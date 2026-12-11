"""Safely synchronize shared cloud data into the local SQLite cache.

Cloud identifiers and local SQLite primary keys are separate namespaces.
The mapping tables below preserve that distinction without rewriting existing
local records or their foreign-key relationships.
"""

import sqlite3

from app.database.schema import DATABASE_PATH
from app.services.cloud_api_client import CloudApiClient, CloudApiError


class CloudSyncError(RuntimeError):
    """Raised when cloud data cannot safely update the local cache."""


class CloudSyncService:
    def __init__(self, api_client=None, db_path=None):
        self.api_client = api_client or CloudApiClient()
        self.db_path = db_path or DATABASE_PATH

    @staticmethod
    def _validate_id(value, field_name):
        try:
            result = int(value)
        except (TypeError, ValueError):
            raise CloudSyncError(f"Invalid {field_name} in cloud snapshot.") from None

        if result <= 0:
            raise CloudSyncError(f"Invalid {field_name} in cloud snapshot.")

        return str(result)

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _ensure_mapping_tables(conn):
        conn.execute("""
            CREATE TABLE IF NOT EXISTS smartdesk_category_mapping (
                cloud_category_id TEXT PRIMARY KEY,
                local_category_id INTEGER NOT NULL UNIQUE,
                FOREIGN KEY(local_category_id) REFERENCES categories(id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS smartdesk_remark_mapping (
                cloud_remark_id TEXT PRIMARY KEY,
                local_remark_id INTEGER NOT NULL UNIQUE,
                FOREIGN KEY(local_remark_id) REFERENCES remarks(id)
            )
        """)

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_cloud_category_local "
            "ON smartdesk_category_mapping(local_category_id)"
        )

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_cloud_remark_local "
            "ON smartdesk_remark_mapping(local_remark_id)"
        )

    def refresh_snapshot(self):
        """Fetch and transactionally upsert cloud records through ID mappings."""
        try:
            snapshot = self.api_client.get_snapshot()
        except CloudApiError:
            raise
        except Exception as exc:
            raise CloudSyncError(f"Unable to retrieve cloud snapshot: {exc}") from exc

        if not isinstance(snapshot, dict):
            raise CloudSyncError("Invalid cloud snapshot response.")

        raw_categories = snapshot.get("categories")
        raw_remarks = snapshot.get("remarks")

        if not isinstance(raw_categories, list) or not isinstance(raw_remarks, list):
            raise CloudSyncError("Cloud snapshot is missing categories or remarks.")

        categories, category_ids = [], set()

        for item in raw_categories:
            if not isinstance(item, dict):
                raise CloudSyncError("Invalid category record.")

            cloud_id = self._validate_id(item.get("id"), "category ID")
            name = str(item.get("name") or "").strip()

            if not name or len(name) > 100 or cloud_id in category_ids:
                raise CloudSyncError("Invalid or duplicate category.")

            category_ids.add(cloud_id)
            categories.append((cloud_id, name))

        remarks, remark_ids = [], set()

        for item in raw_remarks:
            if not isinstance(item, dict):
                raise CloudSyncError("Invalid remark record.")

            cloud_id = self._validate_id(item.get("id"), "remark ID")
            cloud_category_id = self._validate_id(
                item.get("category_id"), "category ID"
            )

            if cloud_category_id not in category_ids:
                raise CloudSyncError(
                    f"Remark {cloud_id} references a missing category."
                )

            title = str(item.get("title") or "").strip()
            content = str(item.get("content") or "")
            keywords = str(item.get("keywords") or "")

            if not title or cloud_id in remark_ids:
                raise CloudSyncError("Invalid or duplicate remark.")

            remark_ids.add(cloud_id)

            remarks.append(
                (
                    cloud_id,
                    cloud_category_id,
                    title,
                    content,
                    keywords,
                    item.get("created_at"),
                    item.get("updated_at"),
                )
            )

        conn = self._connect()

        try:
            conn.execute("BEGIN IMMEDIATE")
            self._ensure_mapping_tables(conn)

            cloud_to_local_categories = {}

            for cloud_id, name in categories:
                mapped = conn.execute(
                    "SELECT local_category_id FROM smartdesk_category_mapping "
                    "WHERE cloud_category_id = ?",
                    (cloud_id,),
                ).fetchone()

                if mapped:
                    local_id = int(mapped["local_category_id"])

                    existing = conn.execute(
                        "SELECT id FROM categories WHERE id = ?",
                        (local_id,),
                    ).fetchone()

                    if not existing:
                        raise CloudSyncError(
                            f"Category mapping {cloud_id} points to missing "
                            f"local category {local_id}."
                        )

                    # Do not silently merge/rename a different local category.
                    conflict = conn.execute(
                        "SELECT id FROM categories "
                        "WHERE lower(trim(name)) = lower(trim(?)) AND id <> ?",
                        (name, local_id),
                    ).fetchone()

                    if conflict:
                        raise CloudSyncError(
                            f"Cannot sync cloud category '{name}': its name "
                            f"already belongs to local category ID "
                            f"{conflict['id']}. Resolve the duplicate name first."
                        )

                    conn.execute(
                        "UPDATE categories SET name = ? WHERE id = ?",
                        (name, local_id),
                    )

                else:
                    # Reuse an exact-name local category only if it is not
                    # mapped to another cloud entity.
                    local = conn.execute(
                        """SELECT c.id FROM categories c
                           LEFT JOIN smartdesk_category_mapping m
                             ON m.local_category_id = c.id
                           WHERE lower(trim(c.name)) = lower(trim(?))
                             AND m.local_category_id IS NULL LIMIT 1""",
                        (name,),
                    ).fetchone()

                    if local:
                        local_id = int(local["id"])

                    else:
                        # A same-name mapped category cannot be reused for a
                        # second cloud entity.
                        conflict = conn.execute(
                            "SELECT id FROM categories "
                            "WHERE lower(trim(name)) = lower(trim(?)) LIMIT 1",
                            (name,),
                        ).fetchone()

                        if conflict:
                            raise CloudSyncError(
                                f"Cloud category '{name}' conflicts with "
                                "an already mapped local category."
                            )

                        cur = conn.execute(
                            "INSERT INTO categories(name) VALUES (?)",
                            (name,),
                        )
                        local_id = int(cur.lastrowid)

                    conn.execute(
                        "INSERT INTO smartdesk_category_mapping"
                        "(cloud_category_id, local_category_id) VALUES (?, ?)",
                        (cloud_id, local_id),
                    )

                cloud_to_local_categories[cloud_id] = local_id

            # Synchronize cloud remarks through their ID mappings.
            for (
                cloud_id,
                cloud_category_id,
                title,
                content,
                keywords,
                created_at,
                updated_at,
            ) in remarks:

                local_category_id = cloud_to_local_categories[cloud_category_id]

                mapped = conn.execute(
                    "SELECT local_remark_id FROM smartdesk_remark_mapping "
                    "WHERE cloud_remark_id = ?",
                    (cloud_id,),
                ).fetchone()

                if mapped:
                    local_id = int(mapped["local_remark_id"])

                    exists = conn.execute(
                        "SELECT id FROM remarks WHERE id = ?",
                        (local_id,),
                    ).fetchone()

                    if not exists:
                        raise CloudSyncError(
                            f"Remark mapping {cloud_id} points to missing "
                            f"local remark {local_id}."
                        )

                    conn.execute(
                        """UPDATE remarks
                           SET category_id = ?, title = ?, content = ?,
                               keywords = ?,
                               updated_at = COALESCE(?, CURRENT_TIMESTAMP)
                           WHERE id = ?""",
                        (
                            local_category_id,
                            title,
                            content,
                            keywords,
                            updated_at,
                            local_id,
                        ),
                    )

                else:
                    cur = conn.execute(
                        """INSERT INTO remarks(
                               category_id, title, content, keywords,
                               usage_count, created_at, updated_at
                           )
                           VALUES (?, ?, ?, ?, 0,
                                   COALESCE(?, CURRENT_TIMESTAMP),
                                   COALESCE(?, CURRENT_TIMESTAMP))""",
                        (
                            local_category_id,
                            title,
                            content,
                            keywords,
                            created_at,
                            updated_at,
                        ),
                    )

                    local_id = int(cur.lastrowid)

                    conn.execute(
                        "INSERT INTO smartdesk_remark_mapping"
                        "(cloud_remark_id, local_remark_id) VALUES (?, ?)",
                        (cloud_id, local_id),
                    )

            # ---------------------------------------------------------
            # RECONCILIATION FIX
            # Remove mappings for cloud records no longer in the snapshot.
            # Preserve the actual local SQLite categories and remarks.
            # ---------------------------------------------------------

            current_cloud_category_ids = set(category_ids)
            current_cloud_remark_ids = set(remark_ids)

            if current_cloud_category_ids:
                placeholders = ",".join("?" for _ in current_cloud_category_ids)

                conn.execute(
                    f"""DELETE FROM smartdesk_category_mapping
                        WHERE cloud_category_id NOT IN ({placeholders})""",
                    tuple(current_cloud_category_ids),
                )
            else:
                conn.execute("DELETE FROM smartdesk_category_mapping")

            if current_cloud_remark_ids:
                placeholders = ",".join("?" for _ in current_cloud_remark_ids)

                conn.execute(
                    f"""DELETE FROM smartdesk_remark_mapping
                        WHERE cloud_remark_id NOT IN ({placeholders})""",
                    tuple(current_cloud_remark_ids),
                )
            else:
                conn.execute("DELETE FROM smartdesk_remark_mapping")

            # Update the synchronization version.
            conn.execute("""
                CREATE TABLE IF NOT EXISTS smartdesk_sync_state (
                    sync_key TEXT PRIMARY KEY,
                    sync_value TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute(
                """INSERT INTO smartdesk_sync_state(
                       sync_key, sync_value, updated_at
                   )
                   VALUES ('shared_data_version', ?, CURRENT_TIMESTAMP)
                   ON CONFLICT(sync_key) DO UPDATE SET
                     sync_value = excluded.sync_value,
                     updated_at = CURRENT_TIMESTAMP""",
                (str(snapshot.get("version", "")),),
            )

            conn.commit()

        except Exception as exc:
            conn.rollback()

            if isinstance(exc, CloudSyncError):
                raise

            raise CloudSyncError(f"Local synchronization failed: {exc}") from exc

        finally:
            conn.close()

        return {
            "version": snapshot.get("version"),
            "categories": len(categories),
            "remarks": len(remarks),
        }

    def get_local_category_id(self, cloud_category_id):
        return self._get_mapped_id(
            "smartdesk_category_mapping",
            "cloud_category_id",
            "local_category_id",
            cloud_category_id,
        )

    def get_cloud_category_id(self, local_category_id):
        return self._get_mapped_id(
            "smartdesk_category_mapping",
            "local_category_id",
            "cloud_category_id",
            local_category_id,
        )

    def get_local_remark_id(self, cloud_remark_id):
        return self._get_mapped_id(
            "smartdesk_remark_mapping",
            "cloud_remark_id",
            "local_remark_id",
            cloud_remark_id,
        )

    def get_cloud_remark_id(self, local_remark_id):
        return self._get_mapped_id(
            "smartdesk_remark_mapping",
            "local_remark_id",
            "cloud_remark_id",
            local_remark_id,
        )

    def _get_mapped_id(self, table, lookup_column, result_column, value):
        conn = self._connect()

        try:
            row = conn.execute(
                f"SELECT {result_column} FROM {table} " f"WHERE {lookup_column} = ?",
                (str(value),),
            ).fetchone()

            return row[result_column] if row else None

        finally:
            conn.close()

    def get_cloud_managed_category_ids(self):
        return self._get_local_ids(
            "smartdesk_category_mapping",
            "local_category_id",
        )

    def get_cloud_managed_remark_ids(self):
        return self._get_local_ids(
            "smartdesk_remark_mapping",
            "local_remark_id",
        )

    def _get_local_ids(self, table, column):
        conn = self._connect()

        try:
            try:
                rows = conn.execute(f"SELECT {column} FROM {table}").fetchall()

            except sqlite3.OperationalError:
                return set()

            return {int(row[column]) for row in rows}

        finally:
            conn.close()

    def remove_remark_mapping(self, cloud_remark_id):
        conn = self._connect()

        try:
            conn.execute(
                "DELETE FROM smartdesk_remark_mapping " "WHERE cloud_remark_id = ?",
                (str(cloud_remark_id),),
            )
            conn.commit()

        finally:
            conn.close()
