"""Compact Admin/TL interface for shared category management."""

import json
import customtkinter as ctk
from tkinter import messagebox

from app.services.cloud_management_client import (
    CloudManagementClient,
    CloudManagementError,
)
from app.services.cloud_sync_service import CloudSyncService
from app.services.knowledge_service import KnowledgeService
from app.services.change_log_service import ChangeLogService


class CategoryManagementFrame(ctk.CTkFrame):
    """Manage shared Knowledge Centre categories."""

    def __init__(
        self,
        parent,
        on_audit_change=None,
        on_categories_changed=None,
    ):
        super().__init__(parent, corner_radius=12)

        self.on_audit_change = on_audit_change
        self.on_categories_changed = on_categories_changed

        self.knowledge_service = KnowledgeService()
        self.change_log_service = ChangeLogService()
        self.cloud_sync_service = CloudSyncService()

        self.categories = []
        self.category_by_name = {}

        self._build_ui()
        self.refresh_categories()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(14, 6))

        ctk.CTkLabel(
            header,
            text="📁 Category Management",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="↻ Refresh",
            width=100,
            height=32,
            command=self.refresh_categories,
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text="Manage shared Knowledge Centre categories",
            font=("Segoe UI", 12),
            text_color="gray",
        ).pack(anchor="w", padx=20, pady=(0, 10))

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.pack(fill="x", padx=20, pady=(0, 8))
        controls.grid_columnconfigure(0, weight=1)
        controls.grid_columnconfigure(1, weight=1)

        self.category_selector = ctk.CTkComboBox(
            controls,
            values=["Loading categories..."],
            state="readonly",
            height=36,
            command=self._on_category_selected,
        )
        self.category_selector.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )

        self.category_entry = ctk.CTkEntry(
            controls,
            placeholder_text="Enter category name",
            height=36,
        )
        self.category_entry.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=20, pady=(0, 14))

        self.add_button = ctk.CTkButton(
            actions,
            text="+ Add Category",
            height=36,
            command=self.add_category,
        )
        self.add_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 5),
        )

        self.rename_button = ctk.CTkButton(
            actions,
            text="Rename Selected",
            height=36,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.rename_category,
        )
        self.rename_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=5,
        )
        self.delete_button = ctk.CTkButton(
            actions,
            text="Delete Selected",
            height=36,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_category,
        )
        self.delete_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(5, 0),
        )

        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=("Segoe UI", 11),
            anchor="w",
        )
        self.status_label.pack(
            fill="x",
            padx=20,
            pady=(0, 12),
        )

    def _cloud_client(self):
        """Return an authenticated cloud management client."""

        top = self.winfo_toplevel()

        if not getattr(top, "admin_authenticated", False):
            raise CloudManagementError(
                "Admin/TL session is missing. Please log in again."
            )

        session = getattr(top, "admin_session", None)
        access_token = getattr(session, "access_token", None)

        if not access_token:
            raise CloudManagementError(
                "Admin/TL access token is missing. Please log in again."
            )

        return CloudManagementClient(access_token)

    def _selected_category(self):
        """Return the currently selected category."""

        name = self.category_selector.get().strip()
        return self.category_by_name.get(name)

    def _on_category_selected(self, selected_name):
        """Display the selected category name in the entry field."""

        category = self.category_by_name.get(selected_name)

        if category:
            self.category_entry.delete(0, "end")
            self.category_entry.insert(0, category.name)

    def refresh_categories(self):
        """Reload categories from the local knowledge database."""

        try:
            # Pull the authoritative cloud snapshot first so every displayed
            # category has a valid cloud-to-local mapping.
            self.cloud_sync_service.refresh_snapshot()
            managed_ids = self.cloud_sync_service.get_cloud_managed_category_ids()
            categories = self.knowledge_service.get_categories()

            self.categories = sorted(
                [item for item in categories if item.id in managed_ids],
                key=lambda item: item.name.casefold(),
            )

            self.category_by_name = {item.name: item for item in self.categories}

            names = [item.name for item in self.categories]

            self.category_selector.configure(
                values=names or ["No categories available"]
            )

            if names:
                current = self.category_selector.get()

                if current not in self.category_by_name:
                    self.category_selector.set(names[0])
                    self._on_category_selected(names[0])
            else:
                self.category_selector.set("No categories available")
                self.category_entry.delete(0, "end")

            self.status_label.configure(
                text=f"{len(names)} shared categories loaded.",
                text_color="gray",
            )

        except Exception as error:
            self.status_label.configure(
                text=f"Could not load categories: {error}",
                text_color="#DC2626",
            )

    def _sync_after_change(self):
        """Refresh local cloud data and notify dependent UI components."""

        warnings = []

        try:
            self.cloud_sync_service.refresh_snapshot()
        except Exception as error:
            warnings.append(f"Local cloud sync failed: {error}")

        self.refresh_categories()

        if self.on_categories_changed:
            try:
                self.on_categories_changed()
            except Exception as error:
                warnings.append(f"Category display refresh failed: {error}")

        return "; ".join(warnings) if warnings else None

    def _record_audit(
        self,
        action,
        category_name,
        old_value=None,
        new_value=None,
    ):
        """Record a category change in the local audit history."""

        top = self.winfo_toplevel()

        user_name = getattr(
            top,
            "admin_user_name",
            None,
        )

        if not user_name or not user_name.strip():
            return False, "The active TL identity could not be found."

        try:
            self.change_log_service.record_change(
                user_name=user_name,
                action=action,
                remark_title=f"Category: {category_name}",
                old_value=(
                    json.dumps(
                        old_value,
                        ensure_ascii=False,
                        sort_keys=True,
                    )
                    if old_value is not None
                    else None
                ),
                new_value=(
                    json.dumps(
                        new_value,
                        ensure_ascii=False,
                        sort_keys=True,
                    )
                    if new_value is not None
                    else None
                ),
            )

        except Exception as error:
            return False, str(error)

        if self.on_audit_change:
            try:
                self.on_audit_change()
            except Exception as error:
                return (
                    True,
                    f"Audit saved, but history refresh failed: {error}",
                )

        return True, None

    def add_category(self):
        """Create a shared category in the cloud."""

        name = self.category_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Category Required",
                "Please enter a category name.",
                parent=self,
            )
            return

        if len(name) > 100:
            messagebox.showwarning(
                "Invalid Category",
                "Category names cannot exceed 100 characters.",
                parent=self,
            )
            return

        try:
            result = self._cloud_client().create_category(name)

        except Exception as error:
            self.status_label.configure(
                text=f"Could not create category: {error}",
                text_color="#DC2626",
            )

            messagebox.showerror(
                "Category Creation Failed",
                str(error),
                parent=self,
            )
            return

        # The cloud operation succeeded. Handle local sync and audit
        # separately so their failures do not misreport cloud creation.
        sync_warning = self._sync_after_change()

        created_name = result.get("name", name)

        logged, log_error = self._record_audit(
            action="Category Created",
            category_name=created_name,
            new_value=created_name,
        )

        self.category_entry.delete(0, "end")

        warnings = []

        if sync_warning:
            warnings.append(sync_warning)

        if not logged:
            warnings.append(f"Local audit logging failed: {log_error}")
        elif log_error:
            warnings.append(log_error)

        if warnings:
            self.status_label.configure(
                text=(
                    f"Category '{created_name}' created successfully. "
                    + " | ".join(warnings)
                ),
                text_color="#D97706",
            )
        else:
            self.status_label.configure(
                text=f"Category '{created_name}' created successfully.",
                text_color="#16A34A",
            )

    def rename_category(self):
        """Rename an existing shared category in the cloud."""

        category = self._selected_category()
        new_name = self.category_entry.get().strip()

        if not category:
            messagebox.showwarning(
                "Select Category",
                "Please select a category to rename.",
                parent=self,
            )
            return

        if not new_name:
            messagebox.showwarning(
                "Category Required",
                "Please enter the new category name.",
                parent=self,
            )
            return

        if len(new_name) > 100:
            messagebox.showwarning(
                "Invalid Category",
                "Category names cannot exceed 100 characters.",
                parent=self,
            )
            return

        if new_name.casefold() == category.name.casefold():
            self.status_label.configure(
                text="The category name has not changed.",
                text_color="gray",
            )
            return

        old_name = category.name

        try:
            cloud_category_id = self.cloud_sync_service.get_cloud_category_id(
                category.id
            )
            if cloud_category_id is None:
                raise CloudManagementError(
                    "This local category is not linked to a cloud category. Refresh and try again."
                )

            result = self._cloud_client().update_category(
                cloud_category_id,
                new_name,
            )

        except Exception as error:
            self.status_label.configure(
                text=f"Could not rename category: {error}",
                text_color="#DC2626",
            )

            messagebox.showerror(
                "Category Rename Failed",
                str(error),
                parent=self,
            )
            return

        # The cloud rename succeeded. Refresh local data and audit
        # independently so neither failure misreports the cloud result.
        sync_warning = self._sync_after_change()

        renamed_name = result.get("name", new_name)

        logged, log_error = self._record_audit(
            action="Category Renamed",
            category_name=renamed_name,
            old_value=old_name,
            new_value=renamed_name,
        )

        warnings = []

        if sync_warning:
            warnings.append(sync_warning)

        if not logged:
            warnings.append(f"Local audit logging failed: {log_error}")
        elif log_error:
            warnings.append(log_error)

        if warnings:
            self.status_label.configure(
                text=(
                    f"Category renamed from '{old_name}' "
                    f"to '{renamed_name}'. " + " | ".join(warnings)
                ),
                text_color="#D97706",
            )
        else:
            self.status_label.configure(
                text=(f"Category renamed from '{old_name}' " f"to '{renamed_name}'."),
                text_color="#16A34A",
            )

    def delete_category(self):
        """Delete a shared category from the cloud."""

        category = self._selected_category()

        if not category:
            messagebox.showwarning(
                "Select Category",
                "Please select a category to delete.",
                parent=self,
            )
            return

        category_name = category.name

        confirmed = messagebox.askyesno(
            "Confirm Category Deletion",
            (
                f"Are you sure you want to delete the category "
                f"'{category_name}'?\n\n"
                "Categories containing remarks cannot be deleted.\n"
                "This action cannot be undone."
            ),
            parent=self,
        )

        if not confirmed:
            return

        try:
            cloud_category_id = self.cloud_sync_service.get_cloud_category_id(
                category.id
            )

            if cloud_category_id is None:
                raise CloudManagementError(
                    "This category is not linked to a cloud category. "
                    "Refresh and try again."
                )

            result = self._cloud_client().delete_category(cloud_category_id)

        except Exception as error:
            self.status_label.configure(
                text=f"Could not delete category: {error}",
                text_color="#DC2626",
            )

            messagebox.showerror(
                "Category Deletion Failed",
                str(error),
                parent=self,
            )
            return

        # Cloud deletion succeeded; refresh local data independently.
        sync_warning = self._sync_after_change()

        logged, log_error = self._record_audit(
            action="Category Deleted",
            category_name=category_name,
            old_value=category_name,
        )

        warnings = []

        if sync_warning:
            warnings.append(sync_warning)

        if not logged:
            warnings.append(f"Local audit logging failed: {log_error}")
        elif log_error:
            warnings.append(log_error)

        if warnings:
            self.status_label.configure(
                text=(
                    f"Category '{category_name}' deleted successfully. "
                    + " | ".join(warnings)
                ),
                text_color="#D97706",
            )
        else:
            self.status_label.configure(
                text=f"Category '{category_name}' deleted successfully.",
                text_color="#16A34A",
            )
