from datetime import datetime, timezone
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import require_authenticated_user, require_roles
from app.config import settings
from app.repositories.dynamodb_repository import (
    DynamoDBRepository,
    RepositoryEntityConflict,
    RepositoryImportConflict,
    RepositoryVersionConflict,
)
from app.schemas import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
    RemarkCreate,
    RemarkImport,
    RemarkImportResponse,
    RemarkResponse,
    RemarkUpdate,
)

router = APIRouter(tags=["Shared Data Management"])


@lru_cache
def get_repository() -> DynamoDBRepository:
    """Return the shared DynamoDB repository."""
    return DynamoDBRepository(
        table_name=settings.dynamodb_table_name,
        region_name=settings.aws_region,
        endpoint_url=settings.dynamodb_endpoint_url,
    )


def _category_name_exists(
    repository: DynamoDBRepository,
    name: str,
    exclude_id: str | None = None,
) -> bool:
    """Check category names without regard to letter case."""
    normalized = name.strip().casefold()

    return any(
        str(category.get("id")) != str(exclude_id)
        and str(category.get("name", "")).strip().casefold() == normalized
        for category in repository.list_entities("category")
    )


def _require_category(
    repository: DynamoDBRepository,
    category_id: str,
) -> dict:
    """Return a category or raise 404."""
    category = repository.get_entity("category", category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found.",
        )

    return category


# ==========================================================
# Categories
# ==========================================================


@router.get(
    "/categories",
    response_model=list[CategoryResponse],
)
def list_categories(
    _user=Depends(require_authenticated_user),
    repository: DynamoDBRepository = Depends(get_repository),
):
    return repository.list_entities("category")


@router.get(
    "/categories/{category_id}",
    response_model=CategoryResponse,
)
def get_category(
    category_id: str,
    _user=Depends(require_authenticated_user),
    repository: DynamoDBRepository = Depends(get_repository),
):
    return _require_category(repository, category_id)


@router.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    payload: CategoryCreate,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    # Capture the version before checking for duplicate names.
    expected_version = repository.get_current_version()

    if _category_name_exists(repository, payload.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists.",
        )

    category_id = repository.next_entity_id("category")

    data = {
        "id": category_id,
        "name": payload.name.strip(),
    }

    try:
        repository.save_entity(
            "category",
            category_id,
            data,
            expected_version=expected_version,
            require_absent=True,
        )

    except RepositoryVersionConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shared data changed. Please retry the operation.",
        ) from exc

    except RepositoryEntityConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists. Please retry.",
        ) from exc

    return data


@router.put(
    "/categories/{category_id}",
    response_model=CategoryResponse,
)
def update_category(
    category_id: str,
    payload: CategoryUpdate,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    expected_version = repository.get_current_version()

    existing = repository.get_entity("category", category_id)

    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found.",
        )

    if _category_name_exists(
        repository,
        payload.name,
        exclude_id=category_id,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists.",
        )

    data = {
        "id": category_id,
        "name": payload.name.strip(),
    }

    try:
        repository.save_entity(
            "category",
            category_id,
            data,
            expected_version=expected_version,
            require_exists=True,
        )

    except RepositoryVersionConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shared data changed. Please retry the operation.",
        ) from exc

    except RepositoryEntityConflict as exc:
        if repository.get_entity("category", category_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category no longer exists.",
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category changed. Please retry.",
        ) from exc

    return data


@router.delete(
    "/categories/{category_id}",
)
def delete_category(
    category_id: str,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    expected_version = repository.get_current_version()

    _require_category(repository, category_id)

    if repository.category_has_remarks(category_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a category that still contains remarks.",
        )

    try:
        version = repository.delete_entity(
            "category",
            category_id,
            expected_version=expected_version,
            require_exists=True,
        )

    except RepositoryVersionConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shared data changed. Please retry the deletion.",
        ) from exc

    except RepositoryEntityConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category no longer exists.",
        ) from exc

    return {
        "deleted": True,
        "id": category_id,
        "version": version,
    }


# ==========================================================
# Remarks
# ==========================================================


@router.get(
    "/remarks",
    response_model=list[RemarkResponse],
)
def list_remarks(
    _user=Depends(require_authenticated_user),
    repository: DynamoDBRepository = Depends(get_repository),
):
    return repository.list_entities("remark")


