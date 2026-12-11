"""
Cognito authentication for the shared Travelogy SmartDesk Admin/TL account.

Uses Cognito's public USER_PASSWORD_AUTH flow. No AWS access keys, app-client
secret, or shared password are embedded in the desktop application.
"""

from dataclasses import dataclass
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config.security import (
    COGNITO_CLIENT_ID,
    COGNITO_LOGIN_IDENTIFIER,
    COGNITO_REGION,
)


class CognitoAuthError(Exception):
    """Raised when Cognito authentication fails."""


@dataclass(frozen=True)
class CognitoSession:
    """Short-lived Cognito session retained in application memory."""

    access_token: str
    id_token: str
    refresh_token: str | None
    expires_in: int
    token_type: str


class CognitoAuthService:
    """Authenticates the shared Admin/TL account against Amazon Cognito."""

    def __init__(self, timeout: float = 12.0):
        self.timeout = timeout
        self.endpoint = f"https://cognito-idp.{COGNITO_REGION}.amazonaws.com/"

    def _post(self, target: str, payload: dict) -> dict:
        request = Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "X-Amz-Target": f"AWSCognitoIdentityProviderService.{target}",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            try:
                error_data = json.loads(exc.read().decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                error_data = {}
            error_type = str(error_data.get("__type", "")).split("#")[-1]

            if error_type in {"NotAuthorizedException", "UserNotFoundException"}:
                raise CognitoAuthError("Invalid shared password.") from None
            if error_type == "PasswordResetRequiredException":
                raise CognitoAuthError(
                    "The shared account requires a password reset. "
                    "Contact the SmartDesk administrator."
                ) from None
            if error_type == "UserNotConfirmedException":
                raise CognitoAuthError(
                    "The shared Cognito account is not confirmed. "
                    "Contact the SmartDesk administrator."
                ) from None
            if error_type == "InvalidParameterException":
                raise CognitoAuthError(
                    "Cognito rejected the login configuration. "
                    "Check the SmartDesk Cognito account setup."
                ) from None
            raise CognitoAuthError(
                "Cognito authentication failed. Please try again or "
                "contact the SmartDesk administrator."
            ) from None
        except (URLError, TimeoutError, OSError):
            raise CognitoAuthError(
                "Cannot reach the authentication service. "
                "Check your internet connection and try again."
            ) from None
        except (ValueError, UnicodeDecodeError):
            raise CognitoAuthError(
                "The authentication service returned an invalid response."
            ) from None

    def authenticate(self, password: str) -> CognitoSession:
        """Validate the shared password and return an in-memory session."""
        if not isinstance(password, str) or not password:
            raise CognitoAuthError("Enter the shared password.")

        result = self._post(
            "InitiateAuth",
            {
                "AuthFlow": "USER_PASSWORD_AUTH",
                "ClientId": COGNITO_CLIENT_ID,
                "AuthParameters": {
                    "USERNAME": COGNITO_LOGIN_IDENTIFIER,
                    "PASSWORD": password,
                },
            },
        )

        if result.get("ChallengeName"):
            raise CognitoAuthError(
                "The shared Cognito account needs administrator setup "
                "before it can be used."
            )

        auth = result.get("AuthenticationResult") or {}
        access_token = auth.get("AccessToken")
        id_token = auth.get("IdToken")
        if not access_token or not id_token:
            raise CognitoAuthError(
                "Cognito did not return a valid authentication session."
            )

        return CognitoSession(
            access_token=access_token,
            id_token=id_token,
            refresh_token=auth.get("RefreshToken"),
            expires_in=int(auth.get("ExpiresIn", 3600)),
            token_type=auth.get("TokenType", "Bearer"),
        )
