"""
Database Manager
"""

import sqlite3

from app.utils.logger import logger

from .schema import create_tables, DATABASE_PATH
from .seed_data import CATEGORIES, REMARKS


class DatabaseManager:
    """
    Handles database initialization and seed data.
    """

    def __init__(self):

        self.connection = sqlite3.connect(DATABASE_PATH)
        self.connection.row_factory = sqlite3.Row

        logger.info("Database connected.")

    # ==========================================================
    # Initialize
    # ==========================================================

    def initialize(self):

        create_tables()

        self.seed_database()

    # ==========================================================
    # Seed Database
    # ==========================================================

    def seed_database(self):

        cursor = self.connection.cursor()

        # ------------------------------------------------------
        # Categories
        # ------------------------------------------------------

        cursor.execute("SELECT COUNT(*) FROM categories")

        if cursor.fetchone()[0] == 0:

            cursor.executemany(
                """
                INSERT INTO categories(name)
                VALUES(?)
                """,
                [(category,) for category in CATEGORIES],
            )

            logger.info("Categories inserted.")

        # ------------------------------------------------------
        # Build Category Map
        # ------------------------------------------------------

        cursor.execute("""
            SELECT
                id,
                name
            FROM categories
            """)

        category_map = {row["name"]: row["id"] for row in cursor.fetchall()}

        # ------------------------------------------------------
        # Remarks
        # ------------------------------------------------------

        cursor.execute("SELECT COUNT(*) FROM remarks")

        if cursor.fetchone()[0] == 0:

            records = []

            for remark in REMARKS:

                records.append(
                    (
                        category_map[remark["category"]],
                        remark["title"],
                        remark["content"],
                        remark["keywords"],
                    )
                )

            cursor.executemany(
                """
                INSERT INTO remarks
                (
                    category_id,
                    title,
                    content,
                    keywords
                )

                VALUES
                (
                    ?, ?, ?, ?
                )
                """,
                records,
            )

            logger.info("Remarks inserted.")

        self.connection.commit()

    # ==========================================================
    # Close
    # ==========================================================

    def close(self):

        self.connection.close()

        logger.info("Database connection closed.")
