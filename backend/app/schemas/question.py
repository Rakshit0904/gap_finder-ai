from datetime import datetime
from enum import Enum
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict, Field


class QuestionType(str, Enum):
    MCQ = "mcq"
    MULTIPLE_SELECT = "multiple_select"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    LONG_ANSWER = "long_answer"
    NUMERICAL = "numerical"


class QuestionSource(str, Enum):
    AI_GENERATED = "ai_generated"
    PAST_PAPER = "past_paper"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    PRO = "pro"


class QuestionCreateRequest(BaseModel):
    subject_id: uuid.UUID
    topic_id: uuid.UUID | None = None
    question_type: QuestionType = QuestionType.MCQ
    difficulty: Difficulty = Difficulty.MEDIUM
    source: QuestionSource = QuestionSource.AI_GENERATED
    prompt: str = Field(..., min_length=1)
    options: dict[str, Any] | list[Any] | None = None
    correct_answer: str | None = None
    explanation: str | None = None
    max_marks: int = Field(default=1, ge=1)
    source_context: str | None = None


class QuestionUpdateRequest(BaseModel):
    topic_id: uuid.UUID | None = None
    question_type: QuestionType | None = None
    difficulty: Difficulty | None = None
    source: QuestionSource | None = None
    prompt: str | None = Field(default=None, min_length=1)
    options: dict[str, Any] | list[Any] | None = None
    correct_answer: str | None = None
    explanation: str | None = None
    max_marks: int | None = Field(default=None, ge=1)
    source_context: str | None = None


class QuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    topic_id: uuid.UUID | None = None
    question_type: QuestionType
    difficulty: Difficulty
    source: QuestionSource
    prompt: str
    options: dict[str, Any] | list[Any] | None = None
    correct_answer: str | None = None
    explanation: str | None = None
    max_marks: int
    source_context: str | None = None
    created_at: datetime
    updated_at: datetime


class QuestionListResponse(BaseModel):
    total: int
    questions: list[QuestionResponse]