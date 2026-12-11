from unittest.mock import MagicMock, patch

import pytest
from boto3.dynamodb.types import TypeSerializer

from app.repositories.dynamodb_repository import DynamoDBRepository

serializer = TypeSerializer()


def encode_item(item):
    return {key: serializer.serialize(value) for key, value in item.items()}


@pytest.fixture
def repository():
    with patch("app.repositories.dynamodb_repository.boto3.client") as factory:
        client = MagicMock()
        factory.return_value = client

        repo = DynamoDBRepository(table_name="travelogy-smartdesk-test")

        yield repo, client


def test_get_changes_returns_ordered_events(repository):
    repo, client = repository

    client.query.return_value = {
        "Items": [
            encode_item(
                {
                    "PK": "CHANGELOG",
                    "SK": "V#000000000002",
                    "version": 2,
                    "entity_type": "remark",
                    "entity_id": "remark-1",
                    "operation": "upsert",
                    "changed_at": "2026-10-30T10:00:00+00:00",
                    "data": {"id": "remark-1", "title": "VPN"},
                }
            ),
            encode_item(
                {
                    "PK": "CHANGELOG",
                    "SK": "V#000000000003",
                    "version": 3,
                    "entity_type": "remark",
                    "entity_id": "remark-2",
                    "operation": "delete",
                    "changed_at": "2026-10-30T10:01:00+00:00",
                }
            ),
        ]
    }

    result = repo.get_changes(since_version=1)

    assert [event.version for event in result.changes] == [2, 3]
    assert result.next_version == 3
    assert result.has_more is False


def test_get_changes_supports_pagination(repository):
    repo, client = repository

    client.query.return_value = {
        "Items": [
            encode_item(
                {
                    "PK": "CHANGELOG",
                    "SK": "V#000000000001",
                    "version": 1,
                    "entity_type": "category",
                    "entity_id": "category-1",
                    "operation": "upsert",
                    "changed_at": "2026-10-30T10:00:00+00:00",
                    "data": {"id": "category-1", "name": "Networking"},
                }
            ),
            encode_item(
                {
                    "PK": "CHANGELOG",
                    "SK": "V#000000000002",
                    "version": 2,
                    "entity_type": "remark",
                    "entity_id": "remark-1",
                    "operation": "upsert",
                    "changed_at": "2026-10-30T10:01:00+00:00",
                    "data": {"id": "remark-1", "title": "VPN"},
                }
            ),
        ]
    }

    result = repo.get_changes(since_version=0, page_size=1)

    assert len(result.changes) == 1
    assert result.next_version == 1
    assert result.has_more is True


def test_get_changes_keeps_cursor_when_no_changes(repository):
    repo, client = repository
    client.query.return_value = {"Items": []}

    result = repo.get_changes(since_version=8)

    assert result.changes == []
    assert result.next_version == 8
    assert result.has_more is False


def test_get_changes_rejects_negative_cursor(repository):
    repo, client = repository

    with pytest.raises(ValueError):
        repo.get_changes(since_version=-1)

    client.query.assert_not_called()


def test_get_changes_rejects_invalid_page_size(repository):
    repo, client = repository

    with pytest.raises(ValueError):
        repo.get_changes(page_size=501)

    client.query.assert_not_called()
