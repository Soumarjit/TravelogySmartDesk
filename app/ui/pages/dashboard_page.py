"""
Dashboard page.
"""

import customtkinter as ctk


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

        title = ctk.CTkLabel(
            self,
            text="Dashboard",
            font=("Segoe UI", 30, "bold"),
        )

        title.pack(pady=(40, 10))

        subtitle = ctk.CTkLabel(
            self,
            text="Welcome to Travelogy SmartDesk",
            font=("Segoe UI", 16),
        )

        subtitle.pack()
