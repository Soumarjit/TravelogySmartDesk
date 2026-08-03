import customtkinter as ctk


class MessageBar(ctk.CTkFrame):
    """
    Reusable inline message widget.

    Used inside pages to display:
        ✔ Success
        ⚠ Warning
        ✖ Error
        ℹ Information

    Example:
        self.message.success("Saved successfully.")
    """

    SUCCESS = "#2E7D32"
    WARNING = "#F9A825"
    ERROR = "#C62828"
    INFO = "#1E88E5"

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="transparent",
        )

        self.label = ctk.CTkLabel(
            self,
            text="",
            font=("Segoe UI", 15, "bold"),
        )

        self.label.pack()

        # Hidden by default

        self.label.configure(text="")

    # -------------------------------------------------
    # Public API
    # -------------------------------------------------

    def success(self, text):
        self._show("✔", text, self.SUCCESS)

    def warning(self, text):
        self._show("⚠", text, self.WARNING)

    def error(self, text):
        self._show("✖", text, self.ERROR)

    def info(self, text):
        self._show("ℹ", text, self.INFO)

    def hide(self):

        self.label.configure(text="")

        if hasattr(self, "_hide_job"):
            self._hide_job = None

    # -------------------------------------------------
    # Internal
    # -------------------------------------------------

    def _show(self, icon, text, color):

        self.label.configure(
            text=f"{icon}  {text}",
            text_color=color,
        )

        if hasattr(self, "_hide_job") and self._hide_job is not None:
            self.after_cancel(self._hide_job)

        self._hide_job = self.after(
            2000,
            self.hide,
        )
