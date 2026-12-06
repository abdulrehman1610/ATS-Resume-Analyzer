"""Unit tests for Stage 1 document parsing (PDF, DOCX, and layout inspection)."""

from __future__ import annotations

import io

import pymupdf
import pytest
from docx import Document

from app.parsing import docx as docx_parser
from app.parsing import pdf as pdf_parser


def _make_text_pdf(pages: list[list[tuple[float, float, str]]]) -> bytes:
    """Create an in-memory PDF with explicit positioned text lines."""
    doc = pymupdf.open()
    for page_lines in pages:
        page = doc.new_page(width=595, height=842)
        for x, y, text in page_lines:
            page.insert_text((x, y), text, fontsize=11, fontname="helv")
    raw = doc.tobytes()
    doc.close()
    return raw


def _make_table_pdf() -> bytes:
    """Create an in-memory PDF containing a bordered 3x3 skills table."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((50, 60), "Amina Tariq - Data Analyst", fontsize=14, fontname="helv")

    # Draw a 3x3 grid table from (50, 100) to (500, 190)
    x_coords = [50, 200, 350, 500]
    y_coords = [100, 130, 160, 190]
    for y in y_coords:
        page.draw_line((x_coords[0], y), (x_coords[-1], y))
    for x in x_coords:
        page.draw_line((x, y_coords[0]), (x, y_coords[-1]))

    rows = [
        ["Category", "Primary", "Secondary"],
        ["Languages", "Python", "SQL"],
        ["Tools", "Pandas", "Docker"],
    ]
    for r_idx, row in enumerate(rows):
        for c_idx, cell in enumerate(row):
            page.insert_text(
                (x_coords[c_idx] + 8, y_coords[r_idx] + 20),
                cell,
                fontsize=10,
                fontname="helv",
            )

    raw = doc.tobytes()
    doc.close()
    return raw


def _make_image_only_pdf() -> bytes:
    """Create an in-memory PDF containing only an embedded raster image and zero text."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 100, 100), 0)
    pix.clear_with(240)
    page.insert_image(pymupdf.Rect(50, 50, 500, 750), pixmap=pix)
    raw = doc.tobytes()
    doc.close()
    return raw


def test_parse_pdf_extracts_text_blocks_and_metadata() -> None:
    pdf_bytes = _make_text_pdf(
        [
            [
                (50, 80, "Amina Tariq"),
                (50, 100, "amina@example.com | +92-300-1234567 | linkedin.com/in/aminatariq"),
                (50, 140, "EXPERIENCE"),
                (50, 160, "Data Analyst Intern - Built Python and SQL ETL pipelines for analytics."),
                (50, 190, "SKILLS"),
                (50, 210, "Python, SQL, Pandas, NumPy, scikit-learn, PostgreSQL"),
            ]
        ]
    )

    parsed = pdf_parser.parse_pdf(pdf_bytes, filename="amina_cv.pdf")

    assert parsed.filename == "amina_cv.pdf"
    assert parsed.file_type == "pdf"
    assert parsed.page_count == 1
    assert parsed.page_count_estimated is False
    assert parsed.parser_used == "pymupdf"
    assert parsed.word_count >= 15
    assert "Amina Tariq" in parsed.raw_text
    assert "scikit-learn" in parsed.raw_text
    assert len(parsed.blocks) >= 1
    assert len(parsed.layout.fonts_used) >= 1
    assert parsed.layout.has_tables is False


def test_parse_pdf_handles_multipage_documents() -> None:
    pdf_bytes = _make_text_pdf(
        [
            [(50, 100, "Page One: Experience working on FastAPI services and PostgreSQL databases.")],
            [(50, 100, "Page Two: Projects building NLP resume matching models with Python.")],
            [(50, 100, "Page Three: Certifications and open-source software contributions.")],
        ]
    )

    parsed = pdf_parser.parse_pdf(pdf_bytes, filename="three_page.pdf")

    assert parsed.page_count == 3
    assert "Page One" in parsed.raw_text
    assert "Page Two" in parsed.raw_text
    assert "Page Three" in parsed.raw_text


def test_parse_pdf_detects_bordered_tables_via_pdfplumber() -> None:
    pdf_bytes = _make_table_pdf()
    parsed = pdf_parser.parse_pdf(pdf_bytes, filename="table_cv.pdf")

    assert parsed.layout.has_tables is True
    assert parsed.layout.table_count >= 1
    assert "Python" in parsed.raw_text


