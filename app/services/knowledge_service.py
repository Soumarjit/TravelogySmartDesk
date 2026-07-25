"""
Knowledge service.
"""

from app.repositories import (
    CategoryRepository,
    RemarkRepository,
)


class KnowledgeService:
    """
    Business logic for Knowledge Centre.
    """

    def __init__(self):

        self.category_repo = CategoryRepository()
        self.remark_repo = RemarkRepository()

    def get_categories(self):

        return self.category_repo.get_all()

    def get_all_remarks(self):

        return self.remark_repo.get_all()

    def get_remarks_by_category(self, category_id):

        return self.remark_repo.get_by_category(category_id)

    def get_remark(self, remark_id):

        return self.remark_repo.get_by_id(remark_id)
