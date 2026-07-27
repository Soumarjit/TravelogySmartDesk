"""
Knowledge Centre page.
"""

import customtkinter as ctk


from app.services import KnowledgeService


class KnowledgePage(ctk.CTkFrame):
    """Knowledge Centre page."""

    def __init__(self, parent):
        super().__init__(parent)

        # Services
        self.knowledge_service = KnowledgeService()
        self.selected_remark = None
        # Build UI
        self._create_layout()

        # Load data
        self._load_categories()

    # ==========================================================
    # Layout
    # ==========================================================

    def _create_layout(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_columnconfigure(2, weight=3)

        self.grid_rowconfigure(1, weight=1)

        # ------------------------------------------------------
        # Search
        # ------------------------------------------------------

        self.search_entry = ctk.CTkEntry(
            self,
            placeholder_text="Search remarks...",
            height=36,
        )

        self.search_entry.grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=10,
            pady=(10, 15),
        )

        # ------------------------------------------------------
        # Categories
        # ------------------------------------------------------

        self.category_frame = ctk.CTkFrame(self)

        self.category_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(10, 5),
            pady=(0, 10),
        )

        ctk.CTkLabel(
            self.category_frame,
            text="Categories",
            font=("Segoe UI", 18, "bold"),
        ).pack(pady=10)

        self.category_list = ctk.CTkScrollableFrame(
            self.category_frame,
            width=180,
        )

        self.category_list.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10),
        )

        # ------------------------------------------------------
        # Templates
        # ------------------------------------------------------

        self.template_frame = ctk.CTkFrame(self)

        self.template_frame.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=5,
            pady=(0, 10),
        )

        ctk.CTkLabel(
            self.template_frame,
            text="Templates",
            font=("Segoe UI", 18, "bold"),
        ).pack(pady=10)

        self.template_list = ctk.CTkScrollableFrame(
            self.template_frame,
        )

        self.template_list.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10),
        )

        # ------------------------------------------------------
        # Preview
        # ------------------------------------------------------

        self.preview_frame = ctk.CTkFrame(self)

        self.preview_frame.grid(
            row=1,
            column=2,
            sticky="nsew",
            padx=(5, 10),
            pady=(0, 10),
        )

        ctk.CTkLabel(
            self.preview_frame,
            text="Preview",
            font=("Segoe UI", 18, "bold"),
        ).pack(pady=10)

        self.preview = ctk.CTkTextbox(
            self.preview_frame,
            wrap="word",
        )

        self.preview.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10),
        )

        # ------------------------------------------------------
        # Buttons
        # ------------------------------------------------------

        button_frame = ctk.CTkFrame(
            self.preview_frame,
            fg_color="transparent",
        )

        button_frame.pack(
            fill="x",
            padx=10,
            pady=(0, 10),
        )

        self.copy_button = ctk.CTkButton(
            button_frame,
            text="Copy",
        )

        self.copy_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 5),
        )

        self.favourite_button = ctk.CTkButton(
            button_frame,
            text="Favourite",
        )

        self.favourite_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(5, 0),
        )

    # ==========================================================
    # Load Categories
    # ==========================================================

    def _load_categories(self):
        """
        Load categories from SQLite.
        """

        categories = self.knowledge_service.get_categories()

        for category in categories:

            button = ctk.CTkButton(
                self.category_list,
                text=category.name,
                command=lambda c=category: self._load_templates(c),
            )

            button.pack(
                fill="x",
                pady=3,
            )

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            "Select a category to load its templates.",
        )

    def _load_templates(self, category):
        """
        Load templates for the selected category.
        """

        # Remove old buttons
        for widget in self.template_list.winfo_children():
            widget.destroy()

        remarks = self.knowledge_service.get_remarks_by_category(category.id)

        for remark in remarks:

            btn = ctk.CTkButton(
                self.template_list,
                text=remark.title,
                command=lambda r=remark: self._show_preview(r),
            )

            btn.pack(
                fill="x",
                pady=3,
            )

    def _show_preview(self, remark):
        """
        Display the selected remark.
        """

        self.selected_remark = remark

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            remark.content,
        )
