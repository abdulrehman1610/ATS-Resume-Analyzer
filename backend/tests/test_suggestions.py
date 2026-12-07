"""Unit tests for Stage 7 rule-based suggestions and multi-LLM bullet rewriter."""

from app.models.schemas import (
    ATSFormatReport,
    EducationBreakdown,
    ExperienceBreakdown,
    FormatBreakdown,
    FormatIssue,
    JDRequirements,
    ScoreBreakdown,
    SemanticBreakdown,
    SkillsBreakdown,
)
from app.sections.detector import detect_sections
from app.suggestions.rules import find_weak_bullets, generate_rule_suggestions


def test_find_weak_bullets_flags_passive_verbs_and_skips_strong_quantified_bullets() -> None:
    resume = """
EXPERIENCE
Data Analyst Intern
- Worked on churn prediction model using Python.
- Engineered automated SQL ETL pipelines reducing weekly reporting latency by 45%.
- Made dashboards in Tableau for sales team.
- Responsible for cleaning datasets.

PROJECTS
ATS Analyzer
- Built hybrid NLP scorer with FastAPI achieving 0.84 Spearman correlation across 100 pairs.
"""
    sections = detect_sections(resume)
    weak = find_weak_bullets(sections)
    weak_texts = [text for _, text, _ in weak]

    assert "Worked on churn prediction model using Python." in weak_texts
    assert "Made dashboards in Tableau for sales team." in weak_texts
    assert "Responsible for cleaning datasets." in weak_texts
    assert not any("reducing weekly reporting latency by 45%" in t for t in weak_texts)
    assert not any("0.84 Spearman correlation" in t for t in weak_texts)


def test_generate_rule_suggestions_ranks_fixes_descending_by_recoverable_points() -> None:
    resume = """
EXPERIENCE
Data Analyst
- Worked on churn model in Python.
"""
    sections = detect_sections(resume)
    issue_multi = FormatIssue(
        rule_id="multi_column",
        rule="Multi-column layout detected",
        severity="high",
        penalty=5,
        detail="Two-column layout on page 1.",
        fix_hint="Convert multi-column sections into a single-column layout.",
    )
    issue_pages = FormatIssue(
        rule_id="page_length_exceeded",
        rule="Resume length exceeds target role page limit",
        severity="low",
        penalty=2,
        detail="Resume is 2 pages for a 1-page Junior role.",
        fix_hint="Trim resume to 1 page.",
    )
    ats_report = ATSFormatReport(
        score=13,
        max=20,
        issues=[issue_multi, issue_pages],
        warnings=["No LinkedIn URL found in body text."],
    )
    jd = JDRequirements(
        required_skills=["Python", "SQL", "Pandas", "Docker", "PostgreSQL", "Git"],
        preferred_skills=["AWS", "MLflow"],
        years_required=2.0,
    )
    breakdown = ScoreBreakdown(
        skills=SkillsBreakdown(
            score=26,
            matched=["Python", "SQL", "Pandas", "PostgreSQL", "Git"],
            missing_required=["Docker"],
            missing_preferred=["AWS", "MLflow"],
        ),
        semantic=SemanticBreakdown(score=18, max=25),
        experience=ExperienceBreakdown(score=11, years_found=1.5, years_required=2.0),
        education=EducationBreakdown(score=5),
        format=FormatBreakdown(score=13, issues=[issue_multi, issue_pages]),
    )

    suggestions, warnings = generate_rule_suggestions(sections, breakdown, ats_report, jd)

    assert len(suggestions) >= 4
    # Strictly descending by points_recoverable
    pts = [s.points_recoverable for s in suggestions]
    assert pts == sorted(pts, reverse=True)
    assert suggestions[0].points_recoverable == 5
    assert any("Docker" in s.text for s in suggestions)
    assert any("Experience gap: 1.5 yrs" in w for w in warnings)
    assert "No LinkedIn URL found in body text." in warnings


def test_generate_rule_suggestions_empty_for_clean_perfect_candidate() -> None:
    resume = """
EXPERIENCE
Senior Backend Engineer
- Architected FastAPI microservices serving 250k daily requests with 99.95% uptime.
"""
    sections = detect_sections(resume)
    ats_report = ATSFormatReport(score=20, max=20, issues=[], warnings=[])
    jd = JDRequirements(required_skills=["Python", "FastAPI"], years_required=3.0)
    breakdown = ScoreBreakdown(
        skills=SkillsBreakdown(score=35, matched=["Python", "FastAPI"]),
        semantic=SemanticBreakdown(score=25, max=25),
        experience=ExperienceBreakdown(score=15, years_found=4.0, years_required=3.0),
        education=EducationBreakdown(score=5),
        format=FormatBreakdown(score=20, issues=[]),
    )

    suggestions, warnings = generate_rule_suggestions(sections, breakdown, ats_report, jd)
    assert suggestions == []
    assert warnings == []
