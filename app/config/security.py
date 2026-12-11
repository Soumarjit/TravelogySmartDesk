"""
Travelogy SmartDesk authentication configuration.

These values identify the Cognito app client and a technical sign-in account.
They are not credentials. The shared password is never stored in this file.
"""

import os

COGNITO_REGION = os.getenv("SMARTDESK_COGNITO_REGION", "ap-south-1")
COGNITO_CLIENT_ID = os.getenv(
    "SMARTDESK_COGNITO_CLIENT_ID",
    "1rs4jm2l758ag5jbfj5liebu68",
)

# The existing User Pool uses email as its sign-in attribute. This reserved
# .invalid identifier is technical only; users never see or enter it.
COGNITO_LOGIN_IDENTIFIER = os.getenv(
    "SMARTDESK_COGNITO_LOGIN_IDENTIFIER",
    "smartdesk-admin@internal.travelogy.invalid",
)
