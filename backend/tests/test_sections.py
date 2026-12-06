"""Unit tests for Stage 2 resume section detection."""

from app.models.schemas import ParsedDocument
from app.sections.detector import detect_sections


def test_detect_sections_splits_all_seven_canonical_sections() -> None:
    resume_text = """
Amina Tariq
amina@example.com | +92-300-1234567 | linkedin.com/in/aminatariq

SUMMARY
Final-year Computer Science student specializing in NLP and backend engineering.

EXPERIENCE
Data Analyst Intern — Analytics Co (Jan 2025 - Present)
- Built Python ETL pipelines for weekly churn analytics.
- Automated SQL reporting tables in PostgreSQL.

EDUCATION
BS Computer Science — Superior University (2022 - 2026)

SKILLS
Python, SQL, Pandas, NumPy, scikit-learn, FastAPI, Docker

PROJECTS
ATS Resume Analyzer
• Built explainable hybrid scoring pipeline with FastAPI and spaCy.

CERTIFICATIONS
Deep Learning Specialization — Coursera

ACHIEVEMENTS
Dean's List Honor Roll (2024)
"""

    result = detect_sections(resume_text)

    assert "Amina Tariq" in result.header_block
    assert result.section_order == [
        "summary",
        "experience",
        "education",
        "skills",
        "projects",
        "certifications",
        "achievements",
    ]
    assert len(result.sections["experience"].bullets) == 2
    assert "Built Python ETL pipelines" in result.sections["experience"].bullets[0]
    assert len(result.sections["projects"].bullets) == 1
    assert "scikit-learn" in result.sections["skills"].text
    assert all(sec.match_type == "exact" for sec in result.sections.values())


def test_detect_sections_maps_standard_synonym_headings() -> None:
    resume_text = """
Ali Raza
Career Objective
Seeking a Junior Backend Engineer role.

Work History
Junior Python Developer at SoftLab (2023 - 2025)
- Designed REST endpoints in FastAPI.

Academic Background
BS Software Engineering (2019 - 2023)

Core Competencies
Python, FastAPI, PostgreSQL, Docker

Personal Projects
Inventory Microservice
"""

    result = detect_sections(resume_text)

    assert result.section_order == [
        "summary",
        "experience",
        "education",
        "skills",
        "projects",
    ]
    assert result.sections["summary"].raw_heading == "Career Objective"
    assert result.sections["experience"].raw_heading == "Work History"
    assert result.sections["education"].raw_heading == "Academic Background"
    assert result.sections["skills"].raw_heading == "Core Competencies"


def test_detect_sections_handles_inline_colon_heading() -> None:
    resume_text = """
Sara Khan
Skills: Python, SQL, Pandas, Tableau
Experience
Data Intern — Insight Ltd
"""

    result = detect_sections(resume_text)

    assert "skills" in result.sections
    assert "Python, SQL, Pandas, Tableau" in result.sections["skills"].text
    assert "experience" in result.sections


def test_detect_sections_ignores_prose_sentences_containing_section_words() -> None:
    resume_text = """
Hamza Ali
SUMMARY
Over 3 years of experience building education platforms and skills assessments.
EXPERIENCE
Software Engineer — EduTech
- Improved search latency by 40%.
"""

    result = detect_sections(resume_text)

    assert result.section_order == ["summary", "experience"]
    assert "education" not in result.sections
    assert "skills" not in result.sections
    assert "Over 3 years of experience" in result.sections["summary"].text


def test_detect_sections_accepts_parsed_document_directly() -> None:
    parsed = ParsedDocument(
        filename="sample.pdf",
        file_type="pdf",
        raw_text="Bilal Ahmed\nEXPERIENCE\n- Built ML models\nSKILLS\nPython, SQL",
        lines=["Bilal Ahmed", "EXPERIENCE", "- Built ML models", "SKILLS", "Python, SQL"],
    )

    result = detect_sections(parsed)

    assert result.header_block == "Bilal Ahmed"
    assert result.section_order == ["experience", "skills"]
    assert result.sections["experience"].bullets == ["Built ML models"]
