from datetime import date, datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field


class SubjectCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    exam_date: date | None = None


class SubjectUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    exam_date: date | None = None


class SubjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: str | None = None
    exam_date: date | None = None
    created_at: datetime
    updated_at: datetime


class SubjectSummaryItem(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None = None
    exam_date: date | None = None
    document_count: int = 0
    topic_count: int = 0
    completed_assessments: int = 0
    overall_mastery: float | None = None


class SubjectListResponse(BaseModel):
    total: int
    subjects: list[SubjectSummaryItem]

class SubjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    exam_date: datetime | None = None


class SubjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    exam_date: datetime | None = None


class SubjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: str | None = None
    exam_date: datetime | None = None
    created_at: datetime
    updated_at: datetime