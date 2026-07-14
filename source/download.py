import io
import os
from datetime import date

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from fastapi.responses import StreamingResponse

# Brand colors, matching the logo and index.html
GREEN = RGBColor(0x22, 0xC4, 0x52)  # darker brand green, readable as text on white
GRAY = RGBColor(0x62, 0x74, 0x84)
GREEN_HEX = "00ac8c"  # XML borders take a hex string, not an RGBColor

# Relative to the project root, where uvicorn runs (same as index.html)
LOGO_PATH = os.path.join("assets", "dumarey-logo.png")


def _add_green_rule(paragraph):
    """Draw a thin brand-green line under a paragraph."""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")  # border width in eighths of a point (1.5 pt)
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), GREEN_HEX)
    pBdr.append(bottom)
    pPr.append(pBdr)


def _add_section(document, title: str, body_text: str):
    heading = document.add_paragraph()
    heading.paragraph_format.space_before = Pt(16)
    heading.paragraph_format.space_after = Pt(6)
    run = heading.add_run(title.upper())
    run.font.bold = True
    run.font.size = Pt(13)
    run.font.color.rgb = GREEN
    _add_green_rule(heading)

    for line in body_text.split("\n"):
        # Strip stray markdown the model may emit despite the prompt
        line = line.replace("**", "").lstrip("#").strip()
        if not line:
            continue
        paragraph = document.add_paragraph(line)
        paragraph.paragraph_format.space_after = Pt(6)


def create_word_document(price_text: str, duration_text: str, deliverable_text: str) -> io.BytesIO:
    """Build a branded quote document with price, duration, and deliverable sections.

    Returns an in-memory file buffer so nothing is written to disk.
    """
    document = Document()

    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    # Logo in the page header so it repeats on every page
    header_par = document.sections[0].header.paragraphs[0]
    if os.path.exists(LOGO_PATH):
        header_par.add_run().add_picture(LOGO_PATH, width=Inches(1.4))
    else:
        run = header_par.add_run("DUMAREY")
        run.font.bold = True
        run.font.size = Pt(14)
        run.font.color.rgb = GREEN

    # Tagline footer on every page
    footer_par = document.sections[0].footer.paragraphs[0]
    footer_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_par.add_run("Dumarey Group — Energineering your future")
    run.font.size = Pt(8.5)
    run.font.color.rgb = GRAY

    # Date line under the logo, separated from the body by a green rule
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(12)
    run = subtitle.add_run(date.today().strftime("%B %d, %Y"))
    run.font.size = Pt(10)
    run.font.color.rgb = GRAY
    _add_green_rule(subtitle)

    _add_section(document, "Price", price_text)
    _add_section(document, "Duration", duration_text)
    _add_section(document, "Deliverables", deliverable_text)

    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return buffer


def download_word_document(buffer: io.BytesIO, filename: str = "quote.docx") -> StreamingResponse:
    """Return the Word document as a browser download."""
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )