"""REST endpoints: /health, /api/v1/parse, /api/v1/analyze, /api/v1/rank."""

from __future__ import annotations

import re

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.ats.checker import check_ats_format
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
from app.matching.coverage import run_hybrid_matching
from app.models.schemas import (
    ATSFormatReport,
    AnalyzeResponse,
    HealthResponse,
    JDRequirements,
    ParsedDocument,
    ParseResponse,
    RankCandidateBreakdown,
    RankCandidateItem,
    RankResponse,
    ResumeEntities,
    ResumePreview,
    ResumePreviewBullet,
    ResumePreviewEducation,
    ResumePreviewExperience,
    ResumePreviewHeaderNote,
    ResumePreviewSkill,
    ScoreBreakdown,
    SectionDetectionResult,
)
from app.parsing.layout import parse_document
from app.scoring.scorer import compute_score
from app.sections.detector import detect_sections
from app.suggestions.llm_rewriter import rewrite_weak_bullets
from app.suggestions.rules import find_weak_bullets, generate_rule_suggestions

router = APIRouter()

_ALLOWED_EXTENSIONS = (".pdf", ".docx")
_MAX_BATCH_RESUMES = 25
_YEAR_RANGE_RE = re.compile(r"(?:19|20)\d{2}(?:\s*[-–—]\s*(?:present|current|(?:19|20)\d{2}))?", re.IGNORECASE)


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


def _build_resume_preview(
    parsed: ParsedDocument,
    sections: SectionDetectionResult,
    entities: ResumeEntities,
    breakdown: ScoreBreakdown,
    ats_report: ATSFormatReport,
) -> ResumePreview:
    """Assemble structured ResumePreview matching frontend PaperResumeSheet.jsx."""
    header_lines = [ln.strip() for ln in sections.header_block.splitlines() if ln.strip()]
    candidate_name = "Candidate Resume"
    for line in header_lines[:2]:
        if "@" not in line and "http" not in line.lower() and len(line.split()) <= 5:
            candidate_name = line
            break

    headline = entities.most_recent_title or (
        header_lines[1] if len(header_lines) > 1 and "@" not in header_lines[1] else "Applicant Profile"
    )
    location = parsed.filename

    # Highlight header-trapped contact penalty directly on PaperResumeSheet
    header_note: ResumePreviewHeaderNote | None = None
    for issue in ats_report.issues:
        if issue.rule_id == "header_footer_contact":
            header_note = ResumePreviewHeaderNote(
                penalty=f"-{issue.penalty}",
                label=issue.rule,
            )
            break

    summary_sec = sections.sections.get("summary")
    summary_text = (
        summary_sec.text.strip()[:420]
        if summary_sec and summary_sec.text.strip()
        else f"Parsed {parsed.word_count} words across {parsed.page_count} page(s) ({parsed.file_type.upper()})."
    )

    matched_lower = {s.lower() for s in breakdown.skills.matched}
    preview_skills = [
        ResumePreviewSkill(name=skill, matched=(skill.lower() in matched_lower))
        for skill in entities.skills[:24]
    ]

    weak_map = {
        bullet.lower(): (
            "Weak verb — strengthen starter"
            if "weak_verb" in reasons
            else "Add verified outcome/scope"
        )
        for _, bullet, reasons in find_weak_bullets(sections, max_items=6)
    }

    preview_experience: list[ResumePreviewExperience] = []
    for entry in entities.experience_entries[:4]:
        preview_bullets = [
            ResumePreviewBullet(text=b, annotation=weak_map.get(b.lower()))
            for b in entry.bullets[:4]
        ]
        preview_experience.append(
            ResumePreviewExperience(
                title=entry.title or "Experience Role",
                company=entry.company or "Organization",
                dates=entry.raw_date_range,
                bullets=preview_bullets,
            )
        )

    if not preview_experience:
        exp_sec = sections.sections.get("experience")
        if exp_sec and exp_sec.bullets:
            preview_experience.append(
                ResumePreviewExperience(
                    title=entities.most_recent_title or "Experience",
                    company="",
                    dates="",
                    bullets=[
                        ResumePreviewBullet(text=b, annotation=weak_map.get(b.lower()))
                        for b in exp_sec.bullets[:4]
                    ],
                )
            )

    # Education preview object
    if entities.education_entries:
        top_edu = entities.education_entries[0]
        year_match = _YEAR_RANGE_RE.search(top_edu.raw_text)
        year_str = year_match.group(0) if year_match else ""
        inst_parts = re.split(r"\s+(?:—|–|-|\||·)\s+", top_edu.raw_text)
        institution = inst_parts[1].strip() if len(inst_parts) > 1 else top_edu.raw_text
        if year_str:
            institution = institution.replace(f"({year_str})", "").replace(year_str, "").strip(" -–—|,()")
        preview_edu = ResumePreviewEducation(
            degree=entities.highest_degree or top_edu.degree_level,
            institution=institution,
            year=year_str,
        )
    else:
        preview_edu = ResumePreviewEducation(
            degree=entities.highest_degree or "No degree detected",
            institution="",
            year="",
        )

    return ResumePreview(
        candidateName=candidate_name,
        headline=headline,
        location=location,
        headerNote=header_note,
        summary=summary_text,
        skills=preview_skills,
        experience=preview_experience,
        education=preview_edu,
    )


