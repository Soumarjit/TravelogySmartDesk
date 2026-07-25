"""
Status bar widget.
"""

import customtkinter as ctk


class StatusBar(ctk.CTkFrame):
    """Bottom status bar."""

    def __init__(self, parent):
        super().__init__(parent, height=30)

        self.pack_propagate(False)

        self.status = ctk.StringVar(value="Ready")

        self.label = ctk.CTkLabel(
            self,
            textvariable=self.status,
            anchor="w",
        )

        self.label.pack(
            fill="both",
            expand=True,
            padx=10,
        )

    def set(self, message: str):
        self.status.set(message)
