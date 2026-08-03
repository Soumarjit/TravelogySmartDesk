"""
Application settings.

Holds global configuration values.
"""

from pathlib import Path
import sys


class Settings:
    """Application configuration."""

    def __init__(self) -> None:
        self.theme = "dark"

        if getattr(sys, "frozen", False):
            base_path = Path(sys.executable).parent
        else:
            base_path = Path(__file__).resolve().parents[2]

        self.database_path = base_path / "smartdesk.db"

        self.logs_path = Path("logs")

        self.assets_path = Path("app/assets")

        self.icons_path = Path("app/resources/icons")

        self.fonts_path = Path("app/resources/fonts")

        self.themes_path = Path("app/resources/themes")

        self.backup_path = Path("backups")

        self.default_page = "Dashboard"

        self.live_search = True
