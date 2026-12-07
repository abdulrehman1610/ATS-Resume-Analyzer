"""100-point explainable ATS rubric scorer driven by config/weights.yaml."""

from __future__ import annotations

from app.core.config import WeightsConfig, get_weights_config
from app.extraction.titles import compute_title_similarity
from app.models.schemas import (
    ATSFormatReport,
    EducationBreakdown,
    ExperienceBreakdown,
    FormatBreakdown,
    JDRequirements,
    MatchResult,
    ResumeEntities,
    ScoreBreakdown,
    SemanticBreakdown,
    SkillsBreakdown,
)


def _build_semantic_note(embedding_cos: float, lexical_cos: float) -> str:
    if embedding_cos >= 0.72 and lexical_cos >= 0.50:
        return "Strong semantic and keyword alignment across experience and project bullets."
    if embedding_cos >= 0.65:
        return "Solid conceptual alignment with the JD; adding exact domain keywords can raise lexical overlap."
    if lexical_cos >= 0.50:
        return "Good keyword overlap; expand bullet context and outcomes to improve semantic relevance."
    return "Low overall content alignment with the job description — tailor experience and project descriptions."


def _score_education(
    entities: ResumeEntities,
    jd: JDRequirements,
    max_points: int,
) -> EducationBreakdown:
    req_rank = jd.required_degree_rank
    found_rank = entities.highest_degree_rank

    if req_rank <= 0:
        pts = max_points
        req_label = "No specific degree required in JD"
    elif found_rank >= req_rank:
        pts = max_points
        req_label = jd.required_degree or "Degree requirement met"
    elif found_rank == req_rank - 1 and found_rank > 0:
        pts = round(max_points * 0.6)
        req_label = jd.required_degree or "Higher degree preferred in JD"
    elif found_rank > 0:
        pts = round(max_points * 0.2)
        req_label = jd.required_degree or "Higher degree required in JD"
    else:
        pts = 0
        req_label = jd.required_degree or "Degree required in JD"

    return EducationBreakdown(
        score=min(max_points, max(0, pts)),
        max=max_points,
        degree_found=entities.highest_degree or "No degree detected",
        degree_required=req_label,
    )


def compute_score(
    entities: ResumeEntities,
    jd: JDRequirements,
    match_result: MatchResult,
    ats_report: ATSFormatReport,
    weights: WeightsConfig | None = None,
) -> tuple[int, ScoreBreakdown]:
    """Compute the 100-point explainable ATS score and full 5-component breakdown."""
    cfg = weights or get_weights_config()
    rubric = cfg.rubric
    exp_cfg = cfg.experience_matching

    # 1. Skill Coverage (default 35 pts)
    cov = match_result.skill_coverage
    skills_score = min(rubric.skills, max(0, round(cov.weighted_coverage * rubric.skills)))
    skills_bd = SkillsBreakdown(
        score=skills_score,
        max=rubric.skills,
        matched=list(cov.matched),
        partial=list(cov.partial),
        missing_required=list(cov.missing_required),
        missing_preferred=list(cov.missing_preferred),
    )

    # 2. Semantic + Lexical Relevance (default 25 pts)
    semantic_score = min(
        rubric.semantic,
        max(0, round(match_result.hybrid_relevance * rubric.semantic)),
    )
    semantic_bd = SemanticBreakdown(
        score=semantic_score,
        max=rubric.semantic,
        lexical_cosine=round(match_result.lexical.combined_lexical, 3),
        embedding_cosine=round(match_result.semantic.raw_cosine, 3),
        note=_build_semantic_note(
            match_result.semantic.raw_cosine,
            match_result.lexical.combined_lexical,
        ),
    )

    # 3. Experience & Title Fit (default 15 pts = 10 years + 5 title)
    if jd.years_required <= 0.0:
        years_pts = float(exp_cfg.years_points)
    else:
        ratio = min(1.0, max(0.0, entities.years_of_experience / jd.years_required))
        years_pts = ratio * exp_cfg.years_points

    title_sim, title_label = compute_title_similarity(entities.titles, jd.target_title)
    title_pts = title_sim * exp_cfg.title_points
    experience_score = min(rubric.experience, max(0, round(years_pts + title_pts)))

    experience_bd = ExperienceBreakdown(
        score=experience_score,
        max=rubric.experience,
        years_found=entities.years_of_experience,
        years_required=jd.years_required,
        seniority_tier=jd.seniority_tier,
        title_fit=title_label,
    )

    # 4. Education Fit (default 5 pts)
    education_bd = _score_education(entities, jd, max_points=rubric.education)

    # 5. ATS Format Compliance (default 20 pts)
    if ats_report.max > 0 and rubric.format != ats_report.max:
        format_score = round((ats_report.score / ats_report.max) * rubric.format)
    else:
        format_score = ats_report.score
    format_score = min(rubric.format, max(0, format_score))

    format_bd = FormatBreakdown(
        score=format_score,
        max=rubric.format,
        issues=list(ats_report.issues),
    )

    breakdown = ScoreBreakdown(
        skills=skills_bd,
        semantic=semantic_bd,
        experience=experience_bd,
        education=education_bd,
        format=format_bd,
    )

    overall_score = min(
        100,
        max(
            0,
            skills_bd.score
            + semantic_bd.score
            + experience_bd.score
            + education_bd.score
            + format_bd.score,
        ),
    )

    return overall_score, breakdown
