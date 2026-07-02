from __future__ import annotations

import re
from datetime import datetime, timezone
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
_PAGE_WIDTH, _PAGE_HEIGHT = A4
_MARGIN_LEFT = 18 * mm
_MARGIN_RIGHT = 18 * mm
_MARGIN_TOP = 18 * mm
_MARGIN_BOTTOM = 16 * mm
_DRAFT_WATERMARK = "DRAFT — FOR REVIEW ONLY"

_BRAND_DARK = colors.HexColor("#173A3A")
_BRAND_META = colors.HexColor("#52616B")
_BRAND_HEADING = colors.HexColor("#1F2D3D")
_ADVISORY_BG = colors.HexColor("#FFF8E1")
_ADVISORY_BORDER = colors.HexColor("#F9A825")


# ---------------------------------------------------------------------------
# Page-level callbacks (header / footer / watermark)
# ---------------------------------------------------------------------------

def _first_page(canvas, doc):
    """First page: generation timestamp, DRAFT watermark, and page number."""
    canvas.saveState()

    # --- DRAFT watermark (diagonal, translucent) ---
    canvas.setFont("Helvetica-Bold", 52)
    canvas.setFillColor(colors.Color(0.85, 0.85, 0.85, alpha=0.45))
    canvas.translate(_PAGE_WIDTH / 2, _PAGE_HEIGHT / 2)
    canvas.rotate(45)
    canvas.drawCentredString(0, 0, _DRAFT_WATERMARK)
    canvas.restoreState()
    canvas.saveState()

    # --- Generation timestamp in top-right ---
    ts = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(_BRAND_META)
    canvas.drawRightString(
        _PAGE_WIDTH - _MARGIN_RIGHT,
        _PAGE_HEIGHT - _MARGIN_TOP + 8 * mm,
        f"Generated on {ts}",
    )

    # --- Page number in footer ---
    _draw_page_number(canvas, doc)
    canvas.restoreState()


def _later_pages(canvas, doc):
    """Subsequent pages: page number only."""
    canvas.saveState()
    _draw_page_number(canvas, doc)
    canvas.restoreState()


def _draw_page_number(canvas, doc):
    """Render 'Page X of Y' centred in footer."""
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(_BRAND_META)
    page_text = f"Page {doc.page}"
    canvas.drawCentredString(_PAGE_WIDTH / 2, _MARGIN_BOTTOM - 6 * mm, page_text)


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

