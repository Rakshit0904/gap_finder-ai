from datetime import datetime
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict


class AnalysisCreateRequest(BaseModel):
    subject_id: uuid.UUID
    assessment_id: uuid.UUID | None = None


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    assessment_id: uuid.UUID | None = None
    overall_score: float
    readiness_level: str
    summary: str | None = None
    weak_topic_ids: list[Any] | None = None
    strong_topic_ids: list[Any] | None = None
    gap_breakdown: dict[str, Any] | list[Any] | None = None
    recommendations: list[Any] | dict[str, Any] | None = None
    version: int
    analyzed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class AnalysisListResponse(BaseModel):
    total: int
    analyses: list[AnalysisResponse]