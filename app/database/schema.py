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
    # Change Logs
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS change_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_name TEXT NOT NULL,

            action TEXT NOT NULL,

            remark_id INTEGER,

            remark_title TEXT,

            old_value TEXT,

            new_value TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

    # ==========================================================
    # Cloud-to-local ID mappings (shared data cache)
    # ==========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS smartdesk_category_mapping (
            cloud_category_id TEXT PRIMARY KEY,
            local_category_id INTEGER NOT NULL UNIQUE,
            FOREIGN KEY(local_category_id) REFERENCES categories(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS smartdesk_remark_mapping (
            cloud_remark_id TEXT PRIMARY KEY,
            local_remark_id INTEGER NOT NULL UNIQUE,
            FOREIGN KEY(local_remark_id) REFERENCES remarks(id)
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_cloud_category_local
        ON smartdesk_category_mapping(local_category_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_cloud_remark_local
        ON smartdesk_remark_mapping(local_remark_id)
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
