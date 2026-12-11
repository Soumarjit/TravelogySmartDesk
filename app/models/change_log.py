"""
Travelogy SmartDesk
Change Log Model
"""


class ChangeLog:
    """Represents a single audit-log entry."""

    def __init__(
        self,
        id=None,
        user_name=None,
        action=None,
        remark_id=None,
        remark_title=None,
        old_value=None,
        new_value=None,
        created_at=None,
    ):
        self.id = id
        self.user_name = user_name
        self.action = action
        self.remark_id = remark_id
        self.remark_title = remark_title
        self.old_value = old_value
        self.new_value = new_value
        self.created_at = created_at
