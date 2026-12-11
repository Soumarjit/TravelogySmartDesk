"""
Travelogy SmartDesk
Knowledge Service
"""

from app.repositories.category_repository import CategoryRepository
from app.repositories.remark_repository import RemarkRepository


class KnowledgeService:
    """
    Business logic for the Knowledge Centre.
    """

    def __init__(self):
        self.category_repository = CategoryRepository()
        self.remark_repository = RemarkRepository()

    # ==========================================================
    # Categories
    # ==========================================================

    def get_categories(self):
        """
        Returns all categories.
        """
        return self.category_repository.get_all()

    # ==========================================================
    # Remarks
    # ==========================================================

    def get_remarks_by_category(self, category_id):
        """
        Returns all remarks for the selected category.
        """
        return self.remark_repository.get_by_category(category_id)

    def get_all_remarks(self):
        """
        Returns every remark.
        """
        return self.remark_repository.get_all()

    def get_remark(self, remark_id):
        """
        Returns a single remark.
        """
        return self.remark_repository.get_by_id(remark_id)

    # ==========================================================
    # Remark Management
    # ==========================================================

    def create_remark(
        self,
        category_id,
        title,
        content,
        keywords="",
    ):
        """
        Creates a new knowledge base remark.
        """

        return self.remark_repository.create(
            category_id=category_id,
            title=title,
            content=content,
            keywords=keywords,
        )

    def update_remark(
        self,
        remark_id,
        category_id,
        title,
        content,
        keywords="",
    ):
        """
        Updates an existing knowledge base remark.
        """

        return self.remark_repository.update(
            remark_id=remark_id,
            category_id=category_id,
            title=title,
            content=content,
            keywords=keywords,
        )

    # ==========================================================
    # Delete Remark
    # ==========================================================

    def delete_remark(self, remark_id):
        """
        Deletes a knowledge base remark.

        Returns:
            bool: True if deleted, False if not found.
        """

        return self.remark_repository.delete(
            remark_id=remark_id,
        )

    # ==========================================================
    # Search
    # ==========================================================

    def search(self, text):
        """
        Smart ranked search.
        """

        if not text.strip():
            return self.get_all_remarks()

        text = text.lower().strip()

        remarks = self.remark_repository.search(text)

        ranked = []

        for remark in remarks:

            score = 0

            title = remark.title.lower()
            keywords = remark.keywords.lower()
            content = remark.content.lower()

            # Exact title
            if title == text:
                score = 100

            # Starts with
            elif title.startswith(text):
                score = 90

            # Contains title
            elif text in title:
                score = 75

            # Keyword match
            elif text in keywords:
                score = 60

            # Content match
            elif text in content:
                score = 20

            ranked.append((score, remark))

        ranked.sort(key=lambda item: (item[0], item[1].usage_count), reverse=True)

        return [remark for score, remark in ranked]

    # ==========================================================
    # Frequently Used
    # ==========================================================

    def get_frequently_used(self, limit=10):
        return self.remark_repository.get_frequently_used(limit)

    # ==========================================================
    # Usage
    # ==========================================================

    def increment_usage(self, remark_id):
        self.remark_repository.increment_usage(remark_id)

    # ==========================================================
    # Copy Workflow
    # ==========================================================

    def copy_remark(self, remark_id):
        """
        Executes the complete copy workflow.

        Returns:
            Remark | None
        """

        remark = self.get_remark(remark_id)

        if remark is None:
            return None

        # Increase usage count
        self.increment_usage(remark_id)

        # Save to Recent
        self.remark_repository.add_recent(remark_id)

        # Keep only latest 50
        self.remark_repository.trim_recent()

        # Save Clipboard History
        self.remark_repository.add_clipboard_history(
            remark_id,
            remark.content,
        )

        # Keep only latest 10
        self.remark_repository.trim_clipboard_history()

        return remark

    # ==========================================================
    # Favourites
    # ==========================================================

    def is_favourite(self, remark_id):
        """
        Returns True if the remark is marked as favourite.
        """
        return self.remark_repository.is_favourite(remark_id)

    def get_favourites(self):
        """
        Returns all favourite remarks.
        """
        return self.remark_repository.get_favourites()

    def clear_favourites(self):
        """
        Removes all favourites.
        """
        self.remark_repository.clear_favourites()

    def toggle_favourite(self, remark_id):
        """
        Adds or removes a favourite.
        Returns True if the remark is now favourited,
        False if it was removed.
        """

        if self.remark_repository.is_favourite(remark_id):
            self.remark_repository.remove_favourite(remark_id)
            return False

        self.remark_repository.add_favourite(remark_id)
        return True

    # ==========================================================
    # Recent
    # ==========================================================

    def get_recent(self, limit=50):
        """
        Returns recently copied unique remarks.
        """
        return self.remark_repository.get_recent(limit)

    def clear_recent(self):
        """
        Clears recent history.
        """
        self.remark_repository.clear_recent()

    # ==========================================================
    # Clipboard History
    # ==========================================================

    def get_clipboard_history(self, limit=10):
        """
        Returns clipboard history.
        """
        return self.remark_repository.get_clipboard_history(limit)

    def clear_clipboard_history(self):
        """
        Clears clipboard history.
        """
        self.remark_repository.clear_clipboard_history()

    # ==========================================================
    # Dashboard Statistics
    # ==========================================================

    def get_total_categories(self):
        return self.category_repository.get_total_categories()

    def get_total_remarks(self):
        return self.remark_repository.get_total_remarks()

    def get_total_favourites(self):
        return self.remark_repository.get_total_favourites()

    def get_total_recent(self):
        return self.remark_repository.get_total_recent()

    def get_total_clipboard_history(self):
        return self.remark_repository.get_total_clipboard_history()