@router.get(
    "/remarks/{remark_id}",
    response_model=RemarkResponse,
)
def get_remark(
    remark_id: str,
    _user=Depends(require_authenticated_user),
    repository: DynamoDBRepository = Depends(get_repository),
):
    remark = repository.get_entity("remark", remark_id)

    if remark is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remark not found.",
        )

    return remark


@router.post(
    "/remarks",
    response_model=RemarkResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_remark(
    payload: RemarkCreate,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    expected_version = repository.get_current_version()

    # Ensure the selected category exists.
    _require_category(repository, payload.category_id)

    remark_id = repository.next_entity_id("remark")
    now = datetime.now(timezone.utc).isoformat()

    data = {
        "id": remark_id,
        "category_id": payload.category_id,
        "title": payload.title.strip(),
        "content": payload.content.strip(),
        "keywords": payload.keywords.strip(),
        "usage_count": 0,
        "created_at": now,
        "updated_at": now,
    }

    try:
        repository.save_entity(
            "remark",
            remark_id,
            data,
            expected_version=expected_version,
            require_absent=True,
        )

    except RepositoryVersionConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shared data changed. Please retry creating the remark.",
        ) from exc

    except RepositoryEntityConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Remark already exists. Please retry.",
        ) from exc

    return data


@router.post(
    "/remarks/import",
    response_model=RemarkImportResponse,
    status_code=status.HTTP_200_OK,
)
def import_remark(
    payload: RemarkImport,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    """
    Import one legacy local remark without losing its original metadata.

    Repeating an identical request returns the existing cloud record.
    """
    # Verify the destination category before attempting the import.
    _require_category(repository, payload.category_id)

    data = {
        "category_id": str(payload.category_id),
        "title": payload.title.strip(),
        "content": payload.content.strip(),
        "keywords": payload.keywords.strip(),
        "usage_count": payload.usage_count,
        "created_at": payload.created_at.isoformat(),
        "updated_at": payload.updated_at.isoformat(),
    }

    try:
        remark, imported = repository.import_remark(
            source_local_id=payload.source_local_id,
            data=data,
        )

    except RepositoryImportConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return {
        "id": remark["id"],
        "source_local_id": payload.source_local_id,
        "imported": imported,
        "remark": remark,
    }


@router.put(
    "/remarks/{remark_id}",
    response_model=RemarkResponse,
)
def update_remark(
    remark_id: str,
    payload: RemarkUpdate,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    expected_version = repository.get_current_version()

    existing = repository.get_entity("remark", remark_id)

    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remark not found.",
        )

    # Validate the destination category.
    _require_category(repository, payload.category_id)

    data = {
        "id": remark_id,
        "category_id": payload.category_id,
        "title": payload.title.strip(),
        "content": payload.content.strip(),
        "keywords": payload.keywords.strip(),
        # Usage count belongs to each employee's local database.
        "usage_count": 0,
        "created_at": existing.get("created_at"),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        repository.save_entity(
            "remark",
            remark_id,
            data,
            expected_version=expected_version,
            require_exists=True,
        )

    except RepositoryVersionConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shared data changed. Please retry updating the remark.",
        ) from exc

    except RepositoryEntityConflict as exc:
        if repository.get_entity("remark", remark_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Remark no longer exists.",
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Remark changed. Please retry.",
        ) from exc

    return data


@router.delete(
    "/remarks/{remark_id}",
)
def delete_remark(
    remark_id: str,
    user=Depends(require_roles("Admin", "TL")),
    repository: DynamoDBRepository = Depends(get_repository),
):
    expected_version = repository.get_current_version()

    existing = repository.get_entity("remark", remark_id)

    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remark not found.",
        )

    try:
        version = repository.delete_entity(
            "remark",
            remark_id,
            expected_version=expected_version,
            require_exists=True,
        )

    except RepositoryVersionConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shared data changed. Please retry deleting the remark.",
        ) from exc

    except RepositoryEntityConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remark no longer exists.",
        ) from exc

    return {
        "deleted": True,
        "id": remark_id,
        "version": version,
    }