def _build_styles():
    styles = getSampleStyleSheet()

    # --- Existing styles (unchanged for backward compatibility) -----------
    styles.add(
        ParagraphStyle(
            name="LegalTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=24,
            textColor=_BRAND_DARK,
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="LegalMeta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=_BRAND_META,
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="LegalHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.5,
            leading=16,
            textColor=_BRAND_HEADING,
            spaceBefore=8,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="LegalBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=15,
            alignment=TA_JUSTIFY,
            textColor=colors.black,
            spaceAfter=6,
        )
    )

    # --- New styles -------------------------------------------------------

    # WHEREAS / recital paragraphs
    styles.add(
        ParagraphStyle(
            name="LegalRecital",
            parent=styles["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            textColor=colors.black,
            leftIndent=12 * mm,
            rightIndent=6 * mm,
            spaceBefore=4,
            spaceAfter=6,
        )
    )

    # Signature block lines
    styles.add(
        ParagraphStyle(
            name="LegalSignature",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=22,
            alignment=TA_LEFT,
            textColor=colors.black,
            spaceBefore=18,
            spaceAfter=4,
        )
    )

    # Stamp duty / notarization advisory notes
    styles.add(
        ParagraphStyle(
            name="LegalAdvisory",
            parent=styles["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=9,
            leading=12.5,
            alignment=TA_JUSTIFY,
            textColor=colors.HexColor("#6D4C00"),
            leftIndent=4 * mm,
            rightIndent=4 * mm,
            spaceBefore=2,
            spaceAfter=2,
        )
    )

    # Witness signature lines
    styles.add(
        ParagraphStyle(
            name="LegalWitness",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=20,
            alignment=TA_LEFT,
            textColor=colors.black,
            spaceBefore=10,
            spaceAfter=4,
            leftIndent=6 * mm,
        )
    )

    # Sub-clause headings (e.g., 4.1, 4.2)
    styles.add(
        ParagraphStyle(
            name="LegalSubHeading",
            parent=styles["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=_BRAND_HEADING,
            spaceBefore=6,
            spaceAfter=3,
            leftIndent=6 * mm,
        )
    )

    return styles


# ---------------------------------------------------------------------------
# Paragraph-style detection helpers
# ---------------------------------------------------------------------------

_RE_WHEREAS = re.compile(r"^\s*WHEREAS\b", re.IGNORECASE)
_RE_SIGNATURE = re.compile(r"Signature\s*:|_{4,}", re.IGNORECASE)
_RE_ADVISORY = re.compile(r"^\s*(ADVISORY|NOTE)\s*:", re.IGNORECASE)
_RE_SUBCLAUSE = re.compile(r"^\s*\d+\.\d+[\.\s]")
_RE_BR_TAG = re.compile(r"<br\s*/?>", re.IGNORECASE)


def _detect_style(text: str, styles) -> ParagraphStyle:
    """Return the most appropriate style for a paragraph based on content."""
    stripped = text.strip()
    if _RE_WHEREAS.match(stripped):
        return styles["LegalRecital"]
    if _RE_SIGNATURE.search(stripped):
        return styles["LegalSignature"]
    if _RE_ADVISORY.match(stripped):
        return styles["LegalAdvisory"]
    if _RE_SUBCLAUSE.match(stripped):
        return styles["LegalSubHeading"]
    return styles["LegalBody"]


def _normalise_breaks(text: str) -> str:
    """Convert <br/> tags into ReportLab-compatible line breaks."""
    return _RE_BR_TAG.sub("<br/>", text)


# ---------------------------------------------------------------------------
# Advisory box builder
# ---------------------------------------------------------------------------

def _build_advisory_box(
    advisory_notes: list[str],
    stamp_paper_required: bool,
    styles,
) -> list:
    """Return flowable elements for the advisory/stamp-duty box."""
    elements: list = []

    notes: list[str] = list(advisory_notes) if advisory_notes else []

    if stamp_paper_required:
        notes.insert(
            0,
            (
                "ADVISORY: This document may be required to be executed on "
                "non-judicial stamp paper of the appropriate denomination as "
                "prescribed under the Indian Stamp Act, 1899 (as amended by "
                "the relevant State amendment). Parties are advised to "
                "verify the applicable stamp duty with a local legal "
                "practitioner or the Sub-Registrar's office before execution."
            ),
        )
        notes.append(
            (
                "NOTE: Where applicable, this document may require "
                "registration under the Indian Registration Act, 1908. "
                "Failure to register a registrable document may render it "
                "inadmissible as evidence under Section 49 of the said Act."
            ),
        )

    if not notes:
        return elements

    elements.append(Spacer(1, 14))

    inner_flowables = [
        Paragraph(
            "<b>⚖  Important Legal Advisories</b>",
            ParagraphStyle(
                "AdvisoryTitle",
                parent=styles["LegalHeading"],
                fontSize=11,
                textColor=colors.HexColor("#6D4C00"),
                alignment=TA_LEFT,
                spaceBefore=0,
                spaceAfter=4,
            ),
        ),
    ]
    for note in notes:
        inner_flowables.append(
            Paragraph(_normalise_breaks(str(note)), styles["LegalAdvisory"])
        )

    # Wrap in a bordered table cell for visual distinction
    advisory_table = Table(
        [[inner_flowables]],
        colWidths=[_PAGE_WIDTH - _MARGIN_LEFT - _MARGIN_RIGHT - 8 * mm],
    )
    advisory_table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 1, _ADVISORY_BORDER),
                ("BACKGROUND", (0, 0), (-1, -1), _ADVISORY_BG),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(advisory_table)
    return elements


# ---------------------------------------------------------------------------
# Witness block builder
# ---------------------------------------------------------------------------

def _build_witness_block(witnesses: list[str], styles) -> list:
    """Return flowable elements for the witness signature section."""
    elements: list = []
    if not witnesses:
        return elements

    elements.append(Spacer(1, 12))
    elements.append(
        Paragraph("IN THE PRESENCE OF THE FOLLOWING WITNESSES:", styles["LegalHeading"])
    )
    for idx, name in enumerate(witnesses, start=1):
        block = (
            f"{idx}. Name: {name}<br/>"
            f"&nbsp;&nbsp;&nbsp;&nbsp;Signature: ________________________<br/>"
            f"&nbsp;&nbsp;&nbsp;&nbsp;Date: ____________________________"
        )
        elements.append(Paragraph(block, styles["LegalWitness"]))
    return elements


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_legal_pdf(
    *,
    title: str,
    subtitle: str | None,
    sections: list[dict[str, Any]],
    disclaimer: str,
    recitals: list[str] | None = None,
    witnesses: list[str] | None = None,
    advisory_notes: list[str] | None = None,
    stamp_paper_required: bool = False,
) -> bytes:
    """Generate a professional legal PDF and return the raw bytes.

    Parameters
    ----------
    title:
        Document title rendered at the top of the first page.
    subtitle:
        Optional subtitle / document reference line.
    sections:
        Ordered list of dicts, each with ``heading`` (str) and
        ``paragraphs`` (list[str]).  An optional ``numbered`` bool
        (default True) controls heading numbering.
    disclaimer:
        Disclaimer / generated-by notice rendered beneath the subtitle.
    recitals:
        Optional WHEREAS paragraphs inserted before the main sections.
    witnesses:
        Optional witness names — a signature block is appended for each.
    advisory_notes:
        Optional advisory/stamp-duty/notarization notes rendered in a
        highlighted box at the end of the document.
    stamp_paper_required:
        When True, standard Indian stamp-paper and registration
        advisories are automatically included in the advisory box.
    """
    buffer = BytesIO()

    # Build document with page-level callbacks for header/footer
    frame = Frame(
        _MARGIN_LEFT,
        _MARGIN_BOTTOM,
        _PAGE_WIDTH - _MARGIN_LEFT - _MARGIN_RIGHT,
        _PAGE_HEIGHT - _MARGIN_TOP - _MARGIN_BOTTOM,
        id="main_frame",
    )
    first_page_template = PageTemplate(
        id="FirstPage",
        frames=[frame],
        onPage=_first_page,
    )
    later_page_template = PageTemplate(
        id="LaterPages",
        frames=[frame],
        onPage=_later_pages,
    )

    doc = BaseDocTemplate(
        buffer,
        pagesize=A4,
        title=title,
        pageTemplates=[first_page_template, later_page_template],
    )

    styles = _build_styles()

    # --- Story assembly ---------------------------------------------------
    story: list = []

    # Title block
    story.append(Paragraph(title, styles["LegalTitle"]))
    if subtitle:
        story.append(Paragraph(subtitle, styles["LegalMeta"]))
    story.append(Paragraph(disclaimer, styles["LegalMeta"]))
    story.append(Spacer(1, 8))

    # Recitals (WHEREAS paragraphs)
    if recitals:
        story.append(
            Paragraph(
                "<b>RECITALS</b>",
                ParagraphStyle(
                    "RecitalHeader",
                    parent=styles["LegalHeading"],
                    fontSize=11.5,
                    alignment=TA_CENTER,
                    spaceAfter=6,
                ),
            )
        )
        for recital in recitals:
            text = _normalise_breaks(str(recital))
            if not _RE_WHEREAS.match(text.strip()):
                text = f"WHEREAS {text}"
            story.append(Paragraph(text, styles["LegalRecital"]))
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                "NOW, THEREFORE, in consideration of the mutual covenants "
                "and agreements set forth herein, and for other good and "
                "valuable consideration, the receipt and sufficiency of "
                "which are hereby acknowledged, the Parties agree as follows:",
                styles["LegalBody"],
            )
        )
        story.append(Spacer(1, 6))

    # Sections
    for index, section in enumerate(sections, start=1):
        heading = str(section.get("heading") or f"Section {index}")
        numbered = bool(section.get("numbered", True))
        heading_text = f"{index}. {heading}" if numbered else heading
        story.append(Paragraph(heading_text, styles["LegalHeading"]))

        for paragraph in section.get("paragraphs", []):
            text = _normalise_breaks(str(paragraph))
            style = _detect_style(text, styles)
            story.append(Paragraph(text, style))

        story.append(Spacer(1, 4))

    # Witness block
    if witnesses:
        story.extend(_build_witness_block(witnesses, styles))

    # Advisory box
    if advisory_notes or stamp_paper_required:
        story.extend(
            _build_advisory_box(advisory_notes, stamp_paper_required, styles)
        )

    # Build the PDF
    doc.build(story)
    return buffer.getvalue()
