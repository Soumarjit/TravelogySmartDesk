import customtkinter as ctk

from app.ui.utilities.date_time_difference_frame import (
    DateTimeDifferenceFrame,
)
from app.ui.utilities.add_subtract_days_frame import AddSubtractDaysFrame
from app.ui.utilities.date_format_converter_frame import DateFormatConverterFrame
from app.ui.utilities.agent_workspace_frame import AgentWorkspaceFrame


class UtilitiesPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        # ==========================================================
        # Page Header
        # ==========================================================

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        header.pack(
            fill="x",
            padx=30,
            pady=(25, 15),
        )

        title = ctk.CTkLabel(
            header,
            text="Utilities",
            font=("Segoe UI", 30, "bold"),
        )

        title.pack(anchor="w")

        # ==========================================================
        # Main Body
        # ==========================================================

        body = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        body.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 20),
        )

        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # ==========================================================
        # Navigation Panel
        # ==========================================================

        self.navigation_frame = ctk.CTkFrame(
            body,
            fg_color="#242A38",
            corner_radius=16,
            width=220,
        )

        self.navigation_frame.grid(
            row=0,
            column=0,
            sticky="ns",
            padx=(0, 20),
        )

        self.navigation_frame.grid_propagate(False)

        navigation_title = ctk.CTkLabel(
            self.navigation_frame,
            text="🛠 Utilities",
            font=("Segoe UI", 18, "bold"),
        )

        navigation_title.pack(
            anchor="w",
            padx=20,
            pady=(20, 15),
        )

        # ==========================================================
        # Navigation Buttons
        # ==========================================================

        button_style = {
            "anchor": "w",
            "height": 46,
            "corner_radius": 10,
            "font": ("Segoe UI", 14),
        }

        self.date_time_difference_btn = ctk.CTkButton(
            self.navigation_frame,
            text="🧮  Date & Time Difference",
            command=lambda: self.show_frame("date_time_difference"),
            **button_style,
        )

        self.add_subtract_btn = ctk.CTkButton(
            self.navigation_frame,
            text="📆  Add / Subtract Days",
            command=lambda: self.show_frame("add_subtract"),
            **button_style,
        )

        self.date_format_btn = ctk.CTkButton(
            self.navigation_frame,
            text="📅  Date Format",
            command=lambda: self.show_frame("date_format"),
            **button_style,
        )

        self.agent_workspace_btn = ctk.CTkButton(
            self.navigation_frame,
            text="📋  Agent Workspace",
            command=lambda: self.show_frame("agent_workspace"),
            **button_style,
        )

        self.date_time_difference_btn.pack(
            fill="x",
            padx=20,
            pady=(10, 10),
        )

        self.add_subtract_btn.pack(
            fill="x",
            padx=20,
            pady=10,
        )

        self.date_format_btn.pack(
            fill="x",
            padx=20,
            pady=10,
        )

        self.agent_workspace_btn.pack(
            fill="x",
            padx=20,
            pady=10,
        )

        # ==========================================================
        # Content Panel
        # ==========================================================

        self.content_frame = ctk.CTkFrame(
            body,
            corner_radius=16,
        )

        self.content_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
        )

        self.content_frame.grid_columnconfigure(
            0,
            weight=1,
        )

        self.content_frame.grid_rowconfigure(
            0,
            weight=1,
        )

        # ==========================================================
        # Utility Frame Cache
        # ==========================================================

        self.utility_frames = {}

        # ==========================================================
        # Load Only Initial Utility
        # ==========================================================

        self._create_utility_frame("date_time_difference")

        self.show_frame("date_time_difference")

        # ==========================================================
        # Close widget popups when the window moves/resizes
        # ==========================================================

        self.winfo_toplevel().bind(
            "<Configure>",
            self._on_window_configure,
        )

    # ==========================================================
    # Lazy Loading
    # ==========================================================

    def _create_utility_frame(self, frame_name):
        """
        Create a utility frame only when it is needed.

        Already-created frames are stored in utility_frames
        and reused on subsequent visits.
        """

        if frame_name in self.utility_frames:
            return self.utility_frames[frame_name]

        frame_classes = {
            "date_time_difference": DateTimeDifferenceFrame,
            "add_subtract": AddSubtractDaysFrame,
            "date_format": DateFormatConverterFrame,
            "agent_workspace": AgentWorkspaceFrame,
        }

        frame_class = frame_classes.get(frame_name)

        if frame_class is None:
            return None

        frame = frame_class(self.content_frame)

        self.utility_frames[frame_name] = frame

        return frame

    # ==========================================================
    # Show Utility Frame
    # ==========================================================

    def show_frame(self, frame_name):

        # ----------------------------------------------------------
        # Create requested frame only when first needed
        # ----------------------------------------------------------

        frame = self._create_utility_frame(frame_name)

        if frame is None:
            return

        # ----------------------------------------------------------
        # Hide all currently created utility frames
        # ----------------------------------------------------------

        for utility_frame in self.utility_frames.values():

            utility_frame.grid_forget()

        # ----------------------------------------------------------
        # Reset button colours
        # ----------------------------------------------------------

        buttons = [
            self.date_time_difference_btn,
            self.add_subtract_btn,
            self.date_format_btn,
            self.agent_workspace_btn,
        ]

        for button in buttons:

            button.configure(
                fg_color="transparent",
                hover_color="#1D4ED8",
                text_color="gray85",
            )

        # ----------------------------------------------------------
        # Show selected frame
        # ----------------------------------------------------------

        frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=20,
            pady=20,
        )

        # ----------------------------------------------------------
        # Highlight selected button
        # ----------------------------------------------------------

        selected_buttons = {
            "date_time_difference": self.date_time_difference_btn,
            "add_subtract": self.add_subtract_btn,
            "date_format": self.date_format_btn,
            "agent_workspace": self.agent_workspace_btn,
        }

        selected_button = selected_buttons.get(frame_name)

        if selected_button is not None:

            selected_button.configure(
                fg_color="#2563EB",
                text_color="white",
            )

    # ==========================================================
    # Window Events
    # ==========================================================

    def _on_window_configure(self, event=None):
        """
        Close any open widget popups whenever the main
        application window moves or resizes.
        """

        frame = self.utility_frames.get("date_time_difference")

        if frame is None:
            return

        frame.start_date.close_popup()
        frame.end_date.close_popup()

        frame.start_time.close_popup()
        frame.end_time.close_popup()
