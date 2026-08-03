"""
Main application window.
"""

from pathlib import Path

import customtkinter as ctk

from app.config import (
    APP_NAME,
    APP_VERSION,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    MIN_WIDTH,
    MIN_HEIGHT,
)

from app.ui.pages import (
    DashboardPage,
    KnowledgePage,
    RecentPage,
    FavouritePage,
    ClipboardPage,
    UtilitiesPage,
    SettingsPage,
    AdminPage,
)

from app.ui.widgets import StatusBar


class MainWindow(ctk.CTk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        icon_path = (
            Path(__file__).resolve().parent.parent
            / "resources"
            / "icons"
            / "travelogy_smartdesk.ico"
        )

        if icon_path.exists():
            self.iconbitmap(str(icon_path))

        # -------------------------
        # Window Settings
        # -------------------------

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WIDTH, MIN_HEIGHT)

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.current_page = None

        self._create_layout()

        # Open Dashboard on startup
        self.show_page(DashboardPage, "Dashboard")

    # ==========================================================
    # Layout
    # ==========================================================

    def _create_layout(self):

        # Root Grid

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # -------------------------
        # Sidebar
        # -------------------------

        self.sidebar = ctk.CTkFrame(self, width=220)

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="ns",
        )

        self.sidebar.grid_propagate(False)

        # -------------------------
        # Content Area
        # -------------------------

        self.content = ctk.CTkFrame(self)

        self.content.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=10,
            pady=(10, 0),
        )

        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # -------------------------
        # Status Bar
        # -------------------------

        self.status_bar = StatusBar(self)

        self.status_bar.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
        )

        # -------------------------
        # Sidebar Title
        # -------------------------

        title = ctk.CTkLabel(
            self.sidebar,
            text="Travelogy\nSmartDesk",
            font=("Segoe UI", 22, "bold"),
        )

        title.pack(pady=(25, 30))

        # -------------------------
        # Navigation Buttons
        # -------------------------

        buttons = [
            ("Dashboard", DashboardPage),
            ("Knowledge", KnowledgePage),
            ("Recent", RecentPage),
            ("Favourite", FavouritePage),
            ("Clipboard", ClipboardPage),
            ("Utilities", UtilitiesPage),
            ("Settings", SettingsPage),
            ("Admin", AdminPage),
        ]

        for text, page in buttons:

            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                height=42,
                command=lambda p=page, t=text: self.show_page(p, t),
            )

            btn.pack(
                fill="x",
                padx=15,
                pady=5,
            )

    # ==========================================================
    # Navigation
    # ==========================================================

    def show_page(self, page_class, page_name):

        if self.current_page is not None:
            self.current_page.destroy()

        self.current_page = page_class(self.content)

        self.current_page.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15,
        )
        if hasattr(self.current_page, "on_show"):
            self.current_page.on_show()

        self.status_bar.set(f"{page_name} opened")

    # ==========================================================
    # Run
    # ==========================================================

    def run(self):
        self.mainloop()
