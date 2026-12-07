"""End-to-end API tests for POST /api/v1/analyze and POST /api/v1/rank."""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.matching.semantic import set_embedder_override


class _FastTestEmbedder:
    """Lightweight deterministic embedder so API tests run fast offline without downloading BGE."""

    CLUSTERS = (
        ("python", "sql", "pandas", "numpy", "scikit", "data", "analytics", "ml", "model", "churn", "etl", "tableau"),
        ("fastapi", "backend", "api", "rest", "postgresql", "microservices", "server", "endpoint"),
        ("docker", "kubernetes", "container"),
        ("aws", "cloud", "sagemaker", "ec2", "s3"),
        ("mlflow", "wandb", "experiment tracking"),
        ("git", "github", "version control"),
        ("react", "typescript", "javascript", "tailwind", "frontend", "css", "html"),
        ("pastry", "bakery", "chef", "kitchen", "sourdough", "catering"),
    )

    def encode(self, texts: list[str]) -> np.ndarray:
        rows: list[np.ndarray] = []
        for text in texts:
            lower = text.lower()
            vec = np.zeros(len(self.CLUSTERS), dtype=np.float32)
            for idx, kws in enumerate(self.CLUSTERS):
                vec[idx] = float(sum(1 for kw in kws if kw in lower))
            norm = float(np.linalg.norm(vec))
            rows.append(vec / norm if norm > 0 else vec)
        return np.vstack(rows) if rows else np.zeros((0, len(self.CLUSTERS)), dtype=np.float32)


@pytest.fixture(autouse=True)
def _inject_fast_embedder() -> Iterator[None]:
    set_embedder_override(_FastTestEmbedder())
    try:
        yield
    finally:
        set_embedder_override(None)


def _make_resume_pdf(lines: list[str]) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    y = 85
    for line in lines:
        page.insert_text((50, y), line, fontsize=10.5, fontname="helv")
        y += 18
    raw = doc.tobytes()
    doc.close()
    return raw


SAMPLE_JD = """
Junior Data Scientist
We are looking for a Junior Data Scientist with 2-3 years of experience.

Required skills:
- Python, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Git, Docker
- BS in Computer Science or Data Science

Preferred skills:
- Tableau, AWS, MLflow
"""


def test_analyze_endpoint_returns_full_explainable_breakdown_and_preview() -> None:
    pdf_bytes = _make_resume_pdf(
        [
            "Amina Tariq",
            "amina@example.com | +92-300-1234567 | linkedin.com/in/aminatariq",
            "SUMMARY",
            "Data Analyst specializing in Python analytics and predictive ML modeling.",
            "EXPERIENCE",
            "Data Analyst - Insight Labs (Jan 2024 - Jun 2025)",
            "- Worked on churn prediction model using Python and sklearn.",
            "- Automated SQL reporting tables in PostgreSQL reducing report time by 35%.",
            "EDUCATION",
            "BS Computer Science - Superior University (2020 - 2024)",
            "SKILLS",
            "Python, SQL, Pandas, NumPy, sklearn, PostgreSQL, Tableau, Git",
        ]
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/analyze",
            files={"resume": ("Amina_Tariq_Resume.pdf", pdf_bytes, "application/pdf")},
            data={"job_description": SAMPLE_JD, "include_rewrites": "true"},
        )

    assert response.status_code == 200
    body = response.json()

    bd = body["breakdown"]
    component_sum = (
        bd["skills"]["score"]
        + bd["semantic"]["score"]
        + bd["experience"]["score"]
        + bd["education"]["score"]
        + bd["format"]["score"]
    )
    assert body["overall_score"] == component_sum
    assert 50 <= body["overall_score"] <= 95

    assert "scikit-learn" in bd["skills"]["matched"]
    assert "Docker" in bd["skills"]["missing_required"]
    assert "AWS" in bd["skills"]["missing_preferred"]
    assert bd["experience"]["years_found"] == 1.5
    assert bd["experience"]["years_required"] == 2.0
    assert bd["education"]["score"] == 5
    assert bd["format"]["score"] == 20

    # Suggestions sorted descending by recoverable points
    pts = [s["points_recoverable"] for s in body["suggestions"]]
    assert pts == sorted(pts, reverse=True)
    assert any("Docker" in s["text"] for s in body["suggestions"])

    # Rule-based fallback rewrite returned when no LLM key is set
    assert len(body["rewrites"]) >= 1
    assert body["rewrites"][0]["before"].startswith("Worked on")

    # PaperResumeSheet preview shape matches frontend expectations exactly
    preview = body["resume_preview"]
    assert preview["candidateName"] == "Amina Tariq"
    assert any(s["name"] == "scikit-learn" and s["matched"] is True for s in preview["skills"])
    assert preview["experience"][0]["title"] == "Data Analyst"
    assert isinstance(preview["experience"][0]["bullets"][0]["text"], str)
    assert "BS Computer Science" in preview["education"]["degree"]


