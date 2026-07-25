"""
Travelogy SmartDesk
Application entry point.
"""

from __future__ import annotations

import customtkinter as ctk

from app.core.application import SmartDeskApp
from app.utils.logger import configure_logger


def main() -> None:
    """
    Bootstrap the application.
    """

    configure_logger()

    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    app = SmartDeskApp()

    app.run()


if __name__ == "__main__":
    main()
