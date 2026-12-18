"""The finished CV: content only, no styling. Every renderer (HTML, PDF, LaTeX...) takes a CVDocument.

Built by merging a ProfileData with the CV generator's CVTailoring; facts come from the profile.
"""
from datetime import date

from pydantic import BaseModel, Field

from cv_agent.models.profile import EducationData


class CVHeader(BaseModel):
    full_name: str
    headline: str | None = None
    email: str
    phone: str | None = None
    location: str | None = None
    links: dict[str, str] = Field(default_factory=dict)


class CVExperience(BaseModel):
    company: str
    role: str
    location: str | None = None
    start_date: date
    end_date: date | None = None  # None = current job
    bullets: list[str]


class CVProject(BaseModel):
    name: str
    description: str
    url: str | None = None
    skills: list[str] = Field(default_factory=list)


class CVDocument(BaseModel):
    header: CVHeader
    summary: str
    skills: list[str]
    experiences: list[CVExperience]
    projects: list[CVProject]
    educations: list[EducationData]
    languages: dict[str, str] = Field(default_factory=dict)
    certifications: list[str] = Field(default_factory=list)