def test_analyze_endpoint_respects_include_rewrites_false_and_validates_jd() -> None:
    pdf_bytes = _make_resume_pdf(
        [
            "Ali Raza",
            "ali@example.com | +92-300-5551234",
            "EXPERIENCE",
            "Data Analyst - SoftLab (Jan 2023 - Dec 2024)",
            "- Worked on Python ETL scripts.",
            "SKILLS",
            "Python, SQL",
        ]
    )

    with TestClient(app) as client:
        no_rw = client.post(
            "/api/v1/analyze",
            files={"resume": ("ali.pdf", pdf_bytes, "application/pdf")},
            data={"job_description": SAMPLE_JD, "include_rewrites": "false"},
        )
        assert no_rw.status_code == 200
        assert no_rw.json()["rewrites"] == []

        short_jd = client.post(
            "/api/v1/analyze",
            files={"resume": ("ali.pdf", pdf_bytes, "application/pdf")},
            data={"job_description": "too short"},
        )
        assert short_jd.status_code == 400


# ---------------------------------------------------------------------------
# POST /api/v1/rank Batch Endpoint Tests (Commit 26)
# ---------------------------------------------------------------------------
def test_rank_endpoint_sorts_multiple_candidates_accurately() -> None:
    strong_pdf = _make_resume_pdf(
        [
            "Amina Tariq",
            "amina@example.com | +92-300-1234567 | linkedin.com/in/amina",
            "SUMMARY",
            "Junior Data Scientist experienced in Python, SQL, Pandas, scikit-learn, and Docker.",
            "EXPERIENCE",
            "Junior Data Scientist - Insight Labs (Jan 2024 - Jun 2026)",
            "- Built churn prediction models with Python, Pandas, NumPy, scikit-learn, and Docker.",
            "- Deployed PostgreSQL analytics pipelines and MLflow tracking on AWS with Tableau.",
            "EDUCATION",
            "BS Computer Science - Superior University (2020 - 2024)",
            "SKILLS",
            "Python, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Git, Docker, Tableau, AWS, MLflow",
        ]
    )
    mid_pdf = _make_resume_pdf(
        [
            "Bilal Khan",
            "bilal@example.com | +92-300-2223333",
            "EXPERIENCE",
            "Data Analyst - Retail Co (Jan 2025 - Dec 2025)",
            "- Wrote SQL queries and built Python Pandas reports.",
            "EDUCATION",
            "BS Computer Science - Superior University (2020 - 2024)",
            "SKILLS",
            "Python, SQL, Pandas, Git",
        ]
    )
    weak_pdf = _make_resume_pdf(
        [
            "Zain Chef",
            "zain@example.com",
            "EXPERIENCE",
            "Pastry Chef - Artisan Bakery (Jan 2023 - Dec 2024)",
            "- Baked artisan sourdough bread and French pastries for catering orders.",
            "SKILLS",
            "Baking, Menu Planning, Inventory",
        ]
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/rank",
            files=[
                ("resumes", ("weak_chef.pdf", weak_pdf, "application/pdf")),
                ("resumes", ("strong_ds.pdf", strong_pdf, "application/pdf")),
                ("resumes", ("mid_analyst.pdf", mid_pdf, "application/pdf")),
            ],
            data={"job_description": SAMPLE_JD},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "api"
    candidates = body["candidates"]
    assert len(candidates) == 3

    # Must be ranked strictly descending by score
    assert [c["rank"] for c in candidates] == [1, 2, 3]
    assert candidates[0]["fileName"] == "strong_ds.pdf"
    assert candidates[1]["fileName"] == "mid_analyst.pdf"
    assert candidates[2]["fileName"] == "weak_chef.pdf"
    assert candidates[0]["score"] > candidates[1]["score"] > candidates[2]["score"]
    assert candidates[0]["requiredMatched"] == candidates[0]["requiredTotal"]
    assert candidates[0]["topGap"] == "No required skill gaps"
    assert "Missing required:" in candidates[1]["topGap"]

    for cand in candidates:
        b = cand["breakdown"]
        assert cand["score"] == (
            b["skills"] + b["semantic"] + b["experience"] + b["education"] + b["format"]
        )


def test_rank_endpoint_rejects_short_jd_and_invalid_file_in_batch() -> None:
    pdf_bytes = _make_resume_pdf(["Ali", "SKILLS", "Python"])

    with TestClient(app) as client:
        short_jd = client.post(
            "/api/v1/rank",
            files=[("resumes", ("ali.pdf", pdf_bytes, "application/pdf"))],
            data={"job_description": "short"},
        )
        assert short_jd.status_code == 400

        bad_ext = client.post(
            "/api/v1/rank",
            files=[
                ("resumes", ("ali.pdf", pdf_bytes, "application/pdf")),
                ("resumes", ("bad.txt", b"plain text", "text/plain")),
            ],
            data={"job_description": SAMPLE_JD},
        )
        assert bad_ext.status_code == 400
