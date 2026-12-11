from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from app.schemas import SyncResponse
from app.services.sync_service import SyncService


@pytest.fixture
def service():
    repository = MagicMock()

    repository.get_changes.return_value = SyncResponse(
        changes=[],
        next_version=5,
        has_more=False,
        server_time=datetime.now(timezone.utc),
    )

    return SyncService(repository), repository


def test_get_changes_delegates_to_repository(service):
    sync_service, repository = service

    result = sync_service.get_changes(
        since_version=3,
        page_size=50,
    )

    repository.get_changes.assert_called_once_with(
        since_version=3,
        page_size=50,
    )

    assert result.next_version == 5


def test_get_changes_uses_default_values(service):
    sync_service, repository = service

    sync_service.get_changes()

    repository.get_changes.assert_called_once_with(
        since_version=0,
        page_size=100,
    )


def test_get_changes_rejects_negative_version(service):
    sync_service, repository = service

    with pytest.raises(ValueError):
        sync_service.get_changes(since_version=-1)

    repository.get_changes.assert_not_called()


def test_get_changes_rejects_invalid_page_size(service):
    sync_service, repository = service

    with pytest.raises(ValueError):
        sync_service.get_changes(page_size=501)

    repository.get_changes.assert_not_called()
