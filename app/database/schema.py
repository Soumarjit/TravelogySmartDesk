"""
SQLite schema for Travelogy SmartDesk.
"""

SCHEMA = """

CREATE TABLE IF NOT EXISTS categories
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL UNIQUE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS remarks
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    category_id INTEGER NOT NULL,

    title TEXT NOT NULL,

    content TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(category_id)
        REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS remark_keywords
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    remark_id INTEGER NOT NULL,

    keyword TEXT NOT NULL,

    FOREIGN KEY(remark_id)
        REFERENCES remarks(id)
);

CREATE TABLE IF NOT EXISTS favourites
(
    remark_id INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS pinned
(
    remark_id INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS recent
(
    remark_id INTEGER PRIMARY KEY,

    last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS settings
(
    key TEXT PRIMARY KEY,

    value TEXT
);

"""
