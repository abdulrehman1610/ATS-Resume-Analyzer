"""Dynamic job description analyzer (Required/Preferred split + 3-priority seniority resolver)."""

from __future__ import annotations

import re

from app.core.config import get_weights_config
from app.extraction.education import extract_education_from_text
from app.extraction.skills import extract_skills
from app.models.schemas import JDRequirements, SenioritySource

_PREFERRED_HEADING_RE = re.compile(
    r"^\s*(?:preferred|nice[\s-]+to[\s-]+have|good[\s-]+to[\s-]+have|bonus|desired|"
    r"optional|plus(?:es)?|preferred\s+(?:skills|qualifications|experience)|"
    r"bonus\s+(?:skills|points)|what\s+sets\s+you\s+apart)\b",
    re.IGNORECASE,
)

_REQUIRED_HEADING_RE = re.compile(
    r"^\s*(?:required|must[\s-]+have|requirements|qualifications|minimum\s+qualifications|"
    r"required\s+(?:skills|qualifications|experience)|core\s+requirements|"
    r"essential\s+(?:skills|requirements)|what\s+you(?:'ll|\s+will)?\s+bring|"
    r"who\s+you\s+are)\b",
    re.IGNORECASE,
)

_NEUTRAL_HEADING_RE = re.compile(
    r"^\s*(?:about\s+us|about\s+the\s+(?:role|company|team)|benefits|perks|"
    r"compensation|salary|how\s+to\s+apply|equal\s+opportunity)\b",
    re.IGNORECASE,
)

_INLINE_PREFERRED_RE = re.compile(
    r"\b(?:nice[\s-]+to[\s-]+have|good[\s-]+to[\s-]+have|preferred|bonus|"
    r"is\s+a\s+plus|as\s+a\s+plus|a\s+big\s+plus|optional|advantageous|would\s+be\s+an?\s+advantage)\b",
    re.IGNORECASE,
)

_INLINE_REQUIRED_RE = re.compile(
    r"\b(?:must[\s-]+have|required|mandatory|essential|strong\s+proficiency)\b",
    re.IGNORECASE,
)

_EXPLICIT_TITLE_RE = re.compile(
    r"(?:(?:job\s+title|role|position|title)\s*[:\-]\s*(?P<labeled>[^\n.;,]{3,64}))|"
    r"(?:(?:looking\s+for|hiring|seeking)\s+(?:an?\s+)?(?P<seeking>[A-Za-z0-9/+#.\- ]{3,56}?)"
    r"(?:\s+(?:to\s+|who\s+|with\s+|for\s+|at\s+|in\s+)|[.,;\n]|$))",
    re.IGNORECASE,
)

_ROLE_HINT_RE = re.compile(
    r"\b(?:engineer|developer|scientist|analyst|architect|designer|manager|lead|"
    r"intern|trainee|specialist|consultant|administrator|devops|sre|qa|researcher)\b",
    re.IGNORECASE,
)


def extract_jd_target_title(jd_text: str) -> str:
    """Extract the target role title from explicit JD cues or the opening title line."""
    if not jd_text or not jd_text.strip():
        return ""

    lines = [ln.strip() for ln in jd_text.splitlines() if ln.strip()]
    if lines:
        first = lines[0].strip(" -–—:|#")
        if len(first.split()) <= 7 and len(first) <= 64 and _ROLE_HINT_RE.search(first):
            if not first.lower().startswith(("we are", "about ", "required", "responsibilities")):
                return first

    match = _EXPLICIT_TITLE_RE.search(jd_text)
    if match:
        candidate = (match.group("labeled") or match.group("seeking") or "").strip(" -–—:|.,;")
        if candidate and len(candidate.split()) <= 8:
            return candidate

    return lines[0][:60] if lines else ""


def _split_into_clauses(line: str) -> list[str]:
    """Split a multi-sentence line into individual clauses for inline cue routing."""
    if not re.search(r"[.;]\s+", line):
        return [line]
    return [part.strip() for part in re.split(r"(?<=[.;])\s+", line) if part.strip()]


