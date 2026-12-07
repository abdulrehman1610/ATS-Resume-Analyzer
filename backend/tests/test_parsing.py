"""Unit tests for Stage 1 document parsing (PDF, DOCX, and layout inspection)."""

from __future__ import annotations

import io

import pymupdf
import pytest
from docx import Document

from app.parsing import docx as docx_parser
from app.parsing import layout as layout_inspector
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
    doc.add_paragraph("Worked on RAG chatbot pipelines using FastAPI.", style="List Bullet")
    doc.add_paragraph("SKILLS")
    doc.add_paragraph("Python, FastAPI, SQL, Docker, Git")

    parsed = docx_parser.parse_docx(_docx_to_bytes(doc), filename="ali_cv.docx")

    assert parsed.file_type == "docx"
    assert parsed.parser_used == "python-docx"
    assert parsed.page_count == 1
    assert parsed.layout.has_tables is False
    assert "FastAPI" in parsed.raw_text
    assert "- Worked on RAG chatbot pipelines using FastAPI." in parsed.lines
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


# ---------------------------------------------------------------------------
# Layout Risk Inspector Tests (Commit 6)
# ---------------------------------------------------------------------------
def test_layout_detects_multi_column_pdf_and_repairs_reading_order() -> None:
    # Left sidebar (x=40) + right main column (x=300) overlapping on 4 vertical rows
    pdf_bytes = _make_text_pdf(
        [
            [
                (40, 120, "SKILLS"),
                (40, 145, "Python, SQL, Pandas"),
                (40, 170, "PostgreSQL, Docker"),
                (40, 195, "EDUCATION"),
                (40, 220, "BS Computer Science"),
                (300, 120, "EXPERIENCE"),
                (300, 145, "Data Analyst - Built automated ETL pipelines"),
                (300, 170, "Trained churn classifiers with scikit-learn"),
                (300, 195, "PROJECTS"),
                (300, 220, "ATS Resume Analyzer with FastAPI and NLP"),
            ]
        ]
    )

    parsed = layout_inspector.parse_document(pdf_bytes, filename="two_col.pdf")

    assert parsed.layout.is_multi_column is True
    assert parsed.layout.multi_column_pages == [1]
    # Left column items appear together before right column items in repaired text
    assert parsed.raw_text.index("BS Computer Science") < parsed.raw_text.index("EXPERIENCE")


def test_layout_does_not_flag_single_column_pdf_with_right_aligned_dates() -> None:
    pdf_bytes = _make_text_pdf(
        [
            [
                (50, 120, "EXPERIENCE"),
                (50, 150, "Backend Engineer — Acme Labs"),
                (455, 150, "Jan 2023 - Present"),
                (50, 180, "Junior Developer — Beta Soft"),
                (455, 180, "Jun 2021 - Dec 2022"),
                (50, 210, "Software Intern — Gamma Tech"),
                (455, 210, "Jan 2021 - May 2021"),
                (50, 240, "Teaching Assistant — Superior University"),
                (455, 240, "Sep 2020 - Dec 2020"),
            ]
        ]
    )

    parsed = layout_inspector.parse_document(pdf_bytes, filename="clean_single_col.pdf")

    assert parsed.layout.is_multi_column is False
    assert parsed.layout.multi_column_pages == []


def test_layout_flags_scanned_image_only_pdf() -> None:
    pdf_bytes = _make_image_only_pdf()
    parsed = layout_inspector.parse_document(pdf_bytes, filename="scanned_resume.pdf")

    assert parsed.layout.is_scanned is True


def test_layout_flags_pdf_contact_trapped_in_running_header() -> None:
    # y=28 is inside the top 8% header zone (842 * 0.08 = 67.36)
    pdf_bytes = _make_text_pdf(
        [
            [
                (50, 28, "amina@example.com | +92-300-1234567 | linkedin.com/in/amina"),
                (50, 120, "Amina Tariq"),
                (50, 150, "EXPERIENCE"),
                (50, 180, "Data Analyst Intern building Python dashboards and SQL reports."),
            ]
        ]
    )

    parsed = layout_inspector.parse_document(pdf_bytes, filename="header_contact.pdf")

    assert parsed.layout.contacts.email_in_header_footer is True
    assert parsed.layout.contacts.email_in_body is False
    assert parsed.layout.contacts.contact_trapped_in_header_footer is True
    assert "amina@example.com" in parsed.layout.contacts.emails_found


def test_layout_flags_docx_contact_trapped_in_header_and_decorative_icons() -> None:
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "ali@example.com | linkedin.com/in/aliraza"
    doc.add_paragraph("Ali Raza")
    doc.add_paragraph("\ue001 \ue002 \ue003 \u2605 \u2605 \u2605 \u2714 \u2714 \u2714 SKILLS")
    doc.add_paragraph("Python, FastAPI, Docker, PostgreSQL")

    parsed = layout_inspector.parse_document(_docx_to_bytes(doc), filename="icons_header.docx")

    assert parsed.layout.contacts.contact_trapped_in_header_footer is True
    assert parsed.layout.contacts.linkedin_in_header_footer is True
    assert parsed.layout.contacts.linkedin_in_body is False
    assert parsed.layout.unusual_symbol_count >= 9


def test_parse_document_rejects_unsupported_extension() -> None:
    with pytest.raises(ValueError, match="Unsupported file format"):
        layout_inspector.parse_document(b"hello", filename="resume.txt")
