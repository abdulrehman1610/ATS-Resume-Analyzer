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
