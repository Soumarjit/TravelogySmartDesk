import customtkinter as ctk


class RecentPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

        title = ctk.CTkLabel(
            self,
            text="Recent",
            font=("Segoe UI", 28, "bold"),
        )
        title.pack(pady=35)
