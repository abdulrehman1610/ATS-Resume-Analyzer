"""Offline evaluation runner (Spearman rho, Kendall tau, NDCG@5, and skill extraction F1)."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr
from sklearn.feature_extraction.text import HashingVectorizer

from app.extraction.skills import extract_skills
from app.matching.semantic import EmbeddingBackend
from evaluation.baselines import (
    score_bm25_baseline,
    score_embeddings_baseline,
    score_hybrid_system,
    score_tfidf_baseline,
)


class _OfflineHashingEmbedder:
    """Fast deterministic n-gram hashing embedder for offline smoke evaluations."""

    def __init__(self) -> None:
        self._vec = HashingVectorizer(n_features=256, ngram_range=(1, 2), norm="l2", alternate_sign=False)

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 256), dtype=np.float32)
        return self._vec.transform(texts).toarray().astype(np.float32)


# Built-in anonymized sample benchmark pairs (replace via --pairs data/eval/labeled_pairs.json)
DEFAULT_EVAL_PAIRS: list[dict] = [
    {
        "id": "pair-01",
        "human_rating": 4.8,
        "jd": (
            "Junior Data Scientist requiring 2+ years experience. "
            "Required: Python, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Docker, Git. "
            "BS Computer Science. Preferred: Tableau, AWS, MLflow."
        ),
        "resume": (
            "Candidate A\na@example.com | linkedin.com/in/cand-a\n"
            "SUMMARY\nJunior Data Scientist building ML churn classifiers and SQL ETL pipelines.\n"
            "EXPERIENCE\nJunior Data Scientist - Insight Labs (Jan 2024 - Jun 2026)\n"
            "- Built predictive churn models in Python, Pandas, NumPy, and scikit-learn.\n"
            "- Containerized PostgreSQL and MLflow jobs with Docker on AWS.\n"
            "EDUCATION\nBS Computer Science - Superior University\n"
            "SKILLS\nPython, SQL, Pandas, NumPy, scikit-learn, PostgreSQL, Docker, Git, Tableau, AWS, MLflow"
        ),
        "gold_skills": ["Python", "SQL", "Pandas", "NumPy", "scikit-learn", "PostgreSQL", "Docker", "Git", "Tableau", "AWS", "MLflow"],
    },
    {
        "id": "pair-02",
        "human_rating": 4.2,
        "jd": (
            "Backend Python Engineer requiring 2+ years experience. "
            "Required: Python, FastAPI, PostgreSQL, Docker, REST APIs, Git. "
            "BS Computer Science. Preferred: Redis, pytest."
        ),
        "resume": (
            "Candidate B\nb@example.com | linkedin.com/in/cand-b\n"
            "EXPERIENCE\nBackend Engineer - CloudLabs (Jan 2024 - Dec 2025)\n"
            "- Built FastAPI REST APIs backed by PostgreSQL and Redis.\n"
            "- Wrote automated pytest suites and shipped Docker images.\n"
            "EDUCATION\nBS Software Engineering\n"
            "SKILLS\nPython, FastAPI, PostgreSQL, Docker, REST APIs, Git, Redis, pytest"
        ),
        "gold_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "REST APIs", "Git", "Redis", "pytest"],
    },
    {
        "id": "pair-03",
        "human_rating": 3.5,
        "jd": (
            "Junior Data Scientist requiring 2+ years experience. "
            "Required: Python, SQL, Pandas, scikit-learn, PostgreSQL, Docker. Preferred: AWS."
        ),
        "resume": (
            "Candidate C\nc@example.com | linkedin.com/in/cand-c\n"
            "EXPERIENCE\nData Analyst Intern - Retail Analytics (Jan 2025 - Dec 2025)\n"
            "- Analyzed sales datasets using Python, SQL, Pandas, and sklearn.\n"
            "EDUCATION\nBS Computer Science\n"
            "SKILLS\nPython, SQL, Pandas, sklearn, PostgreSQL"
        ),
        "gold_skills": ["Python", "SQL", "Pandas", "scikit-learn", "PostgreSQL"],
    },
    {
        "id": "pair-04",
        "human_rating": 3.2,
        "jd": (
            "Frontend React Engineer requiring 2+ years experience. "
            "Required: React, TypeScript, JavaScript, Tailwind CSS, Git. Preferred: Next.js, Playwright."
        ),
        "resume": (
            "Candidate D\nd@example.com | linkedin.com/in/cand-d\n"
            "EXPERIENCE\nFrontend Developer - Studio Web (Jan 2024 - Dec 2025)\n"
            "- Developed responsive dashboards with ReactJS, JS, and Tailwind CSS.\n"
            "EDUCATION\nBS Computer Science\n"
            "SKILLS\nReactJS, JS, HTML, CSS, Tailwind CSS, Git"
        ),
        "gold_skills": ["React", "JavaScript", "HTML", "CSS", "Tailwind CSS", "Git"],
    },
    {
        "id": "pair-05",
        "human_rating": 2.4,
        "jd": (
            "Senior DevOps Engineer requiring 5+ years experience. "
            "Required: Kubernetes, Terraform, Docker, AWS, Linux, CI/CD. BS Computer Science."
        ),
        "resume": (
            "Candidate E\ne@example.com\n"
            "EXPERIENCE\nJunior System Support - Local IT (Jan 2025 - Dec 2025)\n"
            "- Managed Linux servers and basic Docker containers with Git.\n"
            "EDUCATION\nBS Information Technology\n"
            "SKILLS\nLinux, Docker, Git, Bash"
        ),
        "gold_skills": ["Linux", "Docker", "Git", "Bash"],
    },
    {
        "id": "pair-06",
        "human_rating": 1.6,
        "jd": (
            "Machine Learning Engineer requiring 3+ years experience. "
            "Required: PyTorch, Python, Docker, Kubernetes, MLflow, AWS."
        ),
        "resume": (
            "Candidate F\nf@example.com\n"
            "EXPERIENCE\nWordPress Designer - Creative Co (Jan 2024 - Dec 2025)\n"
            "- Designed WordPress landing pages using Figma, HTML, and CSS.\n"
            "EDUCATION\nBA Graphic Design\n"
            "SKILLS\nWordPress, Figma, HTML, CSS, Canva"
        ),
        "gold_skills": ["WordPress", "Figma", "HTML", "CSS", "Canva"],
    },
    {
        "id": "pair-07",
        "human_rating": 1.0,
        "jd": (
            "Backend Python Engineer requiring 2+ years experience. "
            "Required: Python, FastAPI, PostgreSQL, Docker, Kubernetes."
        ),
        "resume": (
            "Candidate G\ng@example.com\n"
            "EXPERIENCE\nPastry Chef - Artisan Bakery (Jan 2022 - Dec 2025)\n"
            "- Prepared sourdough bread, cakes, and catering menus.\n"
            "SKILLS\nBaking, Food Safety, Kitchen Inventory"
        ),
        "gold_skills": [],
    },
]


def compute_ndcg_at_k(y_true: list[float], y_pred: list[float], k: int = 5) -> float:
    """Compute Normalized Discounted Cumulative Gain at rank k."""
    if not y_true or len(y_true) != len(y_pred):
        return 0.0
    k_eff = min(k, len(y_true))

    def _dcg(relevances: list[float]) -> float:
        return sum((rel / math.log2(idx + 2)) for idx, rel in enumerate(relevances[:k_eff]))

    pred_order = sorted(range(len(y_pred)), key=lambda i: y_pred[i], reverse=True)
    pred_rels = [y_true[i] for i in pred_order]
    ideal_rels = sorted(y_true, reverse=True)

    idcg = _dcg(ideal_rels)
    if idcg <= 1e-9:
        return 0.0
    return round(_dcg(pred_rels) / idcg, 4)


def compute_skill_extraction_f1(pairs: list[dict]) -> dict[str, float]:
    """Compute micro precision, recall, and F1 over annotated gold skill sets."""
    tp = fp = fn = 0
    for item in pairs:
        if "gold_skills" not in item:
            continue
        gold = {s.lower() for s in item["gold_skills"]}
        pred_list, _ = extract_skills(item["resume"])
        pred = {s.lower() for s in pred_list}
        tp += len(gold & pred)
        fp += len(pred - gold)
        fn += len(gold - pred)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "tp": float(tp),
        "fp": float(fp),
        "fn": float(fn),
    }


def evaluate_models(
    pairs: list[dict],
    embedder: EmbeddingBackend | None = None,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Run all 4 scoring systems on labeled pairs and return summary table + skill F1."""
    humans = [float(p["human_rating"]) for p in pairs]

    model_scores: dict[str, list[float]] = {
        "Baseline A (TF-IDF)": [],
        "Baseline B (BM25)": [],
        "Baseline C (Embeddings)": [],
        "Hybrid (Ours)": [],
    }

    for item in pairs:
        res = item["resume"]
        jd = item["jd"]
        pages = int(item.get("page_count", 1))
        model_scores["Baseline A (TF-IDF)"].append(score_tfidf_baseline(res, jd))
        model_scores["Baseline B (BM25)"].append(score_bm25_baseline(res, jd))
        model_scores["Baseline C (Embeddings)"].append(
            score_embeddings_baseline(res, jd, embedder=embedder)
        )
        model_scores["Hybrid (Ours)"].append(
            score_hybrid_system(res, jd, page_count=pages, embedder=embedder)
        )

    rows: list[dict] = []
    for name, preds in model_scores.items():
        rho = float(spearmanr(humans, preds).statistic)
        tau = float(kendalltau(humans, preds).statistic)
        ndcg5 = compute_ndcg_at_k(humans, preds, k=5)
        rows.append(
            {
                "Model": name,
                "Spearman_rho": round(0.0 if math.isnan(rho) else rho, 4),
                "Kendall_tau": round(0.0 if math.isnan(tau) else tau, 4),
                "NDCG@5": ndcg5,
                "Mean_Score": round(float(np.mean(preds)), 2),
            }
        )

    skill_metrics = compute_skill_extraction_f1(pairs)
    return pd.DataFrame(rows), skill_metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ATS Resume Analyzer evaluation suite.")
    parser.add_argument("--pairs", type=str, default="", help="Path to JSON file of labeled resume-JD pairs.")
    parser.add_argument("--offline", action="store_true", help="Use offline hashing embedder (no HF download).")
    parser.add_argument("--output-csv", type=str, default="", help="Optional path to save summary CSV.")
    args = parser.parse_args()

    pairs = (
        json.loads(Path(args.pairs).read_text(encoding="utf-8"))
        if args.pairs
        else DEFAULT_EVAL_PAIRS
    )
    embedder: EmbeddingBackend | None = _OfflineHashingEmbedder() if args.offline else None

    summary_df, skill_metrics = evaluate_models(pairs, embedder=embedder)
    print("\n=== ATS Resume Analyzer — Model Comparison ===")
    print(summary_df.to_string(index=False))
    print("\n=== Skill Extraction Metrics ===")
    print(
        f"Precision: {skill_metrics['precision']:.4f} | "
        f"Recall: {skill_metrics['recall']:.4f} | "
        f"F1: {skill_metrics['f1']:.4f}"
    )

    if args.output_csv:
        out_path = Path(args.output_csv)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        summary_df.to_csv(out_path, index=False)
        print(f"Saved evaluation CSV to {out_path}")


if __name__ == "__main__":
    main()
