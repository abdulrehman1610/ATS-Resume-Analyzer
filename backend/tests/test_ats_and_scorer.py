"""Unit tests for Stage 5 ATS format checker and Stage 6 weighted rubric scorer."""

from app.ats.checker import check_ats_format
from app.models.schemas import (
    ContactPresence,
    DetectedSection,
    JDRequirements,
    LayoutFlags,
    ParsedDocument,
    ResumeEntities,
    SectionDetectionResult,
)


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
