"""
Dashboard page.
"""

from PIL import Image
import customtkinter as ctk

from app.utils.resources import resource_path
from app.services import KnowledgeService


class DashboardPage(ctk.CTkFrame):
    """
    SmartDesk Dashboard
    """

    def __init__(self, parent):
        super().__init__(parent)
        # Services
        self.knowledge_service = KnowledgeService()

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
        # Frequently Used Templates
        # ==========================================================

        self.frequent_frame = ctk.CTkFrame(self)

        self.frequent_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(10, 15),
        )

        frequent_title = ctk.CTkLabel(
            self.frequent_frame,
            text="Frequently Used Templates",
            font=("Segoe UI", 18, "bold"),
        )

        frequent_title.pack(
            anchor="w",
            padx=20,
            pady=(15, 10),
        )

        self.frequent_list = ctk.CTkScrollableFrame(
            self.frequent_frame,
            fg_color="transparent",
        )

        self.frequent_list.pack(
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
            text="Travelogy SmartDesk v1.1",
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
        self.load_frequently_used()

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
    # Frequently Used
    # ==========================================================

    def load_frequently_used(self):
        """
        Load top frequently used templates.
        """

        self._clear_frequent_list()

        remarks = self.knowledge_service.get_frequently_used()

        if not remarks:

            empty = ctk.CTkLabel(
                self.frequent_list,
                text="No frequently used templates yet.",
                font=("Segoe UI", 14),
                text_color="gray60",
            )

            empty.pack(
                pady=20,
            )

            return

        for index, remark in enumerate(remarks[:5], start=1):

            self._create_template_item(
                index,
                remark.title,
                remark.category_name,
                remark.usage_count,
            )

    # ==========================================================
    # Helpers
    # ==========================================================

    def _clear_frequent_list(self):

        for widget in self.frequent_list.winfo_children():
            widget.destroy()

    def _create_template_item(
        self,
        serial,
        title,
        category,
        usage_count,
    ):

        row = ctk.CTkFrame(
            self.frequent_list,
            corner_radius=10,
        )

        row.pack(
            fill="x",
            padx=5,
            pady=5,
        )

        left = ctk.CTkFrame(
            row,
            fg_color="transparent",
        )

        left.pack(
            side="left",
            fill="both",
            expand=True,
            padx=15,
            pady=12,
        )

        title_label = ctk.CTkLabel(
            left,
            text=f"{serial}. {title}",
            font=("Segoe UI", 15, "bold"),
            anchor="w",
        )

        title_label.pack(
            anchor="w",
        )

        category_label = ctk.CTkLabel(
            left,
            text=f"Category : {category}",
            font=("Segoe UI", 12),
            text_color="gray65",
            anchor="w",
        )

        category_label.pack(
            anchor="w",
            pady=(2, 0),
        )

        right = ctk.CTkFrame(
            row,
            fg_color="transparent",
        )

        right.pack(
            side="right",
            padx=15,
        )

        usage_badge = ctk.CTkLabel(
            right,
            text=f"{usage_count} Uses",
            font=("Segoe UI", 12, "bold"),
            fg_color="#2563EB",
            corner_radius=12,
            text_color="white",
            padx=14,
            pady=6,
        )

        usage_badge.pack(
            pady=10,
        )
