from datetime import datetime
from enum import Enum
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict, Field


class AssessmentType(str, Enum):
    DIAGNOSTIC = "diagnostic"
    PRACTICE = "practice"
    REASSESSMENT = "reassessment"
    MOCK_TEST = "mock_test"


class AssessmentScope(str, Enum):
    ENTIRE_SYLLABUS = "entire_syllabus"
    SELECTED_TOPICS = "selected_topics"
    WEAK_TOPICS = "weak_topics"


class AssessmentStatus(str, Enum):
    GENERATING = "generating"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    FAILED = "failed"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    PRO = "pro"


class AssessmentCreateRequest(BaseModel):
    subject_id: uuid.UUID
    title: str = Field(..., min_length=1, max_length=255)
    assessment_type: AssessmentType = AssessmentType.DIAGNOSTIC
    scope: AssessmentScope = AssessmentScope.ENTIRE_SYLLABUS
    difficulty: Difficulty = Difficulty.MEDIUM
    question_count: int = Field(default=10, ge=1, le=200)
    time_limit_minutes: int | None = Field(default=None, ge=1)
    topic_ids: list[uuid.UUID] | None = None


class AssessmentSubmitRequest(BaseModel):
    responses_payload: list[dict[str, Any]] | dict[str, Any]


class AssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    title: str
    assessment_type: AssessmentType
    scope: AssessmentScope
    difficulty: Difficulty
    status: AssessmentStatus
    question_count: int
    total_marks: float
    scored_marks: float | None = None
    percentage: float | None = None
    time_limit_minutes: int | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    questions_payload: list[Any] | dict[str, Any] | None = None
    responses_payload: list[Any] | dict[str, Any] | None = None
    evaluation_payload: dict[str, Any] | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class AssessmentListResponse(BaseModel):
    total: int
    assessments: list[AssessmentResponse]