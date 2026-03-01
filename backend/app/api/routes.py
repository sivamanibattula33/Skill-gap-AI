"""
Analysis API: upload resume PDF + target role (and optional JD) -> analysis result.
Async processing; file size and type validated.
"""
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import get_settings
from app.models.schemas import AnalysisRequest, AnalysisResponse
from app.services.analysis_service import run_analysis
from app.utils.exceptions import ResumeParseError, SkillGapError

router = APIRouter(prefix="/analysis", tags=["analysis"])
settings = get_settings()
MAX_BYTES = settings.max_upload_size_mb * 1024 * 1024


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    target_role: str = Form(..., min_length=1, max_length=256),
    job_description: str | None = Form(None),
    file: UploadFile = File(...),
) -> AnalysisResponse:
    """
    Upload a resume PDF and get readiness score, skill matches, gaps, and 30-day roadmap.
    """
    if file.content_type not in (settings.allowed_pdf_content_types or ["application/pdf"]):
        raise HTTPException(400, "Only PDF files are allowed")
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(400, f"File too large (max {settings.max_upload_size_mb} MB)")
    if not content:
        raise HTTPException(400, "Empty file")

    request = AnalysisRequest(target_role=target_role.strip(), job_description=job_description.strip() or None)
    try:
        result = await run_analysis(content, request)
    except ResumeParseError as e:
        raise HTTPException(422, e.message)
    except SkillGapError as e:
        raise HTTPException(500, e.message)
    except Exception as e:
        raise HTTPException(500, f"Analysis failed: {e}")
    return result
