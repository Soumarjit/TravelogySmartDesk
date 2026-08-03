"""
Backup Service
"""

from pathlib import Path
from shutil import copy2
from datetime import datetime
import os
import subprocess

from app.database.schema import DATABASE_PATH


class BackupService:
    """
    Handles SQLite database backups.
    """

    def create_backup(self):
        """
        Creates a timestamped backup of the SQLite database.

        Returns:
            Path of the created backup file.
        """

        database = Path(DATABASE_PATH)

        backups_folder = Path("backups")

        backups_folder.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        backup_file = backups_folder / f"travelogy_backup_{timestamp}.db"

        copy2(database, backup_file)

        return backup_file

    def open_database_folder(self):
        """
        Opens the folder containing the SQLite database.
        """

        database_folder = Path(DATABASE_PATH).parent

        subprocess.Popen(["explorer", str(database_folder)])

    def open_backup_folder(self):
        """
        Opens the backups folder.
        """

        backups_folder = Path("backups")
        backups_folder.mkdir(exist_ok=True)

        subprocess.Popen(["explorer", str(backups_folder.resolve())])
