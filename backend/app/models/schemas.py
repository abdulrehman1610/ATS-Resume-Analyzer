"""Pydantic v2 stage contracts and REST API request/response schemas."""

from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low"]
FileType = Literal["pdf", "docx"]
SenioritySource = Literal["exact_years", "tier_keyword", "fallback"]


# ---------------------------------------------------------------------------
# Stage 1 — Document Parsing & Layout Inspection
# ---------------------------------------------------------------------------
class TextBlock(BaseModel):
    """Single positioned text block extracted from a PDF page."""

    page: int = Field(..., ge=1)
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    fonts: list[str] = Field(default_factory=list)
    font_sizes: list[float] = Field(default_factory=list)


class ContactPresence(BaseModel):
    """Tracks whether contact details exist in document body vs running headers/footers."""

    email_in_body: bool = False
    phone_in_body: bool = False
    linkedin_in_body: bool = False
    email_in_header_footer: bool = False
    phone_in_header_footer: bool = False
    linkedin_in_header_footer: bool = False
    emails_found: list[str] = Field(default_factory=list)
    phones_found: list[str] = Field(default_factory=list)
    linkedin_urls: list[str] = Field(default_factory=list)

    @property
    def contact_trapped_in_header_footer(self) -> bool:
        email_trapped = self.email_in_header_footer and not self.email_in_body
        phone_trapped = self.phone_in_header_footer and not self.phone_in_body
        linkedin_trapped = self.linkedin_in_header_footer and not self.linkedin_in_body
        return email_trapped or phone_trapped or linkedin_trapped


class LayoutFlags(BaseModel):
    """Structural and ATS layout signals detected while parsing a document."""

    is_scanned: bool = False
    is_multi_column: bool = False
    multi_column_pages: list[int] = Field(default_factory=list)
    has_tables: bool = False
    table_count: int = 0
    has_text_boxes: bool = False
    has_images: bool = False
    image_count: int = 0
    header_footer_text: str = ""
    fonts_used: list[str] = Field(default_factory=list)
    unusual_font_count: int = 0
    unusual_symbol_count: int = 0
    chars_per_page: float = 0.0
    contacts: ContactPresence = Field(default_factory=ContactPresence)


class ParsedDocument(BaseModel):
    """Typed output of Stage 1 (Document Parsing & Layout Inspection)."""

    filename: str
    file_type: FileType
    raw_text: str
    lines: list[str] = Field(default_factory=list)
    page_count: int = Field(default=1, ge=1)
    page_count_estimated: bool = False
    word_count: int = Field(default=0, ge=0)
    parser_used: str = "pymupdf"
    page_widths: list[float] = Field(default_factory=list)
    page_heights: list[float] = Field(default_factory=list)
    blocks: list[TextBlock] = Field(default_factory=list)
    layout: LayoutFlags = Field(default_factory=LayoutFlags)


# ---------------------------------------------------------------------------
# Stage 2 — Section Detection
# ---------------------------------------------------------------------------
class DetectedSection(BaseModel):
    """One detected resume section mapped to a canonical section key."""

    canonical_name: str
    raw_heading: str
    match_type: Literal["exact", "fuzzy", "implicit"] = "exact"
    match_score: float = Field(default=100.0, ge=0.0, le=100.0)
    start_line: int = Field(default=0, ge=0)
    end_line: int = Field(default=0, ge=0)
    text: str = ""
    bullets: list[str] = Field(default_factory=list)


class SectionDetectionResult(BaseModel):
    """Typed output of Stage 2 (Section Detection)."""

    header_block: str = ""
    sections: dict[str, DetectedSection] = Field(default_factory=dict)
    section_order: list[str] = Field(default_factory=list)
    missing_core_sections: list[str] = Field(default_factory=list)
    non_standard_headings: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 3 — Resume & JD Entity Extraction
