import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWTError

from app.config import (
    COGNITO_CLIENT_ID,
    COGNITO_ISSUER,
    COGNITO_JWKS_URL,
)

bearer_scheme = HTTPBearer(auto_error=False)

_jwks_client = None


def get_jwks_client():
    global _jwks_client

    if not COGNITO_JWKS_URL:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Cognito authentication is not configured.",
        )

    if _jwks_client is None:
        _jwks_client = PyJWKClient(COGNITO_JWKS_URL)

    return _jwks_client


def require_authenticated_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not COGNITO_CLIENT_ID or not COGNITO_ISSUER:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Cognito authentication is not configured.",
        )

    token = credentials.credentials

    try:
        signing_key = get_jwks_client().get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=COGNITO_ISSUER,
            options={
                "require": ["exp", "iat", "iss", "token_use"],
            },
        )

        if payload.get("token_use") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="An access token is required.",
            )

        if payload.get("client_id") != COGNITO_CLIENT_ID:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token client.",
            )

        return payload

    except HTTPException:
        raise
    except PyJWTError as exc:
        # Invalid tokens and JWKS retrieval errors fail closed.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        ) from exc


def require_roles(*allowed_roles: str):
    def role_checker(user=Depends(require_authenticated_user)):
        groups = user.get("cognito:groups", [])

        if not isinstance(groups, list):
            groups = []

        if not set(groups).intersection(allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return user

    return role_checker
