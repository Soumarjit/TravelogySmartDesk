import customtkinter as ctk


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
            text="Travelogy SmartDesk User Guide",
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

        help_text = """
═══════════════════════════════════════════════
TRAVELOGY SMARTDESK v1.1
═══════════════════════════════════════════════

KEYBOARD SHORTCUTS

Ctrl + D          Dashboard
Ctrl + K          Knowledge Centre
Ctrl + R          Recent
Ctrl + U          Utilities
Ctrl + Shift + F  Favourites

KNOWLEDGE CENTRE SHORTCUTS

Ctrl + F      Focus Search Bar
Enter         Open Selected Template
Ctrl + C      Copy Selected Remark
Delete        Clear Search

KNOWLEDGE CENTRE TIPS

• Use Search to find templates faster.
• Add templates to Favourites for quick access.
• Recently copied templates appear in Recent.
• Use Keywords in templates for better search results.

DATABASE TOOLS

Feature               Purpose
----------------------------------------------------------
Backup Database       Creates a backup copy of smartdesk.db

Restore Database      Replaces current database with a
                      selected backup file

Open Backup Folder    Opens backup directory

Rebuild Database      Repairs/Recreates database tables
                      if database becomes corrupted

                      
UPCOMING FEATURES for v2.0

✓ v2.0 Firebase Migration
✓ Team Leader Portal
✓ Multi-user Sync
✓ Update Checker
✓ User Roles & Permissions
✓ A.I Integration for Template Suggestions.


VERSION

Travelogy SmartDesk v1.1
Created by Soumarjit
"""

        textbox.insert("1.0", help_text)
        textbox.configure(state="disabled")
