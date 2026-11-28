# app/models/analysis.py
from datetime import datetime
import uuid
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin 


class Analysis(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "analysis"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    assessment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("assessments.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    overall_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    readiness_level: Mapped[str] = mapped_column(String(50), default="needs_work", nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    weak_topic_ids: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    strong_topic_ids: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    gap_breakdown: Mapped[dict | list | None] = mapped_column(JSONB, nullable=True)
    recommendations: Mapped[list | dict | None] = mapped_column(JSONB, nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    analyzed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)