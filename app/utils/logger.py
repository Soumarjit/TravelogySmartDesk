"""
Logging configuration for Travelogy SmartDesk.
"""

from __future__ import annotations

import logging
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "smartdesk.log"

# Global logger object
logger = logging.getLogger("SmartDesk")


def configure_logger() -> None:
    """
    Configure application logging.
    """

    LOG_DIR.mkdir(exist_ok=True)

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