def split_jd_required_preferred_skills(
    jd_text: str,
) -> tuple[list[str], list[str], list[str]]:
    """Split extracted JD skills into required vs preferred lists using cue phrases.

    Returns:
        (required_skills, preferred_skills, all_skills)
    """
    if not jd_text or not jd_text.strip():
        return [], [], []

    mode = "required"
    required_chunks: list[str] = []
    preferred_chunks: list[str] = []

    for raw_line in jd_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Update section-level mode on short heading lines
        is_short_header = len(line.split()) <= 7 and (
            line.endswith(":") or not line.startswith(("-", "*", "•"))
        )
        if is_short_header:
            if _PREFERRED_HEADING_RE.match(line):
                mode = "preferred"
                remainder = line.split(":", 1)[1].strip() if ":" in line else ""
                if remainder:
                    preferred_chunks.append(remainder)
                continue
            if _REQUIRED_HEADING_RE.match(line):
                mode = "required"
                remainder = line.split(":", 1)[1].strip() if ":" in line else ""
                if remainder:
                    required_chunks.append(remainder)
                continue
            if _NEUTRAL_HEADING_RE.match(line):
                mode = "neutral"
                continue

        if mode == "neutral":
            continue

        # Route each clause independently so inline 'nice to have' / 'is a plus' splits cleanly
        for clause in _split_into_clauses(line):
            if _INLINE_PREFERRED_RE.search(clause) and not _INLINE_REQUIRED_RE.search(clause):
                preferred_chunks.append(clause)
            elif _INLINE_REQUIRED_RE.search(clause):
                required_chunks.append(clause)
            elif mode == "preferred":
                preferred_chunks.append(clause)
            else:
                required_chunks.append(clause)

    req_skills, _ = extract_skills("\n".join(required_chunks))
    pref_raw, _ = extract_skills("\n".join(preferred_chunks))

    req_set = set(req_skills)
    pref_skills = [skill for skill in pref_raw if skill not in req_set]
    all_skills = req_skills + pref_skills

    # Edge case: if every skill landed in preferred and none in required, keep as-is
    return req_skills, pref_skills, all_skills


_EXACT_YEARS_PATTERNS: list[re.Pattern[str]] = [
    # Ranges: '2-4 years', '0–2 yrs', '3 to 5 years' -> take minimum floor
    re.compile(
        r"(?<!\w)(?P<min>\d+(?:\.\d+)?)\s*(?:-|–|—|\bto\b)\s*\d+(?:\.\d+)?\+?\s*(?:years?|yrs?)\b"
        r"(?!\s+(?:degree|bachelor|bs|ba|university|program|ago|old))",
        re.IGNORECASE,
    ),
    # Explicit lower-bound or count: '5+ years', 'at least 2 years', 'minimum of 3 years'
    re.compile(
        r"(?:(?:minimum(?:\s+of)?|at\s+least|over|more\s+than)\s+)?(?P<min>\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\b"
        r"(?:\s+of)?(?:\s+[a-zA-Z0-9/+\-]+){0,4}\s+(?:experience|exp\b|hands-on|background|in\s+)",
        re.IGNORECASE,
    ),
    # Explicit plus suffix: '5+ years'
    re.compile(
        r"(?<!\w)(?P<min>\d+(?:\.\d+)?)\+\s*(?:years?|yrs?)\b"
        r"(?!\s+(?:degree|bachelor|ago|old))",
        re.IGNORECASE,
    ),
]

_DEGREE_YEAR_CONTEXT_RE = re.compile(
    r"\b\d+\s*[- ]?years?\s+(?:degree|bachelor|undergraduate|university|college|program|ago|old)\b",
    re.IGNORECASE,
)

_REPORTING_LINE_RE = re.compile(
    r"\b(?:report(?:ing)?\s+to|mentored\s+by|guided\s+by|supervised\s+by|"
    r"work(?:ing)?\s+(?:closely\s+)?with\s+(?:our\s+)?(?:senior|lead|principal)|"
    r"collaborate\s+with\s+(?:our\s+)?(?:senior|lead|principal))[^.\n]*",
    re.IGNORECASE,
)


