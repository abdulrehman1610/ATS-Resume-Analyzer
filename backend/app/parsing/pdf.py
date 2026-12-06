"""PDF text and bounding-box extractor (PyMuPDF primary + pdfplumber fallback/table check)."""

from __future__ import annotations

import io
import re

import pymupdf
import pdfplumber

from app.core.config import get_ats_rules_config
from app.models.schemas import LayoutFlags, ParsedDocument, TextBlock

_FONT_SUBSET_PREFIX = re.compile(r"^[A-Z]{6}\+")


def _clean_font_name(raw_font: str) -> str:
    """Strip PDF subset tag prefixes like 'ABCDEF+Calibri-Bold' -> 'Calibri'."""
    name = _FONT_SUBSET_PREFIX.sub("", raw_font.strip())
    base = name.split(",")[0].split("-")[0].strip()
    return base or name


def _extract_with_pymupdf(
    data: bytes,
) -> tuple[list[TextBlock], list[str], list[float], list[float], set[str], int]:
    """Extract positioned text blocks, page text, dimensions, fonts, and image count."""
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise ValueError("Invalid or corrupted PDF file.") from exc

    if doc.page_count == 0:
        doc.close()
        raise ValueError("PDF file contains no pages.")

    blocks: list[TextBlock] = []
    page_texts: list[str] = []
    page_widths: list[float] = []
    page_heights: list[float] = []
    fonts_used: set[str] = set()
    image_count = 0

    try:
        for page_idx, page in enumerate(doc, start=1):
            page_widths.append(float(page.rect.width))
            page_heights.append(float(page.rect.height))
            image_count += len(page.get_images(full=True))

            page_dict = page.get_text("dict", sort=True)
            page_block_texts: list[str] = []

            for raw_block in page_dict.get("blocks", []):
                if raw_block.get("type") != 0:  # 0 == text block
                    continue

                block_lines: list[str] = []
                block_fonts: set[str] = set()
                block_sizes: set[float] = set()

                for line in raw_block.get("lines", []):
                    span_parts: list[str] = []
                    for span in line.get("spans", []):
                        span_text = span.get("text", "")
                        if span_text:
                            span_parts.append(span_text)
                        font_name = span.get("font")
                        if font_name:
                            cleaned = _clean_font_name(str(font_name))
                            if cleaned:
                                block_fonts.add(cleaned)
                                fonts_used.add(cleaned)
                        size = span.get("size")
                        if isinstance(size, (int, float)) and size > 0:
                            block_sizes.add(round(float(size), 1))

                    joined_line = "".join(span_parts).strip()
                    if joined_line:
                        block_lines.append(joined_line)

                block_text = "\n".join(block_lines).strip()
                if not block_text:
                    continue

                x0, y0, x1, y1 = raw_block.get("bbox", (0.0, 0.0, 0.0, 0.0))
                blocks.append(
                    TextBlock(
                        page=page_idx,
                        x0=round(float(x0), 2),
                        y0=round(float(y0), 2),
                        x1=round(float(x1), 2),
                        y1=round(float(y1), 2),
                        text=block_text,
                        fonts=sorted(block_fonts),
                        font_sizes=sorted(block_sizes),
                    )
                )
                page_block_texts.append(block_text)

            page_texts.append("\n".join(page_block_texts).strip())
    finally:
        doc.close()

    return blocks, page_texts, page_widths, page_heights, fonts_used, image_count


def _inspect_with_pdfplumber(data: bytes, extract_text: bool) -> tuple[int, str]:
    """Count real multi-cell tables via pdfplumber and optionally extract fallback text."""
    table_count = 0
    fallback_pages: list[str] = []

    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for page in pdf.pages:
                found_tables = page.find_tables() or []
                for tbl in found_tables:
                    rows = tbl.extract() or []
                    non_empty_rows = [
                        r for r in rows if any((cell or "").strip() for cell in r)
                    ]
                    max_cols = max((len(r) for r in non_empty_rows), default=0)
                    if len(non_empty_rows) >= 2 and max_cols >= 2:
                        table_count += 1

                if extract_text:
                    page_text = (page.extract_text() or "").strip()
                    if page_text:
                        fallback_pages.append(page_text)
    except Exception:
        return table_count, ""

    return table_count, "\n\n".join(fallback_pages).strip()


def parse_pdf(data: bytes, filename: str = "resume.pdf") -> ParsedDocument:
    """Parse an in-memory PDF into a typed ParsedDocument with layout metadata."""
    if not data:
        raise ValueError("Uploaded PDF file is empty.")

    thresholds = get_ats_rules_config().thresholds
    blocks, page_texts, page_widths, page_heights, fonts_used, image_count = (
        _extract_with_pymupdf(data)
    )

    page_count = max(1, len(page_widths))
    primary_text = "\n\n".join(t for t in page_texts if t).strip()
    primary_chars_per_page = len(primary_text) / page_count
    need_fallback = primary_chars_per_page < thresholds.scanned_min_chars_per_page

    table_count, fallback_text = _inspect_with_pdfplumber(data, extract_text=need_fallback)

    parser_used = "pymupdf"
    raw_text = primary_text
    if need_fallback and len(fallback_text) >= 40 and len(fallback_text) > len(primary_text) * 1.25:
        raw_text = fallback_text
        parser_used = "pdfplumber_fallback"

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    word_count = len(re.findall(r"\b\w+\b", raw_text))
    chars_per_page = round(len(raw_text) / page_count, 2)

    layout = LayoutFlags(
        has_tables=table_count > 0,
        table_count=table_count,
        has_images=image_count > 0,
        image_count=image_count,
        fonts_used=sorted(fonts_used),
        chars_per_page=chars_per_page,
    )

    return ParsedDocument(
        filename=filename,
        file_type="pdf",
        raw_text=raw_text,
        lines=lines,
        page_count=page_count,
        page_count_estimated=False,
        word_count=word_count,
        parser_used=parser_used,
        page_widths=page_widths,
        page_heights=page_heights,
        blocks=blocks,
        layout=layout,
    )
