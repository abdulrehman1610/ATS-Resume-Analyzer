"""Heading dictionary and RapidFuzz fuzzy resume section detector."""

from __future__ import annotations

import re

from app.models.schemas import (
    DetectedSection,
    ParsedDocument,
    SectionDetectionResult,
)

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
    """Reject body sentences, URLs, emails, and numeric bullet lines."""
    if not normalized or len(normalized) < 3 or len(normalized) > 48:
        return False
    words = normalized.split()
    if len(words) > 6:
        return False
    if "@" in raw_line or "http" in normalized or "linkedin.com" in normalized:
        return False
    if raw_line.strip().endswith("."):
        return False
    if any(ch.isdigit() for ch in normalized):
        return False
    return True


def _match_heading(
    raw_line: str,
) -> tuple[str | None, str, str | None, str, float]:
    """Match a line against the canonical heading dictionary.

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

    normalized = normalize_heading_candidate(stripped)
    if not _is_plausible_heading_line(stripped, normalized):
        return None, "", None, "exact", 0.0

    if normalized in EXACT_HEADING_MAP:
        return EXACT_HEADING_MAP[normalized], stripped, None, "exact", 100.0

    return None, "", None, "exact", 0.0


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


def detect_sections(source: str | ParsedDocument) -> SectionDetectionResult:
    """Split a resume into canonical sections using the heading dictionary."""
    if isinstance(source, ParsedDocument):
        lines = list(source.lines) if source.lines else [
            ln.strip() for ln in source.raw_text.splitlines() if ln.strip()
        ]
    else:
        lines = [ln.strip() for ln in source.splitlines() if ln.strip()]

    header_lines: list[str] = []
    sections: dict[str, DetectedSection] = {}
    section_order: list[str] = []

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
            # Merge repeated sections (e.g., Experience continued on page 2)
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
        canonical, raw_heading, remainder, match_type, score = _match_heading(line)
        if canonical is not None:
            _flush_current(idx - 1)
            current_key = canonical
            current_heading = raw_heading
            current_match_type = match_type
            current_score = score
            current_start = idx
            current_lines = [remainder] if remainder else []
        else:
            if current_key is None:
                header_lines.append(line)
            else:
                current_lines.append(line)

    _flush_current(max(0, len(lines) - 1))

    return SectionDetectionResult(
        header_block="\n".join(header_lines).strip(),
        sections=sections,
        section_order=section_order,
    )
