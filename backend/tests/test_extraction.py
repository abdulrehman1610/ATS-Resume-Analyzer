"""Unit tests for Stage 3A resume entity extraction (skills, experience, titles, education)."""

from app.extraction.skills import extract_skills, load_skill_taxonomy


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
