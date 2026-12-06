"""Work-history date-range parser and overlap-merging experience calculator."""

from __future__ import annotations

import re
from datetime import date

from dateutil import parser as dateutil_parser

from app.models.schemas import ExperienceEntry, SectionDetectionResult

_PRESENT_RE = r"(?:present|current|now|ongoing|till\s+date|to\s+date)"
_MONTH_NAME_RE = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|"
    r"nov(?:ember)?|dec(?:ember)?)\.?"
)
_RANGE_SEP_RE = r"\s*(?:-|–|—|\bto\b)\s*"

# Ordered from most specific format to least specific format
_DATE_RANGE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "month_year",
        re.compile(
            rf"(?P<start>{_MONTH_NAME_RE}\s+'?\d{{2,4}})"
            rf"{_RANGE_SEP_RE}"
            rf"(?P<end>{_PRESENT_RE}|{_MONTH_NAME_RE}\s+'?\d{{2,4}})",
            re.IGNORECASE,
        ),
    ),
    (
        "numeric_slash",
        re.compile(
            rf"(?P<start>(?:0?[1-9]|1[0-2])/\d{{4}})"
            rf"{_RANGE_SEP_RE}"
            rf"(?P<end>{_PRESENT_RE}|(?:0?[1-9]|1[0-2])/\d{{4}})",
            re.IGNORECASE,
        ),
    ),
    (
        "iso_year_month",
        re.compile(
            rf"(?P<start>(?:19|20)\d{{2}}-(?:0[1-9]|1[0-2]))"
            rf"{_RANGE_SEP_RE}"
            rf"(?P<end>{_PRESENT_RE}|(?:19|20)\d{{2}}-(?:0[1-9]|1[0-2]))",
            re.IGNORECASE,
        ),
    ),
    (
        "year_only",
        re.compile(
            rf"(?<!\d)(?P<start>(?:19|20)\d{{2}})"
            rf"{_RANGE_SEP_RE}"
            rf"(?P<end>{_PRESENT_RE}|(?:19|20)\d{{2}})(?!\d)",
            re.IGNORECASE,
        ),
    ),
]

_SEASON_SINGLE_RE = re.compile(
    r"\b(?P<season>spring|summer|fall|autumn|winter)\s+(?P<year>(?:19|20)\d{2})\b",
    re.IGNORECASE,
)

_SEASON_MONTHS: dict[str, tuple[int, int]] = {
    "spring": (3, 5),
    "summer": (6, 8),
    "fall": (9, 11),
    "autumn": (9, 11),
    "winter": (12, 2),
}

_EXPLICIT_YEARS_RE = re.compile(
    r"\b(?P<years>\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:\w+\s+){0,3}experience\b",
    re.IGNORECASE,
)

_BULLET_PREFIX_RE = re.compile(r"^(?:[\u2022\u2023\u25e6\u2043\u25aa\u25b8\u25ba\-\*\–\—•·]+)\s+")
_HEADER_SPLIT_RE = re.compile(r"\s+(?:—|–|-|\||·|•|@|\bat\b)\s+", re.IGNORECASE)


def _parse_single_point(
    raw: str,
    style: str,
    is_end: bool,
    ref: date,
) -> tuple[int, int, bool] | None:
    """Parse one endpoint of a date range into (year, month, is_current)."""
    cleaned = raw.strip().strip(".,()")
    if re.fullmatch(_PRESENT_RE, cleaned, re.IGNORECASE):
        return ref.year, ref.month, True

    if style == "year_only":
        year = int(cleaned)
        month = 12 if is_end else 1
        if is_end and year == ref.year:
            month = ref.month
        return year, month, False

    if style == "numeric_slash":
        m_str, y_str = cleaned.split("/")
        return int(y_str), int(m_str), False

    if style == "iso_year_month":
        y_str, m_str = cleaned.split("-")
        return int(y_str), int(m_str), False

    # month_year (e.g., 'Jan 2022', "Sept '21", 'October 2024')
    normalized = re.sub(r"'(\d{2})\b", r"20\1", cleaned)
    try:
        dt = dateutil_parser.parse(normalized, default=date(ref.year, 1, 1))
        if 1970 <= dt.year <= ref.year + 1:
            return dt.year, dt.month, False
    except (ValueError, OverflowError):
        return None
    return None


def _to_month_index(year: int, month: int) -> int:
    return year * 12 + (month - 1)


