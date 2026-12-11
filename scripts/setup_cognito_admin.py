"""
One-time Cognito setup for Travelogy SmartDesk shared Admin/TL account.

Run from the project root:
    backend\\.venv\\Scripts\\python.exe scripts\\setup_cognito_admin.py

The shared password is entered interactively and is never written to a file
or placed in the command line. The technical user is added to both groups.
"""

import getpass
import secrets
import string
import sys

import boto3
from botocore.exceptions import ClientError

REGION = "ap-south-1"
USER_POOL_ID = "ap-south-1_uwNmqth36"
USERNAME = "smartdesk-admin@internal.travelogy.invalid"


def validate_password(password: str) -> None:
    checks = {
        "at least 12 characters": len(password) >= 12,
        "an uppercase letter": any(c.isupper() for c in password),
        "a lowercase letter": any(c.islower() for c in password),
        "a number": any(c.isdigit() for c in password),
        "a symbol": any(not c.isalnum() for c in password),
    }
    failed = [label for label, passed in checks.items() if not passed]
    if failed:
        raise ValueError("Password must contain " + ", ".join(failed) + ".")


def main() -> int:
    print("Travelogy SmartDesk — shared Admin/TL Cognito setup")
    print("Technical account:", USERNAME)
    print("No email will be sent. Users will not enter this identifier.")
    print()

    password = getpass.getpass("Set the common Admin/TL password: ")
    confirmation = getpass.getpass("Confirm the common password: ")
    if password != confirmation:
        print("ERROR: Passwords do not match.")
        return 1
    try:
        validate_password(password)
    except ValueError as error:
        print("ERROR:", error)
        return 1

    client = boto3.client("cognito-idp", region_name=REGION)
    try:
        try:
            client.admin_get_user(UserPoolId=USER_POOL_ID, Username=USERNAME)
            print("Existing technical account found; updating it.")
        except client.exceptions.UserNotFoundException:
            temporary = (
                secrets.token_urlsafe(32)
                + "A1!"
                + secrets.choice(string.punctuation)
            )
            client.admin_create_user(
                UserPoolId=USER_POOL_ID,
                Username=USERNAME,
                UserAttributes=[
                    {"Name": "email", "Value": USERNAME},
                    {"Name": "email_verified", "Value": "true"},
                ],
                TemporaryPassword=temporary,
                MessageAction="SUPPRESS",
            )
            print("Created technical account without sending an email.")

        client.admin_set_user_password(
            UserPoolId=USER_POOL_ID,
            Username=USERNAME,
            Password=password,
            Permanent=True,
        )
        for group in ("Admin", "TL"):
            client.admin_add_user_to_group(
                UserPoolId=USER_POOL_ID,
                Username=USERNAME,
                GroupName=group,
            )

        print()
        print("SUCCESS: Shared account is configured.")
        print("The account belongs to both Admin and TL groups.")
        print("The shared password was not saved to disk.")
        return 0
    except ClientError as error:
        code = error.response.get("Error", {}).get("Code", "Unknown")
        print("AWS ERROR:", code)
        print(
            "Check that the current AWS identity has Cognito admin "
            "permissions for this User Pool."
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
