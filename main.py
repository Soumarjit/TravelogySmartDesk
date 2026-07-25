"""
Travelogy SmartDesk
Application Entry Point
"""

from app.utils.logger import configure_logger
from app.core.bootstrap import Bootstrap
from app.core.application import SmartDeskApp


def main() -> None:
    """
    Application entry point.
    """

    # Configure logging first
    configure_logger()

    # Bootstrap application
    Bootstrap()

    # Start application
    app = SmartDeskApp()
    app.run()


if __name__ == "__main__":
    main()
