import customtkinter as ctk
from app.config.app_info import APP_NAME, APP_VERSION, APP_BUILD


class HelpPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # ==========================================================
        # Header
        # ==========================================================

        header = ctk.CTkLabel(
            self,
            text="Help & Shortcuts",
            font=("Segoe UI", 30, "bold"),
        )

        header.pack(
            anchor="w",
            padx=30,
            pady=(25, 10),
        )

        subtitle = ctk.CTkLabel(
            self,
            text=f"{APP_NAME} User Guide",
            font=("Segoe UI", 14),
        )

        subtitle.pack(
            anchor="w",
            padx=30,
            pady=(0, 20),
        )

        # ==========================================================
        # Content Box
        # ==========================================================

        textbox = ctk.CTkTextbox(
            self,
            font=("Consolas", 14),
        )

        textbox.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 30),
        )

        help_text = f"""
══════════════════════════════════════════════════
{APP_NAME.upper()} v{APP_VERSION}
USER GUIDE
══════════════════════════════════════════════════


APPLICATION OVERVIEW

{APP_NAME} is an internal Knowledge Centre application
designed to help employees quickly search, access and
copy standardized operational remarks and templates.


KEYBOARD SHORTCUTS

Ctrl + D          Dashboard
Ctrl + K          Knowledge Centre
Ctrl + R          Recent
Ctrl + U          Utilities
Ctrl + Shift + F  Favourites


KNOWLEDGE CENTRE SHORTCUTS

Ctrl + F           Focus Search Bar
Enter              Open Selected Template
Ctrl + C           Copy Selected Remark
Delete             Clear Search


KNOWLEDGE CENTRE TIPS

• Use the Search bar to find templates quickly.
• Select a template to view its content.
• Copy templates for use in daily operations.
• Use relevant keywords to improve search results.


FAVOURITES & RECENT

• Add frequently used templates to Favourites for
  quick access.
• Recently copied templates appear in Recent.
• Use Favourites and Recent to reduce repetitive searches.


ADMINISTRATION

• Category Management allows authorized administrators
  to manage shared Knowledge Centre categories.
• Remark Management allows authorized administrators
  to manage shared templates and remarks.
• Recent Changes and Audit History help track management
  activities where available.
• Administrative access is restricted to authorized users.


DATABASE TOOLS

Feature                  Purpose
----------------------------------------------------------

Backup Database          Creates a backup copy of the
                         local database.

Restore Database         Restores the database using a
                         selected backup file.

Open Backup Folder       Opens the backup directory.

Rebuild Database         Repairs or recreates database
                         structures when required.


CLOUD SYNCHRONIZATION

• Shared categories and remarks are synchronized with
  the cloud.
• Cloud-managed data is synchronized with the local cache.
• An internet connection is required for cloud
  synchronization and shared data management.
• Use Refresh in Category Management to reload
  shared categories.
• Local database backups are recommended before major
  database operations.


TROUBLESHOOTING

• Restart the application if it becomes unresponsive.
• Check your internet connection if shared data cannot
  be synchronized.
• Use Refresh in Category Management to reload
  shared categories.
• Contact IT Support if you experience application,
  database or synchronization issues.


VERSION & CREDITS

Application: {APP_NAME}
Version: v{APP_VERSION}
Build: {APP_BUILD}


Internal application - Travelogy Online pvt. ltd.
"""

        textbox.insert("1.0", help_text)
        textbox.configure(state="disabled")
