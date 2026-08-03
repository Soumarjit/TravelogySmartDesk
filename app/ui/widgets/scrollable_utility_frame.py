import customtkinter as ctk


class ScrollableUtilityFrame(ctk.CTkScrollableFrame):
    """
    Base scrollable container for all utility pages.

    Every utility should inherit from this instead of CTkFrame.
    """

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="transparent",
            corner_radius=0,
        )
