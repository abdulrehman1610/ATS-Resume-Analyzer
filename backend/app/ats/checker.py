"""Rule-based ATS format checker (9 rules + dynamic JD-based page limits)."""

from __future__ import annotations

from app.core.config import ATSRuleDefinition, get_ats_rules_config
from app.models.schemas import (
    ATSFormatReport,
    FormatIssue,
    JDRequirements,
    ParsedDocument,
    ResumeEntities,
    SectionDetectionResult,
)

_SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def _build_issue(
    rule_id: str,
    rule_def: ATSRuleDefinition,
    detail_override: str | None = None,
) -> FormatIssue:
    return FormatIssue(
        rule_id=rule_id,
        rule=rule_def.label,
        severity=rule_def.severity,
        penalty=rule_def.penalty,
        detail=detail_override or rule_def.detail,
        fix_hint=rule_def.fix_hint,
    )


def check_ats_format(
    parsed: ParsedDocument,
    sections: SectionDetectionResult,
    entities: ResumeEntities | None = None,
    jd: JDRequirements | None = None,
) -> ATSFormatReport:
    """Evaluate ATS format compliance rules loaded from config/ats_rules.yaml."""
    cfg = get_ats_rules_config()
    rules = cfg.rules
    layout = parsed.layout
    contacts = layout.contacts

    issues: list[FormatIssue] = []
    warnings: list[str] = []

    # Rule 1 — Scanned / image-only PDF (Critical, -15)
    if layout.is_scanned:
        issues.append(
            _build_issue(
                "scanned_pdf",
                rules["scanned_pdf"],
                detail_override=(
                    f"Only {layout.chars_per_page:.0f} characters per page were extracted. "
                    f"{rules['scanned_pdf'].detail}"
                ),
            )
        )
        warnings.append("Scanned or image-only PDF detected — export as a text-selectable PDF.")

    # Rule 2 — Multi-column layout (High, -5)
    if layout.is_multi_column:
        pages_str = ", ".join(str(p) for p in layout.multi_column_pages) or "1"
        issues.append(
            _build_issue(
                "multi_column",
                rules["multi_column"],
                detail_override=(
                    f"Multi-column text blocks detected on page(s) {pages_str}. "
                    f"{rules['multi_column'].detail}"
                ),
            )
        )

    # Rule 3 — Tables used for content (High, -5)
    if layout.has_tables:
        issues.append(
            _build_issue(
                "tables_used",
                rules["tables_used"],
                detail_override=(
                    f"Detected {layout.table_count} table(s) used for resume content. "
                    f"{rules['tables_used'].detail}"
                ),
            )
        )

    # Rule 4 — Contact info trapped inside running header/footer (Medium, -3)
    if contacts.contact_trapped_in_header_footer:
        trapped_fields: list[str] = []
        if contacts.email_in_header_footer and not contacts.email_in_body:
            trapped_fields.append("email")
        if contacts.phone_in_header_footer and not contacts.phone_in_body:
            trapped_fields.append("phone number")
        if contacts.linkedin_in_header_footer and not contacts.linkedin_in_body:
            trapped_fields.append("LinkedIn URL")

        fields_label = ", ".join(trapped_fields) or "contact details"
        issues.append(
            _build_issue(
                "header_footer_contact",
                rules["header_footer_contact"],
                detail_override=(
                    f"Found {fields_label} only inside running header/footer. "
                    f"{rules['header_footer_contact'].detail}"
                ),
            )
        )

    # Rule 5 — Missing core sections or creative non-standard headings (Medium, -3)
    if sections.missing_core_sections or sections.non_standard_headings:
        parts: list[str] = []
        if sections.missing_core_sections:
            missing_str = ", ".join(s.title() for s in sections.missing_core_sections)
            parts.append(f"Missing core section(s): {missing_str}.")
        if sections.non_standard_headings:
            ns_str = ", ".join(f"'{h}'" for h in sections.non_standard_headings[:4])
            parts.append(f"Non-standard heading(s) found: {ns_str}.")
        issues.append(
            _build_issue(
                "missing_sections",
                rules["missing_sections"],
                detail_override=" ".join(parts),
            )
        )

    # Rule 6 — Missing email, phone, or LinkedIn URL in body (Medium, -2)
    missing_contacts: list[str] = []
    if not contacts.email_in_body:
        missing_contacts.append("email")
        if not contacts.email_in_header_footer:
            warnings.append("No email address found in resume body.")
    if not contacts.phone_in_body:
        missing_contacts.append("phone")
        if not contacts.phone_in_header_footer:
            warnings.append("No phone number found in resume body.")
    if not contacts.linkedin_in_body:
        missing_contacts.append("LinkedIn URL")
        if not contacts.linkedin_in_header_footer:
            warnings.append("No LinkedIn URL found in body text.")

    if missing_contacts:
        issues.append(
            _build_issue(
                "missing_contact_links",
                rules["missing_contact_links"],
                detail_override=(
                    f"Missing {', '.join(missing_contacts)} in main document body. "
                    f"{rules['missing_contact_links'].detail}"
                ),
            )
        )

    # Sort highest severity & penalty first for clean report presentation
    issues.sort(key=lambda i: (_SEVERITY_ORDER.get(i.severity, 9), -i.penalty))
    total_penalty = sum(issue.penalty for issue in issues)
    final_score = max(0, cfg.max_format_score - total_penalty)

    return ATSFormatReport(
        score=final_score,
        max=cfg.max_format_score,
        issues=issues,
        warnings=warnings,
    )
