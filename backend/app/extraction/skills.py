"""spaCy PhraseMatcher / EntityRuler skill extractor and alias normalizer."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import spacy
from spacy.language import Language
from spacy.matcher import PhraseMatcher
from spacy.tokens import Span
from spacy.util import filter_spans

from app.core.config import DATA_DIR

TAXONOMY_PATH = DATA_DIR / "taxonomy" / "skills.json"

# Short or English-colliding terms that require strict case / context guards
_STRICT_UPPERCASE_TERMS: frozenset[str] = frozenset(
    {
        "c",
        "r",
        "ai",
        "ml",
        "dl",
        "cv",
        "rl",
        "bi",
        "fp",
        "qa",
        "ui",
        "ux",
        "sh",
        "py",
        "ts",
        "tf",
        "js",
        "db",
        "cd",
        "ci",
        "os",
        "ip",
        "s3",
        "ec2",
        "eks",
        "ecs",
        "iam",
        "sqs",
        "sns",
        "rds",
        "ado",
        "aks",
        "gke",
        "gcp",
        "aws",
        "eda",
        "oop",
        "dsa",
        "tdd",
        "bdd",
        "sre",
        "soc",
        "waf",
        "sso",
        "mfa",
        "ner",
        "ocr",
        "asr",
        "rag",
        "llm",
        "xai",
        "pil",
        "dvc",
        "etl",
        "elt",
        "iot",
        "ros",
        "sap",
        "pmp",
        "seo",
        "pwa",
        "mui",
        "rtk",
        "gql",
        "sql",
        "php",
        "css",
        "xml",
        "yml",
        "api",
    }
)

# Phrases where capital 'Go' is an English verb rather than the Go language
_GO_FALSE_FOLLOWERS: frozenset[str] = frozenset(
    {
        "to",
        "through",
        "ahead",
        "back",
        "beyond",
        "from",
        "into",
        "live",
        "on",
        "out",
        "over",
        "up",
        "down",
    }
)


@lru_cache(maxsize=1)
def load_skill_taxonomy(path: Path | None = None) -> tuple[list[dict], dict[str, str]]:
    """Load skills.json and return (entries, lowercase_term -> canonical_name)."""
    target = path or TAXONOMY_PATH
    data = json.loads(target.read_text(encoding="utf-8"))
    entries: list[dict] = data.get("skills", [])
    term_to_canonical: dict[str, str] = {}

    for entry in entries:
        canonical = entry["canonical"].strip()
        term_to_canonical[canonical.lower()] = canonical
        for alias in entry.get("aliases", []):
            alias_clean = alias.strip()
            if alias_clean:
                term_to_canonical[alias_clean.lower()] = canonical

    return entries, term_to_canonical


@lru_cache(maxsize=1)
def _get_spacy_nlp() -> Language:
    """Load en_core_web_sm when installed; fall back cleanly to blank('en') tokenizer."""
    try:
        return spacy.load("en_core_web_sm", disable=["ner", "parser", "lemmatizer"])
    except OSError:
        return spacy.blank("en")


@lru_cache(maxsize=1)
def _build_phrase_matcher() -> tuple[Language, PhraseMatcher, dict[str, str]]:
    """Compile a case-insensitive spaCy PhraseMatcher over the full skill taxonomy."""
    nlp = _get_spacy_nlp()
    entries, term_to_canonical = load_skill_taxonomy()
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

    for entry in entries:
        canonical = entry["canonical"].strip()
        surfaces = [canonical, *(a.strip() for a in entry.get("aliases", []) if a.strip())]
        patterns = [nlp.make_doc(term) for term in surfaces if term]
        if patterns:
            matcher.add(canonical, patterns)

    return nlp, matcher, term_to_canonical


def _passes_token_guard(span: Span, canonical: str, full_text: str) -> bool:
    """Prevent false positives on single-letter or English-colliding tech tokens."""
    surface = span.text
    lower = surface.lower()
    start_char = span.start_char
    end_char = span.end_char

    # Ensure match is not glued to alphanumeric chars (e.g. inside a word or identifier)
    if start_char > 0 and full_text[start_char - 1].isalnum():
        return False
    if end_char < len(full_text) and full_text[end_char].isalnum():
        return False

    # Guard single-letter C / R against 'C++', 'C#', 'R&D', 'C.', or lowercase letters
    if lower in {"c", "r"}:
        if surface != surface.upper():
            return False
        if end_char < len(full_text) and full_text[end_char] in {"+", "#", "&", "."}:
            return False
        if start_char > 0 and full_text[start_char - 1] in {".", "/", "&"}:
            return False
        # Reject outline labels like '(C)' or 'C)'
        if end_char < len(full_text) and full_text[end_char] == ")":
            return False
        return True

    # Guard 'Go' (language) vs English verb 'go' / 'Go to market'
    if lower == "go":
        if surface not in {"Go", "GO"}:
            return False
        if span.end < len(span.doc):
            next_tok = span.doc[span.end].text.lower()
            if next_tok in _GO_FALSE_FOLLOWERS:
                return False
        return True

    # Guard short acronyms / abbreviations that collide with common words if lowercase
    if lower in _STRICT_UPPERCASE_TERMS and len(lower) <= 3:
        # Allow exact uppercase ('AI', 'ML', 'JS', 'TS', 'SQL') or titlecase for a few
        if surface != surface.upper():
            # Allow 'py'/'js'/'ts' only when preceded by '.' or in slash pairs like 'js/ts'
            prev_ch = full_text[start_char - 1] if start_char > 0 else ""
            next_ch = full_text[end_char] if end_char < len(full_text) else ""
            if not (lower in {"js", "ts", "py", "ml", "ai", "bi", "qa", "ui", "ux"} and (prev_ch in {"/", ","} or next_ch in {"/", ","})):
                return False
        # Reject 'CV' when used to mean 'resume / curriculum vitae' rather than Computer Vision
        if lower == "cv":
            window_start = max(0, start_char - 25)
            window_end = min(len(full_text), end_char + 25)
            window = full_text[window_start:window_end].lower()
            if any(hint in window for hint in ("resume", "curriculum", "upload", "submit", "your cv", "my cv", "pdf")):
                return False

    # Reject 'rest' when used as English noun ('rest of the team')
    if lower == "rest":
        if surface != "REST":
            return False

    # Reject 'lambda' when lowercase unless near AWS/serverless context
    if lower == "lambda" and surface != "Lambda":
        window = full_text[max(0, start_char - 30) : min(len(full_text), end_char + 30)].lower()
        if "aws" not in window and "serverless" not in window:
            return False

    # Reject 'echo' / 'fiber' / 'gin' / 'ray' / 'rust' / 'swift' / 'dart' / 'spark' / 'chef' / 'puppet'
    # when lowercase and clearly ordinary prose (keep capitalized or skill-list occurrences)
    if lower in {"echo", "fiber", "gin", "ray", "chef", "puppet", "linear", "sanity", "vault", "sketch", "expo", "neon", "ionic"}:
        if surface == lower:
            return False

    return True


def extract_skills(text: str) -> tuple[list[str], dict[str, str]]:
    """Extract canonical normalized skills and matched aliases from raw text.

    Returns:
        (canonical_skills, aliases_matched)
    """
    if not text or not text.strip():
        return [], {}

    nlp, matcher, _ = _build_phrase_matcher()
    doc = nlp(text)
    raw_matches = matcher(doc)

    # Convert matches to spans and keep longest non-overlapping spans first
    # (prevents 'C' from firing inside 'C++' or 'C#', and 'Java' inside 'JavaScript')
    span_to_canonical: dict[tuple[int, int], str] = {}
    spans: list[Span] = []
    for match_id, start, end in raw_matches:
        canonical = nlp.vocab.strings[match_id]
        span = doc[start:end]
        key = (start, end)
        if key not in span_to_canonical:
            span_to_canonical[key] = canonical
            spans.append(span)

    filtered_spans = filter_spans(spans)

    seen: set[str] = set()
    skills: list[str] = []
    aliases_matched: dict[str, str] = {}

    for span in filtered_spans:
        canonical = span_to_canonical[(span.start, span.end)]
        if not _passes_token_guard(span, canonical, text):
            continue

        if canonical not in seen:
            seen.add(canonical)
            skills.append(canonical)

        surface = span.text.strip()
        if surface.lower() != canonical.lower() and surface not in aliases_matched:
            aliases_matched[surface] = canonical

    # Also catch explicit punctuated skills that spaCy may split unexpectedly (e.g., '.NET', 'ASP.NET')
    for pattern, canonical in (
        (re.compile(r"(?<!\w)ASP\.NET(?:\s+Core)?(?!\w)", re.IGNORECASE), "ASP.NET"),
        (re.compile(r"(?<!\w)\.NET(?:\s+Core)?(?!\w)", re.IGNORECASE), ".NET"),
    ):
        for m in pattern.finditer(text):
            if canonical not in seen:
                seen.add(canonical)
                skills.append(canonical)
            surface = m.group(0).strip()
            if surface.lower() != canonical.lower() and surface not in aliases_matched:
                aliases_matched[surface] = canonical

    return skills, aliases_matched
