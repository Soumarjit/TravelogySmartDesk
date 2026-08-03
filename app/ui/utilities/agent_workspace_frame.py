import customtkinter as ctk
from tkinter import messagebox
from app.services.clipboard_service import ClipboardService
from app.services.knowledge_service import KnowledgeService
from app.ui.widgets.scrollable_utility_frame import ScrollableUtilityFrame
from app.ui.widgets.message_bar import MessageBar


class AgentWorkspaceFrame(ScrollableUtilityFrame):

    def __init__(self, parent):
        super().__init__(parent)
        self.clipboard_service = ClipboardService(self)
        self.knowledge_service = KnowledgeService()
        self.remark_cards = []
        self.message_bar = MessageBar(self)

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="📋 Agent Workspace",
            font=("Segoe UI", 24, "bold"),
        )

        title.pack(
            pady=(25, 8),
        )

        description = ctk.CTkLabel(
            self,
            text="Search remarks and keep temporary notes.",
            font=("Segoe UI", 14),
        )

        description.pack(
            pady=(0, 20),
        )
        # ==========================================================
        # Message Bar
        # ==========================================================

        self.message_bar = MessageBar(self)

        self.message_bar.pack(
            fill="x",
            padx=20,
            pady=(0, 15),
        )

        # ==========================================================
        # Main Content
        # ==========================================================

        self.content_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        self.content_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(5, 8),
        )

        self.content_frame.grid_columnconfigure(0, weight=2)
        self.content_frame.grid_columnconfigure(1, weight=3)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # ==========================================================
        # Left Panel (Remarks)
        # ==========================================================

        self.left_panel = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.left_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10),
        )

        # ==========================================================
        # Right Panel (Notes)
        # ==========================================================

        self.right_panel = ctk.CTkFrame(
            self.content_frame,
            corner_radius=12,
        )

        self.right_panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 0),
        )
        # ==========================================================
        # Configure Panels
        # ==========================================================

        self.left_panel.grid_rowconfigure(3, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        # ==========================================================
        # LEFT PANEL
        # ==========================================================

        search_title = ctk.CTkLabel(
            self.left_panel,
            text="🔍 Search Remarks",
            font=("Segoe UI", 16, "bold"),
        )

        search_title.grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 10),
        )

        self.search_entry = ctk.CTkEntry(
            self.left_panel,
            placeholder_text="Search remarks...",
            height=38,
        )

        self.search_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
        )
        self.search_entry.bind(
            "<KeyRelease>",
            self.filter_remarks,
        )

        remarks_title = ctk.CTkLabel(
            self.left_panel,
            text="🔖 Available Remarks",
            font=("Segoe UI", 16, "bold"),
        )

        remarks_title.grid(
            row=2,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 10),
        )

        self.remarks_frame = ctk.CTkScrollableFrame(
            self.left_panel,
            corner_radius=10,
        )

        self.remarks_frame.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 10),
        )
        # ==========================================================
        # Load Remarks from Database
        # ==========================================================

        remarks = self.knowledge_service.get_all_remarks()

        for remark in remarks:
            self.create_remark_card(remark)

        # ==========================================================
        # RIGHT PANEL
        # ==========================================================

        notes_title = ctk.CTkLabel(
            self.right_panel,
            text="📝 NotePad",
            font=("Segoe UI", 16, "bold"),
        )

        notes_title.grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 10),
        )

        self.notes_box = ctk.CTkTextbox(
            self.right_panel,
            corner_radius=10,
        )
        self.notes_box.bind(
            "<Control-c>",
            self.on_notes_ctrl_c,
        )

        self.notes_box.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 0),
        )

        toolbar = ctk.CTkFrame(
            self.right_panel,
            corner_radius=10,
        )

        toolbar.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 6),
        )

        toolbar.grid_columnconfigure(0, weight=1)

        self.copy_notes_btn = ctk.CTkButton(
            toolbar,
            text="📋 Copy Notes",
            width=130,
            command=self.copy_notes,
        )

        self.copy_notes_btn.grid(
            row=0,
            column=1,
            padx=(0, 10),
            pady=6,
        )

        self.clear_notes_btn = ctk.CTkButton(
            toolbar,
            text="🗑 Clear Notes",
            width=130,
            command=self.clear_notes,
        )

        self.clear_notes_btn.grid(
            row=0,
            column=2,
            padx=(0, 10),
            pady=6,
        )

    # ==========================================================
    # Helper Methods
    # ==========================================================

    def create_remark_card(self, remark):

        card = ctk.CTkFrame(
            self.remarks_frame,
            corner_radius=10,
        )

        card.pack(
            fill="x",
            padx=4,
            pady=4,
        )

        card.grid_columnconfigure(0, weight=1)

        remark_label = ctk.CTkLabel(
            card,
            text=remark.content,
            font=("Segoe UI", 13),
            anchor="w",
            justify="left",
        )

        remark_label.grid(
            row=0,
            column=0,
            sticky="w",
            padx=12,
            pady=(8, 2),
        )

        copy_button = ctk.CTkButton(
            card,
            text="📋 Copy",
            width=70,
            height=26,
            command=lambda: self.copy_remark(remark),
        )

        copy_button.grid(
            row=1,
            column=0,
            sticky="e",
            padx=12,
            pady=(0, 8),
        )
        self.remark_cards.append(
            {
                "text": remark.content.lower(),
                "card": card,
            }
        )

    def copy_remark(self, remark):

        self.clipboard_service.copy(remark.content)

        self.message_bar.success("Remark copied to clipboard.")

    def copy_notes(self):

        notes = self.notes_box.get("1.0", "end-1c").strip()

        if not notes:
            self.message_bar.error("No notes to copy.")
            return

        self.clipboard_service.copy(notes)

        self.message_bar.success("Notes copied to clipboard.")

    def on_notes_ctrl_c(self, event):

        try:
            # If text is selected, let the default Ctrl+C work.
            self.notes_box.get("sel.first", "sel.last")
            return

        except Exception:
            pass

        # No selection -> copy the whole NotePad.
        self.copy_notes()

        return "break"

    def clear_notes(self):

        notes = self.notes_box.get("1.0", "end-1c").strip()

        if not notes:
            self.message_bar.error("No notes to clear.")
            return

        answer = messagebox.askyesno(
            "Clear Notes", "Are you sure you want to clear all notes?"
        )

        if not answer:
            return
        self.notes_box.delete("1.0", "end")

        self.message_bar.success("Notes cleared successfully.")

    def filter_remarks(self, event=None):

        search_text = self.search_entry.get().strip().lower()

        for item in self.remark_cards:

            if search_text in item["text"]:

                item["card"].pack(
                    fill="x",
                    padx=4,
                    pady=4,
                )

            else:

                item["card"].pack_forget()
