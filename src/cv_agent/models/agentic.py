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
    company_context: str | None = Field(
        default=None,
        description="1-2 sentences on what the company or team does and its domain, e.g. 'Fintech building payment APIs'",
    )
    seniority: Seniority | None = Field(default=None, description="seniority level expressed as intern, junior, mid, senior or principal")
    requirements: list[str] = Field(min_length=1, description="Must-have skills and experience")
    responsibilities: list[str] = Field(description="What the person will do, one item per bullet")
    nice_to_have: list[str] = Field(default_factory=list, description="Optional or preferred skills")
    tech_stack: list[str] = Field(default_factory=list, description="Technologies, tools and languages mentioned")
    other_sections: list[Section] = Field(
        default_factory=list,
        description="Any other sections, e.g. benefits, about the company, salary, location",
    )

# CV TAILORING MODELS
# What the CV generator decides; facts (names, dates, companies) are filled in from the profile by code.

class TailoredExperience(BaseModel):
    """An experience from the profile, with bullets reworded for the offer."""
    company: str = Field(description="Company name exactly as in the profile")
    role: str = Field(description="Role exactly as in the profile")
    bullets: list[str] = Field(
        min_length=1, max_length=5,
        description="Bullets reworded to match the offer, using only facts from that experience",
    )

class TailoredProject(BaseModel):
    """A project from the profile, described for the offer."""
    name: str = Field(description="Project name exactly as in the profile")
    description: str = Field(description="1-2 sentences, emphasizing what is relevant to the offer")
    highlighted_skills: list[str] = Field(
        max_length=6, description="Skills from this project worth showing, most relevant first",
    )

class CVTailoring(BaseModel):
    """How to tailor the candidate's profile to one job offer."""
    summary: str = Field(description="2-3 sentence professional summary aimed at this offer")
    skills: list[str] = Field(
        max_length=15, description="Skill names from the profile, most relevant to the offer first",
    )
    experiences: list[TailoredExperience] = Field(
        description="Experiences to include; omit only ones clearly irrelevant to the offer",
    )
    projects: list[TailoredProject] = Field(
        max_length=4, description="Most relevant projects first; omit irrelevant ones",
    )

# ATS REVIEW MODELS

class ATSReview(BaseModel):
    """Assessment of a generated CV against the job offer and the candidate's profile."""
    score: int = Field(
        ge=0, le=100,
        description="Overall CV match score for the job offer, from 0 to 100",
    )
    feedback: list[str] = Field(
        description="Actionable suggestions for improving the CV's wording, relevance and clarity",
    )
    missing_from_cv: list[str] = Field(
        description="Relevant skills or experience present in the profile but missing from the CV",
    )
    missing_from_profile: list[str] = Field(
        description="Job requirements not supported by the profile that the candidate should be asked about",
    )
    unsupported_claims: list[str] = Field(
        description="Claims in the CV that are not supported by the candidate's profile",
    )