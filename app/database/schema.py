"""
Travelogy SmartDesk
Database Schema
"""

import sqlite3
from pathlib import Path

from app.config.settings import Settings

DATABASE_PATH = Settings().database_path


def get_connection():
    """
    Returns SQLite connection.
    """
    return sqlite3.connect(DATABASE_PATH)


def create_tables():
    """
    Creates all database tables.
    """

    conn = get_connection()
    cursor = conn.cursor()

    # ==========================================================
    # Categories
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    # ==========================================================
    # Remarks
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS remarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            keywords TEXT,
            usage_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(category_id)
            REFERENCES categories(id)
        )
    """)

    # ==========================================================
    # Favourites
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favourites (
            remark_id INTEGER PRIMARY KEY,

            FOREIGN KEY(remark_id)
            REFERENCES remarks(id)
        )
    """)

    # ==========================================================
    # Recent
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recent (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            remark_id INTEGER NOT NULL,
            copied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(remark_id)
            REFERENCES remarks(id)
        )
    """)

    # ==========================================================
    # Clipboard History
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clipboard_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            remark_id INTEGER,
            copied_text TEXT,
            copied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(remark_id)
            REFERENCES remarks(id)
        )
    """)

    # ==========================================================
    # Pinned Templates
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pinned_templates (
            remark_id INTEGER PRIMARY KEY,

            FOREIGN KEY(remark_id)
            REFERENCES remarks(id)
        )
    """)

    # ==========================================================
    # Indexes
    # ==========================================================

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_category
        ON remarks(category_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_title
        ON remarks(title)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_keywords
        ON remarks(keywords)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_usage
        ON remarks(usage_count)
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
