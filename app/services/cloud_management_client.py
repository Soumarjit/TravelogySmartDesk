"""Authenticated client for Admin/TL shared-data management APIs."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config.cloud import API_BASE_URL, CLOUD_SYNC_TIMEOUT_SECONDS


class CloudManagementError(RuntimeError):
    """Raised when an authenticated management request fails."""


class CloudManagementClient:
    """Uses the active Cognito access token for protected write operations."""

    def __init__(
        self, access_token, base_url=API_BASE_URL, timeout=CLOUD_SYNC_TIMEOUT_SECONDS
    ):
        if not access_token or not isinstance(access_token, str):
            raise CloudManagementError("Admin/TL session is missing or expired.")
        self.access_token = access_token
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method, path, payload=None):
        body = None
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {self.access_token}",
            "User-Agent": "TravelogySmartDesk/1.0",
        }
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(
            f"{self.base_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
                result = json.loads(raw.decode("utf-8")) if raw else {}
        except HTTPError as exc:
            try:
                error_data = json.loads(exc.read().decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                error_data = {}
            detail = error_data.get("detail") or error_data.get("message")

            if exc.code == 401:
                message = "Admin/TL session expired. Log out and sign in again."
            elif exc.code == 403:
                message = "This account is not authorized to manage shared data."
            elif exc.code == 409:
                message = detail or "Shared data changed. Refresh and retry."
            elif exc.code == 404:
                message = detail or "The shared record no longer exists."
            else:
                message = detail or f"Cloud API returned HTTP {exc.code}."
            raise CloudManagementError(str(message)) from None
        except (URLError, TimeoutError, OSError):
            raise CloudManagementError(
                "Cannot reach the cloud service. No local change was made."
            ) from None
        except (ValueError, UnicodeDecodeError):
            raise CloudManagementError(
                "Cloud API returned an invalid response."
            ) from None

        if not isinstance(result, dict):
            raise CloudManagementError("Cloud API returned an unexpected response.")
        return result

    def create_remark(self, category_id, title, content, keywords=""):
        return self._request(
            "POST",
            "/remarks",
            {
                "category_id": str(category_id),
                "title": title,
                "content": content,
                "keywords": keywords,
            },
        )

    def import_remark(
        self,
        source_local_id,
        category_id,
        title,
        content,
        keywords="",
        usage_count=0,
        created_at=None,
        updated_at=None,
    ):
        """
        Import an existing local remark while preserving its metadata.

        The original local ID provides idempotency on the backend.
        """
        if created_at is None or updated_at is None:
            raise CloudManagementError(
                "Original remark timestamps are required for migration."
            )

        payload = {
            "source_local_id": int(source_local_id),
            "category_id": str(category_id),
            "title": title,
            "content": content,
            "keywords": keywords or "",
            "usage_count": int(usage_count),
            "created_at": created_at,
            "updated_at": updated_at,
        }

        return self._request(
            "POST",
            "/remarks/import",
            payload,
        )

    def update_remark(self, remark_id, category_id, title, content, keywords=""):
        return self._request(
            "PUT",
            f"/remarks/{remark_id}",
            {
                "category_id": str(category_id),
                "title": title,
                "content": content,
                "keywords": keywords,
            },
        )

    def delete_remark(self, remark_id):
        return self._request("DELETE", f"/remarks/{remark_id}")

    # ==========================================================
    # Category Management
    # ==========================================================

    def create_category(self, name):
        """Create a shared category in the cloud."""
        return self._request(
            "POST",
            "/categories",
            {"name": name.strip()},
        )

    def update_category(self, category_id, name):
        """Rename an existing shared category."""
        return self._request(
            "PUT",
            f"/categories/{category_id}",
            {"name": name.strip()},
        )

    def delete_category(self, category_id):
        """Delete a shared category."""
        return self._request(
            "DELETE",
            f"/categories/{category_id}",
        )
