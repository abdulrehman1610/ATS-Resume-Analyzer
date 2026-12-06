"""Unit tests for Stage 3A resume entity extraction (skills, experience, titles, education)."""

from datetime import date

from app.extraction.education import extract_education, extract_education_from_text
from app.extraction.experience import extract_experience
from app.extraction.skills import extract_skills, load_skill_taxonomy
from app.extraction.titles import compute_title_similarity, extract_titles
from app.sections.detector import detect_sections


def test_skill_taxonomy_has_500_plus_unique_skills_and_aliases() -> None:
    entries, term_map = load_skill_taxonomy()
    assert len(entries) >= 500

    canonicals = [e["canonical"].lower() for e in entries]
    assert len(canonicals) == len(set(canonicals))
    assert term_map["js"] == "JavaScript"
    assert term_map["sklearn"] == "scikit-learn"
    assert term_map["k8s"] == "Kubernetes"
    assert term_map["postgres"] == "PostgreSQL"


def test_extract_skills_normalizes_aliases_to_canonical_names() -> None:
    text = (
        "Built REST APIs using JS, ReactJS, Postgres, and Python3. "
        "Trained churn models with sklearn and TF, deployed on k8s with Docker Compose."
    )

    skills, aliases = extract_skills(text)

    for expected in (
        "REST APIs",
        "JavaScript",
        "React",
        "PostgreSQL",
        "Python",
        "scikit-learn",
        "TensorFlow",
        "Kubernetes",
        "Docker",
    ):
        assert expected in skills

    assert aliases["JS"] == "JavaScript"
    assert aliases["sklearn"] == "scikit-learn"
    assert aliases["k8s"] == "Kubernetes"
    assert aliases["Postgres"] == "PostgreSQL"


def test_extract_skills_token_safety_prevents_substring_false_positives() -> None:
    text = (
        "Experienced in JavaScript, TypeScript, CSS, and C++ as well as C#. "
        "We go to production weekly from our R&D lab and review your CV in PDF."
    )

    skills, _ = extract_skills(text)

    assert "JavaScript" in skills
    assert "TypeScript" in skills
    assert "CSS" in skills
    assert "C++" in skills
    assert "C#" in skills
    # Must NOT produce false-positive short/substring matches
    assert "Java" not in skills
    assert "C" not in skills
    assert "R" not in skills
    assert "Go" not in skills
    assert "Computer Vision" not in skills


def test_extract_skills_matches_standalone_short_languages_and_punctuated_names() -> None:
    text = (
        "Languages: C, R, Go, Python. "
        "Stack: Node.js, Next.js, Tailwind CSS, .NET Core, ASP.NET, CI/CD, Power BI, scikit-learn."
    )

    skills, _ = extract_skills(text)

    for expected in (
        "C",
        "R",
        "Go",
        "Python",
        "Node.js",
        "Next.js",
        "Tailwind CSS",
        ".NET",
        "ASP.NET",
        "CI/CD",
        "Power BI",
        "scikit-learn",
    ):
        assert expected in skills


def test_extract_skills_handles_empty_text() -> None:
    skills, aliases = extract_skills("   ")
    assert skills == []
    assert aliases == {}


# ---------------------------------------------------------------------------
# Experience Date Range & Overlap Merging Tests (Commit 11)
# ---------------------------------------------------------------------------
def test_extract_experience_computes_exact_years_and_ignores_education_dates() -> None:
    resume = """
Amina Tariq

EXPERIENCE
Data Analyst — Insight Labs (Jan 2023 - Jun 2024)
- Automated SQL ETL jobs across 12 tables.
- Built churn classifier in Python.

EDUCATION
BS Computer Science — Superior University (Sep 2018 - Jun 2022)
"""
    sections = detect_sections(resume)
    years, entries, styles = extract_experience(sections, reference_date=date(2026, 6, 15))

    # Jan 2023 -> Jun 2024 inclusive = 18 months = 1.5 years; Education 2018-2022 must be ignored
    assert years == 1.5
    assert len(entries) == 1
    assert entries[0].title == "Data Analyst"
    assert entries[0].company == "Insight Labs"
    assert len(entries[0].bullets) == 2
    assert styles == ["month_year"]


