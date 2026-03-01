"""
SkillGap AI - Central configuration.
Loads from environment; defaults suitable for local/Docker.
"""
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings. Override via env vars or .env."""

    # App
    app_name: str = "SkillGap AI"
    debug: bool = False

    # API
    api_prefix: str = "/api/v1"

    # Database
    database_url: str = "postgresql+asyncpg://skillgap:skillgap@localhost:5432/skillgap"
    database_echo: bool = False

    # Redis (caching job embeddings, sessions)
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 86400  # 24h for job embeddings

    # ML
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    spacy_model_name: str = "en_core_web_sm"
    max_embedding_batch_size: int = 32
    huggingface_api_key: Optional[str] = None
    hf_llm_model_name: str = "meta-llama/Meta-Llama-3-8B-Instruct" 

    # File upload
    max_upload_size_mb: int = 10
    allowed_pdf_content_types: list[str] = ["application/pdf"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
