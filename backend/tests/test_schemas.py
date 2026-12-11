
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import ChangeEvent, RemarkResponse, SyncResponse


def test_remark_defaults_and_fields():
    remark = RemarkResponse(
        id="remark-1",
        category_id="category-1",
        title="VPN troubleshooting",
        content="Check the VPN connection.",
    )

    assert remark.usage_count == 0
    assert remark.keywords == ""


def test_remark_rejects_negative_usage_count():
    with pytest.raises(ValidationError):
        RemarkResponse(
            id="remark-1",
            category_id="category-1",
            title="VPN troubleshooting",
            content="Check the VPN connection.",
            usage_count=-1,
        )


def test_change_event_supports_deletion():
    event = ChangeEvent(
        version=3,
        entity_type="remark",
        entity_id="remark-1",
        operation="delete",
        changed_at=datetime.now(timezone.utc),
    )

    assert event.operation == "delete"
    assert event.data is None


def test_sync_response_has_version_cursor():
    response = SyncResponse(
        changes=[],
        next_version=0,
        has_more=False,
        server_time=datetime.now(timezone.utc),
    )

    assert response.next_version == 0
    assert response.changes == []
