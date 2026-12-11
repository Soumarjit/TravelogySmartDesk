from fastapi.testclient import TestClient

from app.main import app
from app.api.sync import get_repository


class FakeSnapshotRepository:
    """Provides predictable snapshot data without connecting to AWS."""

    def get_snapshot(self):
        return {
            "categories": [
                {
                    "id": "category-1",
                    "name": "Networking",
                }
            ],
            "remarks": [
                {
                    "id": "remark-1",
                    "category_id": "category-1",
                    "title": "VPN Troubleshooting",
                    "content": "Check the VPN connection.",
                    "keywords": "vpn,network",
                    "usage_count": 0,
                    "updated_at": None,
                }
            ],
            "version": 5,
            "server_time": "2026-11-04T07:00:00Z",
        }


def test_snapshot_endpoint_returns_shared_data_without_login():
    """Agents can download shared categories and remarks without authentication."""

    app.dependency_overrides.clear()
    app.dependency_overrides[get_repository] = lambda: FakeSnapshotRepository()

    try:
        with TestClient(app) as client:
            response = client.get("/sync/snapshot")

        assert response.status_code == 200

        data = response.json()
        assert data["version"] == 5
        assert len(data["categories"]) == 1
        assert data["categories"][0]["name"] == "Networking"
        assert len(data["remarks"]) == 1
        assert data["remarks"][0]["title"] == "VPN Troubleshooting"
        assert "server_time" in data

    finally:
        app.dependency_overrides.clear()


def test_snapshot_endpoint_is_public():
    """Requests without an Authorization header are accepted."""

    app.dependency_overrides.clear()
    app.dependency_overrides[get_repository] = lambda: FakeSnapshotRepository()

    try:
        with TestClient(app) as client:
            response = client.get("/sync/snapshot")

        assert response.status_code == 200

    finally:
        app.dependency_overrides.clear()
