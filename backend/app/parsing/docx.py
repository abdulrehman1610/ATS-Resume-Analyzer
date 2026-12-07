"""DOCX paragraph, table, header/footer, and page-count extractor (python-docx)."""

from __future__ import annotations

import io
import math
import re

from docx import Document
from docx.oxml.ns import qn

from app.core.config import get_ats_rules_config
from app.models.schemas import LayoutFlags, ParsedDocument

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
_ALREADY_BULLETED_RE = re.compile(r"^(?:[\u2022\u2023\u25e6\u2043\u25aa\u25b8\u25ba\-\*\–\—•·]+)\s+")


def _is_word_list_paragraph(p_element) -> bool:
    """Detect native Microsoft Word bullet/numbered list items (<w:numPr> or List style)."""
    p_pr = p_element.find(f"{{{_W_NS}}}pPr")
    if p_pr is None:
        return False
    if p_pr.find(f"{{{_W_NS}}}numPr") is not None:
        return True
    p_style = p_pr.find(f"{{{_W_NS}}}pStyle")
    if p_style is not None:
        style_val = (p_style.get(qn("w:val")) or "").lower()
        if "list" in style_val or "bullet" in style_val:
            return True
    return False


def _collect_run_fonts(element, fonts: set[str]) -> None:
    """Collect explicit font family names from XML run properties."""
    for rfonts in element.iter(f"{{{_W_NS}}}rFonts"):
        for attr in ("ascii", "hAnsi", "cs"):
            val = rfonts.get(qn(f"w:{attr}"))
            if val and val.strip():
                fonts.add(val.strip())


def _extract_table_lines(tbl_element) -> list[str]:
    """Extract readable lines from a DOCX XML table element."""
    lines: list[str] = []
    for tr in tbl_element.findall(f"{{{_W_NS}}}tr"):
        row_cells: list[str] = []
        for tc in tr.findall(f"{{{_W_NS}}}tc"):
            cell_texts = [
                "".join(t.text or "" for t in p.iter(f"{{{_W_NS}}}t")).strip()
                for p in tc.findall(f"{{{_W_NS}}}p")
            ]
            joined = " ".join(c for c in cell_texts if c).strip()
            if joined:
                row_cells.append(joined)
        if row_cells:
            lines.append(" | ".join(row_cells))
    return lines


def _count_page_breaks(body_element) -> int:
    """Count Word rendered page breaks and explicit manual page breaks."""
    rendered = len(list(body_element.iter(f"{{{_W_NS}}}lastRenderedPageBreak")))
    manual = sum(
        1
        for br in body_element.iter(f"{{{_W_NS}}}br")
        if br.get(qn("w:type")) == "page"
    )
    return rendered + manual


def _has_multi_column_section(doc: Document) -> bool:
    """Check DOCX section XML (<w:cols w:num='2'>) for multi-column formatting."""
    for section in doc.sections:
        sect_pr = section._sectPr
        cols = sect_pr.find(f"{{{_W_NS}}}cols")
        if cols is not None:
            num = cols.get(qn("w:num"))
            if num and num.isdigit() and int(num) > 1:
                return True
    return False


def _extract_headers_footers(doc: Document) -> str:
    """Extract unique non-empty lines from DOCX running headers and footers."""
    seen: set[str] = set()
    parts: list[str] = []
    for section in doc.sections:
        containers = (
            section.header,
            section.footer,
            section.first_page_header,
            section.first_page_footer,
        )
        for container in containers:
            if container is None:
                continue
            for paragraph in container.paragraphs:
                text = paragraph.text.strip()
                if text and text not in seen:
                    seen.add(text)
                    parts.append(text)
            for table in container.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text = cell.text.strip()
                        if text and text not in seen:
                            seen.add(text)
                            parts.append(text)
    return "\n".join(parts)


def parse_docx(data: bytes, filename: str = "resume.docx") -> ParsedDocument:
    """Parse an in-memory DOCX into a typed ParsedDocument with layout metadata."""
    if not data:
        raise ValueError("Uploaded DOCX file is empty.")

    try:
        doc = Document(io.BytesIO(data))
    except Exception as exc:
        raise ValueError("Invalid or corrupted DOCX file.") from exc

    thresholds = get_ats_rules_config().thresholds
    body = doc.element.body

    lines: list[str] = []
    fonts_used: set[str] = set()
    table_count = 0

    # Walk body children in exact reading order (paragraphs + tables)
    for child in body:
        tag = child.tag
        if tag == f"{{{_W_NS}}}p":
            _collect_run_fonts(child, fonts_used)
            text = "".join(t.text or "" for t in child.iter(f"{{{_W_NS}}}t")).strip()
            if text:
                if _is_word_list_paragraph(child) and not _ALREADY_BULLETED_RE.match(text):
                    lines.append(f"- {text}")
                else:
                    lines.append(text)
        elif tag == f"{{{_W_NS}}}tbl":
            _collect_run_fonts(child, fonts_used)
            tbl_lines = _extract_table_lines(child)
            if tbl_lines:
                table_count += 1
                lines.extend(tbl_lines)

    # Also capture default Normal style font if no explicit run fonts were set
    if not fonts_used:
        try:
            normal_font = doc.styles["Normal"].font.name
            if normal_font:
                fonts_used.add(normal_font)
        except Exception:
            pass

    header_footer_text = _extract_headers_footers(doc)
    has_text_boxes = len(list(body.iter(f"{{{_W_NS}}}txbxContent"))) > 0
    image_count = len(list(body.iter(f"{{{_A_NS}}}blip")))
    is_multi_column = _has_multi_column_section(doc)

    raw_text = "\n".join(lines).strip()
    word_count = len(re.findall(r"\b\w+\b", raw_text))

    page_breaks = _count_page_breaks(body)
    if page_breaks > 0:
        page_count = page_breaks + 1
        page_count_estimated = False
    else:
        page_count = max(1, math.ceil(word_count / thresholds.docx_words_per_page))
        page_count_estimated = True

    chars_per_page = round(len(raw_text) / page_count, 2)

    layout = LayoutFlags(
        is_multi_column=is_multi_column,
        multi_column_pages=[1] if is_multi_column else [],
        has_tables=table_count > 0,
        table_count=table_count,
        has_text_boxes=has_text_boxes,
        has_images=image_count > 0,
        image_count=image_count,
        header_footer_text=header_footer_text,
        fonts_used=sorted(fonts_used),
        chars_per_page=chars_per_page,
    )

    return ParsedDocument(
        filename=filename,
        file_type="docx",
        raw_text=raw_text,
        lines=lines,
        page_count=page_count,
        page_count_estimated=page_count_estimated,
        word_count=word_count,
        parser_used="python-docx",
        layout=layout,
    )
