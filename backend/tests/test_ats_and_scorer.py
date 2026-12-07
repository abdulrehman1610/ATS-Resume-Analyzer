"""Unit tests for Stage 5 ATS format checker and Stage 6 weighted rubric scorer."""

from app.ats.checker import check_ats_format
from app.models.schemas import (
    ATSFormatReport,
    ContactPresence,
    DetectedSection,
    JDRequirements,
    LayoutFlags,
    LexicalMatchResult,
    MatchResult,
    ParsedDocument,
    ResumeEntities,
    SectionDetectionResult,
    SemanticMatchResult,
    SkillCoverageResult,
)
from app.scoring.scorer import compute_score


def _clean_parsed_and_sections() -> tuple[ParsedDocument, SectionDetectionResult]:
    parsed = ParsedDocument(
        filename="clean_cv.pdf",
        file_type="pdf",
        raw_text="Amina Tariq\namina@example.com | +92-300-1234567 | linkedin.com/in/amina",
        page_count=1,
        word_count=350,
        layout=LayoutFlags(
            fonts_used=["Calibri", "Arial"],
            chars_per_page=1800.0,
            contacts=ContactPresence(
                email_in_body=True,
                phone_in_body=True,
                linkedin_in_body=True,
            ),
        ),
    )
    sections = SectionDetectionResult(
        sections={
            "experience": DetectedSection(canonical_name="experience", raw_heading="EXPERIENCE", text="Data Analyst"),
            "education": DetectedSection(canonical_name="education", raw_heading="EDUCATION", text="BS CS"),
            "skills": DetectedSection(canonical_name="skills", raw_heading="SKILLS", text="Python, SQL"),
        },
        section_order=["experience", "education", "skills"],
        missing_core_sections=[],
        non_standard_headings=[],
    )
    return parsed, sections


def test_ats_checker_awards_full_20_for_clean_resume() -> None:
    parsed, sections = _clean_parsed_and_sections()
    report = check_ats_format(parsed, sections)

    assert report.score == 20
    assert report.max == 20
    assert report.issues == []
    assert report.warnings == []


def test_ats_checker_penalizes_multi_column_tables_and_header_contact() -> None:
    parsed, sections = _clean_parsed_and_sections()
    parsed.layout.is_multi_column = True
    parsed.layout.multi_column_pages = [1]
    parsed.layout.has_tables = True
    parsed.layout.table_count = 1
    parsed.layout.contacts.email_in_body = False
    parsed.layout.contacts.email_in_header_footer = True

    report = check_ats_format(parsed, sections)
    rule_ids = {issue.rule_id for issue in report.issues}

    assert {"multi_column", "tables_used", "header_footer_contact", "missing_contact_links"} <= rule_ids
    # 20 - 5 (multi_col) - 5 (tables) - 3 (header_contact) - 2 (missing_contact_links) = 5
    assert report.score == 5


def test_ats_checker_penalizes_scanned_pdf_and_floors_score_at_zero() -> None:
    parsed, sections = _clean_parsed_and_sections()
    parsed.layout.is_scanned = True
    parsed.layout.chars_per_page = 12.0
    parsed.layout.is_multi_column = True
    sections.missing_core_sections = ["experience", "education", "skills"]
    sections.non_standard_headings = ["My Journey"]

    report = check_ats_format(parsed, sections)
    rule_ids = [issue.rule_id for issue in report.issues]

    assert rule_ids[0] == "scanned_pdf"
    assert "missing_sections" in rule_ids
    # 20 - 15 - 5 - 3 = -3 -> floored strictly at 0
    assert report.score == 0
    assert any("Scanned" in w for w in report.warnings)


