"""Required and preferred skill coverage calculator (exact/alias + >0.80 near-match)."""

from __future__ import annotations

from app.core.config import get_weights_config
from app.matching.lexical import compute_lexical_similarity
from app.matching.semantic import (
    EmbeddingBackend,
    compute_semantic_similarity,
    cosine_sim,
    get_embedder,
)
from app.models.schemas import (
    JDRequirements,
    MatchResult,
    PartialSkillMatch,
    SectionDetectionResult,
    SkillCoverageResult,
)


def compute_skill_coverage(
    resume_skills: list[str],
    jd: JDRequirements,
    embedder: EmbeddingBackend | None = None,
) -> SkillCoverageResult:
    """Calculate required & preferred skill coverage with >0.80 semantic partial credit."""
    cfg = get_weights_config().skills_matching
    resume_lookup = {s.lower(): s for s in resume_skills}

    matched: list[str] = []
    matched_set: set[str] = set()
    unmatched_required: list[str] = []
    unmatched_preferred: list[str] = []

    req_credit = 0.0
    pref_credit = 0.0

    for skill in jd.required_skills:
        if skill.lower() in resume_lookup:
            req_credit += 1.0
            if skill.lower() not in matched_set:
                matched.append(skill)
                matched_set.add(skill.lower())
        else:
            unmatched_required.append(skill)

    for skill in jd.preferred_skills:
        if skill.lower() in resume_lookup:
            pref_credit += 1.0
            if skill.lower() not in matched_set:
                matched.append(skill)
                matched_set.add(skill.lower())
        else:
            unmatched_preferred.append(skill)

    # Semantic near-match pass (cosine > partial_match_threshold -> 0.5 partial credit)
    partial: list[PartialSkillMatch] = []
    missing_required: list[str] = []
    missing_preferred: list[str] = []

    unmatched_all = unmatched_required + unmatched_preferred
    if unmatched_all and resume_skills:
        backend = embedder or get_embedder()
        vectors = backend.encode(unmatched_all + resume_skills)
        n_unmatched = len(unmatched_all)
        jd_vecs = vectors[:n_unmatched]
        res_vecs = vectors[n_unmatched:]

        req_count = len(unmatched_required)
        for idx, jd_skill in enumerate(unmatched_all):
            is_required = idx < req_count
            best_sim = 0.0
            best_resume_term = ""

            for r_idx, r_skill in enumerate(resume_skills):
                sim = cosine_sim(jd_vecs[idx], res_vecs[r_idx])
                if sim > best_sim:
                    best_sim = sim
                    best_resume_term = r_skill

            if best_sim > cfg.partial_match_threshold and best_resume_term:
                partial.append(
                    PartialSkillMatch(
                        resumeTerm=best_resume_term,
                        jdTerm=jd_skill,
                        similarity=round(best_sim, 3),
                    )
                )
                if is_required:
                    req_credit += cfg.partial_match_credit
                else:
                    pref_credit += cfg.partial_match_credit
            else:
                if is_required:
                    missing_required.append(jd_skill)
                else:
                    missing_preferred.append(jd_skill)
    else:
        missing_required = list(unmatched_required)
        missing_preferred = list(unmatched_preferred)

    n_req = len(jd.required_skills)
    n_pref = len(jd.preferred_skills)

    req_coverage = round(min(1.0, req_credit / n_req), 4) if n_req > 0 else 1.0
    pref_coverage = round(min(1.0, pref_credit / n_pref), 4) if n_pref > 0 else 1.0

    if n_req > 0 and n_pref > 0:
        weighted = cfg.required_share * req_coverage + cfg.preferred_share * pref_coverage
    elif n_req > 0:
        weighted = req_coverage
    elif n_pref > 0:
        weighted = pref_coverage
    else:
        weighted = 1.0

    return SkillCoverageResult(
        matched=matched,
        partial=partial,
        missing_required=missing_required,
        missing_preferred=missing_preferred,
        required_coverage=req_coverage,
        preferred_coverage=pref_coverage,
        weighted_coverage=round(min(1.0, max(0.0, weighted)), 4),
    )


def run_hybrid_matching(
    sections: SectionDetectionResult,
    raw_text: str,
    resume_skills: list[str],
    jd: JDRequirements,
    jd_text: str,
    embedder: EmbeddingBackend | None = None,
) -> MatchResult:
    """Run all 3 matching layers (Lexical + Semantic + Skill Coverage) into MatchResult."""
    sem_cfg = get_weights_config().semantic_matching

    lexical = compute_lexical_similarity(raw_text, jd_text)
    semantic = compute_semantic_similarity(sections, raw_text, jd_text, embedder=embedder)
    coverage = compute_skill_coverage(resume_skills, jd, embedder=embedder)

    hybrid_relevance = round(
        min(
            1.0,
            max(
                0.0,
                sem_cfg.embedding_weight * semantic.normalized_semantic
                + sem_cfg.lexical_weight * lexical.combined_lexical,
            ),
        ),
        4,
    )

    return MatchResult(
        skill_coverage=coverage,
        lexical=lexical,
        semantic=semantic,
        hybrid_relevance=hybrid_relevance,
    )
