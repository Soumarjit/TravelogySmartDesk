from datetime import datetime, timezone
from time import sleep
from typing import Any
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError
from boto3.dynamodb.types import TypeDeserializer, TypeSerializer
from app.schemas import ChangeEvent, SyncResponse
import hashlib
import json


class RepositoryImportConflict(Exception):
    """Raised when a migration ID is reused with different source data."""


class RepositoryVersionConflict(Exception):
    """Raised when data changes during a validated operation."""


class RepositoryEntityConflict(Exception):
    """Raised when a conditional entity write cannot be completed."""


class DynamoDBRepository:
    """Stores shared SmartDesk data and its ordered change history."""

    def __init__(
        self,
        table_name: str,
        region_name: str = "ap-south-1",
        endpoint_url: str | None = None,
        max_retries: int = 5,
    ):
        self.client = boto3.client(
            "dynamodb",
            region_name=region_name,
            endpoint_url=endpoint_url,
        )
        self.table_name = table_name
        self.max_retries = max_retries
        self.serializer = TypeSerializer()
        self.deserializer = TypeDeserializer()

    def _serialize(self, item: dict[str, Any]) -> dict[str, Any]:
        return {key: self.serializer.serialize(value) for key, value in item.items()}

    def _deserialize(self, item: dict[str, Any]) -> dict[str, Any]:
        return {
            key: self.deserializer.deserialize(value) for key, value in item.items()
        }

    def _ensure_counter(self) -> None:
        response = self.client.get_item(
            TableName=self.table_name,
            Key=self._serialize({"PK": "META", "SK": "VERSION"}),
            ConsistentRead=True,
        )

        if "Item" in response:
            return

        try:
            self.client.put_item(
                TableName=self.table_name,
                Item=self._serialize(
                    {
                        "PK": "META",
                        "SK": "VERSION",
                        "version": 0,
                    }
                ),
                ConditionExpression="attribute_not_exists(PK)",
            )
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise

    def save_entity(
        self,
        entity_type: str,
        entity_id: str,
        data: dict[str, Any],
        *,
        expected_version: int | None = None,
        require_absent: bool = False,
        require_exists: bool = False,
    ) -> int:
        """Create or update an entity with optional conditional protection."""

        if entity_type not in {"category", "remark"}:
            raise ValueError("Unsupported entity type.")

        if not entity_id or data.get("id") != entity_id:
            raise ValueError("Entity ID must match data['id'].")

        if require_absent and require_exists:
            raise ValueError("Conflicting entity conditions.")

        if require_absent:
            entity_condition = "absent"
        elif require_exists:
            entity_condition = "exists"
        else:
            entity_condition = None

        return self._write_change(
            entity_type=entity_type,
            entity_id=entity_id,
            operation="upsert",
            data=data,
            expected_version=expected_version,
            entity_condition=entity_condition,
        )

    def delete_entity(
        self,
        entity_type: str,
        entity_id: str,
        *,
        expected_version: int | None = None,
        require_exists: bool = False,
    ) -> int:
        """Delete an entity with optional existence and version protection."""

        if entity_type not in {"category", "remark"}:
            raise ValueError("Unsupported entity type.")

        if not entity_id:
            raise ValueError("Entity ID is required.")

        return self._write_change(
            entity_type=entity_type,
            entity_id=entity_id,
            operation="delete",
            data=None,
            expected_version=expected_version,
            entity_condition="exists" if require_exists else None,
        )

    def _write_change(
        self,
        entity_type: str,
        entity_id: str,
        operation: str,
        data: dict[str, Any] | None,
        expected_version: int | None = None,
        entity_condition: str | None = None,
    ) -> int:
        self._ensure_counter()

        entity_name = entity_type.upper()
        entity_key = {
            "PK": f"{entity_name}#{entity_id}",
            "SK": entity_name,
        }

        for attempt in range(self.max_retries):
            response = self.client.get_item(
                TableName=self.table_name,
                Key=self._serialize({"PK": "META", "SK": "VERSION"}),
                ConsistentRead=True,
            )
            current_version = self._deserialize(response["Item"])["version"]

            # DynamoDB version counter must be an integer.
            current_version = int(current_version)

            # Reject operations based on outdated validation results.
            if expected_version is not None and current_version != expected_version:
                raise RepositoryVersionConflict(
                    "Shared data changed. Please retry the operation."
                )

            next_version = current_version + 1

            changed_at = datetime.now(timezone.utc).isoformat()
            change_item = {
                "PK": "CHANGELOG",
                "SK": f"V#{next_version:012d}",
                "version": next_version,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "operation": operation,
                "changed_at": changed_at,
                "data": data,
            }

            if operation == "upsert":
                put_action = {
                    "TableName": self.table_name,
                    "Item": self._serialize(
                        {
                            **entity_key,
                            "data": data,
                        }
                    ),
                }
                if entity_condition == "absent":
                    put_action["ConditionExpression"] = (
                        "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                    )

                elif entity_condition == "exists":
                    put_action["ConditionExpression"] = (
                        "attribute_exists(PK) AND attribute_exists(SK)"
                    )

                entity_action = {"Put": put_action}

            else:
                delete_action = {
                    "TableName": self.table_name,
                    "Key": self._serialize(entity_key),
                }

                if entity_condition == "exists":
                    delete_action["ConditionExpression"] = (
                        "attribute_exists(PK) AND attribute_exists(SK)"
                    )

                entity_action = {"Delete": delete_action}

            transaction = [
                entity_action,
                {
                    "Put": {
                        "TableName": self.table_name,
                        "Item": self._serialize(change_item),
                        "ConditionExpression": (
                            "attribute_not_exists(PK) " "AND attribute_not_exists(SK)"
                        ),
                    }
                },
                {
                    "Update": {
                        "TableName": self.table_name,
                        "Key": self._serialize(
                            {
                                "PK": "META",
                                "SK": "VERSION",
                            }
                        ),
                        "UpdateExpression": "SET #version = :next",
                        "ConditionExpression": "#version = :current",
                        "ExpressionAttributeNames": {
                            "#version": "version",
                        },
                        "ExpressionAttributeValues": self._serialize(
                            {
                                ":current": current_version,
                                ":next": next_version,
                            }
                        ),
                    }
                },
            ]

            try:
                self.client.transact_write_items(
                    TransactItems=transaction,
                    ClientRequestToken=str(uuid4()),
                )
                return next_version

            except ClientError as exc:
                error_code = exc.response["Error"]["Code"]
                # The first transaction action is the entity write.
                # A failed entity condition means the record already exists
                # or no longer exists, depending on the requested operation.
                cancellation_reasons = exc.response.get("CancellationReasons", [])

                if (
                    cancellation_reasons
                    and cancellation_reasons[0].get("Code") == "ConditionalCheckFailed"
                ):
                    raise RepositoryEntityConflict(
                        "The entity no longer satisfies the requested operation."
                    ) from exc

                if error_code not in {
                    "TransactionCanceledException",
                    "TransactionConflictException",
                }:
                    raise

                if attempt == self.max_retries - 1:
                    raise

                sleep(0.05 * (attempt + 1))

        raise RuntimeError("Unable to save the change after retries.")

    def import_remark(
        self,
        source_local_id: int,
        data: dict[str, Any],
    ) -> tuple[dict[str, Any], bool]:
        """
        Import a legacy remark exactly once.

        The migration marker and remark are written in one DynamoDB
        transaction. A retry with identical data returns the original
        cloud record instead of creating another one.
        """
        if not isinstance(source_local_id, int) or source_local_id <= 0:
            raise ValueError("A valid source local ID is required.")

        required = {
            "category_id",
            "title",
            "content",
            "keywords",
            "usage_count",
            "created_at",
            "updated_at",
        }
        if not required.issubset(data):
            raise ValueError("Remark import data is incomplete.")

        source_key = f"LOCAL#{source_local_id}"
        marker_key = {
            "PK": "MIGRATION#REMARK#TRAVELOGY_LOCAL_V1",
            "SK": source_key,
        }

        fingerprint = hashlib.sha256(
            json.dumps(
                data,
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":"),
            default=str,
            ).encode("utf-8")
        ).hexdigest()

        def find_existing():
            response = self.client.get_item(
                TableName=self.table_name,
                Key=self._serialize(marker_key),
                ConsistentRead=True,
            )
            item = response.get("Item")
            return self._deserialize(item) if item else None

        existing_marker = find_existing()
        if existing_marker:
            if existing_marker.get("source_hash") != fingerprint:
                raise RepositoryImportConflict(
                    "This local remark ID was already imported with different data."
                )

            existing_remark = self.get_entity(
                "remark", str(existing_marker["cloud_id"])
            )
            if existing_remark is None:
                raise RepositoryImportConflict(
                    "The migration marker exists but its cloud remark is missing."
                )

            return existing_remark, False

        category = self.get_entity("category", str(data["category_id"]))
        if category is None:
            raise ValueError("The destination cloud category does not exist.")

        for attempt in range(self.max_retries):
            # Allocate a unique cloud ID. Gaps after retries are harmless.
            remark_id = self.next_entity_id("remark")

            remark = {
            **data,
            "created_at": (
                data["created_at"].isoformat()
                if isinstance(data["created_at"], datetime)
                else data["created_at"]
            ),
            "updated_at": (
                data["updated_at"].isoformat()
                if isinstance(data["updated_at"], datetime)
                else data["updated_at"]
            ),
            "id": remark_id,
        }

            current_version = self.get_current_version()
            next_version = current_version + 1
            changed_at = datetime.now(timezone.utc).isoformat()

            change_item = {
                "PK": "CHANGELOG",
                "SK": f"V#{next_version:012d}",
                "version": next_version,
                "entity_type": "remark",
                "entity_id": remark_id,
                "operation": "upsert",
                "changed_at": changed_at,
                "data": remark,
            }

            marker = {
                **marker_key,
                "cloud_id": remark_id,
                "source_hash": fingerprint,
                "source_local_id": source_local_id,
            }

            transaction = [
                {
                    "Put": {
                        "TableName": self.table_name,
                        "Item": self._serialize(
                            {
                                "PK": f"REMARK#{remark_id}",
                                "SK": "REMARK",
                                "data": remark,
                            }
                        ),
                        "ConditionExpression": (
                            "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                        ),
                    }
                },
                {
                    "Put": {
                        "TableName": self.table_name,
                        "Item": self._serialize(marker),
                        "ConditionExpression": (
                            "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                        ),
                    }
                },
                {
                    "Put": {
                        "TableName": self.table_name,
                        "Item": self._serialize(change_item),
                        "ConditionExpression": (
                            "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                        ),
                    }
                },
                {
                    "Update": {
                        "TableName": self.table_name,
                        "Key": self._serialize(
                            {
                                "PK": "META",
                                "SK": "VERSION",
                            }
                        ),
                        "UpdateExpression": "SET #version = :next",
                        "ConditionExpression": "#version = :current",
                        "ExpressionAttributeNames": {
                            "#version": "version",
                        },
                        "ExpressionAttributeValues": self._serialize(
                            {
                                ":current": current_version,
                                ":next": next_version,
                            }
                        ),
                    }
                },
            ]

            try:
                self.client.transact_write_items(
                    TransactItems=transaction,
                    ClientRequestToken=str(uuid4()),
                )
                return remark, True

            except ClientError as exc:
                # A concurrent retry may already have completed this import.
                existing_marker = find_existing()
                if existing_marker:
                    if existing_marker.get("source_hash") != fingerprint:
                        raise RepositoryImportConflict(
                            "This local remark ID was imported with different data."
                        ) from exc

                    existing_remark = self.get_entity(
                        "remark", str(existing_marker["cloud_id"])
                    )
                    if existing_remark is None:
                        raise RepositoryImportConflict(
                            "The migration marker exists but its cloud remark is missing."
                        ) from exc

                    return existing_remark, False

                code = exc.response["Error"]["Code"]
                if code not in {
                    "TransactionCanceledException",
                    "TransactionConflictException",
                }:
                    raise

                if attempt == self.max_retries - 1:
                    raise

                sleep(0.05 * (attempt + 1))

        raise RuntimeError("Remark import could not be completed.")

    def get_entity(self, entity_type: str, entity_id: str) -> dict[str, Any] | None:
        """Fetch one category or remark by its ID."""
        if entity_type not in {"category", "remark"}:
            raise ValueError("Unsupported entity type.")

        entity_name = entity_type.upper()

        response = self.client.get_item(
            TableName=self.table_name,
            Key=self._serialize(
                {
                    "PK": f"{entity_name}#{entity_id}",
                    "SK": entity_name,
                }
            ),
            ConsistentRead=True,
        )

        item = response.get("Item")
        if not item:
            return None

        return self._deserialize(item).get("data")

    def list_entities(self, entity_type: str) -> list[dict[str, Any]]:
        """Return all active categories or remarks."""
        return self._list_entities(entity_type)

    def next_entity_id(self, entity_type: str) -> str:
        """
        Allocate a unique numeric string ID using a DynamoDB atomic counter.

        Counter items must be initialized to the existing maximum IDs
        during migration before API writes are enabled.
        """
        if entity_type not in {"category", "remark"}:
            raise ValueError("Unsupported entity type.")

        counter_key = {
            "PK": "META",
            "SK": f"{entity_type.upper()}_ID",
        }

        response = self.client.update_item(
            TableName=self.table_name,
            Key=self._serialize(counter_key),
            UpdateExpression="ADD #counter :one",
            ExpressionAttributeNames={
                "#counter": "last_id",
            },
            ExpressionAttributeValues=self._serialize(
                {
                    ":one": 1,
                }
            ),
            ReturnValues="UPDATED_NEW",
        )

        new_id = self._deserialize(response["Attributes"])["last_id"]
        return str(int(new_id))

    def category_has_remarks(self, category_id: str) -> bool:
        """Check whether any active remark references this category."""
        remarks = self._list_entities("remark")

        return any(
            str(remark.get("category_id")) == str(category_id) for remark in remarks
        )

    def get_changes(
        self,
        since_version: int = 0,
        page_size: int = 100,
    ) -> SyncResponse:
        """Return ordered changes after the supplied version cursor."""

        if since_version < 0:
            raise ValueError("Version cursor cannot be negative.")

        if not 1 <= page_size <= 500:
            raise ValueError("Page size must be between 1 and 500.")

        response = self.client.query(
            TableName=self.table_name,
            KeyConditionExpression="PK = :pk AND SK > :cursor",
            ExpressionAttributeValues=self._serialize(
                {
                    ":pk": "CHANGELOG",
                    ":cursor": f"V#{since_version:012d}",
                }
            ),
            ScanIndexForward=True,
            ConsistentRead=True,
            Limit=page_size + 1,
        )

        items = [self._deserialize(item) for item in response.get("Items", [])]

        has_more = len(items) > page_size or "LastEvaluatedKey" in response

        page_items = items[:page_size]

        changes = [
            ChangeEvent(
                version=int(item["version"]),
                entity_type=item["entity_type"],
                entity_id=item["entity_id"],
                operation=item["operation"],
                changed_at=item["changed_at"],
                data=item.get("data"),
            )
            for item in page_items
        ]

        next_version = changes[-1].version if changes else since_version

        return SyncResponse(
            changes=changes,
            next_version=next_version,
            has_more=has_more,
            server_time=datetime.now(timezone.utc),
        )

    def get_current_version(self) -> int:
        """Return the current shared-data version."""
        return self._get_current_version()

    def _get_current_version(self) -> int:
        """Read the current shared-data version consistently."""
        self._ensure_counter()

        response = self.client.get_item(
            TableName=self.table_name,
            Key=self._serialize({"PK": "META", "SK": "VERSION"}),
            ConsistentRead=True,
        )

        return int(self._deserialize(response["Item"])["version"])

    def _list_entities(self, entity_type: str) -> list[dict[str, Any]]:
        """Read every active entity of the requested type."""
        if entity_type not in {"category", "remark"}:
            raise ValueError("Unsupported entity type.")

        prefix = entity_type.upper()

        items = []
        exclusive_start_key = None

        while True:
            scan_args = {
                "TableName": self.table_name,
                "FilterExpression": ("begins_with(PK, :prefix) AND SK = :entity_type"),
                "ExpressionAttributeValues": self._serialize(
                    {
                        ":prefix": f"{prefix}#",
                        ":entity_type": prefix,
                    }
                ),
                "ConsistentRead": True,
            }

            if exclusive_start_key:
                scan_args["ExclusiveStartKey"] = exclusive_start_key

            response = self.client.scan(**scan_args)

            for item in response.get("Items", []):
                decoded = self._deserialize(item)
                data = decoded.get("data")

                if data:
                    items.append(data)

            exclusive_start_key = response.get("LastEvaluatedKey")

            if not exclusive_start_key:
                break

        return items

    def get_snapshot(self) -> dict[str, Any]:
        """
        Return a consistent snapshot of categories and remarks.

        If a write occurs during the scan, retry so the returned
        version cursor cannot skip a change.
        """
        for attempt in range(self.max_retries):
            version_before = self._get_current_version()

            categories = self._list_entities("category")
            remarks = self._list_entities("remark")

            version_after = self._get_current_version()

            if version_before == version_after:
                return {
                    "categories": categories,
                    "remarks": remarks,
                    "version": version_after,
                    "server_time": datetime.now(timezone.utc),
                }

            if attempt < self.max_retries - 1:
                sleep(0.05 * (attempt + 1))

        raise RuntimeError("Unable to create a consistent snapshot. Please retry.")
