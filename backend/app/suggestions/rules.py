"""Deterministic actionable fix generator ordered by points_recoverable."""

from __future__ import annotations

import re

from app.core.config import get_weights_config
from app.models.schemas import (
    ATSFormatReport,
    JDRequirements,
    ScoreBreakdown,
    SectionDetectionResult,
    SuggestionItem,
)

WEAK_STARTER_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"^worked\s+on\b", re.IGNORECASE), "Developed"),
    (re.compile(r"^helped\s+(?:to\s+|with\s+)?", re.IGNORECASE), "Contributed to "),
    (re.compile(r"^assisted\s+(?:in\s+|with\s+)?", re.IGNORECASE), "Supported "),
    (re.compile(r"^(?:was\s+)?responsible\s+for\b", re.IGNORECASE), "Managed"),
    (re.compile(r"^made\b", re.IGNORECASE), "Built"),
    (re.compile(r"^did\b", re.IGNORECASE), "Executed"),
    (re.compile(r"^handled\b", re.IGNORECASE), "Coordinated"),
    (re.compile(r"^(?:was\s+)?involved\s+in\b", re.IGNORECASE), "Delivered"),
    (re.compile(r"^participated\s+in\b", re.IGNORECASE), "Collaborated on"),
    (re.compile(r"^tasked\s+with\b", re.IGNORECASE), "Owned"),
    (re.compile(r"^used\b", re.IGNORECASE), "Applied"),
)

_METRIC_RE = re.compile(r"\b\d+(?:\.\d+)?(?:\s*%|\s*x|\+|k|m|ms|s|gb|tb)?\b|\$\d+", re.IGNORECASE)


def find_weak_bullets(
    sections: SectionDetectionResult,
    max_items: int = 4,
    include_polish_fallback: bool = False,
) -> list[tuple[str, str, list[str]]]:
    """Identify Experience/Projects bullets with weak starter verbs or missing outcomes.

    When include_polish_fallback=True (used for explicit rewrite requests), also selects
    unquantified or descriptive bullets/sentences so strong resumes still receive polish options.

    Returns:
        List of (section_label, bullet_text, reasons) ordered with weak-verb bullets first.
    """
    candidates: list[tuple[int, str, str, list[str]]] = []
    fallback_pool: list[tuple[int, str, str, list[str]]] = []

    for key, label in (("experience", "Experience"), ("projects", "Projects")):
        sec = sections.sections.get(key)
        if not sec:
            continue

        # Prefer explicit bullet points; fall back to descriptive lines if CV uses plain paragraphs
        items = list(sec.bullets)
        if not items and include_polish_fallback and sec.text:
            for raw_line in sec.text.splitlines():
                ln = raw_line.strip()
                if len(ln.split()) >= 8 and not ln.isupper():
                    items.append(ln)

        for bullet in items:
            cleaned = bullet.strip()
            if len(cleaned) < 12:
                continue

            reasons: list[str] = []
            has_weak_verb = any(pat.search(cleaned) for pat, _ in WEAK_STARTER_PATTERNS)
            has_metric = bool(_METRIC_RE.search(cleaned))
            word_count = len(cleaned.split())

            if has_weak_verb:
                reasons.append("weak_verb")
            if not has_metric and (word_count < 14 or include_polish_fallback):
                reasons.append("no_metric")

            if reasons:
                priority = 0 if has_weak_verb else 1
                candidates.append((priority, label, cleaned, reasons))
            elif include_polish_fallback:
                fallback_pool.append((2, label, cleaned, ["polish"]))

    candidates.sort(key=lambda item: item[0])
    if include_polish_fallback and not candidates and fallback_pool:
        candidates = fallback_pool[: min(2, max_items)]

    return [(label, text, reasons) for _, label, text, reasons in candidates[:max_items]]


def generate_rule_suggestions(
    sections: SectionDetectionResult,
    breakdown: ScoreBreakdown,
    ats_report: ATSFormatReport,
    jd: JDRequirements,
) -> tuple[list[SuggestionItem], list[str]]:
    """Generate deterministic fixes ranked descending by points_recoverable."""
    weights = get_weights_config()
    suggestions: list[SuggestionItem] = []
    warnings: list[str] = list(dict.fromkeys(ats_report.warnings))

    # 1. ATS Format compliance fixes (exact recoverable penalty per rule)
    for issue in ats_report.issues:
        if issue.penalty <= 0:
            continue
        suggestions.append(
            SuggestionItem(
                type="Format",
                text=issue.fix_hint or issue.rule,
                detail=issue.detail,
                points_recoverable=issue.penalty,
            )
        )

    # 2. Missing required skills (exact share of the 35-pt skills budget)
    missing_req = breakdown.skills.missing_required
    if missing_req:
        n_req = max(1, len(jd.required_skills))
        req_share = weights.skills_matching.required_share if jd.preferred_skills else 1.0
        pts_per_req = max(1, round((weights.rubric.skills * req_share) / n_req))

        for skill in missing_req[:5]:
            suggestions.append(
                SuggestionItem(
                    type="Missing required skill",
                    text=f"Add {skill} if you have hands-on experience with it",
                    detail=f"{skill} is listed under required skills in the job description.",
                    points_recoverable=pts_per_req,
                )
            )

    # 3. Missing preferred skills (smaller share of skills budget)
    missing_pref = breakdown.skills.missing_preferred
    if missing_pref:
        n_pref = max(1, len(jd.preferred_skills))
        pref_share = weights.skills_matching.preferred_share if jd.required_skills else 1.0
        pts_per_pref = max(1, round((weights.rubric.skills * pref_share) / n_pref))

        for skill in missing_pref[:3]:
            suggestions.append(
                SuggestionItem(
                    type="Missing preferred skill",
                    text=f"Highlight {skill} in Skills or Projects if applicable",
                    detail=f"{skill} is listed as a preferred / nice-to-have skill in the JD.",
                    points_recoverable=pts_per_pref,
                )
            )

    # 4. Weak bullets & semantic alignment opportunities
    weak_bullets = find_weak_bullets(sections)
    sem_gap = breakdown.semantic.max - breakdown.semantic.score
    if weak_bullets and sem_gap >= 2:
        recoverable_sem = min(4, max(1, sem_gap // 2))
        suggestions.append(
            SuggestionItem(
                type="Semantic relevance",
                text="Strengthen passive experience bullets with action verbs and concrete scope",
                detail=(
                    f"Flagged {len(weak_bullets)} weak bullet(s) lacking strong action verbs "
                    "or measurable outcomes. Quantify real impact without inventing metrics."
                ),
                points_recoverable=recoverable_sem,
            )
        )
    elif sem_gap >= 6:
        suggestions.append(
            SuggestionItem(
                type="Semantic relevance",
                text="Mirror core domain responsibilities from the job description in Experience bullets",
                detail="Improves both lexical keyword overlap and semantic embedding alignment.",
                points_recoverable=min(4, max(2, sem_gap // 3)),
            )
        )

    # 5. Experience gap context (non-recoverable warning when candidate has fewer years)
    if (
        breakdown.experience.years_required > 0
        and breakdown.experience.years_found < breakdown.experience.years_required
    ):
        warnings.append(
            f"Experience gap: {breakdown.experience.years_found:g} yrs detected vs "
            f"{breakdown.experience.years_required:g} yrs required in JD."
        )

    suggestions.sort(key=lambda item: (-item.points_recoverable, item.type, item.text))
    return suggestions, warnings
