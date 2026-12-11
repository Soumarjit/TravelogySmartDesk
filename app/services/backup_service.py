"""
Backup Service
Creates, validates, and restores SQLite database backups.
"""

import sqlite3
import subprocess
from datetime import datetime
from pathlib import Path
from tkinter import filedialog

from app.config.settings import Settings
from app.database.schema import DATABASE_PATH


class BackupService:
    """Handles SQLite database backups and restoration."""

    REQUIRED_TABLES = {
        "categories",
        "remarks",
        "favourites",
        "recent",
        "clipboard_history",
        "pinned_templates",
        "change_logs",
    }

    def __init__(self):
        self.settings = Settings()

    def _new_backup_path(self, prefix="travelogy_backup"):
        """Return a unique backup filename."""
        folder = self.settings.backup_path
        folder.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
        return folder / f"{prefix}_{timestamp}.db"

    def _validate_database(self, database_path):
        """Raise an error if a database is missing, corrupt, or incomplete."""
        path = Path(database_path)

        if not path.is_file():
            raise FileNotFoundError(f"Database file not found: {path}")

        connection = None

        try:
            connection = sqlite3.connect(str(path), timeout=10)
            cursor = connection.cursor()

            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()

            if not integrity_result or integrity_result[0] != "ok":
                raise ValueError(f"Database integrity check failed: {integrity_result}")

            cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
            existing_tables = {row[0] for row in cursor.fetchall()}
            missing_tables = self.REQUIRED_TABLES - existing_tables

            if missing_tables:
                missing = ", ".join(sorted(missing_tables))
                raise ValueError(f"Database is missing required tables: {missing}")

        except sqlite3.DatabaseError as error:
            raise ValueError(f"Unable to read SQLite database: {path}") from error

        finally:
            if connection is not None:
                connection.close()

        return True

    def _copy_database(self, source_path, destination_path):
        """Copy a database consistently using SQLite's backup API."""
        source_path = Path(source_path)
        destination_path = Path(destination_path)

        if not source_path.is_file():
            raise FileNotFoundError(f"Source database not found: {source_path}")

        if source_path.resolve() == destination_path.resolve():
            raise ValueError("Source and destination databases must differ.")

        destination_existed = destination_path.exists()
        destination_path.parent.mkdir(parents=True, exist_ok=True)

        source = None
        destination = None

        try:
            source = sqlite3.connect(str(source_path), timeout=10)
            destination = sqlite3.connect(str(destination_path), timeout=10)

            source.backup(destination)
            destination.commit()

        except Exception:
            if destination is not None:
                destination.close()
                destination = None

            # Delete a partial file only if it did not exist before.
            # Never delete an existing destination database.
            if not destination_existed and destination_path.exists():
                destination_path.unlink()

            raise

        finally:
            if destination is not None:
                destination.close()
            if source is not None:
                source.close()

    def get_database_health(self):
        """Return the current database health and a readable status."""
        database_path = Path(DATABASE_PATH)

        if not database_path.is_file():
            return False, "✗ Database Missing"

        try:
            self._validate_database(database_path)
            return True, "✓ Database Healthy"
        except (sqlite3.DatabaseError, ValueError, OSError) as error:
            return False, f"✗ Database Error: {error}"

    def create_backup(self):
        """Create and validate a timestamped database backup."""
        database_path = Path(DATABASE_PATH)

        if not database_path.is_file():
            raise FileNotFoundError(f"Application database not found: {database_path}")

        self._validate_database(database_path)

        backup_file = self._new_backup_path()

        try:
            self._copy_database(database_path, backup_file)
            self._validate_database(backup_file)
        except Exception:
            if backup_file.exists():
                backup_file.unlink()
            raise

        return backup_file

    def restore_backup(self):
        """
        Restore a validated backup after preserving the current database.

        Returns False when the file picker is cancelled.
        """
        selected_file = filedialog.askopenfilename(
            title="Select Backup Database",
            filetypes=[("SQLite Database Files", "*.db"), ("All Files", "*.*")],
        )

        if not selected_file:
            return False

        backup_file = Path(selected_file)
        database_path = Path(DATABASE_PATH)

        # Validate before touching the current database.
        self._validate_database(backup_file)

        if backup_file.resolve() == database_path.resolve():
            raise ValueError("Please select a backup file, not the live database.")

        if not database_path.is_file():
            raise FileNotFoundError(
                "The current database is missing. Restore has been stopped "
                "to avoid overwriting an unexpected database state."
            )

        # Preserve the current database before restoration.
        safety_backup = self.create_backup()

        try:
            # Write into the existing database file using SQLite rather
            # than replacing the file with a plain filesystem copy.
            self._copy_database(backup_file, database_path)
            self._validate_database(database_path)

        except Exception as restore_error:
            # Attempt to recover the original state from the safety backup.
            try:
                self._copy_database(safety_backup, database_path)
                self._validate_database(database_path)
            except Exception as recovery_error:
                raise RuntimeError(
                    "Restore failed, and automatic recovery also failed. "
                    f"Safety backup retained at: {safety_backup}. "
                    f"Restore error: {restore_error}. "
                    f"Recovery error: {recovery_error}"
                ) from recovery_error

            raise RuntimeError(
                "Restore failed. The previous database was recovered. "
                f"Safety backup: {safety_backup}"
            ) from restore_error

        return True

    def open_database_folder(self):
        """Open the folder containing the live database."""
        database_folder = Path(DATABASE_PATH).parent
        database_folder.mkdir(parents=True, exist_ok=True)
        subprocess.Popen(["explorer", str(database_folder.resolve())])

    def open_backup_folder(self):
        """Open the backups folder."""
        backups_folder = self.settings.backup_path
        backups_folder.mkdir(parents=True, exist_ok=True)
        subprocess.Popen(["explorer", str(backups_folder.resolve())])
