"""
Pydantic schemas for API request/response and internal data.
JSON-structured response format for analysis and roadmap.
"""
from typing import Any

from pydantic import BaseModel, Field


# ----- Request -----


class AnalysisRequest(BaseModel):
    """Input: target role and optional job description text (or we fetch/store by role)."""

    target_role: str = Field(..., min_length=1, max_length=256, description="Job title or role")
    job_description: str | None = Field(None, max_length=50_000, description="Optional full JD text; if omitted, use stored/fetched by role")


# ----- Response: structured analysis -----


class SkillMatch(BaseModel):
    """One skill: name, match status, similarity score if applicable."""

    skill: str
    match_status: str = Field(..., description="matched | gap | bonus")
    similarity: float | None = None
    source: str = Field(..., description="resume | job | both")


class GapItem(BaseModel):
    """A single gap: missing skill or under-level."""

    skill: str
    importance: float = Field(..., ge=0, le=1)
    suggestion: str | None = None


class RoadmapItem(BaseModel):
    """One item in the 30-day improvement roadmap."""

    day_range: str = Field(..., description="e.g. 'Day 1-7'")
    focus_area: str
    actions: list[str]
    success_metric: str | None = None


class AnalysisResponse(BaseModel):
    """Full analysis result: score, skills, gaps, roadmap, metadata."""

    readiness_score: float = Field(..., ge=0, le=100, description="Market-aware readiness 0-100")
    target_role: str
    skill_matches: list[SkillMatch] = Field(default_factory=list)
    gaps: list[GapItem] = Field(default_factory=list)
    roadmap: list[RoadmapItem] = Field(default_factory=list)
    resume_skills_count: int = 0
    job_skills_count: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "readiness_score": 72.5,
                "target_role": "Senior Data Engineer",
                "skill_matches": [
                    {"skill": "Python", "match_status": "matched", "similarity": 0.92, "source": "both"}
                ],
                "gaps": [{"skill": "Apache Kafka", "importance": 0.8, "suggestion": "Take a Kafka fundamentals course"}],
                "roadmap": [
                    {"day_range": "Day 1-7", "focus_area": "Kafka", "actions": ["Complete Kafka 101"], "success_metric": "Build a producer/consumer"}
                ],
                "resume_skills_count": 15,
                "job_skills_count": 20,
                "metadata": {"model": "all-MiniLM-L6-v2", "cached_job_embedding": True},
            }
        }
