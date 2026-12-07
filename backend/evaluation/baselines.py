"""Evaluation baselines: Baseline A (TF-IDF), Baseline B (BM25), and Embeddings-only."""

from __future__ import annotations

from app.ats.checker import check_ats_format
from app.extraction.education import extract_education
from app.extraction.experience import extract_experience
from app.extraction.jd import analyze_job_description
from app.extraction.skills import extract_skills
from app.extraction.titles import extract_titles
from app.matching.coverage import run_hybrid_matching
from app.matching.lexical import compute_bm25_normalized, compute_tfidf_cosine
from app.matching.semantic import EmbeddingBackend, compute_semantic_similarity
from app.models.schemas import ContactPresence, LayoutFlags, ParsedDocument, ResumeEntities
from app.scoring.scorer import compute_score
from app.sections.detector import detect_sections


def _parsed_from_text(resume_text: str, page_count: int = 1) -> ParsedDocument:
    lines = [ln.strip() for ln in resume_text.splitlines() if ln.strip()]
    return ParsedDocument(
        filename="eval_resume.pdf",
        file_type="pdf",
        raw_text=resume_text,
        lines=lines,
        page_count=page_count,
        word_count=len(resume_text.split()),
        layout=LayoutFlags(
            chars_per_page=float(len(resume_text)) / max(1, page_count),
            fonts_used=["Calibri"],
            contacts=ContactPresence(
                email_in_body="@" in resume_text,
                phone_in_body=True,
                linkedin_in_body="linkedin.com" in resume_text.lower(),
            ),
        ),
    )


def score_tfidf_baseline(resume_text: str, jd_text: str) -> float:
    """Baseline A: TF-IDF cosine similarity scaled to [0, 100]."""
    return round(compute_tfidf_cosine(resume_text, jd_text) * 100.0, 2)


def score_bm25_baseline(resume_text: str, jd_text: str) -> float:
    """Baseline B: Length-normalized BM25 similarity scaled to [0, 100]."""
    return round(compute_bm25_normalized(resume_text, jd_text) * 100.0, 2)


def score_embeddings_baseline(
    resume_text: str,
    jd_text: str,
    embedder: EmbeddingBackend | None = None,
) -> float:
    """Baseline C: Dense embeddings-only cosine similarity scaled to [0, 100]."""
    sections = detect_sections(resume_text)
    sem = compute_semantic_similarity(sections, resume_text, jd_text, embedder=embedder)
    return round(sem.normalized_semantic * 100.0, 2)


def score_hybrid_system(
    resume_text: str,
    jd_text: str,
    page_count: int = 1,
    embedder: EmbeddingBackend | None = None,
) -> float:
    """Hybrid (Ours): Full explainable 5-component weighted ATS rubric [0, 100]."""
    parsed = _parsed_from_text(resume_text, page_count=page_count)
    sections = detect_sections(parsed)
    skills, aliases = extract_skills(parsed.raw_text)
    years, exp_entries, date_styles = extract_experience(sections)
    titles, most_recent = extract_titles(sections, exp_entries)
    edu_entries, highest_deg, highest_rank = extract_education(sections, fallback_text=parsed.raw_text)

    entities = ResumeEntities(
        skills=skills,
        skill_aliases_matched=aliases,
        titles=titles,
        most_recent_title=most_recent,
        years_of_experience=years,
        experience_entries=exp_entries,
        date_styles_used=date_styles,
        education_entries=edu_entries,
        highest_degree=highest_deg,
        highest_degree_rank=highest_rank,
    )
    jd = analyze_job_description(jd_text)
    match_result = run_hybrid_matching(
        sections=sections,
        raw_text=parsed.raw_text,
        resume_skills=entities.skills,
        jd=jd,
        jd_text=jd_text,
        embedder=embedder,
    )
    ats_report = check_ats_format(parsed, sections, entities=entities, jd=jd)
    overall, _ = compute_score(entities, jd, match_result, ats_report)
    return float(overall)
