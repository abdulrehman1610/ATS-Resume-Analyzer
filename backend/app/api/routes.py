"""REST endpoints: /health, /api/v1/parse, /api/v1/analyze, /api/v1/rank."""

from fastapi import APIRouter

from app.core.config import (
    get_active_embedding_model,
    get_env_settings,
    get_weights_config,
)
from app.models.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Return service readiness, active embedding model, and LLM provider status."""
    env = get_env_settings()
    weights = get_weights_config()
    provider, api_key, _ = env.get_active_llm()
    rubric = weights.rubric
    total = rubric.skills + rubric.semantic + rubric.format + rubric.experience + rubric.education

    return HealthResponse(
        status="ok",
        embedding_model=get_active_embedding_model(),
        llm_provider=provider,
        llm_configured=bool(provider and api_key),
        rubric_total=total,
    )
