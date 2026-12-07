"""Lexical similarity engine (BM25 + TF-IDF cosine similarity)."""

from __future__ import annotations

import re

from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.schemas import LexicalMatchResult

# Token pattern preserving technical terms like c++, c#, .net, node.js, scikit-learn, ci/cd
_TECH_TOKEN_RE = re.compile(
    r"[a-zA-Z0-9]+(?:[+#.\-/][a-zA-Z0-9+#]+)*[+#]*|\.[a-zA-Z0-9]+"
)

_STOP_WORDS: frozenset[str] = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "have",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "our",
        "that",
        "the",
        "this",
        "to",
        "we",
        "will",
        "with",
        "you",
        "your",
        "their",
        "they",
        "was",
        "were",
        "been",
        "being",
        "into",
        "using",
        "use",
        "used",
        "work",
        "working",
        "role",
        "team",
        "looking",
        "strong",
        "experience",
        "skills",
        "ability",
        "good",
        "well",
    }
)

# Neutral background corpus (N=12 with resume+JD) so BM25 IDF stays balanced
# instead of over-weighting unmatched single-document JD terms.
_BM25_BACKGROUND_DOCS: tuple[list[str], ...] = (
    ["quarterly", "fiscal", "ledger", "invoice", "procurement", "shipping", "warehouse"],
    ["hospital", "clinical", "nursing", "pharmacy", "patient", "radiology", "triage"],
    ["botany", "agriculture", "irrigation", "harvest", "forestry", "horticulture", "soil"],
    ["bakery", "pastry", "sourdough", "culinary", "kitchen", "catering", "menu"],
    ["maritime", "vessel", "harbor", "cargo", "navigation", "customs", "freight"],
    ["aviation", "runway", "cockpit", "airspace", "hangar", "turbine", "altimeter"],
    ["architecture", "concrete", "masonry", "blueprint", "zoning", "structural", "timber"],
    ["litigation", "courtroom", "statute", "contract", "arbitration", "paralegal", "docket"],
    ["journalism", "editorial", "broadcast", "newsroom", "columnist", "headline", "press"],
    ["theater", "orchestra", "symphony", "rehearsal", "choreography", "stagecraft", "acoustic"],
)


def tokenize_lexical(text: str) -> list[str]:
    """Tokenize text while preserving tech symbols and removing common stop words."""
    if not text or not text.strip():
        return []
    raw_tokens = _TECH_TOKEN_RE.findall(text.lower())
    return [tok for tok in raw_tokens if tok not in _STOP_WORDS and (len(tok) > 1 or tok in {"c", "r"})]


def compute_tfidf_cosine(resume_text: str, jd_text: str) -> float:
    """Compute sublinear TF-IDF (1-2 gram) cosine similarity in [0.0, 1.0]."""
    res_tokens = tokenize_lexical(resume_text)
    jd_tokens = tokenize_lexical(jd_text)
    if not res_tokens or not jd_tokens:
        return 0.0

    vectorizer = TfidfVectorizer(
        tokenizer=tokenize_lexical,
        token_pattern=None,
        lowercase=False,
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    try:
        matrix = vectorizer.fit_transform([resume_text, jd_text])
    except ValueError:
        return 0.0

    score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    return round(min(1.0, max(0.0, score)), 4)


def compute_bm25_normalized(resume_text: str, jd_text: str) -> float:
    """Compute length-normalized, saturation-capped BM25 similarity in [0.0, 1.0]."""
    res_tokens = tokenize_lexical(resume_text)
    jd_tokens = tokenize_lexical(jd_text)
    if not res_tokens or not jd_tokens:
        return 0.0

    corpus = [res_tokens, jd_tokens, *_BM25_BACKGROUND_DOCS]
    bm25 = BM25Okapi(corpus)

    # Deduplicate JD query terms so repeated words in JD don't skew normalization
    query_terms = list(dict.fromkeys(jd_tokens))
    scores = bm25.get_scores(query_terms)

    resume_score = float(scores[0])
    ideal_score = float(scores[1])
    if ideal_score <= 1e-9:
        return 0.0

    normalized = resume_score / ideal_score
    return round(min(1.0, max(0.0, normalized)), 4)


def compute_lexical_similarity(resume_text: str, jd_text: str) -> LexicalMatchResult:
    """Compute combined BM25 + TF-IDF lexical similarity between a resume and JD."""
    tfidf = compute_tfidf_cosine(resume_text, jd_text)
    bm25 = compute_bm25_normalized(resume_text, jd_text)
    combined = round(0.5 * tfidf + 0.5 * bm25, 4)

    return LexicalMatchResult(
        tfidf_cosine=tfidf,
        bm25_normalized=bm25,
        combined_lexical=combined,
    )
