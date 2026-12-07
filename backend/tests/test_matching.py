"""Unit tests for Stage 4 hybrid matching engine (lexical, semantic, skill coverage)."""

from app.matching.lexical import (
    compute_bm25_normalized,
    compute_lexical_similarity,
    compute_tfidf_cosine,
)


def test_lexical_similarity_high_for_matching_resume_and_low_for_unrelated() -> None:
    jd = (
        "Junior Data Scientist: Python, SQL, Pandas, NumPy, scikit-learn, "
        "PostgreSQL, Docker, predictive modeling, and ETL data pipelines."
    )
    strong_resume = (
        "Data Analyst skilled in Python, SQL, Pandas, NumPy, scikit-learn, and PostgreSQL. "
        "Built predictive modeling services and automated ETL data pipelines with Docker."
    )
    unrelated_resume = (
        "Pastry Chef specializing in artisan sourdough bread, French macarons, "
        "cake decorating, kitchen sanitation, and bakery inventory."
    )

    strong = compute_lexical_similarity(strong_resume, jd)
    weak = compute_lexical_similarity(unrelated_resume, jd)

    assert strong.tfidf_cosine > 0.45
    assert strong.bm25_normalized > 0.65
    assert strong.combined_lexical > 0.55
    assert weak.combined_lexical < 0.05
    assert strong.combined_lexical > weak.combined_lexical


def test_bm25_resists_single_keyword_stuffing() -> None:
    jd = (
        "Backend Engineer requiring Python, FastAPI, PostgreSQL, Docker, "
        "Kubernetes, Redis, CI/CD, and distributed systems architecture."
    )
    stuffed_resume = " ".join(["Python"] * 40)
    balanced_resume = (
        "Backend Engineer building FastAPI services with Python, PostgreSQL, "
        "Docker, Redis, and CI/CD pipelines."
    )

    stuffed_bm25 = compute_bm25_normalized(stuffed_resume, jd)
    balanced_bm25 = compute_bm25_normalized(balanced_resume, jd)

    assert stuffed_bm25 < 0.25
    assert balanced_bm25 > stuffed_bm25 * 2.5


def test_lexical_similarity_handles_empty_and_identical_inputs() -> None:
    empty = compute_lexical_similarity("", "Python FastAPI")
    assert empty.tfidf_cosine == 0.0
    assert empty.bm25_normalized == 0.0
    assert empty.combined_lexical == 0.0

    text = "Python FastAPI PostgreSQL Docker microservices"
    assert compute_tfidf_cosine(text, text) == 1.0
    assert compute_bm25_normalized(text, text) == 1.0
