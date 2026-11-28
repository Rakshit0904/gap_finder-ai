from datetime import datetime
from enum import Enum
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict, Field


class MasteryStatus(str, Enum):
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"
    UNASSESSED = "unassessed"


class KnowledgeMapUpsertRequest(BaseModel):
    subject_id: uuid.UUID
    topic_id: uuid.UUID
    mastery_score: float = Field(default=0.0, ge=0.0, le=100.0)
    mastery_status: MasteryStatus = MasteryStatus.UNASSESSED
    questions_attempted: int = Field(default=0, ge=0)
    questions_correct: int = Field(default=0, ge=0)
    confidence_score: float | None = Field(default=None, ge=0.0, le=1.0)
    gap_notes: str | None = None
    prerequisites: list[Any] | dict[str, Any] | None = None
    last_assessed_at: datetime | None = None


class KnowledgeMapResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    topic_id: uuid.UUID
    mastery_score: float
    mastery_status: MasteryStatus
    questions_attempted: int
    questions_correct: int
    confidence_score: float | None = None
    gap_notes: str | None = None
    prerequisites: list[Any] | dict[str, Any] | None = None
    last_assessed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class KnowledgeMapListResponse(BaseModel):
    total: int
    items: list[KnowledgeMapResponse]