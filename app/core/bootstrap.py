"""
Application bootstrap.
"""

from app.config.settings import Settings
from app.database import DatabaseManager
from app.utils.logger import logger


class Bootstrap:

    def __init__(self):

        logger.info("Bootstrapping application...")

        self.settings = Settings()

        logger.info("Settings loaded.")

        self.database = DatabaseManager()

        self.database.initialize()

        logger.info("Database initialized.")
