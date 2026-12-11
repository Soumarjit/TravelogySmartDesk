import pytest

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import (
    require_authenticated_user,
    require_roles,
)


@pytest.fixture
def test_app():
    """Create an isolated API app for permission tests."""
    app = FastAPI()

    @app.get("/sync")
    def sync_endpoint(
        user=Depends(require_authenticated_user),
    ):
        return {"message": "Sync permitted"}

    @app.post("/remarks")
    def create_remark(
        user=Depends(require_roles("Admin", "TL")),
    ):
        return {"message": "Remark management permitted"}

    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


def authenticate_as(test_app, groups):
    """Mock an authenticated Cognito user with specified groups."""
    test_app.dependency_overrides[require_authenticated_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": groups,
    }


def test_agent_can_access_sync(client, test_app):
    authenticate_as(test_app, ["Agent"])

    response = client.get("/sync")

    assert response.status_code == 200
    assert response.json()["message"] == "Sync permitted"


def test_agent_cannot_create_remarks(client, test_app):
    authenticate_as(test_app, ["Agent"])

    response = client.post("/remarks")

    assert response.status_code == 403


@pytest.mark.parametrize("role", ["Admin", "TL"])
def test_admin_and_tl_can_create_remarks(client, test_app, role):
    authenticate_as(test_app, [role])

    response = client.post("/remarks")

    assert response.status_code == 200
    assert response.json()["message"] == ("Remark management permitted")


def test_unknown_role_cannot_manage_remarks(client, test_app):
    authenticate_as(test_app, ["Employee"])

    response = client.post("/remarks")

    assert response.status_code == 403


def test_user_without_required_group_cannot_manage_remarks(
    client,
    test_app,
):
    authenticate_as(test_app, [])

    response = client.post("/remarks")

    assert response.status_code == 403
