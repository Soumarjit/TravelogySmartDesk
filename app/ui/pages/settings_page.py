import customtkinter as ctk
from tkinter import messagebox
from app.services.backup_service import BackupService
from app.ui.widgets.message_bar import MessageBar
from app.config.app_info import APP_NAME, APP_VERSION, APP_BUILD


class SettingsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)
        self.backup_service = BackupService()

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="⚙ Settings",
            font=("Segoe UI", 28, "bold"),
        )

        title.pack(
            pady=(30, 6),
        )

        subtitle = ctk.CTkLabel(
            self,
            text="Application Information & Preferences",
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

        self.content_frame.grid_rowconfigure(0, weight=0)
        self.content_frame.grid_rowconfigure(1, weight=1)

        # ==========================================================
        # Application Card
        # ==========================================================

        self.application_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.application_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(20, 10),
            pady=20,
        )
        # ----------------------------------------------------------
        # Application Title
        # ----------------------------------------------------------

        application_title = ctk.CTkLabel(
            self.application_card,
            text="📦 Application",
            font=("Segoe UI", 18, "bold"),
        )

        application_title.pack(
            anchor="w",
            padx=20,
            pady=(18, 15),
        )

        # ----------------------------------------------------------
        # Application Information
        # ----------------------------------------------------------

        application_info = [
            ("Version", f"v{APP_VERSION}"),
            ("Build", APP_BUILD),
            ("Database", "SQLite"),
            ("Theme", "Dark"),
        ]

        for label, value in application_info:

            row = ctk.CTkFrame(
                self.application_card,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                padx=20,
                pady=4,
            )

            ctk.CTkLabel(
                row,
                text=f"{label} :",
                width=95,
                anchor="w",
                font=("Segoe UI", 14, "bold"),
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=value,
                anchor="w",
                font=("Segoe UI", 14),
            ).pack(side="left")

        # ==========================================================
        # Data Card
        # ==========================================================

        self.data_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.data_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 20),
            pady=20,
        )
        # ----------------------------------------------------------
        # Data Title
        # ----------------------------------------------------------

        data_title = ctk.CTkLabel(
            self.data_card,
            text="📂 Data",
            font=("Segoe UI", 18, "bold"),
        )

        data_title.pack(
            anchor="w",
            padx=20,
            pady=(18, 18),
        )

        # ----------------------------------------------------------
        # Backup Button
        # ----------------------------------------------------------

        self.backup_button = ctk.CTkButton(
            self.data_card,
            text="💾 Backup Database",
            height=38,
            command=self.backup_database,
        )

        self.backup_button.pack(
            padx=20,
            pady=(0, 18),
            fill="x",
        )

        # ----------------------------------------------------------
        # Restore Button
        # ----------------------------------------------------------

        self.restore_button = ctk.CTkButton(
            self.data_card,
            text="📥 Restore Database",
            height=38,
            command=self.restore_database,
        )

        self.restore_button.pack(
            padx=20,
            fill="x",
        )
        # ==========================================================
        # About Card
        # ==========================================================

        self.about_card = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
            height=250,
        )

        self.about_card.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="nsew",
            padx=20,
            pady=(0, 20),
        )

        # ----------------------------------------------------------
        # About Title
        # ----------------------------------------------------------

        about_title = ctk.CTkLabel(
            self.about_card,
            text="ℹ About",
            font=("Segoe UI", 18, "bold"),
        )

        about_title.pack(
            anchor="w",
            padx=20,
            pady=(18, 15),
        )

        about_info = [
            ("Company", "Travelogy Online Pvt. Ltd."),
            ("Developer", "Soumarjit"),
            ("Python", "3.14"),
            ("Platform", "Windows Desktop"),
            ("Status", self.backup_service.get_database_health()[1]),
        ]

        for label, value in about_info:

            row = ctk.CTkFrame(
                self.about_card,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                padx=20,
                pady=4,
            )

            ctk.CTkLabel(
                row,
                text=f"{label} :",
                width=110,
                anchor="w",
                font=("Segoe UI", 14, "bold"),
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=value,
                anchor="w",
                font=("Segoe UI", 14),
            ).pack(side="left")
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
            text=f"© 2026 {APP_NAME} v{APP_VERSION}",
            font=("Segoe UI", 12),
        )

        footer.pack(
            pady=(0, 15),
        )

    def backup_database(self):
        """
        Creates a database backup.
        """

        try:

            # Show wait cursor
            self.configure(cursor="watch")
            self.update_idletasks()

            backup_file = self.backup_service.create_backup()

            self.message_bar.success("Database backed up successfully.")

        except Exception as error:

            self.message_bar.error("Failed to back up database.")
            print(f"Error during backup: {error}")

        finally:

            # Restore normal cursor
            self.configure(cursor="")

    def restore_database(self):
        """
        Restores database from backup.
        """

        answer = messagebox.askyesno(
            "Restore Database", "Current database will be replaced.\n\nContinue?"
        )

        if not answer:
            return

        try:

            restored = self.backup_service.restore_backup()

            if restored:

                self.message_bar.success(
                    "Database restored successfully. Please restart Travelogy SmartDesk."
                )

        except Exception as error:

            self.message_bar.error("Failed to restore database.")

            print(error)
