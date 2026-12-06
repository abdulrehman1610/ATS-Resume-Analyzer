"""Unit tests for Stage 3B dynamic JD analysis and POST /api/v1/parse endpoint."""

from app.extraction.jd import analyze_job_description


def test_jd_splits_required_and_preferred_sections_and_extracts_title_and_degree() -> None:
    jd_text = """
We are looking for a Junior Data Scientist to build predictive models and deploy ML services.

Required skills:
- Strong Python, SQL, Pandas, NumPy, and scikit-learn
- Experience with PostgreSQL and Git version control
- Familiarity with Docker for containerized model deployment
- BS in Computer Science, Data Science, or related field

Preferred skills:
- Tableau or Power BI for stakeholder dashboards
- Cloud deployment experience with AWS
- Experiment tracking with MLflow
"""
    req = analyze_job_description(jd_text)

    assert req.target_title == "Junior Data Scientist"
    assert req.required_degree_rank == 2
    assert "BS" in req.required_degree

    for expected_req in ("Python", "SQL", "Pandas", "NumPy", "scikit-learn", "PostgreSQL", "Git", "Docker"):
        assert expected_req in req.required_skills

    for expected_pref in ("Tableau", "Power BI", "AWS", "MLflow"):
        assert expected_pref in req.preferred_skills

    # No skill may appear in both required and preferred
    assert set(req.required_skills).isdisjoint(set(req.preferred_skills))


def test_jd_routes_inline_nice_to_have_and_plus_cues_to_preferred() -> None:
    jd_text = (
        "Backend Python Developer\n"
        "Must have Python, FastAPI, and PostgreSQL. "
        "Experience with Kubernetes is a plus. "
        "Familiarity with Redis is nice to have."
    )
    req = analyze_job_description(jd_text)

    assert req.target_title == "Backend Python Developer"
    assert {"Python", "FastAPI", "PostgreSQL"}.issubset(set(req.required_skills))
    assert "Kubernetes" in req.preferred_skills
    assert "Redis" in req.preferred_skills


def test_jd_without_preferred_cues_places_all_skills_in_required() -> None:
    jd_text = "Frontend Engineer building React, TypeScript, and Tailwind CSS applications."
    req = analyze_job_description(jd_text)

    assert set(req.required_skills) >= {"React", "TypeScript", "Tailwind CSS"}
    assert req.preferred_skills == []


def test_jd_deduplicates_skill_present_in_both_required_and_preferred() -> None:
    jd_text = """
Required skills:
- Python, Docker, SQL

Preferred skills:
- Docker, AWS, Terraform
"""
    req = analyze_job_description(jd_text)

    assert "Docker" in req.required_skills
    assert "Docker" not in req.preferred_skills
    assert "AWS" in req.preferred_skills
    assert "Terraform" in req.preferred_skills


# ---------------------------------------------------------------------------
# 3-Priority Dynamic JD Seniority Resolver Tests (Commit 14)
# ---------------------------------------------------------------------------
def test_jd_priority_1_exact_years_maps_dynamic_page_limits() -> None:
    jd_2yr = "Junior Data Scientist requiring 2-3 years of experience with Python and SQL."
    req_2 = analyze_job_description(jd_2yr)
    assert req_2.seniority_source == "exact_years"
    assert req_2.years_required == 2.0
    assert req_2.max_pages == 1

    jd_5yr = "Backend Engineer with 5+ years of production Python and Docker experience."
    req_5 = analyze_job_description(jd_5yr)
    assert req_5.seniority_source == "exact_years"
    assert req_5.years_required == 5.0
    assert req_5.max_pages == 2

    jd_10yr = "Staff Architect with 10+ years of distributed systems experience."
    req_10 = analyze_job_description(jd_10yr)
    assert req_10.seniority_source == "exact_years"
    assert req_10.years_required == 10.0
    assert req_10.max_pages == 3


def test_jd_priority_1_ignores_four_year_degree_phrase() -> None:
    jd_text = (
        "Fresh Graduate Software Engineer\n"
        "Requirements: 4-year bachelor's degree in Computer Science, Python, Git."
    )
    req = analyze_job_description(jd_text)
    # Must NOT treat '4-year bachelor's degree' as 4 years of work experience
    assert req.seniority_source == "tier_keyword"
    assert req.seniority_tier == "fresher"
    assert req.years_required == 0.0
    assert req.max_pages == 1


def test_jd_priority_2_tier_keywords_cover_all_levels_and_ignore_reporting_line() -> None:
    cases = [
        ("AI Engineering Internship\nBuild NLP pipelines in Python.", "internship", 0.0, 1),
        (
            "Fresh Graduate Developer\nYou will be mentored by senior engineers while shipping Python APIs.",
            "fresher",
            0.0,
            1,
        ),
        ("Junior Python Developer\nBuild FastAPI services with PostgreSQL.", "junior", 1.0, 1),
        ("Mid-Entry React Developer\nBuild web dashboards in TypeScript.", "mid_entry", 2.0, 2),
        ("Mid-Level Data Engineer\nOwn Airflow and dbt pipelines.", "mid_level", 3.0, 2),
        ("Senior Backend Engineer\nLead Python microservices architecture.", "senior", 6.0, 2),
        ("Principal Systems Architect\nDefine multi-region cloud standards.", "principal", 10.0, 3),
    ]

    for jd_text, expected_tier, expected_years, expected_pages in cases:
        req = analyze_job_description(jd_text)
        assert req.seniority_source == "tier_keyword", f"Failed on: {jd_text}"
        assert req.seniority_tier == expected_tier
        assert req.years_required == expected_years
        assert req.max_pages == expected_pages


def test_jd_priority_3_fallback_when_no_years_or_tier_mentioned() -> None:
    jd_text = "Python Developer building REST APIs with FastAPI, PostgreSQL, and Docker."
    req = analyze_job_description(jd_text)

    assert req.seniority_source == "fallback"
    assert req.seniority_tier == "unspecified"
    assert req.years_required == 0.0
    assert req.max_pages == 2
