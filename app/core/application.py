"""
Application entry point.
"""

from __future__ import annotations

import customtkinter as ctk

import logging


class SmartDeskApp(ctk.CTk):
    """
    Main application window.
    """

    WINDOW_WIDTH = 1280
    WINDOW_HEIGHT = 720

    def __init__(self) -> None:
        super().__init__()

        self._configure_window()

        logging.info("Main window created.")

    def _configure_window(self) -> None:
        """
        Configure the main application window.
        """

        self.title("Travelogy SmartDesk v1.0")

        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")

        self.minsize(1100, 650)

        self.center_window()

    def center_window(self) -> None:
        """
        Center the application window.
        """

        self.update_idletasks()

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width - self.WINDOW_WIDTH) // 2
        y = (screen_height - self.WINDOW_HEIGHT) // 2

        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

    def run(self) -> None:
        """
        Start the GUI.
        """

        logging.info("Application started.")

        self.mainloop()
