import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "ap-south-1")
    dynamodb_table_name: str = os.getenv(
        "DYNAMODB_TABLE_NAME",
        "travelogy-smartdesk-dev",
    )
    dynamodb_endpoint_url: str | None = os.getenv("DYNAMODB_ENDPOINT_URL")


settings = Settings()

COGNITO_REGION = os.getenv("COGNITO_REGION", "ap-south-1")
COGNITO_USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID", "")
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID", "")

COGNITO_ISSUER = (
    f"https://cognito-idp.{COGNITO_REGION}.amazonaws.com/" f"{COGNITO_USER_POOL_ID}"
    if COGNITO_USER_POOL_ID
    else ""
)

COGNITO_JWKS_URL = f"{COGNITO_ISSUER}/.well-known/jwks.json" if COGNITO_ISSUER else ""
