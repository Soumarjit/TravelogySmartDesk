import customtkinter as ctk
from datetime import datetime, timezone
from tkinter import messagebox

from app.services.backup_service import BackupService
from app.services.knowledge_service import KnowledgeService
from app.services.database_repair_service import DatabaseRepairService
from app.services.change_log_service import ChangeLogService
from app.ui.admin.remark_management_frame import RemarkManagementFrame
from app.ui.admin.category_management_frame import CategoryManagementFrame
from app.ui.widgets.message_bar import MessageBar
from app.config.app_info import APP_NAME, APP_VERSION, APP_BUILD


class AdminPage(ctk.CTkFrame):

    def __init__(self, parent, on_logout=None):
        super().__init__(parent)
        self.on_logout = on_logout
        self.backup_service = BackupService()
        self.knowledge_service = KnowledgeService()
        self.database_repair_service = DatabaseRepairService()
        self.change_log_service = ChangeLogService()

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="👤 Admin Panel",
            font=("Segoe UI", 28, "bold"),
        )

        title.pack(
            pady=(18, 4),
        )

        subtitle = ctk.CTkLabel(
            self,
            text="Administrative Tools & Database Management",
            font=("Segoe UI", 15),
        )

        subtitle.pack(
            pady=(0, 12),
        )

        # ==========================================================
        # Active TL / QA Identity
        # ==========================================================

        self.tl_identity_label = ctk.CTkLabel(
            self,
            text="",
            font=("Segoe UI", 13, "bold"),
            text_color="#60A5FA",
        )

        self.tl_identity_label.pack(
            pady=(0, 12),
        )

        # ==========================================================
        # Main Container
        # ==========================================================

        self.content_frame = ctk.CTkScrollableFrame(
            self,
            corner_radius=12,
        )

        self.content_frame.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 10),
        )

        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1)

        self.content_frame.grid_rowconfigure(0, weight=0)
        self.content_frame.grid_rowconfigure(1, weight=0)
        self.content_frame.grid_rowconfigure(2, weight=1)
        self.content_frame.grid_rowconfigure(3, weight=0)

        # ==========================================================
        # Database Card
        # ==========================================================

        self.database_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.database_card.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(8, 5),
        )
        # ----------------------------------------------------------
        # Database Title
        # ----------------------------------------------------------

        database_title = ctk.CTkLabel(
            self.database_card,
            text="🗄 Database",
            font=("Segoe UI", 18, "bold"),
        )

        database_title.pack(
            anchor="w",
            padx=20,
            pady=(12, 8),
        )

        # ----------------------------------------------------------
        # Open Database Folder
        # ----------------------------------------------------------

        # self.open_database_button = ctk.CTkButton(
        # self.database_card,
        # text="📂 Open Database Folder",
        # height=38,
        # command=self.open_database_folder,
        # )

        # self.open_database_button.pack(
        #  fill="x",
        #  padx=20,
        # pady=(0, 15),
        # )

        # ----------------------------------------------------------
        # Open Backup Folder
        # ----------------------------------------------------------

        # ----------------------------------------------------------
        # Database Action Buttons
        # ----------------------------------------------------------

        database_actions = ctk.CTkFrame(
            self.database_card,
            fg_color="transparent",
        )

        database_actions.pack(
            fill="x",
            padx=20,
            pady=(0, 14),
        )

        database_actions.grid_columnconfigure(0, weight=1)
        database_actions.grid_columnconfigure(1, weight=1)

        self.open_backup_button = ctk.CTkButton(
            database_actions,
            text="🗂 Open Backup Folder",
            height=38,
            command=self.open_backup_folder,
        )

        self.open_backup_button.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 5),
        )

        self.rebuild_database_button = ctk.CTkButton(
            database_actions,
            text="🔧 Rebuild Database",
            height=38,
            command=self.rebuild_database,
        )

        self.rebuild_database_button.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(5, 0),
        )

        # ==========================================================
        # Maintenance Card
        # ==========================================================

        # self.maintenance_card = ctk.CTkFrame(
        #   self.content_frame,
        #  corner_radius=12,
        # )

        # self.maintenance_card.grid(
        #   row=0,
        #  column=1,
        # sticky="nsew",
        # padx=(10, 20),
        # pady=20,
        # )
        # ----------------------------------------------------------
        # Maintenance Title
        # ----------------------------------------------------------

        # maintenance_title = ctk.CTkLabel(
        #   self.maintenance_card,
        #  text="🧹 Maintenance",
        # font=("Segoe UI", 18, "bold"),
        # )

        # maintenance_title.pack(
        #   anchor="w",
        #  padx=20,
        # pady=(18, 18),
        # )

        # ----------------------------------------------------------
        # Clear Clipboard History
        # ----------------------------------------------------------
        # Clipboard history removal removed in v1.1
        # self.clear_clipboard_button = ctk.CTkButton(
        #     self.maintenance_card,
        #     text="🗑 Clear Clipboard History",
        #     height=38,
        #     command=self.clear_clipboard_history,
        # )

        # self.clear_clipboard_button.pack(
        #     fill="x",
        #     padx=20,
        #     pady=(0, 15),
        # )

        # ----------------------------------------------------------
        # Clear Recent History
        # ----------------------------------------------------------

        # self.clear_recent_button = ctk.CTkButton(
        #   self.maintenance_card,
        #  text="🕘 Clear Recent History",
        # height=38,
        # command=self.clear_recent_history,
        # )

        # self.clear_recent_button.pack(
        #   fill="x",
        #  padx=20,
        #  pady=(0, 15),
        # )

        # ----------------------------------------------------------
        # Clear Favourites
        # ----------------------------------------------------------

        # self.clear_favourites_button = ctk.CTkButton(
        #   self.maintenance_card,
        #  text="⭐ Clear Favourites",
        # height=38,
        # command=self.clear_favourites,
        # )

        # self.clear_favourites_button.pack(
        #   fill="x",
        #  padx=20,
        # pady=(0, 15),
        # )

        # ==========================================================
        # Remark Management
        # ==========================================================

        self.remark_management_frame = RemarkManagementFrame(
            self.content_frame,
            on_audit_change=self.refresh_audit_history,
        )

        # ==========================================================
        # Category Management
        # ==========================================================

        self.category_management_frame = CategoryManagementFrame(
            self.content_frame,
            on_audit_change=self.refresh_audit_history,
            on_categories_changed=self._refresh_remark_categories,
        )

        self.category_management_frame.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(0, 5),
        )

        self.remark_management_frame.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="nsew",
            padx=20,
            pady=(0, 5),
        )

        # ==========================================================
        # Audit History
        # ==========================================================

        self.audit_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )
        self.audit_card.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(8, 16),
        )

        audit_header = ctk.CTkFrame(
            self.audit_card,
            fg_color="transparent",
        )
        audit_header.pack(fill="x", padx=18, pady=(14, 8))

        audit_title = ctk.CTkLabel(
            audit_header,
            text="🧾 Audit History",
            font=("Segoe UI", 18, "bold"),
        )
        audit_title.pack(side="left")

        refresh_audit_button = ctk.CTkButton(
            audit_header,
            text="↻ Refresh",
            width=110,
            height=32,
            command=self.refresh_audit_history,
        )
        refresh_audit_button.pack(side="right")

        self.audit_status_label = ctk.CTkLabel(
            self.audit_card,
            text="",
            anchor="w",
            font=("Segoe UI", 12),
        )
        self.audit_status_label.pack(fill="x", padx=18, pady=(0, 6))

        # The scrollable table keeps the Admin Panel usable with many records.
        self.audit_table = ctk.CTkScrollableFrame(
            self.audit_card,
            height=230,
            corner_radius=8,
        )
        self.audit_table.pack(fill="x", expand=True, padx=18, pady=(0, 16))

        for column, weight in enumerate((2, 1, 3, 2)):
            self.audit_table.grid_columnconfigure(column, weight=weight)

        self._build_audit_table_headers()
        self.refresh_audit_history()

        # ==========================================================
        # Message Bar
        # ==========================================================

        self.message_bar = MessageBar(self)

        self.message_bar.pack(
            fill="x",
            padx=40,
            pady=(10, 0),
        )

        # ==========================================================
        # Bottom Footer
        # ==========================================================

        footer_bar = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        footer_bar.pack(
            fill="x",
            padx=20,
            pady=(8, 6),
        )

        # ----------------------------------------------------------
        # Logout
        # ----------------------------------------------------------

        logout_button = ctk.CTkButton(
            footer_bar,
            text="🔒 Logout",
            width=110,
            height=34,
            command=self._logout_admin,
        )

        logout_button.pack(
            side="left",
        )

        # ----------------------------------------------------------
        # Version
        # ----------------------------------------------------------

        version_label = ctk.CTkLabel(
            footer_bar,
            text=f"© 2026 {APP_NAME} v{APP_VERSION}",
            font=("Segoe UI", 12),
        )

        version_label.pack(
            side="right",
        )

    def _build_audit_table_headers(self):
        """Create the column headings for the audit history table."""
        headers = ("TL / QA Name", "Action", "Remark Title", "Date & Time (Local)")
        for column, heading in enumerate(headers):
            label = ctk.CTkLabel(
                self.audit_table,
                text=heading,
                font=("Segoe UI", 12, "bold"),
                anchor="w",
            )
            label.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=8,
                pady=(6, 10),
            )

    @staticmethod
    def _format_audit_timestamp(value):
        """Convert SQLite's UTC timestamp to the computer's local time."""
        if not value:
            return ""

        # SQLite CURRENT_TIMESTAMP produces a naive UTC timestamp such as
        # "2026-10-13 11:32:50". Treat naive values as UTC, then convert to
        # the machine's configured local timezone (e.g. India Standard Time).
        try:
            if isinstance(value, datetime):
                parsed = value
            else:
                text_value = str(value).strip()
                try:
                    parsed = datetime.fromisoformat(text_value.replace("Z", "+00:00"))
                except ValueError:
                    parsed = datetime.strptime(text_value, "%Y-%m-%d %H:%M:%S")

            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)

            local_time = parsed.astimezone()
            return local_time.strftime("%Y-%m-%d %I:%M:%S %p")
        except (TypeError, ValueError, OverflowError):
            # Preserve the raw value if an older/unexpected timestamp format
            # cannot be parsed, rather than hiding the audit record.
            return str(value)

    def refresh_audit_history(self):
        """Reload recent audit records from the existing change-log service."""
        # Remove old data rows while preserving the column headings.
        for widget in self.audit_table.winfo_children():
            grid_info = widget.grid_info()
            if grid_info and int(grid_info.get("row", 0)) > 0:
                widget.destroy()

        try:
            records = self.change_log_service.get_recent_changes(limit=200)

            if not records:
                self.audit_status_label.configure(text="No audit records found yet.")
                return

            for row_index, record in enumerate(records, start=1):
                values = (
                    getattr(record, "user_name", "") or "Unknown",
                    getattr(record, "action", "") or "",
                    getattr(record, "remark_title", "") or "(untitled remark)",
                    self._format_audit_timestamp(getattr(record, "created_at", None)),
                )

                for column, value in enumerate(values):
                    label = ctk.CTkLabel(
                        self.audit_table,
                        text=str(value),
                        anchor="w",
                        justify="left",
                    )
                    label.grid(
                        row=row_index,
                        column=column,
                        sticky="ew",
                        padx=8,
                        pady=5,
                    )

            self.audit_status_label.configure(
                text=f"Showing {len(records)} most recent audit record(s)."
            )

        except Exception as error:
            self.audit_status_label.configure(
                text=f"Could not load audit history: {error}"
            )

    def _refresh_remark_categories(self):
        """Refresh remark category selectors after category changes."""

        self.remark_management_frame._load_categories()

        # Reset the filter to avoid retaining a renamed category.
        self.remark_management_frame.category_filter.set("All Categories")

        self.remark_management_frame._load_remarks()

    def on_show(self):
        """Refresh the displayed TL identity whenever Admin opens."""

        user_name = getattr(
            self.winfo_toplevel(),
            "admin_user_name",
            None,
        )

        if user_name and user_name.strip():
            self.tl_identity_label.configure(text=f"Logged in as: {user_name}")
        else:
            self.tl_identity_label.configure(text="No active TL identity")

        self.refresh_audit_history()

    # def open_database_folder(self):
    # """
    # Opens the database folder.
    # """

    # self.backup_service.open_database_folder()

    def open_backup_folder(self):
        """
        Opens the backup folder.
        """

        self.backup_service.open_backup_folder()

    def rebuild_database(self):
        """
        Rebuild database safely.
        """

        answer = messagebox.askyesno(
            "Rebuild Database",
            "This will create missing tables and seed data.\n\n"
            "Existing favourites, recents and templates will NOT be deleted.\n\n"
            "Continue?",
        )

        if not answer:
            return

        try:

            self.database_repair_service.rebuild_database()

            self.message_bar.success("Database rebuilt successfully.")

        except Exception as e:

            self.message_bar.error(f"Database rebuild failed: {str(e)}")

    def clear_clipboard_history(self):
        """
        Clears clipboard history.
        """

        answer = messagebox.askyesno(
            "Clear Clipboard History",
            "Are you sure you want to clear the clipboard history?",
        )

        if not answer:
            return

        self.knowledge_service.clear_clipboard_history()

        self.message_bar.success("Clipboard history cleared successfully.")

    def clear_recent_history(self):
        """
        Clears recent history.
        """

        answer = messagebox.askyesno(
            "Clear Recent History",
            "Are you sure you want to clear the recent history?",
        )

        if not answer:
            return

        self.knowledge_service.clear_recent()

        self.message_bar.success("Recent history cleared successfully.")

    def clear_favourites(self):
        """
        Clears favourite remarks.
        """

        answer = messagebox.askyesno(
            "Clear Favourites",
            "Are you sure you want to clear all favourites?",
        )

        if not answer:
            return

        self.knowledge_service.clear_favourites()

        self.message_bar.success("Favourites cleared successfully.")

    def _logout_admin(self):
        if self.on_logout:
            self.on_logout()
