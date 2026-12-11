
from app.repositories import CategoryRepository, RemarkRepository


def test_category_repository_returns_a_list():
    """Verify that the category repository returns a list."""
    categories = CategoryRepository().get_all()

    assert isinstance(categories, list)


def test_remark_repository_returns_a_list():
    """Verify that the remark repository returns a list."""
    remarks = RemarkRepository().get_all()

    assert isinstance(remarks, list)


def test_existing_remarks_have_titles():
    """Verify that returned remarks contain non-empty titles."""
    remarks = RemarkRepository().get_all()

    for remark in remarks:
        assert isinstance(remark.title, str)
        assert remark.title.strip()
