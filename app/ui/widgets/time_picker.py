import customtkinter as ctk
from app.ui.widgets import widget_theme as theme


class TimePicker(ctk.CTkFrame):
    """
    SmartDesk Time Picker

    Commit 1
    --------------------
    UI only.

    Popup will be implemented in Commit 2.
    """

    # ======================================================
    # Popup Layout
    # ======================================================

    POPUP_WIDTH = 220
    POPUP_HEIGHT = 185
    POPUP_OFFSET_Y = 6

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.selected_hour = "08"
        self.selected_minute = "30"

        self.popup = None

        # ==================================================
        # Main Container
        # ==================================================

        self.container = ctk.CTkFrame(
            self,
            height=theme.CONTROL_HEIGHT,
            corner_radius=theme.CONTROL_RADIUS,
            fg_color=theme.NORMAL_BG,
        )

        self.container.pack(
            fill="x",
            expand=True,
        )

        self.container.pack_propagate(False)

        # ==================================================
        # Left Section
        # ==================================================

        self.left_frame = ctk.CTkFrame(
            self.container,
            fg_color="transparent",
        )

        self.left_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(theme.LEFT_PADDING, 0),
        )

        self.time_label = ctk.CTkLabel(
            self.left_frame,
            text="",
            font=theme.FONT_PRIMARY,
            anchor="w",
        )

        self.time_label.pack(
            side="left",
            expand=True,
            anchor="w",
        )

        # ==================================================
        # Right Section
        # ==================================================

        self.change_label = ctk.CTkLabel(
            self.container,
            text="▼",
            font=theme.FONT_ARROW,
            text_color=theme.NORMAL_TEXT,
        )

        self.change_label.pack(
            side="right",
            padx=(0, theme.RIGHT_PADDING),
        )
        self._bind_events()
        self._update_time_label()

    def _bind_events(self):

        interactive_widgets = (
            self.container,
            self.left_frame,
            self.time_label,
            self.change_label,
        )

        for widget in interactive_widgets:
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_hover_enter)
            widget.bind("<Leave>", self._on_hover_leave)

    def _update_time_label(self):
        self.time_label.configure(
            text=f"🕒 {self.selected_hour}:{self.selected_minute}"
        )

    def _on_click(self, event=None):
        self._on_change_clicked()

    def _on_hover_enter(self, event=None):

        self.container.configure(fg_color=theme.HOVER_BG)

        self.change_label.configure(text_color=theme.HOVER_TEXT)

    def _on_hover_leave(self, event=None):

        self.container.configure(fg_color=theme.NORMAL_BG)

        self.change_label.configure(text_color=theme.NORMAL_TEXT)

    def _on_change_clicked(self):
        """
        Open popup.
        """

        if self.popup is not None:

            if self.popup.winfo_exists():
                self.popup.focus()
                return

        self._open_popup()

    def _open_popup(self):
        """
        Create popup below the TimePicker.
        """

        # -----------------------------------------
        # Screen Position
        # -----------------------------------------

        x = self.container.winfo_rootx()

        y = (
            self.container.winfo_rooty()
            + self.container.winfo_height()
            + self.POPUP_OFFSET_Y
        )

        # -----------------------------------------
        # Popup Window
        # -----------------------------------------

        self.popup = ctk.CTkToplevel(self)

        self.popup.overrideredirect(True)
        self.popup.attributes("-topmost", True)

        # self.popup.bind("<FocusOut>", lambda e: self._close_popup())

        self.popup.geometry(f"{self.POPUP_WIDTH}x{self.POPUP_HEIGHT}+{x}+{y}")

        # -----------------------------------------
        # Popup Frame
        # -----------------------------------------

        self.popup_frame = ctk.CTkFrame(
            self.popup,
            corner_radius=theme.CONTROL_RADIUS,
            fg_color=theme.NORMAL_BG,
        )

        self.popup_frame.pack(
            fill="both",
            expand=True,
            padx=2,
            pady=2,
        )
        title = ctk.CTkLabel(
            self.popup_frame,
            text="Select Time",
            font=theme.FONT_TITLE,
        )

        title.pack(
            pady=(15, 15),
        )
        # --------------------------------------------------
        # Time Picker Row
        # --------------------------------------------------

        picker_row = ctk.CTkFrame(
            self.popup_frame,
            fg_color="transparent",
        )

        picker_row.pack(
            pady=(0, 18),
        )
        # --------------------------------------------------
        # Hour Dropdown
        # --------------------------------------------------

        hours = [f"{i:02d}" for i in range(24)]

        self.hour_box = ctk.CTkComboBox(
            picker_row,
            values=hours,
            width=70,
            state="readonly",
            fg_color=theme.NORMAL_BG,
            border_color=theme.BORDER_COLOR,
            button_color=theme.HOVER_BG,
            button_hover_color=theme.HOVER_BG,
            dropdown_fg_color=theme.NORMAL_BG,
            dropdown_hover_color=theme.HOVER_BG,
            dropdown_text_color="white",
            font=theme.FONT_PRIMARY,
        )

        self.hour_box.set(self.selected_hour)

        self.hour_box.pack(
            side="left",
            padx=(0, 10),
        )
        # --------------------------------------------------
        # Minute Dropdown
        # --------------------------------------------------

        minutes = [f"{i:02d}" for i in range(60)]

        self.minute_box = ctk.CTkComboBox(
            picker_row,
            values=minutes,
            width=70,
            state="readonly",
            fg_color=theme.NORMAL_BG,
            border_color=theme.BORDER_COLOR,
            button_color=theme.HOVER_BG,
            button_hover_color=theme.HOVER_BG,
            dropdown_fg_color=theme.NORMAL_BG,
            dropdown_hover_color=theme.HOVER_BG,
            dropdown_text_color="white",
            font=theme.FONT_PRIMARY,
        )

        self.minute_box.set(self.selected_minute)

        self.minute_box.pack(
            side="left",
        )
        # --------------------------------------------------
        # Apply Button
        # --------------------------------------------------

        apply_btn = ctk.CTkButton(
            self.popup_frame,
            text="Apply",
            width=120,
            height=34,
            font=theme.FONT_SECONDARY,
            corner_radius=theme.CONTROL_RADIUS,
            command=self._apply_time,
        )

        apply_btn.pack(
            pady=(12, 15),
        )

    def _apply_time(self):

        self.selected_hour = self.hour_box.get()
        self.selected_minute = self.minute_box.get()

        self._update_time_label()

        self._close_popup()

    def get_time(self):
        return f"{self.selected_hour}:{self.selected_minute}"

    def set_time(self, time_string):

        hour, minute = time_string.split(":")

        self.selected_hour = hour
        self.selected_minute = minute

        self._update_time_label()

    def _close_popup(self):
        """
        Close popup safely.
        """

        if self.popup is not None:

            if self.popup.winfo_exists():
                self.popup.destroy()

        self.popup = None

    # ======================================================
    # Public API
    # ======================================================

    def close_popup(self):
        self._close_popup()
