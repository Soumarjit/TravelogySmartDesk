import customtkinter as ctk


class FavouritePage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

        title = ctk.CTkLabel(
            self,
            text="Favourite",
            font=("Segoe UI", 28, "bold"),
        )
        title.pack(pady=35)
