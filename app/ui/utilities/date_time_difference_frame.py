import customtkinter as ctk

from app.ui.widgets.scrollable_utility_frame import ScrollableUtilityFrame

from datetime import datetime
from app.ui.widgets.date_picker import DatePicker
from app.ui.widgets.time_picker import TimePicker
from app.ui.widgets.result_card import ResultCard
from app.ui.widgets.message_bar import MessageBar


class DateTimeDifferenceFrame(ScrollableUtilityFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # ==========================================================
        # Title
        # ==========================================================

        title = ctk.CTkLabel(
            self,
            text="🧮 Date & Time Difference Calculator",
            font=("Segoe UI", 24, "bold"),
        )

        title.pack(
            pady=(25, 8),
        )

        description = ctk.CTkLabel(
            self,
            text="Calculate the hours between two dates. " "24-hour format (HH:MM)",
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
            padx=60,
            pady=(10, 20),
        )

        # Two equal columns

        self.input_frame.grid_columnconfigure(0, weight=1)
        self.input_frame.grid_columnconfigure(1, weight=1)

        self.left_column = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent",
        )

        self.left_column.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 25),
        )

        self.right_column = ctk.CTkFrame(
            self.input_frame,
            fg_color="transparent",
        )

        self.right_column.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(25, 0),
        )

        # ----------------------------------------------------------
        # Start Date
        # ----------------------------------------------------------

        start_label = ctk.CTkLabel(
            self.left_column,
            text="Start",
            font=("Segoe UI", 14, "bold"),
        )

        start_label.pack(
            anchor="w",
        )

        self.start_date = DatePicker(self.left_column)

        self.start_date.pack(
            fill="x",
            pady=(6, 18),
        )
        # ----------------------------------------------------------
        # Start Time
        # ----------------------------------------------------------

        self.start_time = TimePicker(self.left_column)

        self.start_time.pack(
            anchor="w",
            pady=(0, 18),
        )

        # ----------------------------------------------------------
        # End Date
        # ----------------------------------------------------------

        end_label = ctk.CTkLabel(
            self.right_column,
            text="End",
            font=("Segoe UI", 14, "bold"),
        )

        end_label.pack(
            anchor="w",
        )

        self.end_date = DatePicker(self.right_column)

        self.end_date.pack(
            fill="x",
            pady=(6, 25),
        )

        # ----------------------------------------------------------
        # End Time
        # ----------------------------------------------------------

        self.end_time = TimePicker(self.right_column)

        self.end_time.pack(
            anchor="w",
        )
        # ======================================================
        # Message Area
        # ======================================================

        self.message_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent",
            height=32,
        )

        self.message_frame.pack(
            fill="x",
            padx=120,
            pady=(8, 8),
        )

        self.message_frame.pack_propagate(False)

        self.message = MessageBar(
            self.message_frame,
        )

        self.message.pack(
            fill="both",
            expand=True,
        )

        # ======================================================
        # Calculate Button
        # ======================================================

        self.calculate_button = ctk.CTkButton(
            self.input_frame,
            text="Calculate Difference",
            width=220,
            height=40,
            command=self.calculate_difference,
        )

        self.calculate_button.grid(
            row=1,
            column=0,
            columnspan=2,
            pady=(18, 10),
        )

        # ==========================================================
        # Result Container
        # ==========================================================

        self.result_section = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent",
        )

        self.result_section.pack(
            fill="x",
            pady=(0, 0),
        )
        # ==========================================================
        # Result Section
        # ==========================================================

        result_title = ctk.CTkLabel(
            self.result_section,
            text="Result",
            font=("Segoe UI", 18, "bold"),
        )

        result_title.pack(
            pady=(30, 15),
        )

        # Human-readable summary, followed by exact elapsed-time metrics.
        self.interval_label = ctk.CTkLabel(
            self.result_section,
            text="Select a start and end date/time, then calculate.",
            font=("Segoe UI", 13),
            wraplength=900,
            justify="left",
        )
        self.interval_label.pack(fill="x", padx=35, pady=(0, 8))

        self.duration_label = ctk.CTkLabel(
            self.result_section,
            text="",
            font=("Segoe UI", 16, "bold"),
            wraplength=900,
            justify="left",
        )
        self.duration_label.pack(fill="x", padx=35, pady=(0, 15))

        self.result_frame = ctk.CTkFrame(
            self.result_section,
            fg_color="transparent",
        )
        self.result_frame.pack()

        self.days_card = ResultCard(
            self.result_frame,
            title="Days (decimal)",
            value="0",
        )
        self.hours_card = ResultCard(
            self.result_frame,
            title="Total Hours",
            value="0",
        )
        self.minutes_card = ResultCard(
            self.result_frame,
            title="Total Minutes",
            value="0",
        )
        self.seconds_card = ResultCard(
            self.result_frame,
            title="Total Seconds",
            value="0",
        )

        for card in (
            self.days_card,
            self.hours_card,
            self.minutes_card,
            self.seconds_card,
        ):
            card.pack(side="left", padx=8)

    def calculate_difference(self):
        """
        Calculate the difference between two date-time values.
        """
        # --------------------------------------------------
        # Clear previous message
        # --------------------------------------------------

        self.message.hide()

        # --------------------------------------------------
        # Read Dates
        # --------------------------------------------------

        start_date = self.start_date.get_date()
        end_date = self.end_date.get_date()

        # --------------------------------------------------
        # Read Times
        # --------------------------------------------------

        start_time = self.start_time.get_time()
        end_time = self.end_time.get_time()

        # --------------------------------------------------
        # Combine Date + Time
        # --------------------------------------------------

        start_datetime = datetime.strptime(
            f"{start_date} {start_time}",
            "%Y-%m-%d %H:%M",
        )

        end_datetime = datetime.strptime(
            f"{end_date} {end_time}",
            "%Y-%m-%d %H:%M",
        )

        # --------------------------------------------------
        # Validation
        # --------------------------------------------------

        if end_datetime < start_datetime:

            self.message.error("End date/time must be after Start date/time.")

            return
        # --------------------------------------------------
        # Calculate Difference
        # --------------------------------------------------

        difference = end_datetime - start_datetime

        # --------------------------------------------------
        # Calculate all metrics from one elapsed-time value.
        # --------------------------------------------------

        total_seconds = int(difference.total_seconds())
        total_minutes = total_seconds // 60
        total_hours = total_seconds / 3600
        decimal_days = total_seconds / 86400

        days, remaining_seconds = divmod(total_seconds, 86400)
        hours, remaining_seconds = divmod(remaining_seconds, 3600)
        minutes, seconds = divmod(remaining_seconds, 60)

        # Show every unit, including zero values, for an unambiguous result.
        duration_parts = []
        for value, singular in (
            (days, "day"),
            (hours, "hour"),
            (minutes, "minute"),
            (seconds, "second"),
        ):
            unit = singular if value == 1 else f"{singular}s"
            duration_parts.append(f"{value:,} {unit}")

        readable_duration = ", ".join(duration_parts[:-1])
        readable_duration += f", and {duration_parts[-1]}"

        start_text = start_datetime.strftime("%b. %d, %Y, %I:%M:%S %p")
        end_text = end_datetime.strftime("%b. %d, %Y, %I:%M:%S %p")
        self.interval_label.configure(
            text=f"The time between {start_text} and {end_text} is:"
        )
        self.duration_label.configure(text=readable_duration)

        # Show decimal days and total elapsed units, not only remainders.
        self.days_card.set_value(f"{decimal_days:,.3f}")
        self.hours_card.set_value(f"{total_hours:,.2f}".rstrip("0").rstrip("."))
        self.minutes_card.set_value(f"{total_minutes:,}")
        self.seconds_card.set_value(f"{total_seconds:,}")

        self.message.success("Difference calculated successfully.")

        # --------------------------------------------------
        # Debug Output
        # --------------------------------------------------

        print("--------------------------------")
        print("Start :", start_datetime)
        print("End   :", end_datetime)
        print("Diff  :", difference)
        print(
            f"Duration={readable_duration}; decimal_days={decimal_days:.3f}; "
            f"total_hours={total_hours:g}; total_minutes={total_minutes}; "
            f"total_seconds={total_seconds}"
        )
        print("--------------------------------")
