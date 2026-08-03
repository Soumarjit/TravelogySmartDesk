"""
Favourite Page
"""

import customtkinter as ctk

from tkinter import messagebox

from app.services import KnowledgeService


class FavouritePage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.knowledge_service = KnowledgeService()

        self.selected_remark = None

        self._create_layout()

    # ==========================================================
    # Layout
    # ==========================================================

    def _create_layout(self):

        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=3)

        self.grid_rowconfigure(1, weight=1)

        # ------------------------------------------------------
        # Header
        # ------------------------------------------------------

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=10,
            pady=(10, 5),
        )

        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="Favourite Templates",
            font=("Segoe UI", 20, "bold"),
        )

        title.grid(
            row=0,
            column=0,
            sticky="w",
        )

        clear_button = ctk.CTkButton(
            header,
            text="Clear Favourites",
            width=140,
            command=self._clear_favourites,
        )

        clear_button.grid(
            row=0,
            column=1,
            padx=(10, 0),
        )

        # ------------------------------------------------------
        # Favourite List
        # ------------------------------------------------------

        self.favourite_list = ctk.CTkScrollableFrame(self)

        self.favourite_list.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(10, 5),
            pady=10,
        )

        # ------------------------------------------------------
        # Preview
        # ------------------------------------------------------

        self.preview = ctk.CTkTextbox(
            self,
            wrap="word",
        )

        self.preview.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=(5, 10),
            pady=10,
        )

        # ------------------------------------------------------
        # Copy Button
        # ------------------------------------------------------

        self.copy_button = ctk.CTkButton(
            self,
            text="Copy",
            command=self._copy_remark,
        )

        self.copy_button.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=10,
            pady=(0, 10),
        )

    # ==========================================================
    # Lifecycle
    # ==========================================================

    def on_show(self):
        self._load_favourites()

    # ==========================================================
    # Load
    # ==========================================================

    def _load_favourites(self):

        for widget in self.favourite_list.winfo_children():
            widget.destroy()

        self.selected_remark = None

        self.preview.delete("1.0", "end")

        remarks = self.knowledge_service.get_favourites()

        if not remarks:

            self.preview.insert("1.0", "No favourite templates.")

            return

        for remark in remarks:

            button = ctk.CTkButton(
                self.favourite_list,
                text=remark.title,
                command=lambda r=remark: self._show_preview(r),
            )

            button.pack(
                fill="x",
                pady=3,
            )

        self.preview.insert("1.0", "Select a favourite template.")

    # ==========================================================
    # Preview
    # ==========================================================

    def _show_preview(self, remark):

        self.selected_remark = remark

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            remark.content,
        )

    # ==========================================================
    # Copy
    # ==========================================================

    def _copy_remark(self):

        if self.selected_remark is None:
            return

        remark = self.knowledge_service.copy_remark(self.selected_remark.id)

        if remark is None:
            return

        self.clipboard_clear()
        self.clipboard_append(remark.content)

        self.update()

    # ==========================================================
    # Clear
    # ==========================================================

    def _clear_favourites(self):

        answer = messagebox.askyesno(
            "Clear Favourites", "Are you sure you want to remove all favourites?"
        )

        if not answer:
            return

        self.knowledge_service.clear_favourites()

        self._load_favourites()
