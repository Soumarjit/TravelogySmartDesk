"""
Admin Authentication dialog.

The shared password is validated by Amazon Cognito. The user does not enter
an email address or technical username.
"""

import customtkinter as ctk
from tkinter import messagebox

from app.services.cognito_auth_service import (
    CognitoAuthError,
    CognitoAuthService,
)


class AdminLoginDialog(ctk.CTkToplevel):
    """Password-only gate shown when the Admin navigation item is clicked."""

    def __init__(self, parent):
        super().__init__(parent)
        self.result = False
        self.session = None
        self._auth_service = CognitoAuthService()

        self.title("Admin Authentication")
        self.geometry("350x180")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.cancel)

        title = ctk.CTkLabel(
            self, text="Admin Login", font=("Segoe UI", 20, "bold")
        )
        title.pack(pady=(22, 10))

        self.password_entry = ctk.CTkEntry(
            self,
            show="*",
            placeholder_text="Enter Password",
            width=250,
        )
        self.password_entry.pack(pady=10)
        self.password_entry.bind(
            "<Return>", lambda _event: self.authenticate()
        )

        self.login_button = ctk.CTkButton(
            self,
            text="Login",
            command=self.authenticate,
        )
        self.login_button.pack(pady=10)
        self.after(100, self.password_entry.focus_set)

    def authenticate(self):
        """Authenticate against Cognito without persisting the password."""
        password = self.password_entry.get()
        if not password:
            messagebox.showwarning(
                "Password Required",
                "Please enter the shared password.",
                parent=self,
            )
            return

        self.login_button.configure(state="disabled", text="Verifying...")
        try:
            self.session = self._auth_service.authenticate(password)
        except CognitoAuthError as error:
            self.login_button.configure(state="normal", text="Login")
            self.password_entry.focus_set()
            messagebox.showerror(
                "Access Denied", str(error), parent=self
            )
            return
        finally:
            self.password_entry.delete(0, "end")

        self.result = True
        self.destroy()

    def cancel(self):
        """Close the dialog without authenticating."""
        self.result = False
        self.session = None
        self.destroy()
