
"""HTTP client for the SmartDesk read-only cloud API."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config.cloud import (
    API_BASE_URL,
    CLOUD_SYNC_TIMEOUT_SECONDS,
)


class CloudApiError(RuntimeError):
    """Raised when the SmartDesk API cannot provide valid data."""


class CloudApiClient:

    def __init__(
        self,
        base_url=API_BASE_URL,
        timeout=CLOUD_SYNC_TIMEOUT_SECONDS,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def get_snapshot(self):
        """Retrieve the public shared-data snapshot."""

        request = Request(
            f"{self.base_url}/sync/snapshot",
            headers={
                "Accept": "application/json",
                "User-Agent": "TravelogySmartDesk/1.0",
            },
            method="GET",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(
                    response.read().decode("utf-8")
                )

        except HTTPError as exc:
            if exc.code == 401:
                raise CloudApiError(
                    "Snapshot endpoint requires authentication. "
                    "Check the approved public-read backend deployment."
                ) from None

            if exc.code == 403:
                raise CloudApiError(
                    "Cloud API denied read access."
                ) from None

            raise CloudApiError(
                f"Cloud API returned HTTP {exc.code}."
            ) from None

        except (URLError, TimeoutError, OSError):
            raise CloudApiError(
                "Cloud service unavailable. Local cache will be used."
            ) from None

        except (ValueError, UnicodeDecodeError):
            raise CloudApiError(
                "Cloud API returned invalid JSON."
            ) from None

        if not isinstance(payload, dict):
            raise CloudApiError("Invalid snapshot response.")

        if not isinstance(payload.get("categories"), list):
            raise CloudApiError("Snapshot has no categories list.")

        if not isinstance(payload.get("remarks"), list):
            raise CloudApiError("Snapshot has no remarks list.")

        if not isinstance(payload.get("version"), int):
            raise CloudApiError("Snapshot has no valid version.")

        return payload
