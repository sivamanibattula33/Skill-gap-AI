"""
SkillGap AI - FastAPI application entry.
- Load embedding (and optionally spaCy) model at startup so first request is fast.
- Async DB and Redis can be wired here for persistence (analysis history).
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as analysis_router
from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML models once at startup. Avoid reload on every request."""
    from app.ml.embedding_engine import get_model
    from app.ml.skill_extractor import get_nlp
    get_model()
    get_nlp()
    yield
    # Optional: cleanup thread pool, Redis, etc.


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description="AI-powered resume and job-readiness analyzer",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(analysis_router, prefix=settings.api_prefix)
    return app


app = create_app()


@app.get("/health")
def health():
    return {"status": "ok", "app": get_settings().app_name}