# ---------------------------------------------------------------------------
# Date Consistency, Font/Icon & Dynamic JD Page-Length Tests (Commit 20)
# ---------------------------------------------------------------------------
def test_ats_checker_flags_inconsistent_dates_and_unusual_fonts_icons() -> None:
    parsed, sections = _clean_parsed_and_sections()
    parsed.layout.unusual_font_count = 1
    parsed.layout.unusual_symbol_count = 10
    entities = ResumeEntities(date_styles_used=["month_year", "numeric_slash"])

    report = check_ats_format(parsed, sections, entities=entities)
    rule_ids = {issue.rule_id for issue in report.issues}

    assert "inconsistent_dates" in rule_ids
    assert "unusual_fonts_icons" in rule_ids
    # 20 - 2 (dates) - 2 (fonts/icons) = 16
    assert report.score == 16


def test_ats_checker_dynamic_page_limit_adapts_to_jd_years_and_tiers() -> None:
    parsed_2pg, sections = _clean_parsed_and_sections()
    parsed_2pg.page_count = 2

    # 2-year Junior JD -> max_pages = 1 -> 2-page resume triggers -2 pts
    jd_junior = JDRequirements(
        years_required=2.0,
        max_pages=1,
        seniority_tier="entry_junior",
        seniority_source="exact_years",
    )
    rep_junior = check_ats_format(parsed_2pg, sections, jd=jd_junior)
    assert any(i.rule_id == "page_length_exceeded" for i in rep_junior.issues)
    assert rep_junior.score == 18

    # 5-year Mid-Level JD -> max_pages = 2 -> same 2-page resume passes with 20/20!
    jd_mid = JDRequirements(
        years_required=5.0,
        max_pages=2,
        seniority_tier="mid_level",
        seniority_source="exact_years",
    )
    rep_mid = check_ats_format(parsed_2pg, sections, jd=jd_mid)
    assert rep_mid.issues == []
    assert rep_mid.score == 20

    # 3-page resume -> flagged on 5-year Mid-Level JD, passes on 10-year Principal JD!
    parsed_3pg = parsed_2pg.model_copy(update={"page_count": 3})
    rep_mid_3pg = check_ats_format(parsed_3pg, sections, jd=jd_mid)
    assert any(i.rule_id == "page_length_exceeded" for i in rep_mid_3pg.issues)
    assert rep_mid_3pg.score == 18

    jd_principal = JDRequirements(
        years_required=10.0,
        max_pages=3,
        seniority_tier="principal",
        seniority_source="tier_keyword",
    )
    rep_principal = check_ats_format(parsed_3pg, sections, jd=jd_principal)
    assert rep_principal.issues == []
    assert rep_principal.score == 20


# ---------------------------------------------------------------------------
# Config-Driven 100-Point Rubric Scorer Tests (Commit 21)
# ---------------------------------------------------------------------------
def test_scorer_computes_proportional_experience_and_exact_component_sum() -> None:
    entities = ResumeEntities(
        skills=["Python", "SQL", "Pandas", "scikit-learn", "PostgreSQL", "Tableau"],
        titles=["Data Analyst"],
        most_recent_title="Data Analyst",
        years_of_experience=1.5,
        highest_degree="BS Computer Science",
        highest_degree_rank=2,
    )
    jd = JDRequirements(
        target_title="Junior Data Scientist",
        required_skills=["Python", "SQL", "Pandas", "scikit-learn", "PostgreSQL", "Docker"],
        preferred_skills=["Tableau", "AWS"],
        all_skills=["Python", "SQL", "Pandas", "scikit-learn", "PostgreSQL", "Docker", "Tableau", "AWS"],
        years_required=2.0,
        max_pages=1,
        seniority_tier="entry_junior",
        seniority_source="exact_years",
        required_degree="BS Computer Science",
        required_degree_rank=2,
    )
    match_result = MatchResult(
        skill_coverage=SkillCoverageResult(
            matched=["Python", "SQL", "Pandas", "scikit-learn", "PostgreSQL", "Tableau"],
            missing_required=["Docker"],
            missing_preferred=["AWS"],
            required_coverage=5 / 6,
            preferred_coverage=0.5,
            weighted_coverage=round(0.75 * (5 / 6) + 0.25 * 0.5, 4),
        ),
        lexical=LexicalMatchResult(tfidf_cosine=0.60, bm25_normalized=0.64, combined_lexical=0.62),
        semantic=SemanticMatchResult(raw_cosine=0.76, normalized_semantic=0.76),
        hybrid_relevance=round(0.70 * 0.76 + 0.30 * 0.62, 4),
    )
    ats_report = ATSFormatReport(score=13, max=20, issues=[])

    overall, bd = compute_score(entities, jd, match_result, ats_report)

    assert bd.skills.score == 26
    assert bd.semantic.score == 18
    # 1.5 / 2.0 * 10 = 7.5 yrs pts + ~3.8 title pts -> 11 or 12
    assert 11 <= bd.experience.score <= 12
    assert bd.experience.years_found == 1.5
    assert bd.experience.years_required == 2.0
    assert bd.education.score == 5
    assert bd.format.score == 13
    assert overall == (
        bd.skills.score
        + bd.semantic.score
        + bd.experience.score
        + bd.education.score
        + bd.format.score
    )


