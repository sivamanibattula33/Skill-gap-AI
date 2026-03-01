"""
SQLAlchemy ORM models for PostgreSQL.
- AnalysisResult: stores analysis runs (resume + job + score + gaps).
- JobDescription: stores job text/role for reuse and embedding cache key.
"""
from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Index, String, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Declarative base for all models."""
    type_annotation_map = {
        dict[str, Any]: JSON,
    }


class JobDescription(Base):
    """Stored job description for a role. Used for caching embeddings."""

    __tablename__ = "job_descriptions"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    role: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    analyses: Mapped[list["AnalysisResult"]] = relationship("AnalysisResult", back_populates="job")

    __table_args__ = (Index("ix_job_role_created", "role", "created_at"),)


class AnalysisResult(Base):
    """Single analysis run: one resume vs one job description."""

    __tablename__ = "analysis_results"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    job_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("job_descriptions.id"), nullable=True, index=True)
    resume_text_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # for idempotency/debug
    target_role: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    readiness_score: Mapped[float] = mapped_column(Float, nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)  # full AnalysisResponse as JSON
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    job: Mapped[JobDescription | None] = relationship("JobDescription", back_populates="analyses")
