"""
Backup Service
"""

from tkinter import filedialog
from pathlib import Path
from shutil import copy2
from datetime import datetime
import os
import subprocess

from app import database
from app.database.schema import DATABASE_PATH
from app.config.settings import Settings


class BackupService:
    """
    Handles SQLite database backups.
    """

    def __init__(self):
        self.settings = Settings()

    def create_backup(self):
        """
        Creates a timestamped backup of the SQLite database.

        Returns:
            Path of the created backup file.
        """

        database = Path(DATABASE_PATH)

        backups_folder = self.settings.backup_path
        backups_folder.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        backup_file = backups_folder / f"travelogy_backup_{timestamp}.db"

        print("DATABASE =", database)
        print("DATABASE EXISTS =", database.exists())
        print("BACKUP FILE =", backup_file)

        copy2(database, backup_file)

        print("BACKUP EXISTS =", backup_file.exists())

        return backup_file

    def restore_backup(self):
        """
        Restores database from selected backup.
        """

        backup_file = filedialog.askopenfilename(
            title="Select Backup Database", filetypes=[("Database Files", "*.db")]
        )

        if not backup_file:
            return False

        copy2(backup_file, DATABASE_PATH)

        return True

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

        backups_folder = self.settings.backup_path
        backups_folder.mkdir(parents=True, exist_ok=True)

        subprocess.Popen(["explorer", str(backups_folder.resolve())])