def test_scorer_awards_100_for_perfect_candidate() -> None:
    entities = ResumeEntities(
        skills=["Python", "FastAPI", "Docker"],
        titles=["Backend Python Engineer"],
        most_recent_title="Backend Python Engineer",
        years_of_experience=4.0,
        highest_degree="MS Computer Science",
        highest_degree_rank=3,
    )
    jd = JDRequirements(
        target_title="Backend Python Engineer",
        required_skills=["Python", "FastAPI", "Docker"],
        years_required=3.0,
        max_pages=2,
        required_degree="BS Computer Science",
        required_degree_rank=2,
    )
    match_result = MatchResult(
        skill_coverage=SkillCoverageResult(
            matched=["Python", "FastAPI", "Docker"],
            required_coverage=1.0,
            preferred_coverage=1.0,
            weighted_coverage=1.0,
        ),
        lexical=LexicalMatchResult(tfidf_cosine=1.0, bm25_normalized=1.0, combined_lexical=1.0),
        semantic=SemanticMatchResult(raw_cosine=0.90, normalized_semantic=1.0),
        hybrid_relevance=1.0,
    )
    ats_report = ATSFormatReport(score=20, max=20, issues=[])

    overall, bd = compute_score(entities, jd, match_result, ats_report)

    assert overall == 100
    assert bd.skills.score == 35
    assert bd.semantic.score == 25
    assert bd.experience.score == 15
    assert bd.education.score == 5
    assert bd.format.score == 20


def test_scorer_handles_education_tiers_and_zero_degree_requirement() -> None:
    base_match = MatchResult(
        skill_coverage=SkillCoverageResult(weighted_coverage=1.0),
        lexical=LexicalMatchResult(combined_lexical=1.0),
        semantic=SemanticMatchResult(raw_cosine=0.85, normalized_semantic=1.0),
        hybrid_relevance=1.0,
    )
    ats_ok = ATSFormatReport(score=20, max=20)

    # One rank below (Associate=1 vs BS=2) -> 3/5
    _, bd_below = compute_score(
        ResumeEntities(highest_degree="Associate / Diploma", highest_degree_rank=1),
        JDRequirements(required_degree="BS Computer Science", required_degree_rank=2),
        base_match,
        ats_ok,
    )
    assert bd_below.education.score == 3

    # Missing degree when BS required -> 0/5
    _, bd_none = compute_score(
        ResumeEntities(highest_degree="", highest_degree_rank=0),
        JDRequirements(required_degree="BS Computer Science", required_degree_rank=2),
        base_match,
        ats_ok,
    )
    assert bd_none.education.score == 0

    # No degree mentioned in JD -> full 5/5 even if resume omits degree
    _, bd_no_req = compute_score(
        ResumeEntities(highest_degree="", highest_degree_rank=0),
        JDRequirements(required_degree="", required_degree_rank=0),
        base_match,
        ats_ok,
    )
    assert bd_no_req.education.score == 5
