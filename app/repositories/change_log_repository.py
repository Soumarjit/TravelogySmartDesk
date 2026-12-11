"""
Travelogy SmartDesk
Change Log Repository
"""

import sqlite3

from app.database.schema import DATABASE_PATH
from app.models.change_log import ChangeLog


class ChangeLogRepository:
    """Repository responsible for audit/change-log database operations."""

    def __init__(self):
        self.db_path = DATABASE_PATH

    def _connect(self):
        """Create a SQLite connection using the project database."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def create(
        self,
        user_name,
        action,
        remark_id=None,
        remark_title=None,
        old_value=None,
        new_value=None,
    ):
        """Insert a new change-log entry and return its model."""

        conn = self._connect()

        try:
            cursor = conn.execute(
                """
                INSERT INTO change_logs (
                    user_name,
                    action,
                    remark_id,
                    remark_title,
                    old_value,
                    new_value
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_name,
                    action,
                    remark_id,
                    remark_title,
                    old_value,
                    new_value,
                ),
            )

            conn.commit()
            log_id = cursor.lastrowid

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

        return self.get_by_id(log_id)

    def get_by_id(self, log_id):
        """Retrieve a change-log entry by its ID."""

        conn = self._connect()

        try:
            row = conn.execute(
                """
                SELECT
                    id,
                    user_name,
                    action,
                    remark_id,
                    remark_title,
                    old_value,
                    new_value,
                    created_at
                FROM change_logs
                WHERE id = ?
                """,
                (log_id,),
            ).fetchone()

            if row is None:
                return None

            return ChangeLog(
                id=row["id"],
                user_name=row["user_name"],
                action=row["action"],
                remark_id=row["remark_id"],
                remark_title=row["remark_title"],
                old_value=row["old_value"],
                new_value=row["new_value"],
                created_at=row["created_at"],
            )

        finally:
            conn.close()

    def get_all(self, limit=100):
        """Return the newest change-log entries first."""

        if not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")

        conn = self._connect()

        try:
            rows = conn.execute(
                """
                SELECT
                    id,
                    user_name,
                    action,
                    remark_id,
                    remark_title,
                    old_value,
                    new_value,
                    created_at
                FROM change_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

            return [
                ChangeLog(
                    id=row["id"],
                    user_name=row["user_name"],
                    action=row["action"],
                    remark_id=row["remark_id"],
                    remark_title=row["remark_title"],
                    old_value=row["old_value"],
                    new_value=row["new_value"],
                    created_at=row["created_at"],
                )
                for row in rows
            ]

        finally:
            conn.close()
