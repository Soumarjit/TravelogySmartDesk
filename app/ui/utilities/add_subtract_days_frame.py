import customtkinter as ctk

from datetime import timedelta

from app.ui.widgets.scrollable_utility_frame import ScrollableUtilityFrame
from app.ui.widgets.date_picker import DatePicker
from app.ui.widgets.message_bar import MessageBar


class AddSubtractDaysFrame(ScrollableUtilityFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="📅 Add / Subtract Days",
            font=("Segoe UI", 24, "bold"),
        )

        title.pack(
            pady=(25, 8),
        )

        description = ctk.CTkLabel(
            self,
            text="Add or subtract a number of days from any date.",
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
            fill="both",
            expand=True,
            padx=120,
            pady=(0, 30),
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
            pady=(10, 20),
        )

        # ----------------------------------------------------------
        # Base Date
        # ----------------------------------------------------------

        date_label = ctk.CTkLabel(
            self.input_frame,
            text="Base Date",
            font=("Segoe UI", 14, "bold"),
        )

        date_label.pack(
            anchor="w",
        )

        self.base_date = DatePicker(
            self.input_frame,
        )

        self.base_date.pack(
            fill="x",
            pady=(6, 20),
        )

        # ----------------------------------------------------------
        # Operation
        # ----------------------------------------------------------

        operation_label = ctk.CTkLabel(
            self.input_frame,
            text="Operation",
            font=("Segoe UI", 14, "bold"),
        )

        operation_label.pack(
            anchor="w",
        )

        self.operation = ctk.StringVar(
            value="add",
        )
        self.day_type = ctk.StringVar(
            value="calendar",
        )

        self.radio_frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent",
        )

        self.radio_frame.pack(
            anchor="w",
            pady=(6, 20),
        )

        self.add_radio = ctk.CTkRadioButton(
            self.radio_frame,
            text="Add Days",
            variable=self.operation,
            value="add",
        )

        self.add_radio.pack(
            side="left",
            padx=(0, 25),
        )

        self.subtract_radio = ctk.CTkRadioButton(
            self.radio_frame,
            text="Subtract Days",
            variable=self.operation,
            value="subtract",
        )

        self.subtract_radio.pack(
            side="left",
        )
        # ----------------------------------------------------------
        # Day Type
        # ----------------------------------------------------------

        day_type_label = ctk.CTkLabel(
            self.input_frame,
            text="Day Type",
            font=("Segoe UI", 14, "bold"),
        )

        day_type_label.pack(
            anchor="w",
        )

        self.day_type_frame = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent",
        )

        self.day_type_frame.pack(
            anchor="w",
            pady=(6, 20),
        )

        self.calendar_radio = ctk.CTkRadioButton(
            self.day_type_frame,
            text="Calendar Days",
            variable=self.day_type,
            value="calendar",
        )

        self.calendar_radio.pack(
            side="left",
            padx=(0, 25),
        )

        self.working_radio = ctk.CTkRadioButton(
            self.day_type_frame,
            text="Working Days (Exclude Sat/Sun)",
            variable=self.day_type,
            value="working",
        )

        self.working_radio.pack(
            side="left",
        )
        # ----------------------------------------------------------
        # Number of Days
        # ----------------------------------------------------------

        days_label = ctk.CTkLabel(
            self.input_frame,
            text="Number of Days",
            font=("Segoe UI", 14, "bold"),
        )

        days_label.pack(
            anchor="w",
        )

        self.days_entry = ctk.CTkEntry(
            self.input_frame,
            width=220,
            placeholder_text="30",
        )

        self.days_entry.pack(
            anchor="w",
            pady=(6, 25),
        )

        # ==========================================================
        # Calculate Button
        # ==========================================================

        self.calculate_button = ctk.CTkButton(
            self.input_frame,
            text="Calculate",
            width=220,
            height=40,
            command=self.calculate_date,
        )

        self.calculate_button.pack(
            pady=(0, 15),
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
            pady=(10, 10),
        )

        self.result_label = ctk.CTkLabel(
            self.content_frame,
            text="--",
            font=("Segoe UI", 22, "bold"),
        )

        self.result_label.pack(
            pady=(0, 0),
        )

        # ==========================================================
        # Keyboard Shortcut
        # ==========================================================

        self.bind_all(
            "<Return>",
            self._on_enter_pressed,
        )

    def _on_enter_pressed(self, event=None):
        """
        Press Enter to calculate.
        """
        self.calculate_date()

    def _add_working_days(self, start_date, days):

        current = start_date
        remaining = days

        while remaining > 0:

            current += timedelta(days=1)

            if current.weekday() < 5:
                remaining -= 1

        return current

    def _subtract_working_days(self, start_date, days):

        current = start_date
        remaining = days

        while remaining > 0:

            current -= timedelta(days=1)

            if current.weekday() < 5:
                remaining -= 1

        return current

    # ==========================================================
    # Calculate Date
    # ==========================================================

    def calculate_date(self):

        # ---------------------------------------------
        # Read Date
        # ---------------------------------------------

        base_date = self.base_date.get_date()

        # ---------------------------------------------
        # Read Number of Days
        # ---------------------------------------------

        value = self.days_entry.get().strip()

        if value == "":

            self.message.error("Please enter the number of days.")
            return

        try:

            days = int(value)

        except ValueError:

            self.message.error("Number of days must be an integer.")
            return

        # ---------------------------------------------
        # Convert Date
        # ---------------------------------------------
        # DatePicker already returns a datetime.date object.

        # ---------------------------------------------
        # Add / Subtract
        # ---------------------------------------------

        operation = self.operation.get()
        day_type = self.day_type.get()

        if day_type == "calendar":

            if operation == "add":

                result = base_date + timedelta(days=days)

            else:

                result = base_date - timedelta(days=days)

        else:

            if operation == "add":

                result = self._add_working_days(
                    base_date,
                    days,
                )

            else:

                result = self._subtract_working_days(
                    base_date,
                    days,
                )

        # ---------------------------------------------
        # Update Result
        # ---------------------------------------------

        formatted = result.strftime("%d %b %Y")

        self.result_label.configure(
            text=formatted,
        )

        self.message.success("Date calculated successfully.")

        # ---------------------------------------------
        # Debug
        # ---------------------------------------------

        print("--------------------------------")
        print("Base Date :", base_date)
        print("Days      :", days)
        print("Operation :", self.operation.get())
        print("Day Type  :", self.day_type.get())
        print("Result    :", formatted)
        print("--------------------------------")
