"""
Travelogy SmartDesk
Change Log Service
"""

from app.repositories.change_log_repository import ChangeLogRepository


class ChangeLogService:
    """Provides business-level operations for change logs."""

    def __init__(self, repository=None):
        # Allow dependency injection for easier testing.
        self.repository = repository or ChangeLogRepository()

    def record_change(
        self,
        user_name,
        action,
        remark_id=None,
        remark_title=None,
        old_value=None,
        new_value=None,
    ):
        """Record one change made by a user."""
        if not user_name or not user_name.strip():
            raise ValueError("User name is required.")

        if not action or not action.strip():
            raise ValueError("Action is required.")

        return self.repository.create(
            user_name=user_name.strip(),
            action=action.strip(),
            remark_id=remark_id,
            remark_title=remark_title,
            old_value=old_value,
            new_value=new_value,
        )

    def get_change(self, log_id):
        """Retrieve one change-log entry by ID."""
        return self.repository.get_by_id(log_id)

    def get_recent_changes(self, limit=100):
        """Retrieve the newest change-log entries."""
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("Limit must be a positive integer.")

        return self.repository.get_all(limit=limit)
