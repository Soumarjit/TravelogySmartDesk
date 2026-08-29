"""
Logging configuration for Travelogy SmartDesk.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

# Store logs in AppData instead of Program Files
APP_DATA = Path(os.getenv("APPDATA")) / "TravelogySmartDesk"
APP_DATA.mkdir(parents=True, exist_ok=True)

LOG_DIR = APP_DATA / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "smartdesk.log"

# Global logger object
logger = logging.getLogger("SmartDesk")


def configure_logger() -> None:
    """
    Configure application logging.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )

    logger.info("==================================================")
    logger.info("Travelogy SmartDesk starting...")
