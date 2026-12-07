"""Configuration loader for weights.yaml, ats_rules.yaml, and .env settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = BACKEND_ROOT / "config"
DATA_DIR = BACKEND_ROOT / "data"

LLMProviderName = Literal["groq", "gemini", "openai", "anthropic"]
SeverityLevel = Literal["critical", "high", "medium", "low"]


# ---------------------------------------------------------------------------
# Environment Settings (.env)
# ---------------------------------------------------------------------------
class EnvSettings(BaseSettings):
    """Runtime settings loaded from environment variables and backend/.env."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_upload_mb: int = Field(default=5, ge=1, le=20)
    embedding_model: str = ""

    # Optional multi-provider LLM rewriter config
    llm_provider: str = ""
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-haiku-latest"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    def get_active_llm(self) -> tuple[str | None, str | None, str | None]:
        """Return (provider, api_key, model) if a supported provider is configured."""
        provider = self.llm_provider.strip().lower()
        provider_map: dict[str, tuple[str, str]] = {
            "groq": (self.groq_api_key.strip(), self.groq_model.strip()),
            "gemini": (self.gemini_api_key.strip(), self.gemini_model.strip()),
            "openai": (self.openai_api_key.strip(), self.openai_model.strip()),
            "anthropic": (self.anthropic_api_key.strip(), self.anthropic_model.strip()),
        }
        if provider in provider_map:
            key, model = provider_map[provider]
            return (provider, key or None, model or None)
        return (None, None, None)


# ---------------------------------------------------------------------------
# weights.yaml Schemas
# ---------------------------------------------------------------------------
class RubricWeights(BaseModel):
    skills: int = Field(..., ge=0, le=100)
    semantic: int = Field(..., ge=0, le=100)
    format: int = Field(..., ge=0, le=100)
    experience: int = Field(..., ge=0, le=100)
    education: int = Field(..., ge=0, le=100)

    @model_validator(mode="after")
    def validate_sum_is_100(self) -> "RubricWeights":
        total = self.skills + self.semantic + self.format + self.experience + self.education
        if total != 100:
            raise ValueError(f"Rubric weights must sum to 100, got {total}.")
        return self


class SkillsMatchingConfig(BaseModel):
    required_share: float = Field(..., ge=0.0, le=1.0)
    preferred_share: float = Field(..., ge=0.0, le=1.0)
    partial_match_threshold: float = Field(..., ge=0.0, le=1.0)
    partial_match_credit: float = Field(..., ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_shares(self) -> "SkillsMatchingConfig":
        if abs((self.required_share + self.preferred_share) - 1.0) > 1e-6:
            raise ValueError("skills_matching.required_share + preferred_share must equal 1.0.")
        return self


class SemanticMatchingConfig(BaseModel):
    embedding_weight: float = Field(..., ge=0.0, le=1.0)
    lexical_weight: float = Field(..., ge=0.0, le=1.0)
    experience_projects_weight: float = Field(..., ge=0.0, le=1.0)
    summary_skills_weight: float = Field(..., ge=0.0, le=1.0)
    cosine_floor: float = Field(..., ge=0.0, le=1.0)
    cosine_ceiling: float = Field(..., ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_weights(self) -> "SemanticMatchingConfig":
        if abs((self.embedding_weight + self.lexical_weight) - 1.0) > 1e-6:
            raise ValueError("semantic_matching.embedding_weight + lexical_weight must equal 1.0.")
        if self.cosine_ceiling <= self.cosine_floor:
            raise ValueError("semantic_matching.cosine_ceiling must exceed cosine_floor.")
        return self


class ExperienceMatchingConfig(BaseModel):
    years_points: int = Field(..., ge=0)
    title_points: int = Field(..., ge=0)


class ExactYearsPageLimit(BaseModel):
    max_years: float = Field(..., ge=0.0)
    max_pages: int = Field(..., ge=1)
    tier_label: str


class SeniorityTierConfig(BaseModel):
    name: str
    years_required: float = Field(..., ge=0.0)
    max_pages: int = Field(..., ge=1)
    keywords: list[str]


class SeniorityFallbackConfig(BaseModel):
    years_required: float = Field(..., ge=0.0)
    max_pages: int = Field(..., ge=1)
    tier_label: str = "unspecified"


class JDSeniorityConfig(BaseModel):
    exact_years_page_limits: list[ExactYearsPageLimit]
    tiers: list[SeniorityTierConfig]
    fallback: SeniorityFallbackConfig


class WeightsConfig(BaseModel):
    embedding_model: str
    rubric: RubricWeights
    skills_matching: SkillsMatchingConfig
    semantic_matching: SemanticMatchingConfig
    experience_matching: ExperienceMatchingConfig
    jd_seniority: JDSeniorityConfig

    @model_validator(mode="after")
    def validate_experience_split(self) -> "WeightsConfig":
        exp_sum = self.experience_matching.years_points + self.experience_matching.title_points
        if exp_sum != self.rubric.experience:
            raise ValueError(
                f"experience_matching points ({exp_sum}) must equal rubric.experience ({self.rubric.experience})."
            )
        return self


# ---------------------------------------------------------------------------
# ats_rules.yaml Schemas
# ---------------------------------------------------------------------------
class ATSThresholdsConfig(BaseModel):
    scanned_min_chars_per_page: int = Field(..., ge=1)
    header_zone_ratio: float = Field(..., gt=0.0, lt=0.5)
    footer_zone_ratio: float = Field(..., gt=0.0, lt=0.5)
    docx_words_per_page: int = Field(..., ge=100)
    multi_column_min_paired_rows: int = Field(..., ge=1)
    unusual_symbol_threshold: int = Field(..., ge=1)
    max_distinct_fonts: int = Field(..., ge=1)
    required_core_sections: list[str]


class ATSRuleDefinition(BaseModel):
    label: str
    severity: SeverityLevel
    penalty: int = Field(..., ge=0, le=20)
    detail: str
    fix_hint: str


class ATSRulesConfig(BaseModel):
    max_format_score: int = Field(..., ge=1, le=100)
    thresholds: ATSThresholdsConfig
    rules: dict[str, ATSRuleDefinition]


# ---------------------------------------------------------------------------
# Cached Loaders
# ---------------------------------------------------------------------------
def _load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping in {path}")
    return data


@lru_cache(maxsize=1)
def get_env_settings() -> EnvSettings:
    return EnvSettings()


@lru_cache(maxsize=1)
def get_weights_config(path: Path | None = None) -> WeightsConfig:
    target = path or (CONFIG_DIR / "weights.yaml")
    return WeightsConfig.model_validate(_load_yaml(target))


@lru_cache(maxsize=1)
def get_ats_rules_config(path: Path | None = None) -> ATSRulesConfig:
    target = path or (CONFIG_DIR / "ats_rules.yaml")
    return ATSRulesConfig.model_validate(_load_yaml(target))


def get_active_embedding_model() -> str:
    """Resolve active embedding model (.env override > config/weights.yaml)."""
    env = get_env_settings()
    if env.embedding_model.strip():
        return env.embedding_model.strip()
    return get_weights_config().embedding_model
