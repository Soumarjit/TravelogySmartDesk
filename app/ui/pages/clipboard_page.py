"""
Clipboard Page
"""

import customtkinter as ctk

from tkinter import messagebox

from app.services import KnowledgeService


class ClipboardPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.knowledge_service = KnowledgeService()

        self.selected_text = None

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
            text="Clipboard History",
            font=("Segoe UI", 20, "bold"),
        )

        title.grid(
            row=0,
            column=0,
            sticky="w",
        )

        clear_button = ctk.CTkButton(
            header,
            text="Clear Clipboard",
            width=130,
            command=self._clear_clipboard,
        )

        clear_button.grid(
            row=0,
            column=1,
            padx=(10, 0),
        )

        # ------------------------------------------------------
        # Clipboard List
        # ------------------------------------------------------

        self.clipboard_list = ctk.CTkScrollableFrame(self)

        self.clipboard_list.grid(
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
            command=self._copy_text,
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
        """
        Called whenever the page becomes visible.
        """
        self._load_clipboard()

    # ==========================================================
    # Load Clipboard
    # ==========================================================

    def _load_clipboard(self):
        """
        Loads clipboard history.
        """

        # Clear previous buttons
        for widget in self.clipboard_list.winfo_children():
            widget.destroy()

        self.selected_text = None

        self.preview.delete("1.0", "end")

        history = self.knowledge_service.get_clipboard_history()

        if not history:

            self.selected_text = None

            self.preview.insert("1.0", "Clipboard history is empty.")

            return

        for text in history:

            # Short preview for button
            preview = text

            if len(preview) > 50:
                preview = preview[:50] + "..."

            button = ctk.CTkButton(
                self.clipboard_list,
                text=preview,
                command=lambda t=text: self._show_preview(t),
            )

            button.pack(
                fill="x",
                pady=3,
            )

        self.preview.insert("1.0", "Select a clipboard item.")

    # ==========================================================
    # Clear Clipboard
    # ==========================================================

    def _clear_clipboard(self):

        answer = messagebox.askyesno(
            "Clear Clipboard", "Are you sure you want to clear clipboard history?"
        )

        if not answer:
            return

        self.knowledge_service.clear_clipboard_history()

        self._load_clipboard()

    # ==========================================================
    # Preview
    # ==========================================================

    def _show_preview(self, text):

        self.selected_text = text

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            text,
        )

    # ==========================================================
    # Copy
    # ==========================================================

    def _copy_text(self):

        if self.selected_text is None:
            return

        self.clipboard_clear()
        self.clipboard_append(self.selected_text)
        self.update()
