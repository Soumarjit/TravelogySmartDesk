import customtkinter as ctk

from app.ui.widgets.scrollable_utility_frame import ScrollableUtilityFrame
from app.ui.widgets.date_picker import DatePicker
from app.ui.widgets.message_bar import MessageBar


class DateFormatConverterFrame(ScrollableUtilityFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="📅 Date Format Converter",
            font=("Segoe UI", 24, "bold"),
        )

        title.pack(
            pady=(25, 8),
        )

        description = ctk.CTkLabel(
            self,
            text="Convert one date into multiple standard formats.",
            font=("Segoe UI", 14),
        )

        description.pack(
            pady=(0, 20),
        )

        # ==========================================================
        # Content Container
        # ==========================================================

        self.content_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        self.content_frame.pack(
            expand=True,
            fill="both",
        )

        # ==========================================================
        # Input Section
        # ==========================================================

        self.input_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent",
        )

        self.input_frame.pack(
            fill="x",
            padx=120,
            pady=(10, 20),
        )

        # ----------------------------------------------------------
        # Date
        # ----------------------------------------------------------

        date_label = ctk.CTkLabel(
            self.input_frame,
            text="Date",
            font=("Segoe UI", 14, "bold"),
        )

        date_label.pack(
            anchor="w",
        )

        self.date_picker = DatePicker(
            self.input_frame,
        )

        self.date_picker.pack(
            fill="x",
            pady=(6, 25),
        )

        # ==========================================================
        # Convert Button
        # ==========================================================

        self.convert_button = ctk.CTkButton(
            self.input_frame,
            text="Convert Date",
            width=220,
            height=40,
            command=self.convert_date,
        )

        self.convert_button.pack(
            pady=(0, 15),
        )
        self.bind_all(
            "<Return>",
            self._on_enter_pressed,
        )

        # ==========================================================
        # Message Area
        # ==========================================================

        self.message_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent",
            height=32,
        )

        self.message_frame.pack(
            fill="x",
            padx=120,
            pady=(5, 10),
        )

        self.message_frame.pack_propagate(False)

        self.message = MessageBar(
            self.message_frame,
        )

        self.message.pack(
            fill="both",
            expand=True,
        )

        # ==========================================================
        # Result
        # ==========================================================

        result_title = ctk.CTkLabel(
            self.content_frame,
            text="Result",
            font=("Segoe UI", 18, "bold"),
        )

        result_title.pack(
            pady=(10, 20),
        )

        self.result_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent",
        )

        self.result_frame.pack(
            fill="x",
            padx=120,
            pady=(0, 25),
        )

        # ==========================================================
        # Result Rows
        # ==========================================================

        self.formats = {}

        rows = [
            ("DD/MM/YYYY", "ddmmyyyy"),
            ("DD-MM-YYYY", "ddmmyyyy_dash"),
            ("YYYY-MM-DD", "iso"),
            ("Month DD, YYYY", "long"),
        ]

        for title, key in rows:

            row = ctk.CTkFrame(
                self.result_frame,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                pady=6,
            )

            left = ctk.CTkLabel(
                row,
                text=title,
                width=170,
                anchor="w",
                font=("Segoe UI", 13, "bold"),
            )

            left.pack(
                side="left",
            )

            value = ctk.CTkEntry(
                row,
                justify="center",
            )
            value.insert(0, "")

            value.configure(
                state="readonly",
            )

            value.pack(
                side="left",
                fill="x",
                expand=True,
                padx=(12, 12),
            )

            copy_button = ctk.CTkButton(
                row,
                text="Copy",
                width=70,
                command=lambda k=key: self.copy_format(k),
            )

            copy_button.pack(
                side="right",
            )

            self.formats[key] = {
                "entry": value,
                "button": copy_button,
            }

    # ==========================================================
    # Convert Date
    # ==========================================================

    def convert_date(self):

        selected_date = self.date_picker.get_date()

        results = {
            "ddmmyyyy": selected_date.strftime("%d/%m/%Y"),
            "ddmmyyyy_dash": selected_date.strftime("%d-%m-%Y"),
            "iso": selected_date.strftime("%Y-%m-%d"),
            "long": selected_date.strftime("%B %d, %Y"),
        }

        for key, value in results.items():

            entry = self.formats[key]["entry"]

            entry.configure(state="normal")
            entry.delete(0, "end")
            entry.insert(0, value)
            entry.configure(state="readonly")

        self.message.success("Date converted successfully.")

        print("--------------------------------")
        print("Selected Date :", selected_date)

        for key, value in results.items():
            print(key, ":", value)

        print("--------------------------------")

    def copy_format(self, key):

        value = self.formats[key]["entry"].get()

        if not value:
            return

        self.clipboard_clear()
        self.clipboard_append(value)

        self.message.success("Copied to clipboard.")

    def _on_enter_pressed(self, event=None):
        self.convert_date()
