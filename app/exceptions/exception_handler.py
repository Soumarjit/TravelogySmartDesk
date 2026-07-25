import traceback

from app.utils.logger import logger


def handle_exception(exc: Exception):

    logger.exception("Unexpected application error")

    traceback.print_exception(exc)
