"""
Main application window.
"""

import ctypes

import customtkinter as ctk

from app.utils.resources import resource_path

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
    UtilitiesPage,
    HelpPage,
    SettingsPage,
    AdminPage,
)

from app.ui.widgets import StatusBar
from app.ui.dialogs.admin_login_dialog import AdminLoginDialog


class MainWindow(ctk.CTk):
    """Main application window."""

    def __init__(self):
        super().__init__()

        # Windows Application ID
        myappid = "Travelogy.SmartDesk.1.1"

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

        # Application icon
        icon_path = resource_path(
            "icons",
            "travelogy_smartdesk.ico",
        )

        if icon_path.exists():
            self.after(
                100,
                lambda: self.iconbitmap(str(icon_path)),
            )

        # -------------------------
        # Window Settings
        # -------------------------

        self.title(f"{APP_NAME} v{APP_VERSION}")

        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        self.minsize(
            MIN_WIDTH,
            MIN_HEIGHT,
        )

        # Start maximized
        self.after(
            100,
            lambda: self.state("zoomed"),
        )

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # -------------------------
        # Page Management
        # -------------------------

        self.current_page = None
        # ==========================================================
        # Admin Session
        # ==========================================================

        self.admin_authenticated = False
        self.admin_user_name = None
        # Cognito session is kept in memory only; never persist access tokens.
        self.admin_session = None

        # Stores already-created pages
        self.page_cache = {}
        self._register_shortcuts()
        # -------------------------
        # Create Layout
        # -------------------------

        self._create_layout()

        # Open Dashboard on startup
        self.show_page(
            DashboardPage,
            "Dashboard",
        )

    # ==========================================================
    # Keyboard Shortcuts
    # ==========================================================

    def _register_shortcuts(self):

        self.bind_all("<Control-d>", self._shortcut_dashboard)
        self.bind_all("<Control-k>", self._shortcut_knowledge)
        self.bind_all("<Control-r>", self._shortcut_recent)
        self.bind_all("<Control-u>", self._shortcut_utilities)
        self.bind_all("<Control-F>", self._shortcut_favourites)

    def _shortcut_dashboard(self, event=None):
        self.show_page(DashboardPage, "Dashboard")

    def _shortcut_knowledge(self, event=None):
        self.show_page(KnowledgePage, "Knowledge")

    def _shortcut_recent(self, event=None):
        self.show_page(RecentPage, "Recent")

    def _shortcut_utilities(self, event=None):
        self.show_page(UtilitiesPage, "Utilities")

    def _shortcut_favourites(self, event=None):
        self.show_page(FavouritePage, "Favourite")

    # ==========================================================
    # Layout
    # ==========================================================

    def _create_layout(self):

        # Root Grid

        self.grid_columnconfigure(
            1,
            weight=1,
        )

        self.grid_rowconfigure(
            0,
            weight=1,
        )

        # -------------------------
        # Sidebar
        # -------------------------

        self.sidebar = ctk.CTkFrame(
            self,
            width=195,
        )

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

        self.content.grid_rowconfigure(
            0,
            weight=1,
        )

        self.content.grid_columnconfigure(
            0,
            weight=1,
        )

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

        title.pack(
            pady=(25, 30),
        )

        # -------------------------
        # Navigation Buttons
        # -------------------------

        buttons = [
            ("Dashboard", DashboardPage),
            ("Knowledge", KnowledgePage),
            ("Recent", RecentPage),
            ("Favourite", FavouritePage),
            ("Utilities", UtilitiesPage),
            ("Help", HelpPage),
            ("Settings", SettingsPage),
            ("Admin", AdminPage),
        ]

        for text, page in buttons:

            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                height=42,
                command=lambda p=page, t=text: self.show_page(
                    p,
                    t,
                ),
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

        # ==========================================================
        # Admin Protection
        # ==========================================================

        if page_name == "Admin":

            # ------------------------------------------------------
            # Ask for authentication only if there is no active
            # admin session.
            # ------------------------------------------------------

            if not self.admin_authenticated:

                from app.ui.dialogs.admin_login_dialog import (
                    AdminLoginDialog,
                )

                from app.ui.dialogs.tl_identity_dialog import (
                    TLIdentityDialog,
                )

                # --------------------------------------------------
                # Step 1: Admin Password
                # --------------------------------------------------

                password_dialog = AdminLoginDialog(self)

                self.wait_window(password_dialog)

                if not password_dialog.result or not password_dialog.session:
                    return

                # --------------------------------------------------
                # Step 2: TL Identity
                # --------------------------------------------------

                identity_dialog = TLIdentityDialog(self)

                self.wait_window(identity_dialog)

                if not identity_dialog.result:
                    return

                # --------------------------------------------------
                # Create Admin Session
                # --------------------------------------------------

                self.admin_authenticated = True
                self.admin_user_name = identity_dialog.result
                self.admin_session = password_dialog.session

        # Hide current page instead of destroying it
        if self.current_page is not None:
            self.current_page.pack_forget()

        # Use cached page if it already exists
        if page_class not in self.page_cache:

            if page_class is AdminPage:
                self.page_cache[page_class] = page_class(
                    self.content,
                    on_logout=self.logout_admin,
                )
            else:
                self.page_cache[page_class] = page_class(self.content)
        # Retrieve cached page
        self.current_page = self.page_cache[page_class]

        # Show page
        self.current_page.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15,
        )

        # Allow page to refresh when shown
        if hasattr(
            self.current_page,
            "on_show",
        ):
            self.current_page.on_show()

        self.status_bar.set(f"{page_name} opened")

    # ==========================================================
    # Admin Logout
    # ==========================================================

    def logout_admin(self):
        """
        Ends the current admin session and returns to Dashboard.
        """

        self.admin_authenticated = False
        self.admin_user_name = None
        self.admin_session = None

        self.show_page(
            DashboardPage,
            "Dashboard",
        )

    # ==========================================================
    # Run
    # ==========================================================

    def run(self):
        self.mainloop()
