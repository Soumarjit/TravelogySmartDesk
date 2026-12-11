from unittest.mock import MagicMock, patch

import pytest
from botocore.exceptions import ClientError
from boto3.dynamodb.types import TypeDeserializer

from app.repositories.dynamodb_repository import DynamoDBRepository

deserializer = TypeDeserializer()


def decode_item(item):
    return {key: deserializer.deserialize(value) for key, value in item.items()}


@pytest.fixture
def repository():
    with patch("app.repositories.dynamodb_repository.boto3.client") as client_factory:
        client = MagicMock()
        client_factory.return_value = client

        repo = DynamoDBRepository(
            table_name="travelogy-smartdesk-test",
            max_retries=3,
        )

        yield repo, client


def counter_response(version):
    return {
        "Item": {
            "PK": {"S": "META"},
            "SK": {"S": "VERSION"},
            "version": {"N": str(version)},
        }
    }


def test_save_remark_creates_atomic_transaction(repository):
    repo, client = repository

    client.get_item.side_effect = [
        counter_response(0),
        counter_response(0),
    ]

    version = repo.save_entity(
        entity_type="remark",
        entity_id="remark-1",
        data={
            "id": "remark-1",
            "title": "VPN troubleshooting",
            "content": "Check the VPN connection.",
        },
    )

    assert version == 1
    client.transact_write_items.assert_called_once()

    transaction = client.transact_write_items.call_args.kwargs["TransactItems"]

    assert len(transaction) == 3
    assert "Put" in transaction[0]
    assert "Put" in transaction[1]
    assert "Update" in transaction[2]

    event = decode_item(transaction[1]["Put"]["Item"])

    assert event["version"] == 1
    assert event["entity_type"] == "remark"
    assert event["entity_id"] == "remark-1"
    assert event["operation"] == "upsert"


def test_delete_remark_creates_deletion_event(repository):
    repo, client = repository

    client.get_item.side_effect = [
        counter_response(4),
        counter_response(4),
    ]

    version = repo.delete_entity("remark", "remark-1")

    assert version == 5

    transaction = client.transact_write_items.call_args.kwargs["TransactItems"]

    assert "Delete" in transaction[0]

    event = decode_item(transaction[1]["Put"]["Item"])

    assert event["version"] == 5
    assert event["operation"] == "delete"
    assert event["data"] is None


def test_save_rejects_mismatched_entity_id(repository):
    repo, client = repository

    with pytest.raises(ValueError):
        repo.save_entity(
            entity_type="remark",
            entity_id="remark-1",
            data={"id": "different-id"},
        )

    client.transact_write_items.assert_not_called()


def test_save_rejects_unsupported_entity_type(repository):
    repo, client = repository

    with pytest.raises(ValueError):
        repo.save_entity(
            entity_type="user",
            entity_id="user-1",
            data={"id": "user-1"},
        )

    client.transact_write_items.assert_not_called()


def test_transaction_retries_after_version_conflict(repository):
    repo, client = repository

    client.get_item.side_effect = [
        counter_response(0),
        counter_response(0),
        counter_response(1),
    ]

    conflict = ClientError(
        {
            "Error": {
                "Code": "TransactionCanceledException",
                "Message": "Transaction cancelled",
            }
        },
        "TransactWriteItems",
    )

    client.transact_write_items.side_effect = [
        conflict,
        {},
    ]

    with patch("app.repositories.dynamodb_repository.sleep"):
        version = repo.save_entity(
            entity_type="category",
            entity_id="category-1",
            data={
                "id": "category-1",
                "name": "Networking",
            },
        )

    assert version == 2
    assert client.transact_write_items.call_count == 2


def test_save_rejects_empty_entity_id(repository):
    repo, client = repository

    with pytest.raises(ValueError):
        repo.save_entity(
            entity_type="remark",
            entity_id="",
            data={"id": ""},
        )

    client.transact_write_items.assert_not_called()

# ---------------------------------------------------------------------------
# Legacy remark migration tests
# ---------------------------------------------------------------------------

from app.repositories.dynamodb_repository import RepositoryImportConflict


def migration_data(title="VPN troubleshooting"):
    return {
        "category_id": "2",
        "title": title,
        "content": "Check the VPN connection and verify credentials.",
        "keywords": "vpn,network,troubleshooting",
        "usage_count": 7,
        "created_at": "2026-01-10T10:30:00+00:00",
        "updated_at": "2026-02-15T14:45:00+00:00",
    }


