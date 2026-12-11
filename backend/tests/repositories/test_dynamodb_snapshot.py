from unittest.mock import MagicMock

import pytest

from app.repositories.dynamodb_repository import DynamoDBRepository


@pytest.fixture
def repository(monkeypatch):
    """Create a repository with a mocked DynamoDB client."""

    client = MagicMock()

    monkeypatch.setattr(
        "app.repositories.dynamodb_repository.boto3.client",
        lambda *args, **kwargs: client,
    )

    repo = DynamoDBRepository(
        table_name="travelogy-smartdesk-test",
        region_name="ap-south-1",
    )

    return repo, client


def ddb_item(repo, data):
    """Serialize a DynamoDB item."""

    return repo._serialize(data)


def ddb_get_response(repo, data):
    """Build the actual DynamoDB get_item response structure."""

    return {"Item": ddb_item(repo, data)}


def test_snapshot_returns_categories_remarks_and_version(repository):
    repo, client = repository

    client.get_item.return_value = ddb_get_response(
        repo,
        {"PK": "META", "SK": "VERSION", "version": 5},
    )

    client.scan.side_effect = [
        {
            "Items": [
                ddb_item(
                    repo,
                    {
                        "PK": "CATEGORY#cat-1",
                        "SK": "CATEGORY",
                        "data": {"id": "cat-1", "name": "Networking"},
                    },
                )
            ]
        },
        {
            "Items": [
                ddb_item(
                    repo,
                    {
                        "PK": "REMARK#remark-1",
                        "SK": "REMARK",
                        "data": {
                            "id": "remark-1",
                            "category_id": "cat-1",
                            "title": "VPN Troubleshooting",
                            "content": "Check the VPN connection.",
                            "keywords": "vpn,network",
                            "usage_count": 0,
                            "updated_at": None,
                        },
                    },
                )
            ]
        },
    ]

    snapshot = repo.get_snapshot()

    assert snapshot["version"] == 5
    assert len(snapshot["categories"]) == 1
    assert snapshot["categories"][0]["name"] == "Networking"
    assert len(snapshot["remarks"]) == 1
    assert snapshot["remarks"][0]["title"] == "VPN Troubleshooting"
    assert snapshot["server_time"] is not None

    assert client.scan.call_count == 2


def test_snapshot_handles_paginated_scan_results(repository):
    repo, client = repository

    client.get_item.return_value = ddb_get_response(
        repo,
        {"PK": "META", "SK": "VERSION", "version": 3},
    )

    client.scan.side_effect = [
        {
            "Items": [
                ddb_item(
                    repo,
                    {
                        "PK": "CATEGORY#cat-1",
                        "SK": "CATEGORY",
                        "data": {"id": "cat-1", "name": "Networking"},
                    },
                )
            ],
            "LastEvaluatedKey": {
                "PK": {"S": "CATEGORY#cat-1"},
                "SK": {"S": "CATEGORY"},
            },
        },
        {
            "Items": [
                ddb_item(
                    repo,
                    {
                        "PK": "CATEGORY#cat-2",
                        "SK": "CATEGORY",
                        "data": {"id": "cat-2", "name": "Hardware"},
                    },
                )
            ]
        },
        {"Items": []},
    ]

    snapshot = repo.get_snapshot()

    assert snapshot["version"] == 3
    assert len(snapshot["categories"]) == 2

    assert {item["name"] for item in snapshot["categories"]} == {
        "Networking",
        "Hardware",
    }

    assert client.scan.call_count == 3

    second_scan_args = client.scan.call_args_list[1].kwargs
    assert "ExclusiveStartKey" in second_scan_args


def test_snapshot_retries_when_version_changes(repository):
    repo, client = repository

    repo.max_retries = 2

    versions = iter([1, 1, 2, 2, 2, 2, 2, 2])

    client.get_item.side_effect = lambda **kwargs: ddb_get_response(
        repo,
        {
            "PK": "META",
            "SK": "VERSION",
            "version": next(versions),
        },
    )

    client.scan.return_value = {"Items": []}

    snapshot = repo.get_snapshot()

    assert snapshot["version"] == 2
    assert client.scan.call_count == 4
