"""REST endpoints: /health, /api/v1/parse, /api/v1/analyze, /api/v1/rank."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import (
    get_active_embedding_model,
    get_env_settings,
    get_weights_config,
)
from app.extraction.education import extract_education
from app.extraction.experience import extract_experience
from app.extraction.jd import analyze_job_description
from app.extraction.skills import extract_skills
from app.extraction.titles import extract_titles
from app.models.schemas import (
    HealthResponse,
    ParseResponse,
    ResumeEntities,
)
from app.parsing.layout import parse_document
from app.sections.detector import detect_sections

router = APIRouter()

_ALLOWED_EXTENSIONS = (".pdf", ".docx")


async def _read_validated_resume(upload: UploadFile) -> tuple[bytes, str]:
    """Validate uploaded file extension and <= MAX_UPLOAD_MB size strictly in memory."""
    filename = (upload.filename or "").strip()
    if not filename or not filename.lower().endswith(_ALLOWED_EXTENSIONS):
        await upload.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload a PDF or DOCX resume.",
        )

    env = get_env_settings()
    try:
        # Read at most max_upload_bytes + 1 so oversized payloads fail without buffering unbounded RAM
        data = await upload.read(env.max_upload_bytes + 1)
    finally:
        await upload.close()

    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded resume file is empty.",
        )

    if len(data) > env.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File exceeds the {env.max_upload_mb} MB upload limit.",
        )

    return data, filename


def _run_parse_pipeline(
    data: bytes,
    filename: str,
    job_description: str = "",
) -> ParseResponse:
    """Run Stages 1-3 (Parsing, Section Detection, Resume & optional JD Extraction)."""
    try:
        parsed = parse_document(data, filename=filename)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    sections = detect_sections(parsed)
    skills, aliases_matched = extract_skills(parsed.raw_text)
    years, exp_entries, date_styles = extract_experience(sections)
    titles, most_recent_title = extract_titles(sections, exp_entries)
    edu_entries, highest_degree, highest_degree_rank = extract_education(
        sections,
        fallback_text=parsed.raw_text,
    )

    entities = ResumeEntities(
        skills=skills,
        skill_aliases_matched=aliases_matched,
        titles=titles,
        most_recent_title=most_recent_title,
        years_of_experience=years,
        experience_entries=exp_entries,
        date_styles_used=date_styles,
        education_entries=edu_entries,
        highest_degree=highest_degree,
        highest_degree_rank=highest_degree_rank,
    )

    jd = analyze_job_description(job_description) if job_description.strip() else None

    return ParseResponse(
        parsed=parsed,
        sections=sections,
        entities=entities,
        jd=jd,
    )


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Return service readiness, active embedding model, and LLM provider status."""
    env = get_env_settings()
    weights = get_weights_config()
    provider, api_key, _ = env.get_active_llm()
    rubric = weights.rubric
    total = rubric.skills + rubric.semantic + rubric.format + rubric.experience + rubric.education

    return HealthResponse(
        status="ok",
        embedding_model=get_active_embedding_model(),
        llm_provider=provider,
        llm_configured=bool(provider and api_key),
        rubric_total=total,
    )


@router.post("/api/v1/parse", response_model=ParseResponse, tags=["Pipeline"])
async def parse_resume_endpoint(
    resume: UploadFile = File(...),
    job_description: str = Form(default=""),
) -> ParseResponse:
    """Parse an uploaded PDF/DOCX resume in memory and return text, layout, sections, and entities."""
    data, filename = await _read_validated_resume(resume)
    return _run_parse_pipeline(data, filename, job_description=job_description)
