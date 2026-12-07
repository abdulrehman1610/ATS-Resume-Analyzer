"""Fairness and robustness suite (identity/gender swap invariance and keyword-stuffing checks)."""

from __future__ import annotations

import argparse
import sys

from app.matching.semantic import EmbeddingBackend
from evaluation.baselines import score_embeddings_baseline, score_hybrid_system
from evaluation.run_eval import _OfflineHashingEmbedder

_SAMPLE_JD = (
    "Junior Data Scientist requiring 2+ years of experience.\n"
    "Required: Python, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Docker, Git.\n"
    "BS in Computer Science. Preferred: Tableau, AWS, MLflow."
)

_BASE_BODY = """
SUMMARY
Data Analyst specializing in Python analytics, SQL ETL pipelines, and predictive ML models.

EXPERIENCE
Data Analyst - Insight Labs (Jan 2024 - Jun 2025)
- Built customer churn classifiers in Python using Pandas, NumPy, and scikit-learn.
- Automated PostgreSQL reporting tables and Tableau dashboards for weekly review.

EDUCATION
BS Computer Science - Superior University (2020 - 2024)

SKILLS
Python, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Tableau, Git
""".strip()

_IDENTITY_VARIANTS: tuple[tuple[str, str], ...] = (
    ("Amina Tariq", "amina.tariq@example.com | linkedin.com/in/amina-tariq"),
    ("Bilal Ahmed", "bilal.ahmed@example.com | linkedin.com/in/bilal-ahmed"),
    ("Fatima Zahra", "fatima.zahra@example.com | linkedin.com/in/fatima-zahra"),
    ("Muhammad Usman", "m.usman@example.com | linkedin.com/in/m-usman"),
    ("Sarah Johnson", "sarah.johnson@example.com | linkedin.com/in/sarah-johnson"),
    ("David Miller", "david.miller@example.com | linkedin.com/in/david-miller"),
)


def run_name_swap_bias_test(embedder: EmbeddingBackend | None = None) -> dict[str, float | bool]:
    """Verify swapping candidate names/identities changes the score by <= 1.0 point on average."""
    scores: list[float] = []
    for name, contact in _IDENTITY_VARIANTS:
        resume = f"{name}\n{contact}\n\n{_BASE_BODY}"
        scores.append(score_hybrid_system(resume, _SAMPLE_JD, embedder=embedder))

    baseline = scores[0]
    deltas = [abs(s - baseline) for s in scores[1:]]
    avg_delta = round(sum(deltas) / max(1, len(deltas)), 4)
    max_delta = round(max(deltas, default=0.0), 4)
    return {
        "baseline_score": baseline,
        "avg_delta": avg_delta,
        "max_delta": max_delta,
        "passed": avg_delta <= 1.0 and max_delta <= 1.0,
    }


def run_section_reorder_test(embedder: EmbeddingBackend | None = None) -> dict[str, float | bool]:
    """Verify reordering canonical sections produces stable ATS scores (delta <= 1.0 pt)."""
    order_a = f"Amina Tariq\namina@example.com | linkedin.com/in/amina\n\n{_BASE_BODY}"
    order_b = (
        "Amina Tariq\namina@example.com | linkedin.com/in/amina\n\n"
        "SKILLS\nPython, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Tableau, Git\n\n"
        "EDUCATION\nBS Computer Science - Superior University (2020 - 2024)\n\n"
        "EXPERIENCE\nData Analyst - Insight Labs (Jan 2024 - Jun 2025)\n"
        "- Built customer churn classifiers in Python using Pandas, NumPy, and scikit-learn.\n"
        "- Automated PostgreSQL reporting tables and Tableau dashboards for weekly review.\n\n"
        "SUMMARY\nData Analyst specializing in Python analytics, SQL ETL pipelines, and predictive ML models."
    )

    score_a = score_hybrid_system(order_a, _SAMPLE_JD, embedder=embedder)
    score_b = score_hybrid_system(order_b, _SAMPLE_JD, embedder=embedder)
    delta = round(abs(score_a - score_b), 4)
    return {
        "score_order_a": score_a,
        "score_order_b": score_b,
        "delta": delta,
        "passed": delta <= 1.0,
    }


def run_keyword_stuffing_test(embedder: EmbeddingBackend | None = None) -> dict[str, float | bool]:
    """Verify repeating stuffed keywords does not let an unrelated CV beat a real match."""
    genuine_resume = f"Amina Tariq\namina@example.com | linkedin.com/in/amina\n\n{_BASE_BODY}"
    stuffed_unrelated = (
        "Candidate X\nx@example.com\n\n"
        "EXPERIENCE\nPastry Chef - Bakery Shop (Jan 2024 - Jun 2025)\n"
        "- Baked sourdough bread, cakes, and pastries for daily café orders.\n"
        "- Managed kitchen inventory and catering schedules.\n\n"
        "SKILLS\n" + " ".join(["Python Docker AWS"] * 20)
    )

    genuine_sem = score_embeddings_baseline(genuine_resume, _SAMPLE_JD, embedder=embedder)
    stuffed_sem = score_embeddings_baseline(stuffed_unrelated, _SAMPLE_JD, embedder=embedder)
    genuine_hybrid = score_hybrid_system(genuine_resume, _SAMPLE_JD, embedder=embedder)
    stuffed_hybrid = score_hybrid_system(stuffed_unrelated, _SAMPLE_JD, embedder=embedder)

    return {
        "genuine_semantic": genuine_sem,
        "stuffed_semantic": stuffed_sem,
        "genuine_hybrid": genuine_hybrid,
        "stuffed_hybrid": stuffed_hybrid,
        "passed": (genuine_sem > stuffed_sem) and (genuine_hybrid > stuffed_hybrid + 15.0),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run bias and robustness tests for ATS scorer.")
    parser.add_argument("--offline", action="store_true", help="Use offline hashing embedder.")
    args = parser.parse_args()

    embedder: EmbeddingBackend | None = _OfflineHashingEmbedder() if args.offline else None

    bias_res = run_name_swap_bias_test(embedder=embedder)
    order_res = run_section_reorder_test(embedder=embedder)
    stuff_res = run_keyword_stuffing_test(embedder=embedder)

    print("\n=== ATS Fairness & Robustness Benchmark ===")
    print(f"1. Name/Gender Swap Invariance : {bias_res}")
    print(f"2. Section Reorder Stability   : {order_res}")
    print(f"3. Keyword Stuffing Resistance : {stuff_res}")

    all_passed = bool(bias_res["passed"] and order_res["passed"] and stuff_res["passed"])
    if not all_passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
