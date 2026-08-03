"""
Category repository.
"""

import sqlite3

from app.database.database_manager import DatabaseManager
from app.models import Category


class CategoryRepository:
    """
    Handles category database operations.
    """

    def __init__(self):
        self.connection = DatabaseManager().connection

    def get_all(self) -> list[Category]:
        """
        Returns all categories.
        """

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT id, name
            FROM categories
            ORDER BY name;
        """)

        rows = cursor.fetchall()

        return [
            Category(
                id=row["id"],
                name=row["name"],
            )
            for row in rows
        ]

    def get_by_id(self, category_id: int):

        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT id, name
            FROM categories
            WHERE id = ?;
            """,
            (category_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return Category(
            id=row["id"],
            name=row["name"],
        )

    # ==========================================================
    # Statistics
    # ==========================================================

    def get_total_categories(self):
        """
        Returns total number of categories.
        """

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM categories;
        """)

        return cursor.fetchone()[0]
