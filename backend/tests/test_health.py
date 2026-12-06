"""Smoke tests for config loading, Pydantic schemas, and GET /health."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import (
    RubricWeights,
    get_ats_rules_config,
    get_weights_config,
)
from app.main import app
from app.models.schemas import (
    AnalyzeResponse,
    EducationBreakdown,
    ExperienceBreakdown,
    FormatBreakdown,
    ScoreBreakdown,
    SemanticBreakdown,
    SkillsBreakdown,
)


def test_health_endpoint_returns_ok_and_config_metadata() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["embedding_model"] == "BAAI/bge-small-en-v1.5"
    assert payload["rubric_total"] == 100
    assert isinstance(payload["llm_configured"], bool)


def test_weights_yaml_rubric_sums_to_100() -> None:
    weights = get_weights_config()
    rubric = weights.rubric
    assert rubric.skills == 35
    assert rubric.semantic == 25
    assert rubric.format == 20
    assert rubric.experience == 15
    assert rubric.education == 5
    assert (
        rubric.skills
        + rubric.semantic
        + rubric.format
        + rubric.experience
        + rubric.education
    ) == 100


def test_rubric_validator_rejects_non_100_sum() -> None:
    with pytest.raises(ValidationError, match="sum to 100"):
        RubricWeights(skills=40, semantic=25, format=20, experience=15, education=5)


def test_ats_rules_yaml_loads_all_nine_rules() -> None:
    ats_rules = get_ats_rules_config()
    expected = {
        "scanned_pdf",
        "multi_column",
        "tables_used",
        "header_footer_contact",
        "missing_sections",
        "missing_contact_links",
        "inconsistent_dates",
        "unusual_fonts_icons",
        "page_length_exceeded",
    }
    assert set(ats_rules.rules.keys()) == expected
    assert ats_rules.max_format_score == 20


def test_analyze_response_schema_serialization() -> None:
    sample = AnalyzeResponse(
        overall_score=72,
        breakdown=ScoreBreakdown(
            skills=SkillsBreakdown(
                score=26,
                matched=["Python", "SQL"],
                missing_required=["Docker"],
                missing_preferred=["AWS"],
            ),
            semantic=SemanticBreakdown(score=18, lexical_cosine=0.64, embedding_cosine=0.78),
            experience=ExperienceBreakdown(score=10, years_found=2.0, years_required=3.0),
            education=EducationBreakdown(score=5, degree_found="BS Computer Science"),
            format=FormatBreakdown(score=13, issues=[]),
        ),
    )
    dumped = sample.model_dump()
    assert dumped["overall_score"] == 72
    assert dumped["breakdown"]["skills"]["max"] == 35
