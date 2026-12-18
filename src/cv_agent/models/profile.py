"""User profile as agents see it: nested, no database IDs, skills referenced by name.

Used both ways: agents read it (profile → prompt) and produce it (structured output → database).
Conversion to and from the table models in models/db.py happens in db/repository.py.
"""
from datetime import date

from pydantic import BaseModel, Field

from cv_agent.models.enums import Seniority, SkillLevel


class SkillData(BaseModel):
    """A skill the user has and how well they know it."""
    name: str = Field(description="Skill name, e.g. 'Python', 'Docker', 'PostgreSQL'")
    level: SkillLevel


class ProjectData(BaseModel):
    """A personal, university or work project."""
    name: str
    description: str | None = None
    url: str | None = Field(default=None, description="Repository or demo link")
    start_date: date | None = None
    end_date: date | None = Field(default=None, description="Null if the project is ongoing")
    skills: list[str] = Field(default_factory=list, description="Names of skills used in the project")


class ExperienceData(BaseModel):
    """A job or internship."""
    company: str
    role: str
    location: str | None = None
    start_date: date
    end_date: date | None = Field(default=None, description="Null if this is the current job")
    bullets: list[str] = Field(default_factory=list, description="Responsibilities and achievements, one per item")


class EducationData(BaseModel):
    """A degree or course of study."""
    institution: str
    degree: str | None = Field(default=None, description="e.g. 'BSc', 'MSc', 'PhD'")
    field_of_study: str | None = None
    start_date: date | None = None
    end_date: date | None = Field(default=None, description="Null if still studying")


class ProfileData(BaseModel):
    """A user's full profile."""
    full_name: str
    email: str
    phone: str | None = None
    location: str | None = None
    headline: str | None = Field(default=None, description="One-line professional title, e.g. 'Backend developer'")
    summary: str | None = Field(default=None, description="Short professional summary")
    target_seniority: Seniority | None = None
    links: dict[str, str] = Field(default_factory=dict, description='e.g. {"github": "...", "linkedin": "..."}')
    languages: dict[str, str] = Field(default_factory=dict, description='Spoken languages and levels, e.g. {"English": "C1"}')
    certifications: list[str] = Field(default_factory=list)
    skills: list[SkillData] = Field(default_factory=list)
    projects: list[ProjectData] = Field(default_factory=list)
    experiences: list[ExperienceData] = Field(default_factory=list)
    educations: list[EducationData] = Field(default_factory=list)
