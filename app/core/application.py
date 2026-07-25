"""
Application class.
"""

from app.core.window import MainWindow


class SmartDeskApp:
    """Main application."""

    def __init__(self):
        self.window = MainWindow()

    def run(self):
        self.window.run()
