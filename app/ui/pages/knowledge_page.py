"""
Knowledge Centre page.
"""

import customtkinter as ctk

from app.models.remark import Remark
from app.services import KnowledgeService
from app.utils.background import run_in_background
from app.services.cloud_sync_service import CloudSyncService, CloudSyncError
from app.services.cloud_api_client import CloudApiError


class KnowledgePage(ctk.CTkFrame):
    """Knowledge Centre page."""

    def __init__(self, parent):
        super().__init__(parent)
        print("KnowledgePage initialized")

        # Services
        self.knowledge_service = KnowledgeService()
        self.selected_remark = None
        self.search_results = []

        # Track the selected category and template.
        self.selected_category_id = None
        self.category_buttons = {}
        self.template_buttons = {}

        # Knowledge-page-only button colours.
        self._selected_color = "#9AF764"
        self._unselected_color = "#2474A9"
        self._hover_color = "#1D5F8A"
        self._selected_text_color = "#172116"
        self._unselected_text_color = "#FFFFFF"

        # Background loading state
        self._categories_loading = False
        # Build UI
        self._create_layout()

        # Keyboard shortcuts
        self.after(200, self._register_shortcuts)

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

        self.search_entry.bind(
            "<KeyRelease>",
            self._search_templates,
        )
        self.search_entry.bind(
            "<Return>",
            self._open_first_search_result,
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
            command=self._copy_remark,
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
            command=self._toggle_favourite,
        )

        self.favourite_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(5, 0),
        )

    def _refresh_cloud_then_get_categories(self):
        """
        Refresh shared cloud data and return only cloud-managed categories.

        If cloud access fails, use the previously cached cloud mappings.
        Local-only SQLite categories remain preserved but are not displayed.
        """

        cloud_sync_service = CloudSyncService()

        try:
            result = cloud_sync_service.refresh_snapshot()

            print(
                "Cloud synchronization successful:",
                f"Version {result['version']},",
                f"{result['categories']} categories,",
                f"{result['remarks']} remarks",
            )

        except (CloudApiError, CloudSyncError) as error:
            print(
                "Cloud synchronization unavailable. " "Using cached cloud mappings:",
                error,
            )

        managed_category_ids = cloud_sync_service.get_cloud_managed_category_ids()

        return [
            category
            for category in self.knowledge_service.get_categories()
            if category.id in managed_category_ids
        ]

    # ==========================================================
    # Load Categories
    # ==========================================================

    def _load_categories(self):
        """
        Refresh shared cloud data and load categories in the background.
        """

        if self._categories_loading:
            return

        self._categories_loading = True

        print("Refreshing shared data and loading categories...")

        run_in_background(
            self._refresh_cloud_then_get_categories,
            on_success=self._categories_loaded,
            on_error=self._categories_load_failed,
        )

    def _categories_loaded(self, categories):
        """
        Handle categories returned by the background worker.

        The background executor callback runs outside the Tkinter
        main thread, so UI updates are scheduled using after().
        """

        self.after(
            0,
            lambda: self._display_categories(categories),
        )

    def _categories_load_failed(self, error):
        """
        Handle category loading errors.
        """

        self.after(
            0,
            lambda: self._display_categories_error(error),
        )

    def _display_categories(self, categories):
        """
        Update the UI with loaded categories.
        """

        self._categories_loading = False

        print("Categories loaded:", categories)

        # Remove any existing category buttons.
        for widget in self.category_list.winfo_children():
            widget.destroy()

        # Reset category button references whenever the list is rebuilt.
        self.category_buttons.clear()
        self.selected_category_id = None

        for category in categories:

            button = ctk.CTkButton(
                self.category_list,
                text=category.name,
                fg_color=self._unselected_color,
                hover_color=self._hover_color,
                text_color=self._unselected_text_color,
                command=lambda c=category: self._load_templates(c),
            )

            button.pack(
                fill="x",
                pady=3,
            )
            # Keep the button reference so its selected state can be updated.
            self.category_buttons[category.id] = button

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            "Select a category to load its templates.",
        )

    def _display_categories_error(self, error):
        """
        Display a friendly error if categories cannot be loaded.
        """

        self._categories_loading = False

        print("Failed to load categories:", error)

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            "Unable to load categories. Please try again.",
        )

    def _update_category_selection(self, selected_id):
        """Highlight only the currently selected category."""

        self.selected_category_id = selected_id

        for category_id, button in self.category_buttons.items():
            is_selected = category_id == selected_id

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

    def _update_template_selection(self, selected_id):
        """Highlight only the currently selected template."""

        for template_id, button in self.template_buttons.items():
            is_selected = template_id == selected_id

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
    # Load Templates
    # ==========================================================

    def _load_templates(self, category):
        """
        Load only cloud-managed templates for the selected category.
        """

        self._update_category_selection(category.id)

        self.selected_remark = None
        self.template_buttons.clear()

        # Clear previously displayed templates.
        for widget in self.template_list.winfo_children():
            widget.destroy()

        self.preview.delete("1.0", "end")
        self.preview.insert(
            "1.0",
            f"Loading templates for {category.name}...",
        )

        # Run database and mapping queries in the background.
        def load_managed_templates():
            managed_remark_ids = CloudSyncService().get_cloud_managed_remark_ids()

            category_remarks = self.knowledge_service.get_remarks_by_category(
                category.id
            )

            return [
                remark for remark in category_remarks if remark.id in managed_remark_ids
            ]

        run_in_background(
            load_managed_templates,
            on_success=lambda remarks: self.after(
                0,
                lambda: self._display_templates(category, remarks),
            ),
            on_error=lambda error: self.after(
                0,
                lambda: self._display_template_error(error),
            ),
        )

    def _display_templates(self, category, remarks):

        for widget in self.template_list.winfo_children():
            widget.destroy()

        if not remarks:

            self.preview.delete("1.0", "end")
            self.preview.insert(
                "1.0",
                "No templates found for this category.",
            )

            return

        self.template_buttons.clear()

        for remark in remarks:

            button = ctk.CTkButton(
                self.template_list,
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

            # Map the template ID to its button for selection highlighting.
            self.template_buttons[remark.id] = button

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            f"{len(remarks)} templates loaded.",
        )

    def _display_template_error(self, error):

        print("Template loading failed:", error)

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            "Failed to load templates.",
        )

    # ==========================================================
    # Show Preview
    # ==========================================================

    def _show_preview(self, remark):
        """
        Load preview in background.
        """

        self.selected_remark = remark
        self._update_template_selection(remark.id)

        self.preview.delete("1.0", "end")

        self.preview.insert("1.0", "Loading template...")

        run_in_background(
            lambda: (remark.content, self.knowledge_service.is_favourite(remark.id)),
            on_success=lambda result: self.after(
                0, lambda: self._preview_loaded(remark, result)
            ),
        )

    def _preview_loaded(self, remark, result):
        """
        Update preview after background load.
        """

        content, is_favourite = result

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            content,
        )

        if is_favourite:
            self.favourite_button.configure(text="★ Remove Favourite")
        else:
            self.favourite_button.configure(text="☆ Add Favourite")

    def _search_templates(self, event=None):
        """
        Search remarks while typing.
        """

        query = self.search_entry.get().strip()

        for widget in self.template_list.winfo_children():
            widget.destroy()
        self.template_buttons.clear()

        if not query:
            return

        self.search_results = self.knowledge_service.search(query)

        for remark in self.search_results:

            button = ctk.CTkButton(
                self.template_list,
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
            self.template_buttons[remark.id] = button

    def _open_first_search_result(self, event=None):
        """
        Opens the first search result when Enter is pressed.
        """

        if not self.search_results:
            return

        first_remark = self.search_results[0]

        self._show_preview(first_remark)

    def _copy_selected_shortcut(self, event=None):
        """
        Ctrl + C copies the currently selected remark.
        """

        self._copy_remark()

        return "break"

    def _copy_remark(self):
        """
        Copy selected remark.
        """

        if self.selected_remark is None:
            return

        remark = self.knowledge_service.copy_remark(self.selected_remark.id)

        if remark is None:
            return

        self.clipboard_clear()
        self.clipboard_append(remark.content)

        print("Copied:", remark.title)

    def _toggle_favourite(self):
        """
        Add or remove favourite.
        """

        if self.selected_remark is None:
            return

        is_favourite = self.knowledge_service.toggle_favourite(self.selected_remark.id)

        if is_favourite:
            self.favourite_button.configure(text="★ Remove Favourite")
            print("Added to favourites.")
        else:
            self.favourite_button.configure(text="☆ Add Favourite")
            print("Removed from favourites.")

    # ==========================================================
    # Keyboard Shortcuts
    # ==========================================================
    def _register_shortcuts(self):

        root = self.winfo_toplevel()

        root.bind("<Control-f>", self._focus_search_shortcut)
        root.bind("<Control-c>", self._copy_selected_shortcut)
        root.bind("<Delete>", self._clear_search_shortcut)
        # root.bind("<Escape>", self._clear_selection_shortcut)

    def _focus_search_shortcut(self, event=None):

        self.search_entry.focus_set()

        return "break"

    def _clear_search_shortcut(self, event=None):

        self.search_entry.delete(0, "end")

        for widget in self.template_list.winfo_children():
            widget.destroy()

        self.template_buttons.clear()

        self.preview.delete("1.0", "end")

        self.preview.insert(
            "1.0",
            "Search cleared.",
        )

        return "break"
