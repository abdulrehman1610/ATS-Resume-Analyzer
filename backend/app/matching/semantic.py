"""Dense semantic similarity engine (cached sentence-transformers embeddings)."""

from __future__ import annotations

from typing import Protocol

import numpy as np

from app.core.config import get_active_embedding_model, get_weights_config
from app.models.schemas import SectionDetectionResult, SemanticMatchResult


class EmbeddingBackend(Protocol):
    """Minimal protocol implemented by SentenceTransformerEmbedder and test fakes."""

    def encode(self, texts: list[str]) -> np.ndarray:
        """Encode a list of texts into L2-normalized 2D float32 vectors (N, D)."""
        ...


class SentenceTransformerEmbedder:
    """CPU-cached sentence-transformers wrapper (defaults to BAAI/bge-small-en-v1.5)."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name, device="cpu")
        return self._model

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 0), dtype=np.float32)
        model = self._load()
        vectors = model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return np.asarray(vectors, dtype=np.float32)


_EMBEDDER_CACHE: dict[str, EmbeddingBackend] = {}
_EMBEDDER_OVERRIDE: EmbeddingBackend | None = None


def set_embedder_override(embedder: EmbeddingBackend | None) -> None:
    """Inject a custom or fake embedder (primarily for offline unit tests and CI)."""
    global _EMBEDDER_OVERRIDE
    _EMBEDDER_OVERRIDE = embedder


def get_embedder(model_name: str | None = None) -> EmbeddingBackend:
    """Return cached embedding backend for the active model (from weights.yaml / .env)."""
    if _EMBEDDER_OVERRIDE is not None:
        return _EMBEDDER_OVERRIDE

    resolved = (model_name or get_active_embedding_model()).strip()
    if resolved not in _EMBEDDER_CACHE:
        _EMBEDDER_CACHE[resolved] = SentenceTransformerEmbedder(resolved)
    return _EMBEDDER_CACHE[resolved]


def preload_embedder(model_name: str | None = None) -> EmbeddingBackend:
    """Eagerly load the sentence-transformers model into RAM at FastAPI startup."""
    backend = get_embedder(model_name)
    if isinstance(backend, SentenceTransformerEmbedder):
        backend._load()
    return backend


def cosine_sim(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Compute bounded cosine similarity in [0.0, 1.0] between two 1D vectors."""
    norm_a = float(np.linalg.norm(vec_a))
    norm_b = float(np.linalg.norm(vec_b))
    if norm_a <= 1e-9 or norm_b <= 1e-9:
        return 0.0
    raw = float(np.dot(vec_a, vec_b) / (norm_a * norm_b))
    return round(min(1.0, max(0.0, raw)), 4)


def _rescale_cosine(raw_cosine: float, floor: float, ceiling: float) -> float:
    """Rescale raw embedding cosine from [floor, ceiling] -> [0.0, 1.0]."""
    if ceiling <= floor:
        return round(min(1.0, max(0.0, raw_cosine)), 4)
    scaled = (raw_cosine - floor) / (ceiling - floor)
    return round(min(1.0, max(0.0, scaled)), 4)


def _join_sections(sections: SectionDetectionResult, keys: tuple[str, ...]) -> str:
    parts: list[str] = []
    for key in keys:
        sec = sections.sections.get(key)
        if sec and sec.text.strip():
            parts.append(sec.text.strip())
    return "\n".join(parts).strip()


def compute_semantic_similarity(
    sections: SectionDetectionResult,
    raw_text: str,
    jd_text: str,
    embedder: EmbeddingBackend | None = None,
) -> SemanticMatchResult:
    """Compute section-weighted dense semantic similarity between resume and JD."""
    if not jd_text or not jd_text.strip():
        return SemanticMatchResult()
    if not raw_text.strip() and not sections.sections:
        return SemanticMatchResult()

    cfg = get_weights_config().semantic_matching
    backend = embedder or get_embedder()

    exp_proj_text = _join_sections(sections, ("experience", "projects"))
    sum_skills_text = _join_sections(sections, ("summary", "skills"))

    # Collect bullet lines from Experience + Projects for fine-grained bullet relevance
    bullets: list[str] = []
    for key in ("experience", "projects"):
        sec = sections.sections.get(key)
        if sec and sec.bullets:
            bullets.extend(b.strip() for b in sec.bullets if len(b.strip()) >= 15)
    bullets = bullets[:12]

    # Single batched encode call: [jd, section chunks..., bullets...]
    texts_to_encode: list[str] = [jd_text.strip()]
    chunk_indices: dict[str, int] = {}

    if exp_proj_text:
        chunk_indices["experience_projects"] = len(texts_to_encode)
        texts_to_encode.append(exp_proj_text)
    if sum_skills_text:
        chunk_indices["summary_skills"] = len(texts_to_encode)
        texts_to_encode.append(sum_skills_text)
    if not chunk_indices and raw_text.strip():
        chunk_indices["full_resume"] = len(texts_to_encode)
        texts_to_encode.append(raw_text.strip())

    bullet_start_idx = len(texts_to_encode)
    texts_to_encode.extend(bullets)

    vectors = backend.encode(texts_to_encode)
    if vectors.size == 0:
        return SemanticMatchResult()

    jd_vec = vectors[0]
    section_scores: dict[str, float] = {}
    for label, idx in chunk_indices.items():
        section_scores[label] = cosine_sim(vectors[idx], jd_vec)

    if bullets:
        bullet_sims = sorted(
            (cosine_sim(vectors[bullet_start_idx + i], jd_vec) for i in range(len(bullets))),
            reverse=True,
        )
        top_k = bullet_sims[: min(5, len(bullet_sims))]
        section_scores["top_bullets"] = round(sum(top_k) / len(top_k), 4)

    # Combine section scores using configured 70% Experience/Projects + 30% Summary/Skills
    if "experience_projects" in section_scores and "summary_skills" in section_scores:
        exp_score = section_scores["experience_projects"]
        if "top_bullets" in section_scores:
            exp_score = 0.75 * exp_score + 0.25 * section_scores["top_bullets"]
        raw_cosine = (
            cfg.experience_projects_weight * exp_score
            + cfg.summary_skills_weight * section_scores["summary_skills"]
        )
    elif "experience_projects" in section_scores:
        raw_cosine = section_scores["experience_projects"]
    elif "summary_skills" in section_scores:
        raw_cosine = section_scores["summary_skills"]
    else:
        raw_cosine = section_scores.get("full_resume", 0.0)

    raw_cosine = round(min(1.0, max(0.0, raw_cosine)), 4)
    normalized = _rescale_cosine(raw_cosine, cfg.cosine_floor, cfg.cosine_ceiling)

    return SemanticMatchResult(
        raw_cosine=raw_cosine,
        normalized_semantic=normalized,
        section_scores=section_scores,
    )
