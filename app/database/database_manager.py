"""
Database manager.
"""

import sqlite3
from pathlib import Path

from app.utils.logger import logger

from .schema import SCHEMA
from .seed_data import CATEGORIES, REMARKS


class DatabaseManager:

    DB_PATH = Path("app/database/smartdesk.db")

    def __init__(self):

        self.connection = sqlite3.connect(self.DB_PATH)

        self.connection.row_factory = sqlite3.Row

        logger.info("Database connected.")

    def initialize(self):

        self.create_tables()

        self.seed_database()

    def create_tables(self):

        self.connection.executescript(SCHEMA)

        self.connection.commit()

        logger.info("Database schema created.")

    def seed_database(self):

        cursor = self.connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM categories")

        count = cursor.fetchone()[0]

        if count > 0:

            logger.info("Seed data already exists.")

            return

        cursor.executemany(
            "INSERT INTO categories(name) VALUES(?)",
            CATEGORIES,
        )

        cursor.executemany(
            """
            INSERT INTO remarks
            (
                category_id,
                title,
                content
            )
            VALUES
            (
                ?, ?, ?
            )
            """,
            REMARKS,
        )

        self.connection.commit()

        logger.info("Seed data inserted.")