def merge_month_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent inclusive (start_idx, end_idx) month intervals."""
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda pair: (pair[0], pair[1]))
    merged: list[tuple[int, int]] = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end + 1:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def _find_date_range_in_line(
    line: str,
    ref: date,
) -> tuple[str, str, int, int, int, int, bool] | None:
    """Return (raw_match, style, s_yr, s_mo, e_yr, e_mo, is_current) if a date range exists."""
    for style, pattern in _DATE_RANGE_PATTERNS:
        m = pattern.search(line)
        if not m:
            continue
        start_parsed = _parse_single_point(m.group("start"), style, is_end=False, ref=ref)
        end_parsed = _parse_single_point(m.group("end"), style, is_end=True, ref=ref)
        if not start_parsed or not end_parsed:
            continue
        s_yr, s_mo, _ = start_parsed
        e_yr, e_mo, is_curr = end_parsed
        if _to_month_index(e_yr, e_mo) < _to_month_index(s_yr, s_mo):
            continue
        return m.group(0).strip(), style, s_yr, s_mo, e_yr, e_mo, is_curr

    season_m = _SEASON_SINGLE_RE.search(line)
    if season_m:
        season = season_m.group("season").lower()
        year = int(season_m.group("year"))
        s_mo, e_mo = _SEASON_MONTHS[season]
        e_yr = year + 1 if e_mo < s_mo else year
        return season_m.group(0).strip(), "season_year", year, s_mo, e_yr, e_mo, False

    return None


def _split_role_and_company(header_text: str) -> tuple[str, str]:
    """Split a role header line like 'Data Analyst — Acme Corp' into (title, company)."""
    cleaned = re.sub(r"[\(\)\[\],]+$", "", header_text).strip(" -–—|")
    if not cleaned:
        return "", ""
    parts = [p.strip() for p in _HEADER_SPLIT_RE.split(cleaned, maxsplit=1) if p.strip()]
    if len(parts) == 2:
        return parts[0], parts[1]
    return cleaned, ""


def extract_experience(
    sections: SectionDetectionResult,
    reference_date: date | None = None,
) -> tuple[float, list[ExperienceEntry], list[str]]:
    """Compute overlap-safe work experience years strictly from the Experience section.

    Returns:
        (years_of_experience, experience_entries, date_styles_used)
    """
    ref = reference_date or date.today()
    exp_section = sections.sections.get("experience")
    entries: list[ExperienceEntry] = []
    intervals: list[tuple[int, int]] = []
    styles_seen: list[str] = []

    if exp_section and exp_section.text.strip():
        raw_lines = [ln.strip() for ln in exp_section.text.splitlines() if ln.strip()]
        current_entry: ExperienceEntry | None = None
        prev_non_bullet_line = ""

        for line in raw_lines:
            is_bullet = bool(_BULLET_PREFIX_RE.match(line))
            date_hit = None if is_bullet else _find_date_range_in_line(line, ref)

            if date_hit is not None:
                raw_range, style, s_yr, s_mo, e_yr, e_mo, is_curr = date_hit
                start_idx = _to_month_index(s_yr, s_mo)
                end_idx = _to_month_index(e_yr, e_mo)
                months = max(1, end_idx - start_idx + 1)

                intervals.append((start_idx, end_idx))
                if style not in styles_seen:
                    styles_seen.append(style)

                # Extract title & company from text remaining on the date line or previous header line
                leftover = line.replace(raw_range, "").strip(" ()[]|-–—,")
                header_candidate = leftover if len(leftover) >= 3 else prev_non_bullet_line
                title, company = _split_role_and_company(header_candidate)

                current_entry = ExperienceEntry(
                    title=title,
                    company=company,
                    raw_date_range=raw_range,
                    date_style=style,
                    start_year=s_yr,
                    start_month=s_mo,
                    end_year=e_yr,
                    end_month=e_mo,
                    is_current=is_curr,
                    months=months,
                    bullets=[],
                )
                entries.append(current_entry)
                prev_non_bullet_line = ""
                continue

            if is_bullet:
                bullet_text = _BULLET_PREFIX_RE.sub("", line).strip()
                if current_entry is not None and bullet_text:
                    current_entry.bullets.append(bullet_text)
            else:
                prev_non_bullet_line = line

    if intervals:
        merged = merge_month_intervals(intervals)
        total_months = sum((end - start + 1) for start, end in merged)
        years = round(total_months / 12.0, 2)
        return years, entries, styles_seen

    # Fallback: check explicit phrasing ('3+ years of experience') in Experience or Summary
    fallback_texts: list[str] = []
    if exp_section and exp_section.text:
        fallback_texts.append(exp_section.text)
    summary_section = sections.sections.get("summary")
    if summary_section and summary_section.text:
        fallback_texts.append(summary_section.text)

    for text in fallback_texts:
        match = _EXPLICIT_YEARS_RE.search(text)
        if match:
            years = round(float(match.group("years")), 2)
            return years, entries, styles_seen

    return 0.0, entries, styles_seen
