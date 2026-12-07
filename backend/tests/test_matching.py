"""Unit tests for Stage 4 hybrid matching engine (lexical, semantic, skill coverage)."""

import numpy as np

from app.matching.lexical import (
    compute_bm25_normalized,
    compute_lexical_similarity,
    compute_tfidf_cosine,
)
from app.matching.semantic import compute_semantic_similarity
from app.sections.detector import detect_sections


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


# ---------------------------------------------------------------------------
# Cached Semantic Similarity Engine Tests (Commit 17)
# ---------------------------------------------------------------------------
class _DeterministicConceptEmbedder:
    """Offline fake embedder projecting domain concept clusters onto unit vectors."""

    CLUSTERS = (
        ("python", "ml", "machine learning", "predictive", "churn", "classifier", "model", "scikit", "pandas", "data", "analytics", "etl", "sql"),
        ("fastapi", "backend", "api", "rest", "endpoints", "web services", "microservices", "postgresql", "server"),
        ("docker", "kubernetes", "container", "deployment", "cloud", "aws", "ci/cd", "mlflow", "experiment", "tracking"),
        ("pastry", "bakery", "sourdough", "kitchen", "chef", "cake", "macarons", "culinary"),
    )

    def __init__(self) -> None:
        self.call_count = 0

    def encode(self, texts: list[str]) -> np.ndarray:
        self.call_count += 1
        rows: list[np.ndarray] = []
        for text in texts:
            lower = text.lower()
            vec = np.zeros(len(self.CLUSTERS), dtype=np.float32)
            for idx, keywords in enumerate(self.CLUSTERS):
                hits = sum(1 for kw in keywords if kw in lower)
                vec[idx] = float(hits)
            norm = float(np.linalg.norm(vec))
            if norm > 0:
                vec = vec / norm
            rows.append(vec)
        return np.vstack(rows) if rows else np.zeros((0, len(self.CLUSTERS)), dtype=np.float32)


def test_semantic_similarity_scores_relevant_sections_high_in_single_batch() -> None:
    resume = """
SUMMARY
Data analyst specializing in analytics and SQL reporting.

EXPERIENCE
Data Analyst Intern
- Built predictive churn classifiers using Python, Pandas, and scikit-learn.
- Deployed backend REST endpoints with FastAPI and PostgreSQL.

SKILLS
Python, SQL, Pandas, FastAPI, PostgreSQL
"""
    jd = (
        "Looking for a Data Scientist to build machine learning predictive models "
        "in Python and deploy backend web services with SQL databases."
    )
    sections = detect_sections(resume)
    fake = _DeterministicConceptEmbedder()

    result = compute_semantic_similarity(sections, resume, jd, embedder=fake)

    assert fake.call_count == 1
    assert result.raw_cosine > 0.80
    assert result.normalized_semantic > 0.90
    assert "experience_projects" in result.section_scores
    assert "summary_skills" in result.section_scores
    assert "top_bullets" in result.section_scores


def test_semantic_similarity_scores_unrelated_resume_near_zero() -> None:
    resume = """
EXPERIENCE
Pastry Chef
- Baked artisan sourdough bread and French macarons in commercial kitchen.
"""
    jd = "Machine learning engineer building predictive Python models and REST APIs."
    sections = detect_sections(resume)
    fake = _DeterministicConceptEmbedder()

    result = compute_semantic_similarity(sections, resume, jd, embedder=fake)

    assert result.raw_cosine == 0.0
    assert result.normalized_semantic == 0.0


def test_semantic_similarity_falls_back_to_raw_text_when_no_sections_detected() -> None:
    raw_resume = "Built FastAPI REST backend services with PostgreSQL and Python machine learning models."
    jd = "Backend API engineer building Python web services and data pipelines."
    sections = detect_sections(raw_resume)
    fake = _DeterministicConceptEmbedder()

    result = compute_semantic_similarity(sections, raw_resume, jd, embedder=fake)

    assert "full_resume" in result.section_scores
    assert result.normalized_semantic > 0.80
