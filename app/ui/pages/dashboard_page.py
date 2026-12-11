"""
Dashboard page.
"""

from PIL import Image
import customtkinter as ctk

from app.utils.resources import resource_path
from app.services import KnowledgeService
from app.services.change_log_service import ChangeLogService
from app.config.app_info import APP_NAME, APP_VERSION, APP_BUILD


class DashboardPage(ctk.CTkFrame):
    """
    SmartDesk Dashboard
    """

    def __init__(self, parent):
        super().__init__(parent)
        # Services
        self.knowledge_service = KnowledgeService()
        self.change_log_service = ChangeLogService()

        logo_path = resource_path("images", "dashboard_logo.png")

        self.dashboard_logo = ctk.CTkImage(
            light_image=Image.open(logo_path),
            dark_image=Image.open(logo_path),
            size=(140, 130),
        )

        # ==========================================================
        # Page Header
        # ==========================================================

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        header.pack(
            fill="x",
            padx=20,
            pady=(8, 8),
        )

        # Left side
        left_header = ctk.CTkFrame(
            header,
            fg_color="transparent",
        )

        left_header.pack(
            side="left",
            anchor="w",
        )

        title = ctk.CTkLabel(
            left_header,
            text="Dashboard",
            font=("Segoe UI", 30, "bold"),
        )

        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            left_header,
            text="Welcome to Travelogy SmartDesk",
            font=("Segoe UI", 15),
            text_color="gray70",
        )

        subtitle.pack(anchor="w", pady=(4, 0))

        # Right side (Logo)

        logo_label = ctk.CTkLabel(
            header,
            image=self.dashboard_logo,
            text="",
        )

        logo_label.pack(
            side="right",
            padx=(0, 10),
        )

        # ==========================================================
        # Statistics Section
        # ==========================================================

        stats_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        stats_frame.pack(
            fill="x",
            padx=30,
            pady=(15, 10),
        )

        stats_frame.grid_columnconfigure((0, 1), weight=1)

        self.categories_card = self._create_stat_card(
            stats_frame,
            "Categories",
        )

        self.categories_card.grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="ew",
        )

        self.templates_card = self._create_stat_card(
            stats_frame,
            "Templates",
        )

        self.templates_card.grid(
            row=0,
            column=1,
            padx=10,
            pady=10,
            sticky="ew",
        )

        self.favourites_card = self._create_stat_card(
            stats_frame,
            "Favourites",
        )

        self.favourites_card.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="ew",
        )

        self.recent_card = self._create_stat_card(
            stats_frame,
            "Recent",
        )

        self.recent_card.grid(
            row=1,
            column=1,
            padx=10,
            pady=10,
            sticky="ew",
        )

        # ==========================================================
        # Recent Changes (read-only audit feed)
        # ==========================================================

        self.recent_changes_frame = ctk.CTkFrame(self)

        self.recent_changes_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(10, 15),
        )

        changes_header = ctk.CTkFrame(
            self.recent_changes_frame,
            fg_color="transparent",
        )
        changes_header.pack(
            fill="x",
            padx=20,
            pady=(15, 10),
        )

        changes_title = ctk.CTkLabel(
            changes_header,
            text="Recent Changes",
            font=("Segoe UI", 18, "bold"),
        )
        changes_title.pack(side="left", anchor="w")

        refresh_button = ctk.CTkButton(
            changes_header,
            text="Refresh",
            width=90,
            command=self.load_recent_changes,
        )
        refresh_button.pack(side="right")

        self.recent_changes_list = ctk.CTkScrollableFrame(
            self.recent_changes_frame,
            fg_color="transparent",
        )
        self.recent_changes_list.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15),
        )

        # ==========================================================
        # Footer
        # ==========================================================

        footer = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        footer.pack(
            fill="x",
            padx=25,
            pady=(0, 12),
        )

        self.version_label = ctk.CTkLabel(
            footer,
            text=f"{APP_NAME} v{APP_VERSION}",
            font=("Segoe UI", 11),
            text_color="gray60",
        )

        self.version_label.pack(
            anchor="e",
        )

        self.on_show()

    # ==========================================================
    # Lifecycle
    # ==========================================================

    def on_show(self):
        """
        Refresh dashboard every time it opens.
        """

        self.load_statistics()
        self.load_recent_changes()

    # ==========================================================
    # Card Factory
    # ==========================================================

    def _create_stat_card(self, parent, title):

        card = ctk.CTkFrame(
            parent,
            fg_color="#242A38",
            corner_radius=16,
            height=110,
        )

        card.grid_propagate(False)

        card.grid_columnconfigure(1, weight=1)
        card.grid_rowconfigure(0, weight=1)

        # Blue accent strip
        accent = ctk.CTkFrame(
            card,
            width=5,
            fg_color="#3B82F6",
            corner_radius=6,
        )

        accent.grid(
            row=0,
            column=0,
            sticky="ns",
            padx=(8, 0),
            pady=10,
        )

        # Content
        content = ctk.CTkFrame(
            card,
            fg_color="transparent",
        )

        content.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=14,
            pady=12,
        )

        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=("Segoe UI", 15, "bold"),
            anchor="w",
        )

        title_label.pack(anchor="w")

        value_label = ctk.CTkLabel(
            content,
            text="0",
            font=("Segoe UI", 28, "bold"),
        )

        value_label.pack(expand=True)

        card.value_label = value_label

        return card

    # ==========================================================

    # Statistics
    # ==========================================================

    def load_statistics(self):
        """
        Load dashboard statistics.
        """

        self.categories_card.value_label.configure(
            text=str(self.knowledge_service.get_total_categories())
        )

        self.templates_card.value_label.configure(
            text=str(self.knowledge_service.get_total_remarks())
        )

        self.favourites_card.value_label.configure(
            text=str(self.knowledge_service.get_total_favourites())
        )

        self.recent_card.value_label.configure(
            text=str(self.knowledge_service.get_total_recent())
        )

    # ==========================================================
    # Recent Changes
    # ==========================================================

    def load_recent_changes(self):
        """Load the latest five audit entries for read-only dashboard viewing."""
        self._clear_recent_changes()

        try:
            changes = self.change_log_service.get_recent_changes(limit=10)
        except Exception:
            # Keep the dashboard usable if audit history cannot be read.
            self._show_changes_message("Recent changes are temporarily unavailable.")
            return

        if not changes:
            self._show_changes_message("No administrative changes recorded yet.")
            return

        for change in changes:
            self._create_change_item(change)

    def _clear_recent_changes(self):
        """Remove old feed rows before refreshing the list."""
        for widget in self.recent_changes_list.winfo_children():
            widget.destroy()

    def _show_changes_message(self, message):
        ctk.CTkLabel(
            self.recent_changes_list,
            text=message,
            font=("Segoe UI", 14),
            text_color="gray60",
        ).pack(pady=20)

    @staticmethod
    def _format_change_timestamp(value):
        """Format stored UTC timestamps in the laptop's local timezone."""
        if not value:
            return "Time unavailable"

        from datetime import datetime, timezone

        try:
            timestamp = datetime.fromisoformat(str(value))
            if timestamp.tzinfo is None:
                # Existing SQLite audit timestamps are stored as naive UTC.
                timestamp = timestamp.replace(tzinfo=timezone.utc)
            return timestamp.astimezone().strftime("%d %b %Y, %I:%M %p")
        except (TypeError, ValueError):
            return str(value)

    @staticmethod
    def _change_summary(change):
        """Describe the change without dumping full remark content into the feed."""
        action = (getattr(change, "action", "") or "CHANGE").upper()
        if action == "CREATE":
            return "New remark created"
        if action == "DELETE":
            return "Remark deleted"

        # For UPDATE events, compare decoded snapshots and list changed fields.
        import json

        try:
            old_value = json.loads(change.old_value) if change.old_value else {}
        except (TypeError, json.JSONDecodeError):
            old_value = {}
        try:
            new_value = json.loads(change.new_value) if change.new_value else {}
        except (TypeError, json.JSONDecodeError):
            new_value = {}

        if isinstance(old_value, dict) and isinstance(new_value, dict):
            labels = {
                "title": "title",
                "category_name": "category",
                "content": "content",
                "keywords": "keywords",
            }
            changed = [
                label
                for key, label in labels.items()
                if old_value.get(key) != new_value.get(key)
            ]
            if changed:
                return "Updated: " + ", ".join(changed)

        return "Remark details updated"

    def _create_change_item(self, change):
        """Render one read-only audit entry in the dashboard feed."""
        row = ctk.CTkFrame(self.recent_changes_list, corner_radius=10)
        row.pack(fill="x", padx=5, pady=5)

        details = ctk.CTkFrame(row, fg_color="transparent")
        details.pack(
            side="left",
            fill="both",
            expand=True,
            padx=15,
            pady=10,
        )

        user_name = getattr(change, "user_name", None) or "Unknown user"
        action = (getattr(change, "action", None) or "CHANGE").upper()
        remark_title = getattr(change, "remark_title", None) or "Untitled remark"
        summary = self._change_summary(change)
        timestamp = self._format_change_timestamp(getattr(change, "created_at", None))

        ctk.CTkLabel(
            details,
            text=f"{user_name}  •  {action}",
            font=("Segoe UI", 14, "bold"),
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            details,
            text=f"Remark: {remark_title}",
            font=("Segoe UI", 13),
            anchor="w",
            wraplength=900,
        ).pack(anchor="w", pady=(3, 0))

        ctk.CTkLabel(
            details,
            text=f"{summary}  •  {timestamp}",
            font=("Segoe UI", 11),
            text_color="gray65",
            anchor="w",
            wraplength=900,
        ).pack(anchor="w", pady=(3, 0))