def migration_marker(repo, source_local_id, data, cloud_id):
    import hashlib
    import json

    fingerprint = hashlib.sha256(
        json.dumps(
            data,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()

    return repo._serialize({
        "PK": "MIGRATION#REMARK#TRAVELOGY_LOCAL_V1",
        "SK": f"LOCAL#{source_local_id}",
        "cloud_id": cloud_id,
        "source_hash": fingerprint,
        "source_local_id": source_local_id,
    })


def test_import_remark_creates_atomic_transaction_and_preserves_metadata(repository):
    repo, client = repository
    data = migration_data()

    client.get_item.return_value = {}

    repo.next_entity_id = MagicMock(return_value="101")
    repo.get_current_version = MagicMock(return_value=7)
    repo.get_entity = MagicMock(return_value={"id": "2", "name": "Booking"})

    remark, imported = repo.import_remark(1, data)

    assert imported is True
    assert remark["id"] == "101"

    for key, value in data.items():
        assert remark[key] == value

    client.transact_write_items.assert_called_once()

    transaction = client.transact_write_items.call_args.kwargs["TransactItems"]

    assert len(transaction) == 4
    assert "Put" in transaction[0]
    assert "Put" in transaction[1]
    assert "Put" in transaction[2]
    assert "Update" in transaction[3]

    stored_remark = decode_item(transaction[0]["Put"]["Item"])
    marker = decode_item(transaction[1]["Put"]["Item"])
    change = decode_item(transaction[2]["Put"]["Item"])

    assert stored_remark["data"] == remark
    assert marker["cloud_id"] == "101"
    assert marker["source_local_id"] == 1
    assert change["version"] == 8
    assert change["entity_id"] == "101"
    assert change["data"] == remark


def test_import_remark_identical_retry_returns_existing_record(repository):
    repo, client = repository
    data = migration_data()

    marker = migration_marker(repo, 1, data, "101")
    existing_remark = {"id": "101", **data}

    client.get_item.return_value = {"Item": marker}
    repo.get_entity = MagicMock(return_value=existing_remark)

    remark, imported = repo.import_remark(1, data)

    assert imported is False
    assert remark == existing_remark
    client.transact_write_items.assert_not_called()
    repo.get_entity.assert_called_once_with("remark", "101")


def test_import_remark_changed_data_returns_conflict(repository):
    repo, client = repository
    data = migration_data()

    marker = repo._serialize({
        "PK": "MIGRATION#REMARK#TRAVELOGY_LOCAL_V1",
        "SK": "LOCAL#1",
        "cloud_id": "101",
        "source_hash": "different-source-hash",
        "source_local_id": 1,
    })

    client.get_item.return_value = {"Item": marker}

    with pytest.raises(RepositoryImportConflict):
        repo.import_remark(1, data)

    client.transact_write_items.assert_not_called()


def test_import_remark_different_local_ids_allow_duplicate_titles(repository):
    repo, client = repository
    data = migration_data("IROP Cancellation")

    client.get_item.return_value = {}
    repo.next_entity_id = MagicMock(side_effect=["101", "102"])
    repo.get_current_version = MagicMock(side_effect=[7, 8])
    repo.get_entity = MagicMock(return_value={"id": "2", "name": "Booking"})

    first, first_imported = repo.import_remark(10, data)
    second, second_imported = repo.import_remark(11, data)

    assert first_imported is True
    assert second_imported is True

    assert first["id"] == "101"
    assert second["id"] == "102"

    assert first["title"] == second["title"]
    assert client.transact_write_items.call_count == 2


def test_import_remark_transaction_failure_does_not_commit_partial_write(repository):
    repo, client = repository
    data = migration_data()

    client.get_item.side_effect = [{}, {}]

    repo.max_retries = 1
    repo.next_entity_id = MagicMock(return_value="101")
    repo.get_current_version = MagicMock(return_value=7)
    repo.get_entity = MagicMock(return_value={"id": "2", "name": "Booking"})

    failure = ClientError(
        {
            "Error": {
                "Code": "TransactionCanceledException",
                "Message": "Simulated transaction failure",
            }
        },
        "TransactWriteItems",
    )

    client.transact_write_items.side_effect = failure

    with pytest.raises(ClientError):
        repo.import_remark(1, data)

    transaction = client.transact_write_items.call_args.kwargs["TransactItems"]

    # The remark and migration marker must be in the same atomic transaction.
    assert len(transaction) == 4
    assert "Put" in transaction[0]
    assert "Put" in transaction[1]


def test_import_remark_handles_concurrent_identical_import(repository):
    repo, client = repository
    data = migration_data()

    marker = migration_marker(repo, 1, data, "101")
    existing_remark = {"id": "101", **data}

    # First read: no marker. Second read: another request completed the import.
    client.get_item.side_effect = [
        {},
        {"Item": marker},
    ]

    repo.next_entity_id = MagicMock(return_value="102")
    repo.get_current_version = MagicMock(return_value=7)

    repo.get_entity = MagicMock(
        side_effect=[
            {"id": "2", "name": "Booking"},
            existing_remark,
        ]
    )

    client.transact_write_items.side_effect = ClientError(
        {
            "Error": {
                "Code": "TransactionCanceledException",
                "Message": "Concurrent import completed first",
            }
        },
        "TransactWriteItems",
    )

    remark, imported = repo.import_remark(1, data)

    assert imported is False
    assert remark == existing_remark
    client.transact_write_items.assert_called_once()
