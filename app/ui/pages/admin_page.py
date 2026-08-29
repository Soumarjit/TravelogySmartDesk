import customtkinter as ctk
from tkinter import messagebox

from app.services.backup_service import BackupService
from app.services.knowledge_service import KnowledgeService
from app.services.database_repair_service import DatabaseRepairService
from app.ui.widgets.message_bar import MessageBar


class AdminPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)
        self.backup_service = BackupService()
        self.knowledge_service = KnowledgeService()
        self.database_repair_service = DatabaseRepairService()

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="👤 Admin Panel",
            font=("Segoe UI", 28, "bold"),
        )

        title.pack(
            pady=(30, 6),
        )

        subtitle = ctk.CTkLabel(
            self,
            text="Administrative Tools & Database Management",
            font=("Segoe UI", 15),
        )

        subtitle.pack(
            pady=(0, 25),
        )

        # ==========================================================
        # Main Container
        # ==========================================================

        self.content_frame = ctk.CTkFrame(
            self,
            corner_radius=12,
        )

        self.content_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25),
        )

        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1)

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
            sticky="nsew",
            padx=(20, 10),
            pady=20,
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
            pady=(18, 18),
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

        self.open_backup_button = ctk.CTkButton(
            self.database_card,
            text="🗂 Open Backup Folder",
            height=38,
            command=self.open_backup_folder,
        )

        self.open_backup_button.pack(
            fill="x",
            padx=20,
            pady=(0, 15),
        )
        self.rebuild_database_button = ctk.CTkButton(
            self.database_card,
            text="🔧 Rebuild Database",
            height=38,
            command=self.rebuild_database,
        )

        self.rebuild_database_button.pack(
            fill="x",
            padx=20,
            pady=(0, 15),
        )

        # ==========================================================
        # Maintenance Card
        # ==========================================================

        self.maintenance_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.maintenance_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 20),
            pady=20,
        )
        # ----------------------------------------------------------
        # Maintenance Title
        # ----------------------------------------------------------

        maintenance_title = ctk.CTkLabel(
            self.maintenance_card,
            text="🧹 Maintenance",
            font=("Segoe UI", 18, "bold"),
        )

        maintenance_title.pack(
            anchor="w",
            padx=20,
            pady=(18, 18),
        )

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

        self.clear_recent_button = ctk.CTkButton(
            self.maintenance_card,
            text="🕘 Clear Recent History",
            height=38,
            command=self.clear_recent_history,
        )

        self.clear_recent_button.pack(
            fill="x",
            padx=20,
            pady=(0, 15),
        )

        # ----------------------------------------------------------
        # Clear Favourites
        # ----------------------------------------------------------

        self.clear_favourites_button = ctk.CTkButton(
            self.maintenance_card,
            text="⭐ Clear Favourites",
            height=38,
            command=self.clear_favourites,
        )

        self.clear_favourites_button.pack(
            fill="x",
            padx=20,
            pady=(0, 15),
        )
        # ==========================================================
        # Safety Card
        # ==========================================================

        self.safety_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.safety_card.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(0, 20),
        )
        # ----------------------------------------------------------
        # Safety Title
        # ----------------------------------------------------------

        safety_title = ctk.CTkLabel(
            self.safety_card,
            text="⚠ Safety",
            font=("Segoe UI", 18, "bold"),
        )

        safety_title.pack(
            anchor="w",
            padx=20,
            pady=(18, 18),
        )

        # ----------------------------------------------------------
        # Reset Application
        # ----------------------------------------------------------

        reset_button = ctk.CTkButton(
            self.safety_card,
            text="🔄 Reset Application",
            height=40,
            state="disabled",
        )

        reset_button.pack(
            padx=20,
            pady=(0, 8),
            fill="x",
        )

        reset_note = ctk.CTkLabel(
            self.safety_card,
            text="Available in a future version",
            font=("Segoe UI", 12),
        )

        reset_note.pack(pady=(0, 18))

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
        # Footer
        # ==========================================================

        footer = ctk.CTkLabel(
            self,
            text="© 2026 Travelogy SmartDesk v1.1",
            font=("Segoe UI", 12),
        )

        footer.pack(
            pady=(0, 15),
        )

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
