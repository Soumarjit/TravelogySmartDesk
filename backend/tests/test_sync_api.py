from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.api.sync import get_sync_service
from app.schemas import SyncResponse


class FakeSyncService:
    """Provides predictable synchronization results."""

    def get_changes(self, since_version=0, page_size=100):
        return SyncResponse(
            changes=[],
            next_version=since_version,
            has_more=False,
            server_time=datetime.now(timezone.utc),
        )


def test_sync_endpoint_returns_changes_without_login():
    """Agents can retrieve incremental changes without authentication."""

    app.dependency_overrides.clear()
    app.dependency_overrides[get_sync_service] = lambda: FakeSyncService()

    try:
        with TestClient(app) as client:
            response = client.get(
                "/sync/changes",
                params={"since_version": 5, "page_size": 50},
            )

        assert response.status_code == 200
        assert response.json()["next_version"] == 5
        assert response.json()["changes"] == []

    finally:
        app.dependency_overrides.clear()


def test_sync_endpoint_rejects_invalid_cursor():
    """Negative synchronization versions must be rejected."""

    app.dependency_overrides.clear()
    app.dependency_overrides[get_sync_service] = lambda: FakeSyncService()

    try:
        with TestClient(app) as client:
            response = client.get(
                "/sync/changes",
                params={"since_version": -1},
            )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


def test_sync_endpoint_is_public():
    """Requests without an Authorization header are accepted."""

    app.dependency_overrides.clear()
    app.dependency_overrides[get_sync_service] = lambda: FakeSyncService()

    try:
        with TestClient(app) as client:
            response = client.get("/sync/changes")

        assert response.status_code == 200

    finally:
        app.dependency_overrides.clear()
