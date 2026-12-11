from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CategoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be empty.")
        return value


class CategoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be empty.")
        return value


class RemarkCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=250)
    content: str = Field(min_length=1)
    keywords: str = ""


class RemarkUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=250)
    content: str = Field(min_length=1)
    keywords: str = ""


class CategoryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str


class RemarkResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    category_id: str
    title: str
    content: str
    keywords: str = ""
    usage_count: int = Field(default=0, ge=0)
    created_at: datetime | None = None
    updated_at: datetime | None = None


class RemarkImport(BaseModel):
    """Original local remark data used for one-time migration."""

    model_config = ConfigDict(extra="forbid")

    source_local_id: int = Field(gt=0)
    category_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=250)
    content: str
    keywords: str = ""
    usage_count: int = Field(default=0, ge=0)
    created_at: datetime
    updated_at: datetime


class RemarkImportResponse(BaseModel):
    """Result of an idempotent remark import."""

    model_config = ConfigDict(extra="forbid")

    id: str
    source_local_id: int
    imported: bool
    remark: RemarkResponse


class ChangeEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int = Field(ge=1)
    entity_type: Literal["category", "remark"]
    entity_id: str
    operation: Literal["upsert", "delete"]
    changed_at: datetime
    data: dict | None = None


class SyncResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    changes: list[ChangeEvent]
    next_version: int = Field(ge=0)
    has_more: bool = False
    server_time: datetime


class SnapshotResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    categories: list[CategoryResponse]
    remarks: list[RemarkResponse]
    version: int = Field(ge=0)
    server_time: datetime