# ---------------------------------------------------------------------------
class ExperienceEntry(BaseModel):
    """Parsed role or date interval from the Experience section."""

    title: str = ""
    company: str = ""
    raw_date_range: str = ""
    date_style: str = ""
    start_year: int | None = None
    start_month: int | None = None
    end_year: int | None = None
    end_month: int | None = None
    is_current: bool = False
    months: int = Field(default=0, ge=0)
    bullets: list[str] = Field(default_factory=list)


class EducationEntry(BaseModel):
    """Parsed degree and field of study from the Education section."""

    degree_level: str = ""
    degree_rank: int = Field(default=0, ge=0, le=4)
    field_of_study: str = ""
    raw_text: str = ""


class ResumeEntities(BaseModel):
    """Typed output of Stage 3A (Resume Information Extraction)."""

    skills: list[str] = Field(default_factory=list)
    skill_aliases_matched: dict[str, str] = Field(default_factory=dict)
    titles: list[str] = Field(default_factory=list)
    most_recent_title: str = ""
    years_of_experience: float = Field(default=0.0, ge=0.0)
    experience_entries: list[ExperienceEntry] = Field(default_factory=list)
    date_styles_used: list[str] = Field(default_factory=list)
    education_entries: list[EducationEntry] = Field(default_factory=list)
    highest_degree: str = ""
    highest_degree_rank: int = Field(default=0, ge=0, le=4)


class JDRequirements(BaseModel):
    """Typed output of Stage 3B (Dynamic Job Description Analysis)."""

    target_title: str = ""
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    all_skills: list[str] = Field(default_factory=list)
    years_required: float = Field(default=0.0, ge=0.0)
    max_pages: int = Field(default=2, ge=1)
    seniority_tier: str = "unspecified"
    seniority_source: SenioritySource = "fallback"
    required_degree: str = ""
    required_degree_rank: int = Field(default=0, ge=0, le=4)


# ---------------------------------------------------------------------------
# Stage 4 — 3-Layer Hybrid Matching Engine
# ---------------------------------------------------------------------------
class PartialSkillMatch(BaseModel):
    """Semantic near-match skill pair (cosine > 0.80) awarded partial credit."""

    resumeTerm: str
    jdTerm: str
    similarity: float = Field(..., ge=0.0, le=1.0)


class SkillCoverageResult(BaseModel):
    matched: list[str] = Field(default_factory=list)
    partial: list[PartialSkillMatch] = Field(default_factory=list)
    missing_required: list[str] = Field(default_factory=list)
    missing_preferred: list[str] = Field(default_factory=list)
    required_coverage: float = Field(default=0.0, ge=0.0, le=1.0)
    preferred_coverage: float = Field(default=0.0, ge=0.0, le=1.0)
    weighted_coverage: float = Field(default=0.0, ge=0.0, le=1.0)


class LexicalMatchResult(BaseModel):
    tfidf_cosine: float = Field(default=0.0, ge=0.0, le=1.0)
    bm25_normalized: float = Field(default=0.0, ge=0.0, le=1.0)
    combined_lexical: float = Field(default=0.0, ge=0.0, le=1.0)


class SemanticMatchResult(BaseModel):
    raw_cosine: float = Field(default=0.0, ge=0.0, le=1.0)
    normalized_semantic: float = Field(default=0.0, ge=0.0, le=1.0)
    section_scores: dict[str, float] = Field(default_factory=dict)


class MatchResult(BaseModel):
    """Typed output of Stage 4 (Hybrid Matching Engine)."""

    skill_coverage: SkillCoverageResult
    lexical: LexicalMatchResult
    semantic: SemanticMatchResult
    hybrid_relevance: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Stage 5 — ATS Format Checker
# ---------------------------------------------------------------------------
class FormatIssue(BaseModel):
    rule_id: str
    rule: str
    severity: Severity
    penalty: int = Field(..., ge=0)
    detail: str
    fix_hint: str = ""


class ATSFormatReport(BaseModel):
    """Typed output of Stage 5 (ATS Format Compatibility Checker)."""

    score: int = Field(..., ge=0, le=20)
    max: int = 20
    issues: list[FormatIssue] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 6 — Weighted Rubric Breakdown
