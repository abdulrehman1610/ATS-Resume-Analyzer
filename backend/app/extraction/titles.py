"""Candidate job-title and role-title extractor."""

from __future__ import annotations

import re

from rapidfuzz import fuzz

from app.models.schemas import ExperienceEntry, SectionDetectionResult

_ROLE_KEYWORDS: tuple[str, ...] = (
    "engineer",
    "developer",
    "scientist",
    "analyst",
    "architect",
    "designer",
    "manager",
    "lead",
    "intern",
    "trainee",
    "consultant",
    "specialist",
    "administrator",
    "researcher",
    "director",
    "coordinator",
    "technician",
    "programmer",
    "coder",
    "tester",
    "qa",
    "devops",
    "sre",
    "scrum master",
    "product owner",
    "teaching assistant",
    "research assistant",
    "fellow",
)

_ROLE_KEYWORD_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(kw) for kw in _ROLE_KEYWORDS) + r")s?\b",
    re.IGNORECASE,
)

# Role family clusters so adjacent titles ('Data Analyst' <-> 'Data Scientist') get fair credit
_ROLE_FAMILIES: dict[str, tuple[str, ...]] = {
    "data_ml": (
        "data scientist",
        "data analyst",
        "machine learning",
        "ml engineer",
        "ai engineer",
        "nlp engineer",
        "data engineer",
        "bi analyst",
        "analytics",
    ),
    "backend": (
        "backend",
        "back-end",
        "python developer",
        "java developer",
        "node developer",
        "api engineer",
        "software engineer",
        "software developer",
        "systems engineer",
    ),
    "frontend": (
        "frontend",
        "front-end",
        "react developer",
        "web developer",
        "ui engineer",
        "javascript developer",
        "full stack",
        "full-stack",
        "fullstack",
    ),
    "mobile": (
        "mobile",
        "flutter",
        "android",
        "ios",
        "react native",
    ),
    "devops_cloud": (
        "devops",
        "cloud engineer",
        "site reliability",
        "sre",
        "infrastructure",
        "platform engineer",
    ),
    "qa_security": (
        "qa",
        "quality assurance",
        "test engineer",
        "sdet",
        "security",
        "cybersecurity",
        "penetration tester",
    ),
    "design_product": (
        "ui/ux",
        "ux designer",
        "ui designer",
        "product designer",
        "product manager",
        "project manager",
    ),
}

_SENIORITY_STRIP_RE = re.compile(
    r"\b(?:senior|sr\.?|junior|jr\.?|lead|principal|staff|associate|intern|internship|entry[- ]level|mid[- ]level|fresher)\b",
    re.IGNORECASE,
)
_BULLET_RE = re.compile(r"^(?:[\u2022\u2023\u25e6\u2043\u25aa\u25b8\u25ba\-\*\–\—•·]+)\s+")


def _clean_title_candidate(raw: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw).strip(" -–—|,:;()[]")
    return cleaned


def _looks_like_job_title(text: str) -> bool:
    if not text or len(text) < 4 or len(text) > 72:
        return False
    if "@" in text or "http" in text.lower() or "linkedin.com" in text.lower():
        return False
    if len(text.split()) > 8:
        return False
    return bool(_ROLE_KEYWORD_RE.search(text))


def _entry_recency_key(entry: ExperienceEntry) -> tuple[int, int, int]:
    """Sort key placing current roles first, then highest (end_year, end_month)."""
    return (
        1 if entry.is_current else 0,
        entry.end_year or 0,
        entry.end_month or 0,
    )


