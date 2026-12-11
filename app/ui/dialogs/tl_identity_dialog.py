import customtkinter as ctk
from tkinter import messagebox


class TLIdentityDialog(ctk.CTkToplevel):
    """Dialog used to identify the TL performing administrative changes."""

    def __init__(self, parent):

        super().__init__(parent)

        self.result = None

        self.title("TL / QA Identification")
        self.geometry("420x220")
        self.resizable(False, False)

        self.grab_set()

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="TL / QA Identification",
            font=("Segoe UI", 20, "bold"),
        )

        title.pack(
            pady=(25, 8),
        )

        # ==========================================================
        # Description
        # ==========================================================

        description = ctk.CTkLabel(
            self,
            text="Enter your name for change tracking.",
            font=("Segoe UI", 13),
        )

        description.pack(
            pady=(0, 12),
        )

        # ==========================================================
        # Name Entry
        # ==========================================================

        self.name_entry = ctk.CTkEntry(
            self,
            placeholder_text="Enter your name",
            width=280,
        )

        self.name_entry.pack(
            pady=5,
        )

        self.name_entry.focus()

        # ==========================================================
        # Continue Button
        # ==========================================================

        continue_button = ctk.CTkButton(
            self,
            text="Continue",
            command=self.submit,
            width=140,
        )

        continue_button.pack(
            pady=15,
        )

        # Allow Enter key
        self.bind(
            "<Return>",
            lambda event: self.submit(),
        )

    # ==========================================================
    # Submit
    # ==========================================================

    def submit(self):

        name = self.name_entry.get().strip()

        if not name:

            messagebox.showwarning(
                "Name Required",
                "Please enter your name.",
                parent=self,
            )

            return

        self.result = name

        self.destroy()
