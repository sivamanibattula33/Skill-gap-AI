"""
Custom exceptions for clean error handling.
Enables consistent API error responses and logging.
"""


class SkillGapError(Exception):
    """Base exception for SkillGap AI."""

    def __init__(self, message: str, code: str = "SKILLGAP_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


class ResumeParseError(SkillGapError):
    """Resume PDF could not be parsed or is invalid."""

    def __init__(self, message: str = "Failed to parse resume PDF"):
        super().__init__(message, "RESUME_PARSE_ERROR")


class EmbeddingError(SkillGapError):
    """Embedding generation failed."""

    def __init__(self, message: str = "Embedding generation failed"):
        super().__init__(message, "EMBEDDING_ERROR")


class SkillExtractionError(SkillGapError):
    """Skill extraction from text failed."""

    def __init__(self, message: str = "Skill extraction failed"):
        super().__init__(message, "SKILL_EXTRACTION_ERROR")


class CacheError(SkillGapError):
    """Redis/cache operation failed (non-fatal in many flows)."""

    def __init__(self, message: str = "Cache operation failed"):
        super().__init__(message, "CACHE_ERROR")
