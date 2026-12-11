from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import require_authenticated_user
from app.api.management import get_repository
from app.repositories.dynamodb_repository import (
    RepositoryEntityConflict,
    RepositoryVersionConflict,
)


class FakeManagementRepository:
    """In-memory repository for management API tests."""

    def __init__(self):
        self.categories = {
            "1": {"id": "1", "name": "Networking"},
        }

        self.remarks = {}
        self.version = 1
        self.category_counter = 1
        self.remark_counter = 0

    def get_current_version(self):
        return self.version

    def list_entities(self, entity_type):
        if entity_type == "category":
            return list(self.categories.values())

        if entity_type == "remark":
            return list(self.remarks.values())

        raise ValueError("Unsupported entity type.")

    def get_entity(self, entity_type, entity_id):
        if entity_type == "category":
            return self.categories.get(entity_id)

        if entity_type == "remark":
            return self.remarks.get(entity_id)

        raise ValueError("Unsupported entity type.")

    def next_entity_id(self, entity_type):
        if entity_type == "category":
            self.category_counter += 1
            return str(self.category_counter)

        if entity_type == "remark":
            self.remark_counter += 1
            return str(self.remark_counter)

        raise ValueError("Unsupported entity type.")

    def save_entity(
        self,
        entity_type,
        entity_id,
        data,
        *,
        expected_version=None,
        require_absent=False,
        require_exists=False,
    ):
        if expected_version is not None and expected_version != self.version:
            raise RepositoryVersionConflict("Version conflict.")

        collection = self.categories if entity_type == "category" else self.remarks

        exists = entity_id in collection

        if require_absent and exists:
            raise RepositoryEntityConflict("Entity already exists.")

        if require_exists and not exists:
            raise RepositoryEntityConflict("Entity does not exist.")

        collection[entity_id] = data.copy()
        self.version += 1

        return self.version

    def delete_entity(
        self,
        entity_type,
        entity_id,
        *,
        expected_version=None,
        require_exists=False,
    ):
        if expected_version is not None and expected_version != self.version:
            raise RepositoryVersionConflict("Version conflict.")

        collection = self.categories if entity_type == "category" else self.remarks

        if require_exists and entity_id not in collection:
            raise RepositoryEntityConflict("Entity does not exist.")

        collection.pop(entity_id, None)
        self.version += 1

        return self.version

    def category_has_remarks(self, category_id):
        return any(
            str(remark.get("category_id")) == str(category_id)
            for remark in self.remarks.values()
        )


@pytest.fixture
def repository():
    return FakeManagementRepository()


@pytest.fixture
def client(repository):
    """Configure an isolated authenticated management API client."""

    app.dependency_overrides.clear()

    app.dependency_overrides[get_repository] = lambda: repository

    app.dependency_overrides[require_authenticated_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": ["Admin"],
    }

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def authenticate_as(role):
    app.dependency_overrides[require_authenticated_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": [role],
    }


# ==========================================================
# Category tests
# ==========================================================


@pytest.mark.parametrize("role", ["Admin", "TL"])
def test_admin_and_tl_can_create_category(client, role):
    authenticate_as(role)

    response = client.post(
        "/categories",
        json={"name": "Hardware"},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Hardware"


def test_agent_cannot_create_category(client):
    authenticate_as("Agent")

    response = client.post(
        "/categories",
        json={"name": "Hardware"},
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_category():
    app.dependency_overrides.clear()

    with TestClient(app) as test_client:
        response = test_client.post(
            "/categories",
            json={"name": "Hardware"},
        )

    assert response.status_code == 401


def test_duplicate_category_name_returns_conflict(client):
    response = client.post(
        "/categories",
        json={"name": "networking"},
    )

    assert response.status_code == 409


def test_update_missing_category_returns_not_found(client):
    response = client.put(
        "/categories/999",
        json={"name": "Hardware"},
    )

    assert response.status_code == 404


def test_category_with_remarks_cannot_be_deleted(client, repository):
    repository.remarks["1"] = {
        "id": "1",
        "category_id": "1",
        "title": "VPN Issue",
        "content": "Check VPN connectivity.",
        "keywords": "vpn",
        "usage_count": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    response = client.delete("/categories/1")

    assert response.status_code == 409
    assert "remarks" in response.json()["detail"]


# ==========================================================
# Remark tests
# ==========================================================


def test_admin_can_create_remark(client):
    response = client.post(
        "/remarks",
        json={
            "category_id": "1",
            "title": "VPN Troubleshooting",
            "content": "Check VPN connectivity.",
            "keywords": "vpn,network",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "VPN Troubleshooting"
    assert data["category_id"] == "1"
    assert data["created_at"] is not None
    assert data["updated_at"] is not None


def test_agent_cannot_create_remark(client):
    authenticate_as("Agent")

    response = client.post(
        "/remarks",
        json={
            "category_id": "1",
            "title": "VPN Troubleshooting",
            "content": "Check VPN connectivity.",
            "keywords": "vpn",
        },
    )

    assert response.status_code == 403


def test_create_remark_with_missing_category_returns_not_found(client):
    response = client.post(
        "/remarks",
        json={
            "category_id": "999",
            "title": "VPN Troubleshooting",
            "content": "Check VPN connectivity.",
            "keywords": "vpn",
        },
    )

    assert response.status_code == 404


def test_update_missing_remark_returns_not_found(client):
    response = client.put(
        "/remarks/999",
        json={
            "category_id": "1",
            "title": "Updated remark",
            "content": "Updated content.",
            "keywords": "updated",
        },
    )

    assert response.status_code == 404


def test_delete_missing_remark_returns_not_found(client):
    response = client.delete("/remarks/999")

    assert response.status_code == 404


def test_tl_can_create_remark(client):
    authenticate_as("TL")

    response = client.post(
        "/remarks",
        json={
            "category_id": "1",
            "title": "Email Issue",
            "content": "Check email configuration.",
            "keywords": "email",
        },
    )

    assert response.status_code == 201


def test_update_existing_remark(client, repository):
    now = datetime.now(timezone.utc).isoformat()

    repository.remarks["1"] = {
        "id": "1",
        "category_id": "1",
        "title": "Old title",
        "content": "Old content",
        "keywords": "old",
        "usage_count": 0,
        "created_at": now,
        "updated_at": now,
    }

    response = client.put(
        "/remarks/1",
        json={
            "category_id": "1",
            "title": "New title",
            "content": "New content",
            "keywords": "new",
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    returned_created_at = response.json()["created_at"].replace("Z", "+00:00")
    assert datetime.fromisoformat(returned_created_at) == datetime.fromisoformat(now)


def test_delete_existing_remark(client, repository):
    now = datetime.now(timezone.utc).isoformat()

    repository.remarks["1"] = {
        "id": "1",
        "category_id": "1",
        "title": "Test remark",
        "content": "Test content",
        "keywords": "test",
        "usage_count": 0,
        "created_at": now,
        "updated_at": now,
    }

    response = client.delete("/remarks/1")

    assert response.status_code == 200
    assert response.json()["deleted"] is True
    assert "1" not in repository.remarks
