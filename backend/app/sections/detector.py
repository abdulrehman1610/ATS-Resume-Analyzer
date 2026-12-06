"""Heading dictionary and RapidFuzz fuzzy resume section detector."""

from __future__ import annotations

import re

from rapidfuzz import fuzz, process

from app.core.config import get_ats_rules_config
from app.models.schemas import (
    DetectedSection,
    ParsedDocument,
    SectionDetectionResult,
)

FUZZY_HEADING_THRESHOLD = 85.0

# Canonical 7 sections defined in PRD FR2 + common standard resume heading variants
CANONICAL_HEADINGS: dict[str, tuple[str, ...]] = {
    "summary": (
        "summary",
        "professional summary",
        "career summary",
        "executive summary",
        "profile",
        "professional profile",
        "objective",
        "career objective",
        "about me",
        "about",
        "overview",
    ),
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "career history",
        "relevant experience",
        "industry experience",
        "internships",
        "internship experience",
        "experience & internships",
    ),
    "education": (
        "education",
        "educational background",
        "academic background",
        "academic qualifications",
        "qualifications",
        "education & training",
        "academic history",
        "degrees",
    ),
    "skills": (
        "skills",
        "technical skills",
        "core skills",
        "key skills",
        "core competencies",
        "technical competencies",
        "skills & technologies",
        "skills and technologies",
        "technologies",
        "tech stack",
        "tools & technologies",
        "tools and technologies",
        "programming skills",
        "skills summary",
    ),
    "projects": (
        "projects",
        "key projects",
        "personal projects",
        "academic projects",
        "selected projects",
        "featured projects",
        "technical projects",
        "software projects",
        "portfolio",
    ),
    "certifications": (
        "certifications",
        "certificates",
        "licenses & certifications",
        "licenses and certifications",
        "certifications & licenses",
        "courses & certifications",
        "training & certifications",
        "professional certifications",
    ),
    "achievements": (
        "achievements",
        "awards",
        "awards & achievements",
        "honors & awards",
        "honors and awards",
        "honours & awards",
        "accomplishments",
        "key achievements",
        "honors",
        "publications & awards",
    ),
}

# Reverse lookup map: normalized phrase -> canonical section name
EXACT_HEADING_MAP: dict[str, str] = {
    phrase: canonical
    for canonical, phrases in CANONICAL_HEADINGS.items()
    for phrase in phrases
}

_ALL_HEADING_CHOICES: list[str] = list(EXACT_HEADING_MAP.keys())

# Known creative/non-standard headings frequently flagged by ATS parsers (PRD FR2)
CREATIVE_NON_STANDARD_HEADINGS: frozenset[str] = frozenset(
    {
        "my journey",
        "career journey",
        "my story",
        "where i've been",
        "where i have been",
        "where i worked",
        "what i do",
        "what i know",
        "what i bring",
        "who am i",
        "my toolbox",
        "toolbox",
        "my superpowers",
        "superpowers",
        "life so far",
        "the story so far",
        "background & story",
    }
)

_BULLET_PREFIX_RE = re.compile(r"^(?:[\u2022\u2023\u25e6\u2043\u25aa\u25b8\u25ba\-\*\–\—•·]+)\s+")
_LEADING_DECORATOR_RE = re.compile(r"^(?:\d+[\.\)]\s*|[\-\*\•\|_=~#]+\s*)")
_TRAILING_DECORATOR_RE = re.compile(r"[\s:\-\|_=~#]+$")
_INLINE_COLON_RE = re.compile(r"^([A-Za-z][A-Za-z &/]{1,36}):\s+(.+)$")