# ---------------------------------------------------------------------------
class SkillsBreakdown(BaseModel):
    score: int
    max: int = 35
    matched: list[str] = Field(default_factory=list)
    partial: list[PartialSkillMatch] = Field(default_factory=list)
    missing_required: list[str] = Field(default_factory=list)
    missing_preferred: list[str] = Field(default_factory=list)


class SemanticBreakdown(BaseModel):
    score: int
    max: int = 25
    lexical_cosine: float = 0.0
    embedding_cosine: float = 0.0
    note: str = ""


class ExperienceBreakdown(BaseModel):
    score: int
    max: int = 15
    years_found: float = 0.0
    years_required: float = 0.0
    seniority_tier: str = "unspecified"
    title_fit: str = ""


class EducationBreakdown(BaseModel):
    score: int
    max: int = 5
    degree_found: str = ""
    degree_required: str = ""


class FormatBreakdown(BaseModel):
    score: int
    max: int = 20
    issues: list[FormatIssue] = Field(default_factory=list)


class ScoreBreakdown(BaseModel):
    skills: SkillsBreakdown
    semantic: SemanticBreakdown
    experience: ExperienceBreakdown
    education: EducationBreakdown
    format: FormatBreakdown


# ---------------------------------------------------------------------------
# Stage 7 — Suggestions & Optional Bullet Rewrites
# ---------------------------------------------------------------------------
class SuggestionItem(BaseModel):
    type: str
    text: str
    detail: str = ""
    points_recoverable: int = Field(default=0, ge=0)


class BulletRewrite(BaseModel):
    section: str
    before: str
    after: str
    note: str
    provider: str = "rule_fallback"


# ---------------------------------------------------------------------------
# REST API Response Models
# ---------------------------------------------------------------------------
class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str = "ats-resume-analyzer-backend"
    version: str = "0.1.0"
    embedding_model: str
    llm_provider: str | None = None
    llm_configured: bool = False
    rubric_total: int = 100


class ParseResponse(BaseModel):
    parsed: ParsedDocument
    sections: SectionDetectionResult
    entities: ResumeEntities
    jd: JDRequirements | None = None


class ResumePreviewHeaderNote(BaseModel):
    penalty: str
    label: str


class ResumePreviewSkill(BaseModel):
    name: str
    matched: bool


class ResumePreviewBullet(BaseModel):
    text: str
    annotation: str | None = None


class ResumePreviewExperience(BaseModel):
    title: str
    company: str = ""
    dates: str = ""
    bullets: list[ResumePreviewBullet] = Field(default_factory=list)


class ResumePreviewEducation(BaseModel):
    degree: str = ""
    institution: str = ""
    year: str = ""


class ResumePreview(BaseModel):
    """Structured preview matching frontend PaperResumeSheet.jsx."""

    candidateName: str = "Candidate Resume"
    headline: str = ""
    location: str = ""
    headerNote: ResumePreviewHeaderNote | None = None
    summary: str = ""
    skills: list[ResumePreviewSkill] = Field(default_factory=list)
    experience: list[ResumePreviewExperience] = Field(default_factory=list)
    education: ResumePreviewEducation = Field(default_factory=ResumePreviewEducation)


class AnalyzeResponse(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    breakdown: ScoreBreakdown
    suggestions: list[SuggestionItem] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    rewrites: list[BulletRewrite] = Field(default_factory=list)
    resume_preview: ResumePreview | None = None


class RankCandidateBreakdown(BaseModel):
    skills: int
    semantic: int
    experience: int
    education: int
    format: int


class RankCandidateItem(BaseModel):
    rank: int
    fileName: str
    score: int
    requiredMatched: int
    requiredTotal: int
    topGap: str
    formatIssues: int
    formatSummary: str
    breakdown: RankCandidateBreakdown
    topFix: str


class RankResponse(BaseModel):
    mode: Literal["api"] = "api"
    candidates: list[RankCandidateItem] = Field(default_factory=list)