def _run_full_analysis_pipeline(
    data: bytes,
    filename: str,
    job_description: str,
    include_rewrites: bool = True,
) -> AnalyzeResponse:
    """Execute Stages 1-7 end-to-end and return a typed AnalyzeResponse."""
    parse_result = _run_parse_pipeline(data, filename, job_description=job_description)
    parsed = parse_result.parsed
    sections = parse_result.sections
    entities = parse_result.entities
    jd: JDRequirements = parse_result.jd or analyze_job_description(job_description)

    match_result = run_hybrid_matching(
        sections=sections,
        raw_text=parsed.raw_text,
        resume_skills=entities.skills,
        jd=jd,
        jd_text=job_description,
    )
    ats_report = check_ats_format(parsed, sections, entities=entities, jd=jd)
    overall_score, breakdown = compute_score(entities, jd, match_result, ats_report)
    suggestions, warnings = generate_rule_suggestions(sections, breakdown, ats_report, jd)

    rewrites = (
        rewrite_weak_bullets(
            sections=sections,
            resume_skills=entities.skills,
            target_title=jd.target_title,
        )
        if include_rewrites
        else []
    )

    preview = _build_resume_preview(parsed, sections, entities, breakdown, ats_report)

    return AnalyzeResponse(
        overall_score=overall_score,
        breakdown=breakdown,
        suggestions=suggestions,
        warnings=warnings,
        rewrites=rewrites,
        resume_preview=preview,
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


@router.post("/api/v1/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
async def analyze_resume_endpoint(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    include_rewrites: bool = Form(default=True),
) -> AnalyzeResponse:
    """Run the full 7-stage explainable ATS analysis pipeline on a single resume + JD."""
    jd_clean = job_description.strip()
    if len(jd_clean) < 20:
        await resume.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a job description with at least 20 characters.",
        )

    data, filename = await _read_validated_resume(resume)
    return _run_full_analysis_pipeline(
        data=data,
        filename=filename,
        job_description=jd_clean,
        include_rewrites=include_rewrites,
    )


@router.post("/api/v1/rank", response_model=RankResponse, tags=["Ranking"])
async def rank_resumes_endpoint(
    resumes: list[UploadFile] = File(...),
    job_description: str = Form(...),
) -> RankResponse:
    """Batch-score and rank multiple PDF/DOCX resumes in memory against one job description."""
    jd_clean = job_description.strip()
    if len(jd_clean) < 20:
        for upload in resumes:
            await upload.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a job description with at least 20 characters.",
        )

    if not resumes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload at least one PDF or DOCX resume to rank.",
        )

    if len(resumes) > _MAX_BATCH_RESUMES:
        for upload in resumes:
            await upload.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Batch limit exceeded: upload at most {_MAX_BATCH_RESUMES} resumes at once.",
        )

    # Read and validate all files in memory first so partial errors fail fast
    validated_files: list[tuple[bytes, str]] = []
    for upload in resumes:
        validated_files.append(await _read_validated_resume(upload))

    jd = analyze_job_description(jd_clean)
    required_total = len(jd.required_skills)

    scored_rows: list[RankCandidateItem] = []
    for data, filename in validated_files:
        analysis = _run_full_analysis_pipeline(
            data=data,
            filename=filename,
            job_description=jd_clean,
            include_rewrites=False,
        )
        bd = analysis.breakdown
        missing_req = bd.skills.missing_required
        required_matched = max(0, required_total - len(missing_req))

        top_gap = (
            f"Missing required: {', '.join(missing_req[:2])}"
            if missing_req
            else "No required skill gaps"
        )
        format_issues_count = len(bd.format.issues)
        format_summary = (
            "Clean single-column layout"
            if format_issues_count == 0
            else f"{format_issues_count} issue(s): {bd.format.issues[0].rule}"
        )
        top_fix = (
            f"+{analysis.suggestions[0].points_recoverable} pts — {analysis.suggestions[0].text}"
            if analysis.suggestions
            else "Strong ATS alignment across all criteria"
        )

        scored_rows.append(
            RankCandidateItem(
                rank=0,
                fileName=filename,
                score=analysis.overall_score,
                requiredMatched=required_matched,
                requiredTotal=required_total,
                topGap=top_gap,
                formatIssues=format_issues_count,
                formatSummary=format_summary,
                breakdown=RankCandidateBreakdown(
                    skills=bd.skills.score,
                    semantic=bd.semantic.score,
                    experience=bd.experience.score,
                    education=bd.education.score,
                    format=bd.format.score,
                ),
                topFix=top_fix,
            )
        )

    scored_rows.sort(
        key=lambda item: (-item.score, -item.requiredMatched, item.fileName.lower())
    )
    ranked = [
        item.model_copy(update={"rank": idx})
        for idx, item in enumerate(scored_rows, start=1)
    ]

    return RankResponse(mode="api", candidates=ranked)
