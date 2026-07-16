import copy
import io
import os

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

def template_choice(choice = str) -> str:
    if choice == "Quote Template 1":
        TEMPLATE_PATH = os.path.join("assets", "Dumarey_Quote_Template.docx")
    if choice == "Quote Template 2":
        TEMPLATE_PATH = os.path.join("assets", "Template_Test_2.docx")
    return TEMPLATE_PATH


def _find_content_controls(document) -> dict:
    """Map field name -> <w:sdt> element for every content control in the body.

    A content control from the Developer tab is a <w:sdt> element. Its
    Properties dialog stores the "Tag" box as <w:tag> and the "Title" box
    as <w:alias>; we prefer the Tag and fall back to the Title.
    """
    controls = {}
    for sdt in document.element.body.iter(qn("w:sdt")):
        props = sdt.find(qn("w:sdtPr"))
        if props is None:
            continue
        name_el = props.find(qn("w:tag"))
        if name_el is None:
            name_el = props.find(qn("w:alias"))
        if name_el is not None:
            controls[name_el.get(qn("w:val"))] = sdt
    return controls


def _make_run(text: str):
    """A run (<w:r>) holding one line of text."""
    run = OxmlElement("w:r")
    text_el = OxmlElement("w:t")
    text_el.set(qn("xml:space"), "preserve")  # keep leading/trailing spaces
    text_el.text = text
    run.append(text_el)
    return run


def _fill_control(sdt, text: str):
    """Replace a content control's placeholder with real text."""
    # An untouched control carries a "still showing placeholder" flag;
    # drop it so Word treats what we insert as real content.
    props = sdt.find(qn("w:sdtPr"))
    if props is not None:
        placeholder = props.find(qn("w:showingPlcHdr"))
        if placeholder is not None:
            props.remove(placeholder)

    content = sdt.find(qn("w:sdtContent"))
    lines = [line.strip() for line in text.split("\n") if line.strip()] or [""]

    # The control's paragraph can be a direct child (block control) or
    # nested deeper - e.g. when the control wraps a whole table cell the
    # structure is sdtContent -> w:tc -> w:p, so search at any depth.
    first_paragraph = content.find(".//" + qn("w:p"))
    if first_paragraph is not None:
        # Replace only the paragraphs inside their container (the cell or
        # the sdtContent itself), one per line. Everything else - like the
        # cell and its <w:tcPr> formatting - must survive untouched.
        container = first_paragraph.getparent()
        formatting = first_paragraph.find(qn("w:pPr"))
        for paragraph in container.findall(qn("w:p")):
            container.remove(paragraph)
        for line in lines:
            paragraph = OxmlElement("w:p")
            if formatting is not None:
                paragraph.append(copy.deepcopy(formatting))
            paragraph.append(_make_run(line))
            container.append(paragraph)
    else:
        # Inline control (sits inside a sentence): a single run, with
        # soft line breaks (<w:br>) between lines.
        for child in list(content):
            content.remove(child)
        run = OxmlElement("w:r")
        for i, line in enumerate(lines):
            if i:
                run.append(OxmlElement("w:br"))
            text_el = OxmlElement("w:t")
            text_el.set(qn("xml:space"), "preserve")
            text_el.text = line
            run.append(text_el)
        content.append(run)


def create_word_document(field_values: dict, template_path: str) -> io.BytesIO:
    """Open the template and write each value into its named field.

    `field_values` maps a content control's Tag (Developer tab ->
    Properties) to the text that should replace it, e.g.:

        {"customer_name": "Acme", "price": price_text, ...}

    Returns an in-memory buffer so nothing touches disk.
    """
    document = Document(template_path)
    controls = _find_content_controls(document)

    for name, value in field_values.items():
        if name not in controls:
            raise ValueError(
                f"No content control tagged '{name}' in the template. "
                f"Fields found: {sorted(controls)}"
            )
        _fill_control(controls[name], value)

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