def extract_titles(
    sections: SectionDetectionResult,
    experience_entries: list[ExperienceEntry] | None = None,
) -> tuple[list[str], str]:
    """Extract candidate job titles and identify the most recent role title.

    Returns:
        (titles, most_recent_title)
    """
    entries = experience_entries or []
    titles: list[str] = []
    seen: set[str] = set()
    most_recent_title = ""

    # 1. Rank experience entries by recency to pick most_recent_title accurately
    ranked_entries = sorted(entries, key=_entry_recency_key, reverse=True)
    for entry in ranked_entries:
        candidate = _clean_title_candidate(entry.title)
        if candidate and _looks_like_job_title(candidate):
            if not most_recent_title:
                most_recent_title = candidate
            key = candidate.lower()
            if key not in seen:
                seen.add(key)
                titles.append(candidate)

    # 2. Scan non-bullet header lines inside Experience section for undated roles
    exp_section = sections.sections.get("experience")
    if exp_section and exp_section.text:
        for line in exp_section.text.splitlines():
            stripped = line.strip()
            if not stripped or _BULLET_RE.match(stripped):
                continue
            head = re.split(r"\s+(?:—|–|-|\||·|•|@|\bat\b)\s+", stripped, maxsplit=1)[0]
            candidate = _clean_title_candidate(head)
            if _looks_like_job_title(candidate):
                key = candidate.lower()
                if key not in seen:
                    seen.add(key)
                    titles.append(candidate)
                if not most_recent_title:
                    most_recent_title = candidate

    # 3. Check candidate headline in header_block (e.g., line 2: 'Junior Data Scientist')
    if sections.header_block:
        header_lines = [ln.strip() for ln in sections.header_block.splitlines() if ln.strip()]
        for line in header_lines[1:4]:
            for segment in re.split(r"\s*[|•·]\s*", line):
                candidate = _clean_title_candidate(segment)
                if _looks_like_job_title(candidate):
                    key = candidate.lower()
                    if key not in seen:
                        seen.add(key)
                        titles.append(candidate)
                    if not most_recent_title:
                        most_recent_title = candidate

    return titles, most_recent_title


def _role_families_for(title: str) -> set[str]:
    lower = title.lower()
    return {
        fam
        for fam, hints in _ROLE_FAMILIES.items()
        if any(hint in lower for hint in hints)
    }


def _strip_seniority(title: str) -> str:
    stripped = _SENIORITY_STRIP_RE.sub("", title)
    return re.sub(r"\s+", " ", stripped).strip()


def compute_title_similarity(
    resume_titles: list[str],
    jd_title: str,
) -> tuple[float, str]:
    """Compute [0.0, 1.0] title alignment between candidate titles and JD target title."""
    jd_clean = _clean_title_candidate(jd_title)
    if not jd_clean:
        return 1.0, "No specific target title parsed from job description"
    if not resume_titles:
        return 0.35, f"No prior role title found (target: {jd_clean})"

    jd_core = _strip_seniority(jd_clean).lower() or jd_clean.lower()
    jd_families = _role_families_for(jd_clean)

    best_score = 0.0
    best_title = resume_titles[0]

    for cand in resume_titles:
        cand_core = _strip_seniority(cand).lower() or cand.lower()
        lexical_sim = max(
            fuzz.token_set_ratio(cand.lower(), jd_clean.lower()),
            fuzz.token_sort_ratio(cand_core, jd_core),
        ) / 100.0

        cand_families = _role_families_for(cand)
        if jd_families and (cand_families & jd_families):
            # Shared role family (e.g., Data Analyst -> Junior Data Scientist)
            family_floor = 0.72
            score = max(lexical_sim, min(0.92, lexical_sim * 0.55 + family_floor * 0.55))
        else:
            score = lexical_sim

        if score > best_score:
            best_score = score
            best_title = cand

    best_score = round(min(1.0, max(0.0, best_score)), 3)
    if best_score >= 0.85:
        label = f"{best_title} -> {jd_clean} (strong match)"
    elif best_score >= 0.65:
        label = f"{best_title} -> {jd_clean} (close match)"
    elif best_score >= 0.45:
        label = f"{best_title} -> {jd_clean} (partial match)"
    else:
        label = f"{best_title} -> {jd_clean} (low alignment)"

    return best_score, label