def test_parse_pdf_detects_image_only_low_text_pdf() -> None:
    pdf_bytes = _make_image_only_pdf()
    parsed = pdf_parser.parse_pdf(pdf_bytes, filename="scanned.pdf")

    assert parsed.layout.has_images is True
    assert parsed.layout.image_count >= 1
    assert parsed.layout.chars_per_page < 80


def test_parse_pdf_uses_pdfplumber_fallback_when_pymupdf_text_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pdf_bytes = _make_text_pdf(
        [
            [
                (50, 100, "Recovered Resume Content: Python FastAPI Docker PostgreSQL Engineer"),
                (50, 120, "Three years building backend REST services and ML pipelines."),
            ]
        ]
    )

    # Simulate PyMuPDF failing to extract text while page dimensions remain valid
    monkeypatch.setattr(
        pdf_parser,
        "_extract_with_pymupdf",
        lambda _data: ([], [""], [595.0], [842.0], set(), 0),
    )

    parsed = pdf_parser.parse_pdf(pdf_bytes, filename="fallback.pdf")

    assert parsed.parser_used == "pdfplumber_fallback"
    assert "Recovered Resume Content" in parsed.raw_text
    assert parsed.word_count >= 10


def test_parse_pdf_rejects_empty_and_corrupt_bytes() -> None:
    with pytest.raises(ValueError, match="empty"):
        pdf_parser.parse_pdf(b"")

    with pytest.raises(ValueError, match="Invalid or corrupted PDF"):
        pdf_parser.parse_pdf(b"not-a-valid-pdf-stream")


# ---------------------------------------------------------------------------
# DOCX Parser Tests (Commit 5)
# ---------------------------------------------------------------------------
def _docx_to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_parse_docx_extracts_body_paragraphs_and_header_footer() -> None:
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "ali.raza@example.com | +92-300-5551234"
    doc.sections[0].footer.paragraphs[0].text = "Confidential Resume"
    doc.add_paragraph("Ali Raza")
    doc.add_paragraph("EXPERIENCE")
    doc.add_paragraph("Backend Engineer - Built FastAPI APIs with Python and PostgreSQL.")
    doc.add_paragraph("SKILLS")
    doc.add_paragraph("Python, FastAPI, SQL, Docker, Git")

    parsed = docx_parser.parse_docx(_docx_to_bytes(doc), filename="ali_cv.docx")

    assert parsed.file_type == "docx"
    assert parsed.parser_used == "python-docx"
    assert parsed.page_count == 1
    assert parsed.layout.has_tables is False
    assert "FastAPI" in parsed.raw_text
    assert "ali.raza@example.com" in parsed.layout.header_footer_text
    assert "ali.raza@example.com" not in parsed.raw_text


def test_parse_docx_detects_tables_and_preserves_cell_text() -> None:
    doc = Document()
    doc.add_paragraph("SKILLS")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Languages"
    table.cell(0, 1).text = "Python, SQL"
    table.cell(1, 0).text = "Frameworks"
    table.cell(1, 1).text = "FastAPI, React"

    parsed = docx_parser.parse_docx(_docx_to_bytes(doc), filename="table_cv.docx")

    assert parsed.layout.has_tables is True
    assert parsed.layout.table_count == 1
    assert "Python, SQL" in parsed.raw_text
    assert "FastAPI, React" in parsed.raw_text


def test_parse_docx_counts_explicit_page_breaks() -> None:
    doc = Document()
    doc.add_paragraph("Page 1 Experience: Built distributed ETL pipelines.")
    doc.add_page_break()
    doc.add_paragraph("Page 2 Projects: Built ATS Resume Analyzer.")

    parsed = docx_parser.parse_docx(_docx_to_bytes(doc), filename="two_page.docx")

    assert parsed.page_count == 2
    assert parsed.page_count_estimated is False


def test_parse_docx_estimates_pages_from_word_count_when_no_breaks() -> None:
    doc = Document()
    # ~1200 words -> ceil(1200 / 525) == 3 pages
    chunk = "Python FastAPI Docker PostgreSQL analytics pipeline engineering delivery " * 30
    for _ in range(5):
        doc.add_paragraph(chunk)

    parsed = docx_parser.parse_docx(_docx_to_bytes(doc), filename="long_cv.docx")

    assert parsed.word_count >= 1100
    assert parsed.page_count == 3
    assert parsed.page_count_estimated is True


def test_parse_docx_rejects_empty_and_corrupt_bytes() -> None:
    with pytest.raises(ValueError, match="empty"):
        docx_parser.parse_docx(b"")

    with pytest.raises(ValueError, match="Invalid or corrupted DOCX"):
        docx_parser.parse_docx(b"not-a-valid-docx")
