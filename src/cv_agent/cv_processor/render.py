"""Render a CVDocument straight to PDF with fpdf2, using the bundled Inter font."""
from datetime import date
from pathlib import Path

from fpdf import FPDF

from cv_agent.models.cv import CVDocument

FONT_DIR = Path(__file__).parent / "fonts"
FONT = "Inter"


def _dates(start: date | None, end: date | None) -> str:
    fmt = lambda d: d.strftime("%b %Y")
    return f"{fmt(start) if start else ''} – {fmt(end) if end else 'Present'}"


def _new_pdf() -> FPDF:
    pdf = FPDF(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_font(FONT, "", FONT_DIR / "Inter-Regular.ttf")
    pdf.add_font(FONT, "B", FONT_DIR / "Inter-Bold.ttf")
    pdf.add_page()
    return pdf


def render_pdf(cv: CVDocument, output: Path) -> Path:
    pdf = _new_pdf()

    def heading(text: str) -> None:
        pdf.ln(3)
        pdf.set_font(FONT, "B", 11)
        pdf.cell(0, 6, text.upper(), border="B", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)

    def text(value: str, size: int = 10, style: str = "") -> None:
        pdf.set_font(FONT, style, size)
        pdf.multi_cell(0, 5, value, new_x="LMARGIN", new_y="NEXT")

    def entry_title(left: str, right: str) -> None:
        pdf.set_font(FONT, "B", 10)
        pdf.cell(0, 5, left)
        pdf.set_font(FONT, "", 9)
        pdf.cell(0, 5, right, align="R", new_x="LMARGIN", new_y="NEXT")

    def bullets(items: list[str]) -> None:
        pdf.set_font(FONT, "", 10)
        for item in items:
            pdf.multi_cell(0, 5, f"•  {item}", new_x="LMARGIN", new_y="NEXT")

    # Header
    h = cv.header
    text(h.full_name, size=20, style="B")
    if h.headline:
        text(h.headline, size=12)
    text(" | ".join(filter(None, [h.email, h.phone, h.location, *h.links.values()])), size=9)

    heading("Summary")
    text(cv.summary)

    if cv.skills:
        heading("Skills")
        text(", ".join(cv.skills))

    if cv.experiences:
        heading("Experience")
        for e in cv.experiences:
            entry_title(f"{e.role} · {e.company}", _dates(e.start_date, e.end_date))
            bullets(e.bullets)
            pdf.ln(2)

    if cv.projects:
        heading("Projects")
        for p in cv.projects:
            entry_title(p.name, ", ".join(p.skills))
            text(p.description)
            pdf.ln(2)

    if cv.educations:
        heading("Education")
        for ed in cv.educations:
            entry_title(ed.institution, _dates(ed.start_date, ed.end_date))
            text(", ".join(filter(None, [ed.degree, ed.field_of_study])))
            pdf.ln(2)

    if cv.languages or cv.certifications:
        heading("Additional")
        if cv.languages:
            text("Languages: " + ", ".join(f"{k} ({v})" for k, v in cv.languages.items()))
        if cv.certifications:
            text("Certifications: " + ", ".join(cv.certifications))

    pdf.output(str(output))
    return output