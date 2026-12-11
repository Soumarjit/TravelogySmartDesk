
"""Cloud configuration for Travelogy SmartDesk."""

import os

API_BASE_URL = os.getenv(
    "SMARTDESK_API_BASE_URL",
    "https://sh3foeg4i3.execute-api.ap-south-1.amazonaws.com",
).rstrip("/")

CLOUD_SYNC_TIMEOUT_SECONDS = float(
    os.getenv("SMARTDESK_CLOUD_SYNC_TIMEOUT", "8")
)
