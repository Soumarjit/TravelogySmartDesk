"""
Travelogy SmartDesk
Admin Remark Management Frame
"""

# Remark_management_frame.py

import json

from app.services.change_log_service import ChangeLogService

import customtkinter as ctk
from tkinter import messagebox

from app.services.knowledge_service import KnowledgeService
from app.services.cloud_management_client import (
    CloudManagementClient,
    CloudManagementError,
)
from app.services.cloud_sync_service import CloudSyncService
from app.services.cloud_api_client import CloudApiError


class RemarkManagementFrame(ctk.CTkFrame):
    """
    Admin interface for viewing and managing knowledge remarks.

    Step 10B:
    UI and read-only loading only.

    CRUD operations and audit logging will be connected
    in later steps.
    """

    def __init__(self, parent, on_audit_change=None):
        super().__init__(parent)

        # Optional callback to refresh Audit History after a successful log write.
        self.on_audit_change = on_audit_change

        self.knowledge_service = KnowledgeService()
        self.change_log_service = ChangeLogService()
        self.cloud_sync_service = CloudSyncService()

        self.current_remarks = []
        self.selected_remark = None

        self._build_ui()
        self._load_categories()
        self._load_remarks()

    # ==========================================================
    # UI
    # ==========================================================

    def _build_ui(self):

        # ------------------------------------------------------
        # Main container
        # ------------------------------------------------------

        self.container = ctk.CTkFrame(
            self,
            corner_radius=12,
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20,
        )

        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_columnconfigure(1, weight=2)

        self.container.grid_rowconfigure(0, weight=0)
        self.container.grid_rowconfigure(1, weight=0)
        self.container.grid_rowconfigure(2, weight=1)

        # ------------------------------------------------------
        # Title
        # ------------------------------------------------------

        title = ctk.CTkLabel(
            self.container,
            text="📝 Remark Management",
            font=("Segoe UI", 20, "bold"),
        )

        title.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(14, 2),
        )

        subtitle = ctk.CTkLabel(
            self.container,
            text="Add, edit and manage Knowledge Centre remarks.",
            font=("Segoe UI", 13),
        )

        subtitle.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(0, 8),
        )

        # ------------------------------------------------------
        # Left panel
        # ------------------------------------------------------

        self.list_panel = ctk.CTkFrame(
            self.container,
            corner_radius=10,
        )

        self.list_panel.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=(20, 10),
            pady=(10, 20),
        )

        self.list_panel.grid_columnconfigure(0, weight=1)
        self.list_panel.grid_rowconfigure(3, weight=1)

        # ------------------------------------------------------
        # Search
        # ------------------------------------------------------

        search_label = ctk.CTkLabel(
            self.list_panel,
            text="Search Remarks",
            font=("Segoe UI", 15, "bold"),
        )

        search_label.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(15, 5),
        )

        self.search_entry = ctk.CTkEntry(
            self.list_panel,
            placeholder_text="Search by title, keyword or content...",
        )

        self.search_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self._search_remarks,
        )

        # ------------------------------------------------------
        # Category filter
        # ------------------------------------------------------

        category_label = ctk.CTkLabel(
            self.list_panel,
            text="Category",
            font=("Segoe UI", 14, "bold"),
        )

        category_label.grid(
            row=2,
            column=0,
            sticky="w",
            padx=15,
            pady=(5, 5),
        )

        self.category_filter = ctk.CTkComboBox(
            self.list_panel,
            values=["All Categories"],
            command=self._filter_by_category,
        )

        self.category_filter.set("All Categories")

        self.category_filter.grid(
            row=2,
            column=0,
            sticky="e",
            padx=15,
            pady=(5, 5),
        )

        # ------------------------------------------------------
        # Remark list
        # ------------------------------------------------------

        self.remark_list = ctk.CTkScrollableFrame(
            self.list_panel,
            corner_radius=8,
        )

        self.remark_list.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=15,
            pady=(5, 15),
        )

        # ------------------------------------------------------
        # Right panel
        # ------------------------------------------------------

        self.editor_panel = ctk.CTkFrame(
            self.container,
            corner_radius=10,
        )

        self.editor_panel.grid(
            row=2,
            column=1,
            sticky="nsew",
            padx=(10, 20),
            pady=(10, 20),
        )

        self.editor_panel.grid_columnconfigure(0, weight=1)
        self.editor_panel.grid_rowconfigure(6, weight=1)

        # ------------------------------------------------------
        # Editor title
        # ------------------------------------------------------

        editor_title = ctk.CTkLabel(
            self.editor_panel,
            text="Remark Details",
            font=("Segoe UI", 15, "bold"),
        )

        editor_title.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(15, 10),
        )

        # ------------------------------------------------------
        # Title field
        # ------------------------------------------------------

        title_label = ctk.CTkLabel(
            self.editor_panel,
            text="Title",
            font=("Segoe UI", 13, "bold"),
        )

        title_label.grid(
            row=1,
            column=0,
            sticky="w",
            padx=15,
            pady=(5, 3),
        )

        self.title_entry = ctk.CTkEntry(
            self.editor_panel,
            placeholder_text="Remark title",
        )

        self.title_entry.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        # ------------------------------------------------------
        # Category
        # ------------------------------------------------------

        category_editor_label = ctk.CTkLabel(
            self.editor_panel,
            text="Category",
            font=("Segoe UI", 13, "bold"),
        )

        category_editor_label.grid(
            row=3,
            column=0,
            sticky="w",
            padx=15,
            pady=(5, 3),
        )

        self.category_entry = ctk.CTkComboBox(
            self.editor_panel,
            values=["Select Category"],
        )

        self.category_entry.set("Select Category")

        self.category_entry.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        # ------------------------------------------------------
        # Content
        # ------------------------------------------------------

        content_label = ctk.CTkLabel(
            self.editor_panel,
            text="Content",
            font=("Segoe UI", 13, "bold"),
        )

        content_label.grid(
            row=5,
            column=0,
            sticky="nw",
            padx=15,
            pady=(5, 3),
        )

        self.content_text = ctk.CTkTextbox(
            self.editor_panel,
            wrap="word",
        )

        self.content_text.grid(
            row=6,
            column=0,
            sticky="nsew",
            padx=15,
            pady=(5, 10),
        )

        # ------------------------------------------------------
        # Keywords
        # ------------------------------------------------------

        keywords_label = ctk.CTkLabel(
            self.editor_panel,
            text="Keywords",
            font=("Segoe UI", 13, "bold"),
        )

        keywords_label.grid(
            row=7,
            column=0,
            sticky="w",
            padx=15,
            pady=(5, 3),
        )

        self.keywords_entry = ctk.CTkEntry(
            self.editor_panel,
            placeholder_text="keyword1, keyword2, keyword3",
        )

        self.keywords_entry.grid(
            row=8,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        # ------------------------------------------------------
        # Action buttons
        # ------------------------------------------------------

        self.button_frame = ctk.CTkFrame(
            self.editor_panel,
            fg_color="transparent",
        )

        self.button_frame.grid(
            row=9,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15),
        )

        self.button_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
        )

        self.new_button = ctk.CTkButton(
            self.button_frame,
            text="＋ New",
            command=self._new_remark,
        )

        self.new_button.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=3,
        )

        self.save_button = ctk.CTkButton(
            self.button_frame,
            text="💾 Save",
            command=self._save_remark,
        )

        self.save_button.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=3,
        )

        self.delete_button = ctk.CTkButton(
            self.button_frame,
            text="🗑 Delete",
            command=self._delete_remark,
        )

        self.delete_button.grid(
            row=0,
            column=2,
            sticky="ew",
            padx=3,
        )

        self.clear_button = ctk.CTkButton(
            self.button_frame,
            text="✕ Clear",
            command=self._clear_editor,
        )

        self.clear_button.grid(
            row=0,
            column=3,
            sticky="ew",
            padx=3,
        )

        # ------------------------------------------------------
        # Status
        # ------------------------------------------------------

        self.status_label = ctk.CTkLabel(
            self.editor_panel,
            text="Select a remark to view its details.",
            font=("Segoe UI", 12),
        )

        self.status_label.grid(
            row=10,
            column=0,
            sticky="w",
            padx=15,
            pady=(0, 15),
        )

    # ==========================================================
    # Data Loading
    # ==========================================================

    def _load_categories(self):

        # Attempt to refresh cloud-managed data.
        # If the cloud is unavailable or authentication fails,
        # continue using the previously cached cloud-managed IDs.
        try:
            self.cloud_sync_service.refresh_snapshot()
        except CloudApiError as exc:
            print(f"Cloud snapshot refresh failed; using cached data: {exc}")

        managed_ids = self.cloud_sync_service.get_cloud_managed_category_ids()

        categories = [
            item
            for item in self.knowledge_service.get_categories()
            if item.id in managed_ids
        ]

        category_names = ["All Categories"]
        editor_categories = []

        for category in categories:
            category_names.append(category.name)
            editor_categories.append(category.name)

        self.category_filter.configure(values=category_names)

        if editor_categories:
            self.category_entry.configure(values=editor_categories)

    def _load_remarks(self):

        managed_ids = self.cloud_sync_service.get_cloud_managed_remark_ids()
        self.current_remarks = [
            item
            for item in self.knowledge_service.get_all_remarks()
            if item.id in managed_ids
        ]

        self._display_remarks(
            self.current_remarks,
        )

    # ==========================================================
    # Remark List
    # ==========================================================

    def _display_remarks(self, remarks):

        for widget in self.remark_list.winfo_children():
            widget.destroy()

        if not remarks:

            empty_label = ctk.CTkLabel(
                self.remark_list,
                text="No remarks found.",
            )

            empty_label.pack(
                pady=20,
            )

            return

        for remark in remarks:

            button = ctk.CTkButton(
                self.remark_list,
                text=remark.title,
                anchor="w",
                command=lambda r=remark: self._select_remark(r),
            )

            button.pack(
                fill="x",
                padx=5,
                pady=3,
            )

    # ==========================================================
    # Search
    # ==========================================================

    def _search_remarks(self, event=None):

        query = self.search_entry.get().strip()

        if not query:

            self._load_remarks()
            return

        managed_ids = self.cloud_sync_service.get_cloud_managed_remark_ids()
        remarks = [
            item
            for item in self.knowledge_service.search(query)
            if item.id in managed_ids
        ]

        self._display_remarks(remarks)

    # ==========================================================
    # Category Filter
    # ==========================================================

    def _filter_by_category(self, category_name):
        """Display only cloud-managed remarks from the selected category."""

        if category_name == "All Categories":
            self._load_remarks()
            return

        managed_category_ids = self.cloud_sync_service.get_cloud_managed_category_ids()

        categories = [
            item
            for item in self.knowledge_service.get_categories()
            if item.id in managed_category_ids
        ]

        selected_category = next(
            (category for category in categories if category.name == category_name),
            None,
        )

        if selected_category is None:
            return

        # Apply the same cloud-managed remark filter used by _load_remarks().
        managed_remark_ids = self.cloud_sync_service.get_cloud_managed_remark_ids()

        remarks = [
            item
            for item in self.knowledge_service.get_remarks_by_category(
                selected_category.id
            )
            if item.id in managed_remark_ids
        ]

        self.current_remarks = remarks
        self._display_remarks(remarks)

    # ==========================================================
    # Select Remark
    # ==========================================================

    def _select_remark(self, remark):

        self.selected_remark = remark

        self.title_entry.delete(
            0,
            "end",
        )

        self.title_entry.insert(
            0,
            remark.title,
        )

        self.category_entry.set(
            remark.category_name if remark.category_name else "Select Category"
        )

        self.content_text.delete(
            "1.0",
            "end",
        )

        self.content_text.insert(
            "1.0",
            remark.content,
        )

        self.keywords_entry.delete(
            0,
            "end",
        )

        self.keywords_entry.insert(
            0,
            remark.keywords,
        )

        self.status_label.configure(
            text=f"Selected: {remark.title}",
        )

    # ==========================================================
    # Editor
    # ==========================================================

    def _new_remark(self):

        self.selected_remark = None

        self._clear_editor()

        self.status_label.configure(
            text="Creating a new remark.",
        )

    def _clear_editor(self):

        self.selected_remark = None

        self.title_entry.delete(
            0,
            "end",
        )

        self.category_entry.set(
            "Select Category",
        )

        self.content_text.delete(
            "1.0",
            "end",
        )

        self.keywords_entry.delete(
            0,
            "end",
        )

        self.status_label.configure(
            text="Editor cleared.",
        )

    def _record_change(
        self,
        action,
        remark_id,
        remark_title,
        old_value=None,
        new_value=None,
    ):
        """Record a remark change using the active TL session."""

        # The TL identity is stored by MainWindow after authentication.
        user_name = getattr(
            self.winfo_toplevel(),
            "admin_user_name",
            None,
        )

        if not user_name or not user_name.strip():
            return False, "The active TL identity could not be found."

        try:
            self.change_log_service.record_change(
                user_name=user_name,
                action=action,
                remark_id=remark_id,
                remark_title=remark_title,
                old_value=(
                    json.dumps(old_value, ensure_ascii=False, sort_keys=True)
                    if old_value is not None
                    else None
                ),
                new_value=(
                    json.dumps(new_value, ensure_ascii=False, sort_keys=True)
                    if new_value is not None
                    else None
                ),
            )

            return True, None

        except Exception as error:
            # The remark operation may already have succeeded.
            # Report audit failure separately from the CRUD operation.
            return False, str(error)

    def _notify_audit_change(self):
        """Refresh the parent audit UI without masking database-write results."""
        if not callable(self.on_audit_change):
            return None

        try:
            self.on_audit_change()
            return None
        except Exception as error:
            # The audit record may already be saved; report refresh errors separately.
            return str(error)

    # ==========================================================
    # CRUD Placeholders
    # ==========================================================

    def _cloud_management_client(self):
        """Return a client bound to the active in-memory Cognito session."""
        window = self.winfo_toplevel()
        session = getattr(window, "admin_session", None)
        access_token = getattr(session, "access_token", None)

        if not getattr(window, "admin_authenticated", False) or not access_token:
            raise CloudManagementError(
                "No active Admin/TL session. Please log in again."
            )

        return CloudManagementClient(access_token=access_token)

    def _refresh_cloud_remark(self, response):
        """Refresh SQLite after a successful cloud write and return its model."""
        cloud_id = response.get("id")
        if cloud_id is None:
            raise RuntimeError("Cloud API did not return the saved remark ID.")

        self.cloud_sync_service.refresh_snapshot()
        local_id = self.cloud_sync_service.get_local_remark_id(cloud_id)
        if local_id is None:
            raise RuntimeError(
                f"Cloud remark {cloud_id!r} was synchronized but has no local ID mapping."
            )
        remark = self.knowledge_service.get_remark(int(local_id))

        if remark is None:
            raise RuntimeError(
                "Cloud write succeeded, but the remark was not found "
                "in the refreshed local cache."
            )

        return remark

    def _save_remark(self):
        """Create or update a remark in AWS, then refresh SQLite and audit."""
        title = self.title_entry.get().strip()
        category_name = self.category_entry.get().strip()
        content = self.content_text.get("1.0", "end").strip()
        keywords = self.keywords_entry.get().strip()

        if not title:
            self.status_label.configure(text="Please enter a remark title.")
            return

        if not category_name or category_name == "Select Category":
            self.status_label.configure(text="Please select a category.")
            return

        if not content:
            self.status_label.configure(text="Please enter remark content.")
            return

        categories = self.knowledge_service.get_categories()
        selected_category = next(
            (category for category in categories if category.name == category_name),
            None,
        )

        if selected_category is None:
            self.status_label.configure(
                text="Selected category could not be found. Refresh and try again."
            )
            return

        cloud_category_id = self.cloud_sync_service.get_cloud_category_id(
            selected_category.id
        )
        if cloud_category_id is None:
            self.status_label.configure(
                text="Selected category is not cloud-managed. Refresh Admin categories and try again."
            )
            return

        new_value = {
            "category_id": selected_category.id,
            "cloud_category_id": cloud_category_id,
            "category_name": selected_category.name,
            "title": title,
            "content": content,
            "keywords": keywords,
        }

        try:
            client = self._cloud_management_client()
            if self.selected_remark is None:
                response = client.create_remark(
                    category_id=cloud_category_id,
                    title=title,
                    content=content,
                    keywords=keywords,
                )
                action = "CREATE"
                old_value = None
            else:
                old_remark = self.selected_remark
                old_value = {
                    "category_id": old_remark.category_id,
                    "category_name": old_remark.category_name,
                    "title": old_remark.title,
                    "content": old_remark.content,
                    "keywords": old_remark.keywords,
                }
                cloud_remark_id = self.cloud_sync_service.get_cloud_remark_id(
                    old_remark.id
                )
                if cloud_remark_id is None:
                    self.status_label.configure(
                        text="Selected remark is not linked to a cloud record. Refresh and try again."
                    )
                    return
                response = client.update_remark(
                    remark_id=cloud_remark_id,
                    category_id=cloud_category_id,
                    title=title,
                    content=content,
                    keywords=keywords,
                )
                action = "UPDATE"

        except CloudManagementError as error:
            self.status_label.configure(
                text=f"Cloud save failed. Local data was not changed: {error}"
            )
            return
        except Exception as error:
            self.status_label.configure(text=f"Could not save to cloud: {error}")
            return

        # Cloud has confirmed the write. Do not repeat the API request if the
        # subsequent local refresh fails; doing so could create duplicates.
        try:
            remark = self._refresh_cloud_remark(response)
        except Exception as error:
            self.status_label.configure(
                text=(
                    "Cloud save succeeded, but local refresh failed. "
                    "Do NOT save again; refresh/reopen SmartDesk. "
                    f"Details: {error}"
                )
            )
            return

        logged, log_error = self._record_change(
            action=action,
            remark_id=remark.id,
            remark_title=remark.title,
            old_value=old_value,
            new_value=new_value,
        )
        refresh_error = self._notify_audit_change() if logged else None

        self._load_remarks()
        self._select_remark(remark)

        if logged:
            status = f"Cloud remark {action.lower()} successful: {remark.title}"
            if refresh_error:
                status += f" (Audit history refresh failed: {refresh_error})"
        else:
            status = (
                f"Cloud save succeeded, but local audit logging failed: {log_error}"
            )

        self.status_label.configure(text=status)

    def _delete_remark(self):
        """Delete from AWS first, then clean up this device's local references."""
        if self.selected_remark is None:
            self.status_label.configure(text="Please select a remark to delete.")
            return

        remark = self.selected_remark
        remark_id = remark.id
        remark_title = remark.title

        old_value = {
            "category_id": remark.category_id,
            "category_name": remark.category_name,
            "title": remark.title,
            "content": remark.content,
            "keywords": remark.keywords,
        }

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            (
                f"Are you sure you want to delete '{remark_title}'?\n\n"
                "This will also remove its associated Favourites, "
                "Recent, Clipboard History, and Pinned Template records "
                "on this device."
            ),
            parent=self.winfo_toplevel(),
        )

        if not confirmed:
            self.status_label.configure(text="Deletion cancelled.")
            return

        # The selected model carries a local SQLite ID. Resolve the cloud ID
        # before calling the API; never assume these IDs are equal.
        cloud_remark_id = self.cloud_sync_service.get_cloud_remark_id(remark_id)
        if cloud_remark_id is None:
            self.status_label.configure(
                text="Selected remark has no cloud ID mapping. Refresh and try again."
            )
            return

        # The cloud operation must succeed before local data is removed.
        try:
            client = self._cloud_management_client()
            client.delete_remark(cloud_remark_id)
        except CloudManagementError as error:
            self.status_label.configure(
                text=f"Cloud delete failed. Local data was not changed: {error}"
            )
            return
        except Exception as error:
            self.status_label.configure(text=f"Could not delete from cloud: {error}")
            return

        try:
            deleted = self.knowledge_service.delete_remark(remark_id=remark_id)
        except Exception as error:
            self.status_label.configure(
                text=(
                    "Cloud deletion succeeded, but local cleanup failed. "
                    "Do not retry the cloud deletion. Contact IT to reconcile "
                    f"this device's cache. Details: {error}"
                )
            )
            return

        if not deleted:
            self.status_label.configure(
                text=(
                    "Cloud deletion succeeded, but this device had no matching "
                    "local record. Refresh the Knowledge Centre."
                )
            )
            self._load_remarks()
            self._clear_editor()
            return

        # Local cleanup succeeded; now remove the cloud/local association.
        self.cloud_sync_service.remove_remark_mapping(cloud_remark_id)

        logged, log_error = self._record_change(
            action="DELETE",
            remark_id=remark_id,
            remark_title=remark_title,
            old_value=old_value,
        )
        refresh_error = self._notify_audit_change() if logged else None

        self._load_remarks()
        self._clear_editor()

        if logged:
            status = f"Cloud remark deleted successfully: {remark_title}"
            if refresh_error:
                status += f" (Audit history refresh failed: {refresh_error})"
        else:
            status = (
                f"Cloud deletion succeeded, but local audit logging failed: {log_error}"
            )

        self.status_label.configure(text=status)
