"""Render a CVDocument straight to PDF with fpdf2, using the bundled Inter font."""
from datetime import date
from pathlib import Path

from fpdf import FPDF

from cv_agent.models.cv import CVDocument

FONT_DIR = Path(__file__).parent / "fonts"
FONT = "Inter"
FONT_UPRIGHT = FONT_DIR / "Inter-VariableFont_opsz,wght.ttf"
FONT_ITALIC = FONT_DIR / "Inter-Italic-VariableFont_opsz,wght.ttf"
REGULAR, BOLD = 400, 700  # weights picked from the variable font's wght axis


def _dates(start: date | None, end: date | None) -> str:
    fmt = lambda d: d.strftime("%b %Y")
    return f"{fmt(start) if start else ''} – {fmt(end) if end else 'Present'}"


def _new_pdf() -> FPDF:
    pdf = FPDF(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(auto=True, margin=16)
    # One variable font file per slant; each style is a weight taken from it
    pdf.add_font(FONT, fname=FONT_UPRIGHT, variations={"": {"wght": REGULAR}, "B": {"wght": BOLD}})
    pdf.add_font(FONT, fname=FONT_ITALIC, variations={"I": {"wght": REGULAR}, "BI": {"wght": BOLD}})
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
        pdf.multi_cell(0, size * 0.5, value, new_x="LMARGIN", new_y="NEXT")  # line height in mm scales with font size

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


if __name__ == "__main__":
    # Quick visual check without the database or LLM: renders a fixed CV to render_test.pdf
    from cv_agent.models.cv import CVExperience, CVHeader, CVProject
    from cv_agent.models.profile import EducationData

    sample = CVDocument(
        header=CVHeader(
            full_name="Alex Example",
            headline="Backend developer",
            email="alex@example.com",
            phone="+48 600 000 000",
            location="Łódź, Poland",
            links={"github": "https://github.com/alex-example"},
        ),
        summary=(
            "Backend developer with hands-on experience building REST APIs in Python and FastAPI, "
            "and LLM-based tools with LangChain. Comfortable with PostgreSQL and Docker-based deployments."
        ),
        skills=["Python", "FastAPI", "PostgreSQL", "Docker", "LangChain", "Git"],
        experiences=[
            CVExperience(
                company="Acme Software",
                role="Backend Developer Intern",
                location="Warsaw",
                start_date=date(2025, 7, 1),
                end_date=date(2025, 9, 30),
                bullets=[
                    "Built REST endpoints in FastAPI for an internal reporting service",
                    "Wrote PostgreSQL queries and migrations for new reporting tables",
                    "Containerized the service with Docker for local development",
                ],
            ),
        ],
        projects=[
            CVProject(
                name="cv-agent",
                description="Multi-agent system that scrapes job offers and tailors CVs to them.",
                url="https://github.com/alex-example/cv-agent",
                skills=["Python", "LangChain", "FastAPI"],
            ),
            CVProject(
                name="expense-tracker",
                description="Web app for tracking shared expenses with a REST API and React frontend.",
                skills=["FastAPI", "PostgreSQL", "React"],
            ),
        ],
        educations=[
            EducationData(
                institution="Łódź University of Technology",
                degree="MSc",
                field_of_study="Computer Science",
                start_date=date(2025, 10, 1),
            ),
        ],
        languages={"Polish": "native", "English": "C1"},
        certifications=["AWS Certified Cloud Practitioner"],
    )

    path = render_pdf(sample, Path("render_test.pdf"))
    print(f"Rendered {path.resolve()}")