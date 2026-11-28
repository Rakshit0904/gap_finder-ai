from datetime import datetime
from enum import Enum
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict, Field


class DocumentType(str, Enum):
    SYLLABUS = "syllabus"
    NOTES = "notes"
    TEXTBOOK = "textbook"
    PAST_PAPER = "past_paper"
    OTHER = "other"


class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentCreateRequest(BaseModel):
    subject_id: uuid.UUID
    title: str = Field(..., min_length=1, max_length=255)
    file_name: str = Field(..., min_length=1, max_length=255)
    file_path: str = Field(..., min_length=1)
    file_size_bytes: int = Field(..., ge=0)
    mime_type: str = Field(..., min_length=1, max_length=100)
    document_type: DocumentType = DocumentType.OTHER
    extra_metadata: dict[str, Any] | None = None


class DocumentUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    document_type: DocumentType | None = None
    status: DocumentStatus | None = None
    page_count: int | None = Field(default=None, ge=0)
    chunk_count: int | None = Field(default=None, ge=0)
    error_message: str | None = None
    extra_metadata: dict[str, Any] | None = None


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    subject_id: uuid.UUID
    title: str
    file_name: str
    file_path: str
    file_size_bytes: int
    mime_type: str
    document_type: DocumentType
    status: DocumentStatus
    page_count: int | None = None
    chunk_count: int
    error_message: str | None = None
    extra_metadata: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    total: int
    documents: list[DocumentResponse]