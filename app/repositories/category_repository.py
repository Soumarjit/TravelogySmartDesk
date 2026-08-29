"""
Category repository.
"""

import sqlite3

from app.database.schema import DATABASE_PATH
from app.models import Category


class CategoryRepository:
    """
    Handles category database operations.

    Each operation creates its own SQLite connection so the
    repository can safely be used by background worker threads.
    """

    def __init__(self):
        self.db_path = DATABASE_PATH

    def _connect(self):
        """
        Create a new SQLite connection for the current operation.
        """

        conn = sqlite3.connect(
            self.db_path,
            timeout=5,
        )

        conn.row_factory = sqlite3.Row

        return conn

    # ==========================================================
    # Fetch Methods
    # ==========================================================

    def get_all(self) -> list[Category]:
        """
        Returns all categories.
        """

        conn = self._connect()

        try:
            rows = conn.execute("""
                SELECT
                    id,
                    name
                FROM categories
                ORDER BY name;
                """).fetchall()

            return [
                Category(
                    id=row["id"],
                    name=row["name"],
                )
                for row in rows
            ]

        finally:
            conn.close()

    def get_by_id(self, category_id: int):
        """
        Returns a category by ID.
        """

        conn = self._connect()

        try:
            row = conn.execute(
                """
                SELECT
                    id,
                    name
                FROM categories
                WHERE id = ?;
                """,
                (category_id,),
            ).fetchone()

            if row is None:
                return None

            return Category(
                id=row["id"],
                name=row["name"],
            )

        finally:
            conn.close()

    # ==========================================================
    # Statistics
    # ==========================================================

    def get_total_categories(self):
        """
        Returns total number of categories.
        """

        conn = self._connect()

        try:
            return conn.execute("""
                SELECT COUNT(*)
                FROM categories;
                """).fetchone()[0]

        finally:
            conn.close()
