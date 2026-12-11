from app.repositories.dynamodb_repository import DynamoDBRepository
from app.schemas import SyncResponse


class SyncService:
    """Coordinates shared-data synchronisation."""

    def __init__(self, repository: DynamoDBRepository):
        self.repository = repository

    def get_changes(
        self,
        since_version: int = 0,
        page_size: int = 100,
    ) -> SyncResponse:
        """Fetch shared-data changes after the client's version."""

        if since_version < 0:
            raise ValueError("Version cursor cannot be negative.")

        if not 1 <= page_size <= 500:
            raise ValueError("Page size must be between 1 and 500.")

        return self.repository.get_changes(
            since_version=since_version,
            page_size=page_size,
        )
