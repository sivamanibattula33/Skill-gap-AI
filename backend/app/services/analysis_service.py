"""
Orchestrates full analysis: parse resume -> extract skills -> embed -> similarity -> score -> roadmap.
Runs CPU-bound ML in thread pool to avoid blocking async event loop; caches job embeddings in Redis.
"""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

from app.config import get_settings
from app.ml.embedding_engine import encode, get_model
from app.ml.resume_parser import extract_text_from_pdf
from app.ml.roadmap_generator import generate_roadmap
from app.ml.scoring_engine import build_skill_matches, compute_readiness_score
from app.ml.skill_extractor import extract_skills
from app.models.schemas import AnalysisRequest, AnalysisResponse, GapItem, SkillMatch

# Thread pool for CPU-bound ML so we don't block async
_executor = ThreadPoolExecutor(max_workers=2)


def _text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _run_sync_analysis(
    resume_path_or_bytes: str | bytes,
    target_role: str,
    job_description_text: Optional[str],
    cached_job_data: Optional[dict],
) -> dict:
    """
    Synchronous analysis (run in thread). Returns dict suitable for AnalysisResponse.
    If cached_job_data is provided (keys: job_skills, embedding), use it to avoid re-embedding job skills.
    """
    import numpy as np

    # 1) Resume text
    if isinstance(resume_path_or_bytes, bytes):
        from io import BytesIO
        resume_text = extract_text_from_pdf(BytesIO(resume_path_or_bytes))
    else:
        resume_text = extract_text_from_pdf(resume_path_or_bytes)

    resume_text_hash = _text_hash(resume_text)

    # 2) Job skills and job embedding: from cache or extract + encode
    if cached_job_data and isinstance(cached_job_data.get("embedding"), list) and cached_job_data.get("job_skills"):
        job_skills = cached_job_data["job_skills"]
        job_emb = np.array(cached_job_data["embedding"], dtype=np.float32)
    else:
        job_text = job_description_text or f"Role: {target_role}. Requirements: general skills for {target_role}."
        job_skills = list(extract_skills(job_text))
        if not job_skills:
            job_skills = [target_role.replace(" ", "_").lower()]
        job_emb = encode(job_skills)

    # 3) Resume skills and embedding
    resume_skills = list(extract_skills(resume_text))
    resume_emb = encode(resume_skills) if resume_skills else np.zeros((0, job_emb.shape[1]), dtype=np.float32)

    # 4) Skill matches and score
    skill_matches = build_skill_matches(resume_skills, job_skills, resume_emb, job_emb)
    job_skills_count = len(job_skills)
    resume_skills_count = len(resume_skills)
    readiness_score = compute_readiness_score(skill_matches, job_skills_count, resume_skills_count)

    # 5) Gaps = job skills not matched
    gaps = [
        GapItem(skill=m.skill, importance=0.7, suggestion=f"Learn or gain experience in {m.skill}")
        for m in skill_matches if m.match_status == "gap"
    ]

    # 6) Roadmap
    roadmap = generate_roadmap(gaps, target_role)

    job_embedding_for_cache = job_emb.tolist() if job_emb.size else []
    used_cache = bool(cached_job_data)

    return {
        "readiness_score": readiness_score,
        "target_role": target_role,
        "skill_matches": [m.model_dump() for m in skill_matches],
        "gaps": [g.model_dump() for g in gaps],
        "roadmap": [r.model_dump() for r in roadmap],
        "resume_skills_count": resume_skills_count,
        "job_skills_count": job_skills_count,
        "metadata": {
            "model": get_settings().embedding_model_name,
            "resume_text_hash": resume_text_hash,
            "cached_job_embedding": used_cache,
        },
        "_job_embedding_cache": {"job_skills": job_skills, "embedding": job_embedding_for_cache},
    }


async def run_analysis(
    resume_path_or_bytes: str | bytes,
    request: AnalysisRequest,
) -> AnalysisResponse:
    """
    Async entry: run _run_sync_analysis in thread pool, handle Redis cache for job embeddings.
    """
    import asyncio

    loop = asyncio.get_event_loop()
    job_text = request.job_description or f"role:{request.target_role}"
    cache_key = f"job_emb:{_text_hash(job_text)}"
    cached_job_data = None
    try:
        from app.services.cache_service import get_json, set_json
        cached_job_data = await get_json(cache_key)
    except Exception:
        pass

    def run():
        return _run_sync_analysis(
            resume_path_or_bytes,
            request.target_role,
            request.job_description,
            cached_job_data,
        )

    result = await loop.run_in_executor(_executor, run)

    try:
        from app.services.cache_service import set_json
        await set_json(cache_key, result["_job_embedding_cache"])
    except Exception:
        pass

    result["metadata"]["cached_job_embedding"] = bool(cached_job_data)
    del result["_job_embedding_cache"]
    return AnalysisResponse(**result)