def test_extract_experience_merges_overlapping_concurrent_roles() -> None:
    resume = """
Ali Raza

EXPERIENCE
Backend Developer — Acme Corp (Jan 2023 - Dec 2023)
- Maintained FastAPI microservices.

Freelance Python Consultant — Self-Employed (Jun 2023 - Dec 2023)
- Delivered analytics dashboards.
"""
    sections = detect_sections(resume)
    years, entries, _ = extract_experience(sections, reference_date=date(2026, 6, 15))

    # Overlapping Jun-Dec 2023 must NOT be double counted -> 12 months = 1.0 year
    assert years == 1.0
    assert len(entries) == 2


def test_extract_experience_handles_present_and_mixed_date_styles() -> None:
    resume = """
Sara Khan

EXPERIENCE
Senior ML Engineer — Beta AI (Jan 2025 - Present)
- Shipped embedding search service.

ML Intern — Alpha Tech (01/2024 - 06/2024)
- Cleaned training data.
"""
    sections = detect_sections(resume)
    years, entries, styles = extract_experience(sections, reference_date=date(2026, 6, 15))

    # Jan 2025..Jun 2026 = 18 months + Jan 2024..Jun 2024 = 6 months -> 24 months = 2.0 years
    assert years == 2.0
    assert entries[0].is_current is True
    assert set(styles) == {"month_year", "numeric_slash"}


def test_extract_experience_falls_back_to_explicit_summary_years() -> None:
    resume = """
Bilal Ahmed

SUMMARY
Software engineer with 3.5+ years of backend development experience in Python and Go.

EXPERIENCE
Worked on REST APIs and cloud deployments.
"""
    sections = detect_sections(resume)
    years, entries, _ = extract_experience(sections, reference_date=date(2026, 6, 15))

    assert years == 3.5
    assert entries == []


# ---------------------------------------------------------------------------
# Job Title & Education Extraction Tests (Commit 12)
# ---------------------------------------------------------------------------
def test_extract_titles_selects_most_recent_role_and_scores_similarity() -> None:
    resume = """
Amina Tariq
Junior Data Scientist | Lahore

EXPERIENCE
Data Analyst Intern — Insight Labs (Jan 2024 - Jun 2024)
- Cleaned weekly datasets in SQL.

Junior Data Scientist — Vision AI (Jul 2024 - Present)
- Deployed scikit-learn churn prediction models.
"""
    sections = detect_sections(resume)
    _, entries, _ = extract_experience(sections, reference_date=date(2026, 6, 15))
    titles, most_recent = extract_titles(sections, entries)

    assert most_recent == "Junior Data Scientist"
    assert "Data Analyst Intern" in titles

    exact_sim, _ = compute_title_similarity(titles, "Junior Data Scientist")
    assert exact_sim >= 0.9

    related_sim, note = compute_title_similarity(["Data Analyst Intern"], "Junior Data Scientist")
    assert related_sim >= 0.65
    assert "close match" in note or "strong match" in note


def test_extract_titles_falls_back_to_header_headline_when_no_experience() -> None:
    resume = """
Usman Ali
Backend Python Developer | Lahore
usman@example.com

EDUCATION
BS Computer Science — Superior University
"""
    sections = detect_sections(resume)
    titles, most_recent = extract_titles(sections, [])

    assert most_recent == "Backend Python Developer"
    assert titles == ["Backend Python Developer"]


def test_extract_education_ranks_degrees_and_parses_local_abbreviations() -> None:
    resume = """
Sara Khan

EDUCATION
MS Data Science — LUMS (2023 - 2025)
BSCS — Superior University (2019 - 2023)
"""
    sections = detect_sections(resume)
    entries, highest, rank = extract_education(sections)

    assert rank == 3
    assert highest == "MS Data Science"
    assert len(entries) == 2
    assert entries[1].degree_rank == 2
    assert entries[1].field_of_study == "Computer Science"


def test_extract_education_from_jd_text_detects_bachelors_and_phd() -> None:
    _, highest_bs, rank_bs = extract_education_from_text(
        "Requirements: BS in Computer Science, Data Science, or related field."
    )
    assert rank_bs == 2
    assert "BS" in highest_bs

    _, highest_phd, rank_phd = extract_education_from_text(
        "Preferred: Ph.D. in Artificial Intelligence or Machine Learning."
    )
    assert rank_phd == 4
    assert highest_phd == "PhD Artificial Intelligence"
