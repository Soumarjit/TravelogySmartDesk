import customtkinter as ctk

from app.ui.widgets import widget_theme as theme


class ResultCard(ctk.CTkFrame):
    """
    SmartDesk Result Card

    Reusable statistic/result card.

    Used for:
    - Utilities
    - Dashboard
    - Reports
    - Analytics
    """

    CARD_WIDTH = theme.RESULT_CARD_WIDTH
    CARD_HEIGHT = theme.RESULT_CARD_HEIGHT

    def __init__(self, parent, title="Title", value="0"):
        super().__init__(
            parent,
            width=self.CARD_WIDTH,
            height=self.CARD_HEIGHT,
            corner_radius=14,
            fg_color=theme.NORMAL_BG,
        )

        self.pack_propagate(False)

        # ==========================================
        # Value
        # ==========================================

        self.value_label = ctk.CTkLabel(
            self,
            text=str(value),
            font=theme.FONT_RESULT_VALUE,
        )

        self.value_label.pack(
            pady=(18, 2),
        )

        # ==========================================
        # Title
        # ==========================================

        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=theme.FONT_RESULT_TITLE,
            text_color=theme.RESULT_TITLE_COLOR,
        )

        self.title_label.pack()

    # ==============================================
    # Public API
    # ==============================================

    def set_value(self, value):
        self.value_label.configure(text=str(value))

    def set_title(self, title):
        self.title_label.configure(text=title)
