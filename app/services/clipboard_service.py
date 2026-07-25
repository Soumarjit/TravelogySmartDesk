"""
Clipboard service.
"""

import customtkinter as ctk


class ClipboardService:
    """
    Handles clipboard operations.
    """

    def __init__(self, window):

        self.window = window

    def copy(self, text: str):

        self.window.clipboard_clear()

        self.window.clipboard_append(text)

        self.window.update()
