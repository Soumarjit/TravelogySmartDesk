"""
Knowledge Service.
"""

from app.repositories import (
    CategoryRepository,
    RemarkRepository,
)


class KnowledgeService:
    """Business logic for the Knowledge Centre."""

    def __init__(self):

        self.category_repository = CategoryRepository()
        self.remark_repository = RemarkRepository()

    # ---------------------------------------------------------
    # Categories
    # ---------------------------------------------------------

    def get_categories(self):
        return self.category_repository.get_all()

    # ---------------------------------------------------------
    # Remarks
    # ---------------------------------------------------------

    def get_remarks_by_category(self, category_id):
        return self.remark_repository.get_by_category(category_id)

    def get_all_remarks(self):
        return self.remark_repository.get_all()
