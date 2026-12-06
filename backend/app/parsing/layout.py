"""Layout risk inspector (multi-column, tables, scanned PDF, headers/footers, fonts/icons)."""

from __future__ import annotations

import re
from collections import defaultdict

from app.core.config import get_ats_rules_config
from app.models.schemas import ContactPresence, ParsedDocument, TextBlock
from app.parsing.docx import parse_docx
from app.parsing.pdf import parse_pdf

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?){2,4}\d{3,4}(?!\w)")
_LINKEDIN_RE = re.compile(
    r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9\-_%]+",
    re.IGNORECASE,
)
_SHORT_DATE_TAG_RE = re.compile(
    r"^(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s*)?"
    r"\d{2,4}(?:\s*[-–—to/]+\s*(?:present|current|now|"
    r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s*)?\d{2,4}))?$",
    re.IGNORECASE,
)

# Private-Use Area (icon fonts like FontAwesome), Dingbats, Misc Symbols, and Emoji blocks
_DECORATIVE_GLYPH_RE = re.compile(
    r"[\uE000-\uF8FF\u2600-\u26FF\u2700-\u27BF\U0001F300-\U0001FAFF]"
)

_STANDARD_FONT_PREFIXES = (
    "arial",
    "aptos",
    "calibri",
    "cambria",
    "carlito",
    "century",
    "cmr",
    "cmbx",
    "cmsl",
    "cmti",
    "consolas",
    "courier",
    "dejavu",
    "franklin",
    "garamond",
    "georgia",
    "gill",
    "helv",
    "helvetica",
    "ibmplex",
    "inter",
    "lato",
    "liberation",
    "lmroman",
    "lmsans",
    "lora",
    "lucida",
    "merriweather",
    "montserrat",
    "nimbus",
    "noto",
    "nunito",
    "opensans",
    "palatino",
    "poppins",
    "ptsans",
    "raleway",
    "roboto",
    "segoe",
    "sourcesans",
    "tahoma",
    "times",
    "trebuchet",
    "ubuntu",
    "verdana",
    "worksans",
)


