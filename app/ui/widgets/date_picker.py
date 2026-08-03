import customtkinter as ctk
from datetime import date

from tkcalendar import Calendar
from app.ui.widgets import widget_theme as theme


class DatePicker(ctk.CTkFrame):
    """
    SmartDesk Date Picker

    Commit 2.1
    --------------------
    SmartDesk styled date picker.

    Popup window implemented.
    Calendar will be added in Commit 2.2.
    """

    # ======================================================
    # Popup Layout
    # ======================================================

    POPUP_WIDTH = 255
    POPUP_HEIGHT = 225
    POPUP_OFFSET_Y = 6

    # ======================================================

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.selected_date = date.today()

        self.popup = None
        self.calendar = None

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

        self.date_label = ctk.CTkLabel(
            self.left_frame,
            text=self._format_date(),
            font=theme.FONT_PRIMARY,
            anchor="w",
        )

        self.date_label.pack(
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
            font=theme.FONT_SECONDARY,
            text_color=theme.NORMAL_TEXT,
            cursor="hand2",
        )

        self.change_label.pack(
            side="right",
            padx=(8, theme.RIGHT_PADDING),
        )

        # ==================================================
        # Event Bindings
        # ==================================================

        self._bind_events()

    # ======================================================
    # Private Helpers
    # ======================================================

    def _bind_events(self):

        interactive_widgets = (
            self.container,
            self.left_frame,
            self.date_label,
            self.change_label,
        )

        for widget in interactive_widgets:
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_hover_enter)
            widget.bind("<Leave>", self._on_hover_leave)

    def _format_date(self):
        return f"📅  {self.selected_date.strftime('%d %b %Y')}"

    # ======================================================
    # Events
    # ======================================================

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

        # Already open?
        if self.popup is not None:

            if self.popup.winfo_exists():

                self._close_popup()

                return

        self._open_calendar_popup()

    def _open_calendar_popup(self):
        """
        Create a borderless popup positioned directly
        below the date picker.
        """

        # Screen position
        x = self.container.winfo_rootx() + 12

        y = (
            self.container.winfo_rooty()
            + self.container.winfo_height()
            + self.POPUP_OFFSET_Y
        )

        # Popup
        self.popup = ctk.CTkToplevel(self)

        self.popup.overrideredirect(True)

        self.popup.attributes("-topmost", True)

        # self.popup.bind("<FocusOut>", lambda e: self._close_popup())

        self.popup.geometry(f"{self.POPUP_WIDTH}x{self.POPUP_HEIGHT}+{x}+{y}")

        # Rounded container
        self.popup_frame = ctk.CTkFrame(
            self.popup,
            corner_radius=theme.CONTROL_RADIUS,
            fg_color=theme.NORMAL_BG,
        )

        self.popup_frame.pack(
            fill="both",
            expand=True,
            padx=theme.POPUP_BORDER,
            pady=theme.POPUP_BORDER,
        )
        self.calendar = Calendar(
            self.popup_frame,
            selectmode="day",
            date_pattern="dd/MM/yyyy",
            year=self.selected_date.year,
            month=self.selected_date.month,
            day=self.selected_date.day,
            borderwidth=0,
        )
        self.calendar.bind("<<CalendarSelected>>", self._on_date_selected)

        self.calendar.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8,
        )

    def _on_date_selected(self, event=None):

        self.selected_date = self.calendar.selection_get()

        self.date_label.configure(text=self._format_date())

        self._close_popup()

    def _close_popup(self):
        """
        Close popup safely.
        """

        if self.popup is not None:

            if self.popup.winfo_exists():
                self.popup.destroy()

        self.popup = None
        self.calendar = None

    # ======================================================
    # Public API
    # ======================================================

    def get_date(self):
        return self.selected_date

    def set_date(self, selected_date):
        self.selected_date = selected_date
        self.date_label.configure(text=self._format_date())

    def close_popup(self):
        self._close_popup()
