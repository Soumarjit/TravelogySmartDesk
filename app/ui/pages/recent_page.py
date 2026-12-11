"""
Recent Page
"""

import customtkinter as ctk
from tkinter import messagebox
from app.services import KnowledgeService


class RecentPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.knowledge_service = KnowledgeService()
        self.selected_remark = None
        self.selected_remark_id = None
        self.remark_buttons = {}

        # Match the selected-state styling used by KnowledgePage.
        self._selected_color = "#9AF764"
        self._unselected_color = "#2474A9"
        self._hover_color = "#1D5F8A"
        self._selected_text_color = "#172116"
        self._unselected_text_color = "#FFFFFF"

        self._create_layout()

    def _create_layout(self):

        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=3)

        self.grid_rowconfigure(1, weight=1)

        # -------------------------
        # Header
        # -------------------------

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
            text="Recent Templates",
            font=("Segoe UI", 20, "bold"),
        )

        title.grid(
            row=0,
            column=0,
            sticky="w",
        )

        clear_button = ctk.CTkButton(
            header,
            text="Clear Recent",
            width=120,
            command=self._clear_recent,
        )

        clear_button.grid(
            row=0,
            column=1,
            padx=(10, 0),
        )

        self.recent_list = ctk.CTkScrollableFrame(self)

        self.recent_list.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(10, 5),
            pady=10,
        )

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
        """
        Called whenever the page becomes visible.
        """
        self._load_recent()

    # ==========================================================
    # Load Recent
    # ==========================================================

    def _load_recent(self):
        """
        Load recently copied templates.
        """

        # Clear old buttons
        for widget in self.recent_list.winfo_children():
            widget.destroy()

        self.selected_remark = None
        self.selected_remark_id = None
        self.remark_buttons.clear()

        self.preview.delete("1.0", "end")

        remarks = self.knowledge_service.get_recent()

        if not remarks:

            self.preview.insert("1.0", "No recently copied templates.")

            self.selected_remark = None

            return

        for remark in remarks:

            button = ctk.CTkButton(
                self.recent_list,
                text=remark.title,
                fg_color=self._unselected_color,
                hover_color=self._hover_color,
                text_color=self._unselected_text_color,
                command=lambda r=remark: self._show_preview(r),
            )

            button.pack(
                fill="x",
                pady=3,
            )
            self.remark_buttons[remark.id] = button

        self.preview.insert("1.0", "Select a recent template.")

    def _update_selection(self, selected_id):
        """Highlight only the currently selected recent template."""
        self.selected_remark_id = selected_id

        for remark_id, button in self.remark_buttons.items():
            is_selected = remark_id == selected_id
            button.configure(
                fg_color=(
                    self._selected_color if is_selected else self._unselected_color
                ),
                hover_color=self._hover_color,
                text_color=(
                    self._selected_text_color
                    if is_selected
                    else self._unselected_text_color
                ),
            )

    # ==========================================================
    # Preview
    # ==========================================================

    def _show_preview(self, remark):

        self.selected_remark = remark
        self._update_selection(remark.id)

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

        print("Copied:", remark.title)

        # Refresh Recent list
        self._load_recent()

    # ==========================================================
    # Clear Recent
    # ==========================================================

    def _clear_recent(self):

        answer = messagebox.askyesno(
            "Clear Recent", "Are you sure you want to clear all recent templates?"
        )

        if not answer:
            return

        self.knowledge_service.clear_recent()

        self._load_recent()
