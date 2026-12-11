"""
Travelogy SmartDesk
Remark Repository
"""

import sqlite3

from app.database.schema import DATABASE_PATH
from app.models.remark import Remark


class RemarkRepository:
    """
    Repository responsible for all Remark database operations.
    """

    def __init__(self):
        self.db_path = DATABASE_PATH

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # ==========================================================
    # Fetch Methods
    # ==========================================================

    def get_all(self):
        conn = self._connect()

        rows = conn.execute("""
            SELECT
                r.id,
                r.category_id,
                c.name AS category_name,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            LEFT JOIN categories c
                ON r.category_id = c.id
            ORDER BY r.title
        """).fetchall()

        conn.close()

        return [Remark.from_row(tuple(row)) for row in rows]

    def get_by_id(self, remark_id):

        conn = self._connect()

        row = conn.execute(
            """
            SELECT
                r.id,
                r.category_id,
                c.name AS category_name,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            LEFT JOIN categories c
                ON r.category_id = c.id
            WHERE r.id=?
            """,
            (remark_id,),
        ).fetchone()

        conn.close()

        if row:
            return Remark.from_row(tuple(row))

        return None

    def get_by_category(self, category_id):

        conn = self._connect()

        rows = conn.execute(
            """
            SELECT
                r.id,
                r.category_id,
                c.name AS category_name,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            LEFT JOIN categories c
                ON r.category_id = c.id
            WHERE r.category_id=?
            ORDER BY r.title
            """,
            (category_id,),
        ).fetchall()

        conn.close()

        return [Remark.from_row(tuple(row)) for row in rows]

    # ==========================================================
    # Search
    # ==========================================================

    def search(self, text):

        conn = self._connect()

        pattern = f"%{text}%"

        rows = conn.execute(
            """
            SELECT
                r.id,
                r.category_id,
                c.name AS category_name,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            LEFT JOIN categories c
                ON r.category_id = c.id
            WHERE
                r.title LIKE ?
                OR r.keywords LIKE ?
                OR r.content LIKE ?
            ORDER BY
                r.title
            """,
            (pattern, pattern, pattern),
        ).fetchall()

        conn.close()

        return [Remark.from_row(tuple(row)) for row in rows]

    # ==========================================================
    # Create
    # ==========================================================

    def create(self, category_id, title, content, keywords=""):
        """
        Create a new remark.
        """

        conn = self._connect()

        cursor = conn.execute(
            """
            INSERT INTO remarks (
                category_id,
                title,
                content,
                keywords
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                category_id,
                title,
                content,
                keywords,
            ),
        )

        conn.commit()

        remark_id = cursor.lastrowid

        conn.close()

        return self.get_by_id(remark_id)

    # ==========================================================
    # Update
    # ==========================================================

    def update(
        self,
        remark_id,
        category_id,
        title,
        content,
        keywords="",
    ):
        """
        Update an existing remark.
        """

        conn = self._connect()

        conn.execute(
            """
            UPDATE remarks
            SET
                category_id = ?,
                title = ?,
                content = ?,
                keywords = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                category_id,
                title,
                content,
                keywords,
                remark_id,
            ),
        )

        conn.commit()
        conn.close()

        return self.get_by_id(remark_id)

    # ==========================================================
    # Delete
    # ==========================================================

    def delete(self, remark_id):
        """
        Delete a remark and its dependent local records.
        """

        conn = self._connect()

        try:
            # Verify that the remark exists.
            row = conn.execute(
                """
                SELECT id
                FROM remarks
                WHERE id = ?
                """,
                (remark_id,),
            ).fetchone()

            if row is None:
                return False

            # Remove dependent records before deleting the remark.
            conn.execute(
                "DELETE FROM favourites WHERE remark_id = ?",
                (remark_id,),
            )

            conn.execute(
                "DELETE FROM recent WHERE remark_id = ?",
                (remark_id,),
            )

            conn.execute(
                "DELETE FROM clipboard_history WHERE remark_id = ?",
                (remark_id,),
            )

            conn.execute(
                "DELETE FROM pinned_templates WHERE remark_id = ?",
                (remark_id,),
            )

            # Delete the remark itself.
            conn.execute(
                "DELETE FROM remarks WHERE id = ?",
                (remark_id,),
            )

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # ==========================================================
    # Usage Count
    # ==========================================================

    def increment_usage(self, remark_id):

        conn = self._connect()

        conn.execute(
            """
            UPDATE remarks
            SET usage_count = usage_count + 1
            WHERE id=?
        """,
            (remark_id,),
        )

        conn.commit()
        conn.close()

    # ==========================================================
    # Frequently Used
    # ==========================================================

    def get_frequently_used(self, limit=10):

        conn = self._connect()

        rows = conn.execute(
            """
            SELECT
                r.id,
                r.category_id,
                c.name AS category_name,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            INNER JOIN categories c ON r.category_id = c.id
            WHERE r.usage_count > 0
            ORDER BY r.usage_count DESC, r.title
            LIMIT ?
        """,
            (limit,),
        ).fetchall()

        conn.close()

        return [Remark.from_row(tuple(row)) for row in rows]

    # ==========================================================
    # Recent
    # ==========================================================

    def add_recent(self, remark_id):
        """
        Save copied remark to Recent.
        """

        conn = self._connect()

        conn.execute(
            """
            INSERT INTO recent (remark_id)
            VALUES (?)
            """,
            (remark_id,),
        )

        conn.commit()
        conn.close()

    def trim_recent(self, limit=50):
        """
        Keep only the latest recent records.
        """

        conn = self._connect()

        conn.execute(
            """
            DELETE FROM recent
            WHERE id NOT IN
            (
                SELECT id
                FROM recent
                ORDER BY copied_at DESC
                LIMIT ?
            )
            """,
            (limit,),
        )

        conn.commit()
        conn.close()

    def clear_recent(self):
        """
        Clear all recent history.
        """

        conn = self._connect()

        conn.execute("""
            DELETE FROM recent
            """)

        conn.commit()
        conn.close()

    # ==========================================================
    # Clipboard History
    # ==========================================================

    def add_clipboard_history(self, remark_id, copied_text):
        """
        Save copied text to clipboard history.
        """

        conn = self._connect()

        conn.execute(
            """
            INSERT INTO clipboard_history
            (
                remark_id,
                copied_text
            )
            VALUES
            (
                ?, ?
            )
            """,
            (
                remark_id,
                copied_text,
            ),
        )

        conn.commit()
        conn.close()

    def trim_clipboard_history(self, limit=10):
        """
        Keep only the latest clipboard records.
        """

        conn = self._connect()

        conn.execute(
            """
            DELETE FROM clipboard_history
            WHERE id NOT IN
            (
                SELECT id
                FROM clipboard_history
                ORDER BY copied_at DESC
                LIMIT ?
            )
            """,
            (limit,),
        )

        conn.commit()
        conn.close()

    def get_clipboard_history(self, limit=10):
        """
        Returns clipboard history.
        """

        conn = self._connect()

        rows = conn.execute(
            """
            SELECT
                copied_text
            FROM clipboard_history
            ORDER BY copied_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        conn.close()

        return [row["copied_text"] for row in rows]

    def clear_clipboard_history(self):
        """
        Clears clipboard history.
        """

        conn = self._connect()

        conn.execute("""
            DELETE FROM clipboard_history
            """)

        conn.commit()
        conn.close()

    # ==========================================================
    # Favourites
    # ==========================================================

    def is_favourite(self, remark_id):
        """
        Returns True if remark is marked as favourite.
        """

        conn = self._connect()

        row = conn.execute(
            """
            SELECT 1
            FROM favourites
            WHERE remark_id = ?
            """,
            (remark_id,),
        ).fetchone()

        conn.close()

        return row is not None

    def add_favourite(self, remark_id):
        """
        Add remark to favourites.
        """

        conn = self._connect()

        conn.execute(
            """
            INSERT OR IGNORE INTO favourites (remark_id)
            VALUES (?)
            """,
            (remark_id,),
        )

        conn.commit()
        conn.close()

    def remove_favourite(self, remark_id):
        """
        Remove remark from favourites.
        """

        conn = self._connect()

        conn.execute(
            """
            DELETE FROM favourites
            WHERE remark_id = ?
            """,
            (remark_id,),
        )

        conn.commit()
        conn.close()

    def get_favourites(self):
        """
        Returns all favourite remarks.
        """

        conn = self._connect()

        rows = conn.execute("""
            SELECT
                r.id,
                r.category_id,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            INNER JOIN favourites f
                ON r.id = f.remark_id
            ORDER BY r.title
            """).fetchall()

        conn.close()

        return [Remark.from_row(tuple(row)) for row in rows]

    def clear_favourites(self):
        """
        Removes all favourites.
        """

        conn = self._connect()

        conn.execute("""
            DELETE FROM favourites
            """)

        conn.commit()
        conn.close()

    # ==========================================================
    # Recent
    # ==========================================================

    def get_recent(self, limit=50):
        """
        Returns unique recently copied remarks.
        """

        conn = self._connect()

        rows = conn.execute(
            """
            SELECT
                r.id,
                r.category_id,
                r.title,
                r.content,
                r.keywords,
                r.usage_count,
                r.created_at,
                r.updated_at
            FROM remarks r
            INNER JOIN
            (
                SELECT
                    remark_id,
                    MAX(copied_at) AS last_copied
                FROM recent
                GROUP BY remark_id
            ) recent_unique
                ON r.id = recent_unique.remark_id
            ORDER BY recent_unique.last_copied DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        conn.close()

        return [Remark.from_row(tuple(row)) for row in rows]

    # ==========================================================
    # Dashboard Statistics
    # ==========================================================

    def get_total_remarks(self):

        conn = self._connect()

        total = conn.execute("""
            SELECT COUNT(*)
            FROM remarks
            """).fetchone()[0]

        conn.close()

        return total

    def get_total_favourites(self):

        conn = self._connect()

        total = conn.execute("""
            SELECT COUNT(*)
            FROM favourites
            """).fetchone()[0]

        conn.close()

        return total

    def get_total_recent(self):

        conn = self._connect()

        total = conn.execute("""
            SELECT COUNT(*)
            FROM recent
            """).fetchone()[0]

        conn.close()

        return total

    def get_total_clipboard_history(self):

        conn = self._connect()

        total = conn.execute("""
            SELECT COUNT(*)
            FROM clipboard_history
            """).fetchone()[0]

        conn.close()

        return total
