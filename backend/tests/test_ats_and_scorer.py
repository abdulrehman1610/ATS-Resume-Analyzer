"""Unit tests for Stage 5 ATS format checker and Stage 6 weighted rubric scorer."""

from app.ats.checker import check_ats_format
from app.models.schemas import (
    ContactPresence,
    DetectedSection,
    LayoutFlags,
    ParsedDocument,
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
