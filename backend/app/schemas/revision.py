from datetime import date, datetime
from enum import Enum
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict, Field


class RevisionStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SUPERSEDED = "superseded"


class RevisionCreateRequest(BaseModel):
    subject_id: uuid.UUID
    topic_id: uuid.UUID | None = None
    analysis_id: uuid.UUID | None = None
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    status: RevisionStatus = RevisionStatus.PENDING
    priority: int = Field(default=1, ge=1)
    scheduled_date: date | None = None
    estimated_minutes: int = Field(default=30, ge=1)
    plan_items: list[Any] | dict[str, Any] | None = None


class RevisionUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    status: RevisionStatus | None = None
    priority: int | None = Field(default=None, ge=1)
    scheduled_date: date | None = None
    estimated_minutes: int | None = Field(default=None, ge=1)
    is_completed: bool | None = None
    completed_at: datetime | None = None
    plan_items: list[Any] | dict[str, Any] | None = None


class RevisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    topic_id: uuid.UUID | None = None
    analysis_id: uuid.UUID | None = None
    title: str
    description: str | None = None
    status: RevisionStatus
    priority: int
    scheduled_date: date | None = None
    estimated_minutes: int
    is_completed: bool
    completed_at: datetime | None = None
    plan_items: list[Any] | dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class RevisionListResponse(BaseModel):
    total: int
    revisions: list[RevisionResponse]