def normalize_heading_candidate(line: str) -> str:
    """Normalize a raw line into lowercase heading text without decorators."""
    cleaned = _LEADING_DECORATOR_RE.sub("", line.strip())
    cleaned = _TRAILING_DECORATOR_RE.sub("", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip().lower()


def _is_plausible_heading_line(raw_line: str, normalized: str) -> bool:
    """Reject body sentences, bullets, URLs, emails, comma lists, and numeric lines."""
    stripped = raw_line.strip()
    if not normalized or len(normalized) < 3 or len(normalized) > 48:
        return False
    if _BULLET_PREFIX_RE.match(stripped):
        return False
    words = normalized.split()
    if len(words) > 6:
        return False
    if "@" in stripped or "http" in normalized or "linkedin.com" in normalized:
        return False
    if "," in stripped or "|" in stripped:
        return False
    if stripped.endswith("."):
        return False
    if any(ch.isdigit() for ch in normalized):
        return False
    return True


def _fuzzy_match_heading(
    normalized: str,
    threshold: float = FUZZY_HEADING_THRESHOLD,
) -> tuple[str | None, float]:
    """Match a heading candidate via RapidFuzz token_sort_ratio (>= 85)."""
    if len(normalized) < 5:
        return None, 0.0

    best = process.extractOne(
        normalized,
        _ALL_HEADING_CHOICES,
        scorer=fuzz.token_sort_ratio,
        score_cutoff=threshold,
    )
    if best is None:
        return None, 0.0

    matched_phrase, score, _ = best
    # Guard against short-word accidental inflation
    if abs(len(normalized) - len(matched_phrase)) > max(6, len(matched_phrase) // 2):
        return None, 0.0
    return EXACT_HEADING_MAP[matched_phrase], round(float(score), 2)


def _match_heading(
    raw_line: str,
    fuzzy_threshold: float = FUZZY_HEADING_THRESHOLD,
) -> tuple[str | None, str, str | None, str, float]:
    """Match a line against exact dictionary first, then RapidFuzz fuzzy matching.

    Returns:
        (canonical_name, raw_heading, inline_remainder, match_type, match_score)
    """
    stripped = raw_line.strip()
    if not stripped:
        return None, "", None, "exact", 0.0

    # Check inline heading syntax such as 'Skills: Python, SQL, FastAPI'
    inline_match = _INLINE_COLON_RE.match(stripped)
    if inline_match:
        prefix = inline_match.group(1).strip()
        remainder = inline_match.group(2).strip()
        norm_prefix = normalize_heading_candidate(prefix)
        if norm_prefix in EXACT_HEADING_MAP:
            return EXACT_HEADING_MAP[norm_prefix], prefix, remainder, "exact", 100.0
        canonical_fuzzy, fuzzy_score = _fuzzy_match_heading(norm_prefix, fuzzy_threshold)
        if canonical_fuzzy is not None:
            return canonical_fuzzy, prefix, remainder, "fuzzy", fuzzy_score

    normalized = normalize_heading_candidate(stripped)
    if not _is_plausible_heading_line(stripped, normalized):
        return None, "", None, "exact", 0.0

    if normalized in EXACT_HEADING_MAP:
        return EXACT_HEADING_MAP[normalized], stripped, None, "exact", 100.0

    canonical_fuzzy, fuzzy_score = _fuzzy_match_heading(normalized, fuzzy_threshold)
    if canonical_fuzzy is not None:
        return canonical_fuzzy, stripped, None, "fuzzy", fuzzy_score

    return None, "", None, "exact", 0.0


def _is_non_standard_heading(raw_line: str, line_idx: int) -> bool:
    """Detect creative non-standard headings such as 'My Journey' or 'WHAT I KNOW'."""
    stripped = raw_line.strip()
    normalized = normalize_heading_candidate(stripped)
    if not _is_plausible_heading_line(stripped, normalized):
        return False

    if normalized in CREATIVE_NON_STANDARD_HEADINGS:
        return True

    # Standalone multi-word ALL-CAPS section banner below the candidate name header
    words = normalized.split()
    if line_idx >= 2 and 2 <= len(words) <= 4:
        alpha_chars = [ch for ch in stripped if ch.isalpha()]
        if alpha_chars and all(ch.isupper() for ch in alpha_chars):
            # Exclude lines with role/company separators ('DATA ANALYST - ACME')
            if not any(sep in stripped for sep in (" - ", " – ", " — ", " / ")):
                return True

    return False


def _extract_bullets(section_lines: list[str]) -> list[str]:
    """Extract cleaned bullet points from a section's body lines."""
    bullets: list[str] = []
    for line in section_lines:
        stripped = line.strip()
        if not stripped:
            continue
        if _BULLET_PREFIX_RE.match(stripped):
            cleaned = _BULLET_PREFIX_RE.sub("", stripped).strip()
            if cleaned:
                bullets.append(cleaned)
    return bullets


def detect_sections(
    source: str | ParsedDocument,
    fuzzy_threshold: float = FUZZY_HEADING_THRESHOLD,
) -> SectionDetectionResult:
    """Split a resume into canonical sections using exact + RapidFuzz matching."""
    if isinstance(source, ParsedDocument):
        lines = list(source.lines) if source.lines else [
            ln.strip() for ln in source.raw_text.splitlines() if ln.strip()
        ]
    else:
        lines = [ln.strip() for ln in source.splitlines() if ln.strip()]

    header_lines: list[str] = []
    sections: dict[str, DetectedSection] = {}
    section_order: list[str] = []
    non_standard_headings: list[str] = []

    current_key: str | None = None
    current_heading = ""
    current_match_type: str = "exact"
    current_score = 100.0
    current_start = 0
    current_lines: list[str] = []

    def _flush_current(end_idx: int) -> None:
        if current_key is None:
            return
        body_text = "\n".join(current_lines).strip()
        bullets = _extract_bullets(current_lines)
        if current_key in sections:
            existing = sections[current_key]
            merged_text = "\n".join(p for p in (existing.text, body_text) if p).strip()
            sections[current_key] = existing.model_copy(
                update={
                    "end_line": max(existing.end_line, end_idx),
                    "text": merged_text,
                    "bullets": existing.bullets + bullets,
                }
            )
        else:
            sections[current_key] = DetectedSection(
                canonical_name=current_key,
                raw_heading=current_heading,
                match_type=current_match_type,  # type: ignore[arg-type]
                match_score=current_score,
                start_line=current_start,
                end_line=end_idx,
                text=body_text,
                bullets=bullets,
            )
            section_order.append(current_key)

    for idx, line in enumerate(lines):
        canonical, raw_heading, remainder, match_type, score = _match_heading(
            line,
            fuzzy_threshold=fuzzy_threshold,
        )
        if canonical is not None:
            _flush_current(idx - 1)
            current_key = canonical
            current_heading = raw_heading
            current_match_type = match_type
            current_score = score
            current_start = idx
            current_lines = [remainder] if remainder else []
            continue

        if _is_non_standard_heading(line, idx):
            non_standard_headings.append(line.strip())

        if current_key is None:
            header_lines.append(line)
        else:
            current_lines.append(line)

    _flush_current(max(0, len(lines) - 1))

    required_core = get_ats_rules_config().thresholds.required_core_sections
    missing_core_sections = [
        sec
        for sec in required_core
        if sec not in sections or not sections[sec].text.strip()
    ]

    return SectionDetectionResult(
        header_block="\n".join(header_lines).strip(),
        sections=sections,
        section_order=section_order,
        missing_core_sections=missing_core_sections,
        non_standard_headings=non_standard_headings,
    )
