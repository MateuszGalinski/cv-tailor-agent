from pydantic import BaseModel, Field
from cv_agent.models.enums import Seniority

# SCRAPING MODELS

class ScrapedOffer(BaseModel):
    """Use when you have the full job offer text."""
    title: str | None = None
    company: str | None = None
    text: str = Field(min_length=300, description="Full offer text as it appears on the page")

class ScrapeFailed(BaseModel):
    """Use when the page is not a job offer or the text cannot be retrieved."""
    reason: str = Field(description="e.g. login wall, offer expired, 404, captcha")

class ScrapeResult(BaseModel):
    """Final answer: either the scraped offer or the reason it failed."""
    result: ScrapedOffer | ScrapeFailed

# EXTRACTION MODELS

class Section(BaseModel):
    """One section of a job offer that has no dedicated field."""
    name: str = Field(description="Section heading, e.g. 'About the team', 'Recruitment process'")
    content: str = Field(description="Section text, copied from the offer, not summarized")

class JobSections(BaseModel):
    """A job offer split into sections."""
    title: str | None = None
    company: str | None = None
    seniority: Seniority | None = Field(default=None, description="seniority level expressed as intern, junior, mid, senior or principal")
    requirements: list[str] = Field(min_length=1, description="Must-have skills and experience")
    responsibilities: list[str] = Field(description="What the person will do, one item per bullet")
    nice_to_have: list[str] = Field(default_factory=list, description="Optional or preferred skills")
    tech_stack: list[str] = Field(default_factory=list, description="Technologies, tools and languages mentioned")
    other_sections: list[Section] = Field(
        default_factory=list,
        description="Any other sections, e.g. benefits, about the company, salary, location",
    )