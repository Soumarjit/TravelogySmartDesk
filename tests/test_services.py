
"""Unit tests for the KnowledgeService business-logic layer."""

from unittest.mock import MagicMock

import pytest

from app.services.knowledge_service import KnowledgeService


@pytest.fixture
def service():
    """Create a service with mocked repositories."""
    instance = KnowledgeService()

    # Prevent tests from accessing or modifying the real database.
    instance.category_repository = MagicMock()
    instance.remark_repository = MagicMock()

    return instance


def test_get_categories_delegates_to_repository(service):
    expected = [MagicMock(), MagicMock()]
    service.category_repository.get_all.return_value = expected

    result = service.get_categories()

    assert result == expected
    service.category_repository.get_all.assert_called_once_with()


def test_get_all_remarks_delegates_to_repository(service):
    expected = [MagicMock(), MagicMock()]
    service.remark_repository.get_all.return_value = expected

    result = service.get_all_remarks()

    assert result == expected
    service.remark_repository.get_all.assert_called_once_with()


def test_get_remarks_by_category_passes_category_id(service):
    expected = [MagicMock()]
    service.remark_repository.get_by_category.return_value = expected

    result = service.get_remarks_by_category(5)

    assert result == expected
    service.remark_repository.get_by_category.assert_called_once_with(5)


def test_get_remark_returns_none_when_not_found(service):
    service.remark_repository.get_by_id.return_value = None

    result = service.get_remark(-999999)

    assert result is None
    service.remark_repository.get_by_id.assert_called_once_with(-999999)


def test_create_remark_passes_arguments_to_repository(service):
    expected = MagicMock()
    service.remark_repository.create.return_value = expected

    result = service.create_remark(
        category_id=1,
        title="Unit Test Remark",
        content="Temporary test content",
        keywords="unit,test",
    )

    assert result is expected
    service.remark_repository.create.assert_called_once_with(
        category_id=1,
        title="Unit Test Remark",
        content="Temporary test content",
        keywords="unit,test",
    )


def test_update_remark_passes_arguments_to_repository(service):
    expected = MagicMock()
    service.remark_repository.update.return_value = expected

    result = service.update_remark(
        remark_id=10,
        category_id=2,
        title="Updated Remark",
        content="Updated content",
        keywords="updated",
    )

    assert result is expected
    service.remark_repository.update.assert_called_once_with(
        remark_id=10,
        category_id=2,
        title="Updated Remark",
        content="Updated content",
        keywords="updated",
    )


@pytest.mark.parametrize(
    ("repository_result", "expected"),
    [(True, True), (False, False)],
)
def test_delete_remark_returns_repository_result(
    service, repository_result, expected
):
    service.remark_repository.delete.return_value = repository_result

    result = service.delete_remark(10)

    assert result is expected
    service.remark_repository.delete.assert_called_once_with(remark_id=10)


def test_search_with_blank_text_returns_all_remarks(service):
    expected = [MagicMock(), MagicMock()]
    service.remark_repository.get_all.return_value = expected

    result = service.search("   ")

    assert result == expected
    service.remark_repository.get_all.assert_called_once_with()
    service.remark_repository.search.assert_not_called()


def test_get_frequently_used_passes_limit(service):
    expected = [MagicMock()]
    service.remark_repository.get_frequently_used.return_value = expected

    result = service.get_frequently_used(limit=5)

    assert result == expected
    service.remark_repository.get_frequently_used.assert_called_once_with(5)


def test_increment_usage_delegates_to_repository(service):
    service.increment_usage(10)

    service.remark_repository.increment_usage.assert_called_once_with(10)


def test_copy_remark_returns_none_when_missing(service):
    service.remark_repository.get_by_id.return_value = None

    result = service.copy_remark(999999)

    assert result is None
    service.remark_repository.increment_usage.assert_not_called()
    service.remark_repository.add_recent.assert_not_called()
    service.remark_repository.add_clipboard_history.assert_not_called()


def test_toggle_favourite_adds_when_not_favourite(service):
    service.remark_repository.is_favourite.return_value = False

    result = service.toggle_favourite(10)

    assert result is True
    service.remark_repository.add_favourite.assert_called_once_with(10)
    service.remark_repository.remove_favourite.assert_not_called()


def test_toggle_favourite_removes_when_already_favourite(service):
    service.remark_repository.is_favourite.return_value = True

    result = service.toggle_favourite(10)

    assert result is False
    service.remark_repository.remove_favourite.assert_called_once_with(10)
    service.remark_repository.add_favourite.assert_not_called()


def test_dashboard_total_methods_delegate_to_repositories(service):
    service.category_repository.get_total_categories.return_value = 11
    service.remark_repository.get_total_remarks.return_value = 68
    service.remark_repository.get_total_favourites.return_value = 3
    service.remark_repository.get_total_recent.return_value = 4
    service.remark_repository.get_total_clipboard_history.return_value = 5

    assert service.get_total_categories() == 11
    assert service.get_total_remarks() == 68
    assert service.get_total_favourites() == 3
    assert service.get_total_recent() == 4
    assert service.get_total_clipboard_history() == 5
