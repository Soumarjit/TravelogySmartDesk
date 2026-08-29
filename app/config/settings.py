"""
Application settings.

Holds global configuration values.
"""

import os
from pathlib import Path


class Settings:
    """Application configuration."""

    def __init__(self) -> None:

        # Store user data in AppData
        app_data = Path(os.getenv("APPDATA")) / "TravelogySmartDesk"
        app_data.mkdir(parents=True, exist_ok=True)

        self.database_path = app_data / "smartdesk.db"
        self.logs_path = app_data / "logs"
        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.backup_path = app_data / "backups"
        self.backup_path.mkdir(parents=True, exist_ok=True)

        self.assets_path = Path("app/assets")

        self.icons_path = Path("app/resources/icons")

        self.fonts_path = Path("app/resources/fonts")

        self.themes_path = Path("app/resources/themes")

        self.default_page = "Dashboard"

        self.live_search = True
