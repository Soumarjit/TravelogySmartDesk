"""
Application settings.

Holds global configuration values.
"""

from pathlib import Path


class Settings:
    """Application configuration."""

    def __init__(self) -> None:
        self.theme = "dark"

        self.database_path = Path("app/database/smartdesk.db")

        self.logs_path = Path("logs")

        self.assets_path = Path("app/assets")

        self.icons_path = Path("app/resources/icons")

        self.fonts_path = Path("app/resources/fonts")

        self.themes_path = Path("app/resources/themes")

        self.backup_path = Path("backup")

        self.default_page = "Dashboard"

        self.live_search = True