def _extract_exact_years_from_jd(jd_text: str) -> float | None:
    """Priority 1: Extract exact minimum required years of experience from a JD."""
    working = _DEGREE_YEAR_CONTEXT_RE.sub(" ", jd_text)
    candidates: list[float] = []

    for pattern in _EXACT_YEARS_PATTERNS:
        spans_to_mask: list[tuple[int, int]] = []
        for match in pattern.finditer(working):
            try:
                val = float(match.group("min"))
            except (TypeError, ValueError):
                continue
            if 0.0 <= val <= 30.0:
                candidates.append(val)
                spans_to_mask.append(match.span())
        # Mask matched range spans so '2-3 years' is not re-matched as standalone '3 years'
        if spans_to_mask:
            chars = list(working)
            for start, end in spans_to_mask:
                for i in range(start, end):
                    chars[i] = " "
            working = "".join(chars)

    if not candidates:
        return None
    # When multiple requirements exist (e.g. '5+ years overall' and '2+ years Docker'),
    # the highest minimum floor governs overall role seniority.
    return round(max(candidates), 2)


def _match_tier_keywords(text: str) -> tuple[str, float, int] | None:
    """Match configured seniority tier keywords using word boundaries."""
    if not text or not text.strip():
        return None

    seniority_cfg = get_weights_config().jd_seniority
    lower = text.lower()

    for tier in seniority_cfg.tiers:
        for kw in tier.keywords:
            kw_clean = kw.strip().lower()
            if not kw_clean:
                continue
            pattern = re.compile(rf"(?<!\w){re.escape(kw_clean)}(?!\w)")
            if pattern.search(lower):
                return tier.name, tier.years_required, tier.max_pages
    return None


def resolve_jd_seniority(
    jd_text: str,
    target_title: str = "",
) -> tuple[float, int, str, SenioritySource]:
    """Resolve (years_required, max_pages, seniority_tier, seniority_source) in 3 priorities.

    1. Exact numeric years in JD -> mapped max_pages from weights.yaml
    2. Seniority tier keywords (title checked before body, ignoring reporting lines)
    3. Configured fallback (0.0 yrs, 2 pages)
    """
    seniority_cfg = get_weights_config().jd_seniority

    # Priority 1: Exact years mentioned in JD
    exact_years = _extract_exact_years_from_jd(jd_text)
    if exact_years is not None:
        max_pages = seniority_cfg.fallback.max_pages
        tier_label = "mid_level"
        for bucket in sorted(seniority_cfg.exact_years_page_limits, key=lambda b: b.max_years):
            if exact_years <= bucket.max_years:
                max_pages = bucket.max_pages
                tier_label = bucket.tier_label
                break
        return exact_years, max_pages, tier_label, "exact_years"

    # Priority 2: Seniority tier keyword (check title first to avoid 'mentored by senior engineers')
    title_hit = _match_tier_keywords(target_title)
    if title_hit is not None:
        tier_name, years_req, max_pages = title_hit
        return years_req, max_pages, tier_name, "tier_keyword"

    sanitized_body = _REPORTING_LINE_RE.sub(" ", jd_text)
    body_hit = _match_tier_keywords(sanitized_body)
    if body_hit is not None:
        tier_name, years_req, max_pages = body_hit
        return years_req, max_pages, tier_name, "tier_keyword"

    # Priority 3: Fallback
    fb = seniority_cfg.fallback
    return fb.years_required, fb.max_pages, fb.tier_label, "fallback"


def analyze_job_description(jd_text: str) -> JDRequirements:
    """Extract structured skills, target title, degree, and dynamic seniority tier from a JD."""
    target_title = extract_jd_target_title(jd_text)
    required_skills, preferred_skills, all_skills = split_jd_required_preferred_skills(jd_text)
    _, required_degree, required_degree_rank = extract_education_from_text(jd_text)
    years_required, max_pages, seniority_tier, seniority_source = resolve_jd_seniority(
        jd_text,
        target_title=target_title,
    )

    return JDRequirements(
        target_title=target_title,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        all_skills=all_skills,
        years_required=years_required,
        max_pages=max_pages,
        seniority_tier=seniority_tier,
        seniority_source=seniority_source,
        required_degree=required_degree,
        required_degree_rank=required_degree_rank,
    )
