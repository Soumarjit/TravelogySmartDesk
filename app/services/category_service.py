"""
Category service.
"""

from app.repositories import CategoryRepository


class CategoryService:
    """Business logic for categories."""

    def __init__(self):
        self.repository = CategoryRepository()

    def get_categories(self):
        """
        Returns all categories.
        """
        return self.repository.get_all()
