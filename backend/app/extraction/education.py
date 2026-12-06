"""Education degree level and field-of-study extractor."""

from __future__ import annotations

import re

from app.models.schemas import EducationEntry, SectionDetectionResult

# Ordered from highest degree rank (4 = PhD) down to Associate/Diploma (1)
_DEGREE_PATTERNS: list[tuple[int, str, str | None, re.Pattern[str]]] = [
    (
        4,
        "PhD",
        None,
        re.compile(
            r"\b(?:ph\.?\s*d\.?|doctor\s+of\s+philosophy|doctorate|doctoral\s+degree)\b",
            re.IGNORECASE,
        ),
    ),
    (
        3,
        "Masters",
        "Computer Science",
        re.compile(r"\b(?:mscs|mcs|m\.?s\.?\s*cs)\b", re.IGNORECASE),
    ),
    (
        3,
        "Masters",
        "Data Science",
        re.compile(r"\b(?:msds|m\.?s\.?\s*ds)\b", re.IGNORECASE),
    ),
    (
        3,
        "Masters",
        "Software Engineering",
        re.compile(r"\b(?:msse|m\.?s\.?\s*se)\b", re.IGNORECASE),
    ),
    (
        3,
        "Masters",
        "Business Administration",
        re.compile(r"\b(?:m\.?b\.?a\.?)\b", re.IGNORECASE),
    ),
    (
        3,
        "Masters",
        None,
        re.compile(
            r"\b(?:master(?:'?s)?(?:\s+of\s+(?:science|engineering|arts|technology))?|"
            r"m\.?\s*sc\.?|m\.?\s*s\.?(?=\s+(?:in\b|computer|data|software|artificial|information|electrical|mathematics|statistics|engineering))|"
            r"m\.?\s*phil\.?|m\.?\s*tech\.?|m\.?\s*eng\.?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        2,
        "Bachelors",
        "Computer Science",
        re.compile(r"\b(?:bscs|b\.?s\.?\s*cs|bcs)\b", re.IGNORECASE),
    ),
    (
        2,
        "Bachelors",
        "Software Engineering",
        re.compile(r"\b(?:bsse|b\.?s\.?\s*se)\b", re.IGNORECASE),
    ),
    (
        2,
        "Bachelors",
        "Data Science",
        re.compile(r"\b(?:bsds|b\.?s\.?\s*ds)\b", re.IGNORECASE),
    ),
    (
        2,
        "Bachelors",
        "Artificial Intelligence",
        re.compile(r"\b(?:bsai|b\.?s\.?\s*ai)\b", re.IGNORECASE),
    ),
    (
        2,
        "Bachelors",
        "Information Technology",
        re.compile(r"\b(?:bsit|b\.?s\.?\s*it)\b", re.IGNORECASE),
    ),
    (
        2,
        "Bachelors",
        "Business Administration",
        re.compile(r"\b(?:b\.?b\.?a\.?)\b", re.IGNORECASE),
    ),
    (
        2,
        "Bachelors",
        None,
        re.compile(
            r"\b(?:bachelor(?:'?s)?(?:\s+of\s+(?:science|engineering|arts|technology|computer\s+science))?|"
            r"b\.?\s*sc\.?(?:\s*\(?\s*hons\.?\s*\)?)?|"
            r"b\.?\s*s\.?(?=\s+(?:in\b|computer|data|software|artificial|information|cyber|electrical|mathematics|statistics|engineering|economics))|"
            r"b\.?\s*tech\.?|b\.?\s*eng\.?|b\.?\s*e\.?(?=\s+(?:in\b|computer|software|electrical|mechanical))|"
            r"undergraduate\s+degree)\b",
            re.IGNORECASE,
        ),
    ),
    (
        1,
        "Associate / Diploma",
        None,
        re.compile(
            r"\b(?:associate(?:'?s)?\s+degree|adp|hnd|higher\s+national\s+diploma|"
            r"diploma\s+in\s+[a-z]+|polytechnic\s+diploma)\b",
            re.IGNORECASE,
        ),
    ),
]

_FIELD_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Computer Science", re.compile(r"\b(?:computer\s+science|comp\s*sci)\b", re.IGNORECASE)),
    ("Data Science", re.compile(r"\b(?:data\s+science|data\s+analytics)\b", re.IGNORECASE)),
    ("Artificial Intelligence", re.compile(r"\b(?:artificial\s+intelligence|machine\s+learning)\b", re.IGNORECASE)),
    ("Software Engineering", re.compile(r"\bsoftware\s+engineering\b", re.IGNORECASE)),
    ("Information Technology", re.compile(r"\b(?:information\s+technology|information\s+systems)\b", re.IGNORECASE)),
    ("Cybersecurity", re.compile(r"\b(?:cyber\s*security|information\s+security)\b", re.IGNORECASE)),
    ("Computer Engineering", re.compile(r"\bcomputer\s+engineering\b", re.IGNORECASE)),
    ("Electrical Engineering", re.compile(r"\belectrical\s+(?:&\s*computer\s+)?engineering\b", re.IGNORECASE)),
    ("Mathematics & Statistics", re.compile(r"\b(?:mathematics|applied\s+math|statistics)\b", re.IGNORECASE)),
    ("Business Administration", re.compile(r"\b(?:business\s+administration|management\s+sciences|finance|economics)\b", re.IGNORECASE)),
]


def _detect_field(line: str, preset_field: str | None) -> str:
    if preset_field:
        return preset_field
    for canonical_field, pattern in _FIELD_PATTERNS:
        if pattern.search(line):
            return canonical_field
    return ""


def _format_degree_label(level: str, field: str) -> str:
    short_prefix = {
        "PhD": "PhD",
        "Masters": "MS",
        "Bachelors": "BS",
        "Associate / Diploma": "Associate / Diploma",
    }.get(level, level)
    if field:
        return f"{short_prefix} {field}"
    return level


def extract_education_from_text(text: str) -> tuple[list[EducationEntry], str, int]:
    """Extract degree entries, highest degree label, and highest rank from text."""
    if not text or not text.strip():
        return [], "", 0

    entries: list[EducationEntry] = []
    seen_keys: set[tuple[int, str]] = set()

    for line in text.splitlines():
        cleaned = line.strip()
        if not cleaned:
            continue

        for rank, level, preset_field, pattern in _DEGREE_PATTERNS:
            if not pattern.search(cleaned):
                continue
            field = _detect_field(cleaned, preset_field)
            key = (rank, field.lower())
            if key not in seen_keys:
                seen_keys.add(key)
                entries.append(
                    EducationEntry(
                        degree_level=level,
                        degree_rank=rank,
                        field_of_study=field,
                        raw_text=cleaned,
                    )
                )
            # Only take the highest-rank match per line
            break

    if not entries:
        return [], "", 0

    entries.sort(key=lambda e: (e.degree_rank, bool(e.field_of_study)), reverse=True)
    top = entries[0]
    highest_label = _format_degree_label(top.degree_level, top.field_of_study)
    return entries, highest_label, top.degree_rank


def extract_education(
    sections: SectionDetectionResult,
    fallback_text: str = "",
) -> tuple[list[EducationEntry], str, int]:
    """Extract education primarily from the Education section, falling back to full text."""
    edu_section = sections.sections.get("education")
    if edu_section and edu_section.text.strip():
        entries, highest, rank = extract_education_from_text(edu_section.text)
        if entries:
            return entries, highest, rank

    if fallback_text:
        return extract_education_from_text(fallback_text)

    return [], "", 0
