import customtkinter as ctk


class KnowledgePage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

        title = ctk.CTkLabel(
            self,
            text="Knowledge Center",
            font=("Segoe UI", 28, "bold"),
        )
        title.pack(pady=35)
