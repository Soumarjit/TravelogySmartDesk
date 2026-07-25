"""
Remark repository.
"""

from app.database.database_manager import DatabaseManager
from app.models import Remark


class RemarkRepository:
    """
    Handles remark database operations.
    """

    def __init__(self):
        self.connection = DatabaseManager().connection

    def get_all(self) -> list[Remark]:

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT
                id,
                category_id,
                title,
                content
            FROM remarks
            ORDER BY title;
        """)

        rows = cursor.fetchall()

        remarks = []

        for row in rows:

            remarks.append(
                Remark(
                    id=row["id"],
                    category_id=row["category_id"],
                    title=row["title"],
                    content=row["content"],
                )
            )

        return remarks

    def get_by_category(self, category_id: int):

        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT
                id,
                category_id,
                title,
                content
            FROM remarks
            WHERE category_id = ?
            ORDER BY title;
            """,
            (category_id,),
        )

        rows = cursor.fetchall()

        return [
            Remark(
                id=row["id"],
                category_id=row["category_id"],
                title=row["title"],
                content=row["content"],
            )
            for row in rows
        ]

    def get_by_id(self, remark_id: int):

        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT
                id,
                category_id,
                title,
                content
            FROM remarks
            WHERE id = ?;
            """,
            (remark_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return Remark(
            id=row["id"],
            category_id=row["category_id"],
            title=row["title"],
            content=row["content"],
        )
