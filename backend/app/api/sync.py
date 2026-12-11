from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.config import settings
from app.repositories.dynamodb_repository import DynamoDBRepository
from app.schemas import SnapshotResponse, SyncResponse
from app.services.sync_service import SyncService

router = APIRouter(
    prefix="/sync",
    tags=["Synchronization"],
)


@lru_cache
def get_repository() -> DynamoDBRepository:
    """Reuse one DynamoDB client per application process."""
    return DynamoDBRepository(
        table_name=settings.dynamodb_table_name,
        region_name=settings.aws_region,
        endpoint_url=settings.dynamodb_endpoint_url,
    )


def get_sync_service() -> SyncService:
    """Provide the incremental sync service."""
    return SyncService(get_repository())


@router.get(
    "/snapshot",
    response_model=SnapshotResponse,
)
def get_snapshot(
    repository: DynamoDBRepository = Depends(get_repository),
):
    try:
        return repository.get_snapshot()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.get(
    "/changes",
    response_model=SyncResponse,
)
def get_changes(
    since_version: Annotated[int, Query(ge=0)] = 0,
    page_size: Annotated[int, Query(ge=1, le=500)] = 100,
    service: SyncService = Depends(get_sync_service),
):
    return service.get_changes(
        since_version=since_version,
        page_size=page_size,
    )