def _normalize_font_key(font_name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", font_name.lower())


def _is_standard_font(font_name: str) -> bool:
    key = _normalize_font_key(font_name)
    if not key:
        return True
    return any(key.startswith(prefix) for prefix in _STANDARD_FONT_PREFIXES)


def _extract_contacts_from_text(text: str) -> tuple[list[str], list[str], list[str]]:
    emails = sorted(set(_EMAIL_RE.findall(text)))
    raw_phones = _PHONE_RE.findall(text)
    phones = sorted(
        {
            p.strip()
            for p in raw_phones
            if 9 <= len(re.sub(r"\D", "", p)) <= 15
        }
    )
    linkedins = sorted(set(_LINKEDIN_RE.findall(text)))
    return emails, phones, linkedins


def _blocks_overlap_vertically(a: TextBlock, b: TextBlock) -> bool:
    overlap = min(a.y1, b.y1) - max(a.y0, b.y0)
    min_h = max(1.0, min(a.y1 - a.y0, b.y1 - b.y0))
    return overlap > 0 and (overlap / min_h) >= 0.25


def _is_right_aligned_short_tag(block: TextBlock, page_width: float) -> bool:
    """Distinguish a right-aligned role date ('Jan 2022 - Present') from a true column."""
    text = block.text.strip()
    if "\n" in text:
        return False
    if _SHORT_DATE_TAG_RE.match(text):
        return True
    if block.x0 > page_width * 0.68 and len(text) <= 22:
        return True
    return False


def _detect_pdf_headers_and_columns(
    doc: ParsedDocument,
    header_zone_ratio: float,
    footer_zone_ratio: float,
    min_paired_rows: int,
) -> tuple[str, str, bool, list[int]]:
    """Inspect PDF blocks for header/footer zones, multi-column pages, and reading order."""
    if not doc.blocks or not doc.page_widths or not doc.page_heights:
        return doc.layout.header_footer_text, doc.raw_text, doc.layout.is_multi_column, doc.layout.multi_column_pages

    by_page: dict[int, list[TextBlock]] = defaultdict(list)
    for block in doc.blocks:
        by_page[block.page].append(block)

    header_footer_parts: list[str] = []
    reordered_pages: list[str] = []
    multi_column_pages: list[int] = []

    for page_num in range(1, doc.page_count + 1):
        page_blocks = by_page.get(page_num, [])
        if not page_blocks:
            continue

        page_w = doc.page_widths[page_num - 1] if page_num <= len(doc.page_widths) else 595.0
        page_h = doc.page_heights[page_num - 1] if page_num <= len(doc.page_heights) else 842.0
        top_cutoff = page_h * header_zone_ratio
        bottom_cutoff = page_h * (1.0 - footer_zone_ratio)

        body_blocks: list[TextBlock] = []
        for blk in page_blocks:
            if blk.y1 <= top_cutoff or blk.y0 >= bottom_cutoff:
                header_footer_parts.append(blk.text)
            else:
                body_blocks.append(blk)

        # Split body blocks into full-width, left-column, and right-column candidates
        full_width: list[TextBlock] = []
        left_col: list[TextBlock] = []
        right_col: list[TextBlock] = []

        for blk in body_blocks:
            width = blk.x1 - blk.x0
            if width >= page_w * 0.58:
                full_width.append(blk)
            elif blk.x1 <= page_w * 0.52:
                left_col.append(blk)
            elif blk.x0 >= page_w * 0.45 and not _is_right_aligned_short_tag(blk, page_w):
                right_col.append(blk)
            else:
                full_width.append(blk)

        # Count distinct vertical bands where left and right columns sit side by side
        paired_left_indices: set[int] = set()
        for l_idx, l_blk in enumerate(left_col):
            for r_blk in right_col:
                if _blocks_overlap_vertically(l_blk, r_blk):
                    paired_left_indices.add(l_idx)
                    break

        is_page_multi_col = len(paired_left_indices) >= min_paired_rows
        if is_page_multi_col:
            multi_column_pages.append(page_num)
            # Reconstruct clean column reading order: top full-width -> left col -> right col -> bottom full-width
            col_top_y = min(
                [b.y0 for b in left_col + right_col],
                default=0.0,
            )
            top_full = sorted(
                [b for b in full_width if b.y1 <= col_top_y + 4.0],
                key=lambda b: (b.y0, b.x0),
            )
            bottom_full = sorted(
                [b for b in full_width if b.y1 > col_top_y + 4.0],
                key=lambda b: (b.y0, b.x0),
            )
            ordered = (
                top_full
                + sorted(left_col, key=lambda b: (b.y0, b.x0))
                + sorted(right_col, key=lambda b: (b.y0, b.x0))
                + bottom_full
            )
            reordered_pages.append("\n".join(b.text for b in ordered).strip())
        else:
            ordered = sorted(body_blocks, key=lambda b: (round(b.y0 / 4.0), b.x0))
            reordered_pages.append("\n".join(b.text for b in ordered).strip())

    header_footer_text = "\n".join(p for p in header_footer_parts if p).strip()
    body_text = "\n\n".join(p for p in reordered_pages if p).strip()
    is_multi_col = len(multi_column_pages) > 0
    return header_footer_text, body_text, is_multi_col, multi_column_pages


def inspect_layout(doc: ParsedDocument) -> ParsedDocument:
    """Populate layout risk flags, contact placement, and column reading order on ParsedDocument."""
    thresholds = get_ats_rules_config().thresholds
    layout = doc.layout.model_copy(deep=True)

    raw_text = doc.raw_text
    lines = list(doc.lines)

    if doc.file_type == "pdf":
        header_footer_text, body_text, is_multi_col, multi_col_pages = (
            _detect_pdf_headers_and_columns(
                doc,
                header_zone_ratio=thresholds.header_zone_ratio,
                footer_zone_ratio=thresholds.footer_zone_ratio,
                min_paired_rows=thresholds.multi_column_min_paired_rows,
            )
        )
        layout.header_footer_text = header_footer_text
        if is_multi_col:
            layout.is_multi_column = True
            layout.multi_column_pages = multi_col_pages
        if body_text:
            raw_text = body_text
            lines = [line.strip() for line in body_text.splitlines() if line.strip()]
        elif header_footer_text and not raw_text:
            raw_text = header_footer_text
            lines = [line.strip() for line in header_footer_text.splitlines() if line.strip()]

        # Scanned PDF check: very low extractable text density
        if layout.chars_per_page < thresholds.scanned_min_chars_per_page and (
            layout.has_images or doc.word_count < 15
        ):
            layout.is_scanned = True

    # Contact presence comparison: main body vs running headers/footers
    body_emails, body_phones, body_linkedins = _extract_contacts_from_text(raw_text)
    hf_emails, hf_phones, hf_linkedins = _extract_contacts_from_text(layout.header_footer_text)

    layout.contacts = ContactPresence(
        email_in_body=len(body_emails) > 0,
        phone_in_body=len(body_phones) > 0,
        linkedin_in_body=len(body_linkedins) > 0,
        email_in_header_footer=len(hf_emails) > 0,
        phone_in_header_footer=len(hf_phones) > 0,
        linkedin_in_header_footer=len(hf_linkedins) > 0,
        emails_found=sorted(set(body_emails + hf_emails)),
        phones_found=sorted(set(body_phones + hf_phones)),
        linkedin_urls=sorted(set(body_linkedins + hf_linkedins)),
    )

    # Unusual fonts and decorative symbols / icon-font glyphs
    layout.unusual_font_count = sum(
        1 for font in layout.fonts_used if not _is_standard_font(font)
    )
    combined_for_glyphs = f"{raw_text}\n{layout.header_footer_text}"
    layout.unusual_symbol_count = len(_DECORATIVE_GLYPH_RE.findall(combined_for_glyphs))

    return doc.model_copy(
        update={
            "raw_text": raw_text,
            "lines": lines,
            "word_count": len(re.findall(r"\b\w+\b", raw_text)),
            "layout": layout,
        }
    )


def parse_document(data: bytes, filename: str) -> ParsedDocument:
    """Unified Stage 1 entrypoint: dispatch PDF/DOCX parser and run layout inspection."""
    lower = filename.lower().strip()
    if lower.endswith(".pdf"):
        parsed = parse_pdf(data, filename=filename)
    elif lower.endswith(".docx"):
        parsed = parse_docx(data, filename=filename)
    else:
        raise ValueError("Unsupported file format. Only PDF and DOCX resumes are accepted.")

    return inspect_layout(parsed)
