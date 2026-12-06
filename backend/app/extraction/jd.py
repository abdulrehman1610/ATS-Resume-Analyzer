"""Dynamic job description analyzer (Required/Preferred split + 3-priority seniority resolver)."""

from __future__ import annotations

import re

from app.extraction.education import extract_education_from_text
from app.extraction.skills import extract_skills
from app.models.schemas import JDRequirements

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


def analyze_job_description(jd_text: str) -> JDRequirements:
    """Extract structured skills, target title, and degree requirements from a JD."""
    target_title = extract_jd_target_title(jd_text)
    required_skills, preferred_skills, all_skills = split_jd_required_preferred_skills(jd_text)
    _, required_degree, required_degree_rank = extract_education_from_text(jd_text)

    return JDRequirements(
        target_title=target_title,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        all_skills=all_skills,
        required_degree=required_degree,
        required_degree_rank=required_degree_rank,
    )
