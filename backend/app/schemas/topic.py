from datetime import datetime
from enum import Enum
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict, Field


class TopicType(str, Enum):
    UNIT = "unit"
    CHAPTER = "chapter"
    TOPIC = "topic"
    SUBTOPIC = "subtopic"
    CONCEPT = "concept"


class TopicCreateRequest(BaseModel):
    subject_id: uuid.UUID
    parent_topic_id: uuid.UUID | None = None
    source_document_id: uuid.UUID | None = None
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    topic_type: TopicType = TopicType.TOPIC
    order_index: int = Field(default=0, ge=0)
    estimated_hours: float | None = Field(default=None, ge=0.0)
    extra_metadata: dict[str, Any] | None = None


class TopicUpdateRequest(BaseModel):
    parent_topic_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    topic_type: TopicType | None = None
    order_index: int | None = Field(default=None, ge=0)
    estimated_hours: float | None = Field(default=None, ge=0.0)
    extra_metadata: dict[str, Any] | None = None


class TopicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    parent_topic_id: uuid.UUID | None = None
    source_document_id: uuid.UUID | None = None
    title: str
    description: str | None = None
    topic_type: TopicType
    order_index: int
    estimated_hours: float | None = None
    extra_metadata: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class TopicListResponse(BaseModel):
    total: int
    topics: list[TopicResponse]