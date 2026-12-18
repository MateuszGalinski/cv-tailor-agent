from datetime import date

from sqlmodel import JSON, Field, Relationship, SQLModel

from cv_agent.models.enums import Seniority, SkillLevel

# LINK TABLES

class UserSkill(SQLModel, table=True):
    """A skill a user has, and how well they know it."""
    user_id: int = Field(foreign_key="userprofile.id", primary_key=True, ondelete="CASCADE")
    skill_id: int = Field(foreign_key="skill.id", primary_key=True, ondelete="CASCADE")
    level: SkillLevel

    user: "UserProfile" = Relationship(back_populates="skills")
    skill: "Skill" = Relationship(back_populates="users")


class ProjectSkill(SQLModel, table=True):
    """A skill used in a project."""
    project_id: int = Field(foreign_key="project.id", primary_key=True, ondelete="CASCADE")
    skill_id: int = Field(foreign_key="skill.id", primary_key=True, ondelete="CASCADE")


# CATALOG

class Skill(SQLModel, table=True):
    """Shared skill catalog, e.g. 'Python', 'Docker'. One row per skill across all users."""
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)

    users: list[UserSkill] = Relationship(back_populates="skill")
    projects: list["Project"] = Relationship(back_populates="skills", link_model=ProjectSkill)


# USER DATA

class UserProfile(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    full_name: str
    email: str = Field(unique=True, index=True)
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    summary: str | None = None
    target_seniority: Seniority | None = None

    # Free-form data that nothing queries on
    links: dict[str, str] = Field(default_factory=dict, sa_type=JSON)  # {"github": "...", "linkedin": "..."}
    languages: dict[str, str] = Field(default_factory=dict, sa_type=JSON)  # {"English": "C1", "Polish": "native"}
    certifications: list[str] = Field(default_factory=list, sa_type=JSON)

    skills: list[UserSkill] = Relationship(back_populates="user", cascade_delete=True)
    projects: list["Project"] = Relationship(back_populates="user", cascade_delete=True)
    experiences: list["Experience"] = Relationship(back_populates="user", cascade_delete=True)
    educations: list["Education"] = Relationship(back_populates="user", cascade_delete=True)


class Project(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="userprofile.id", index=True, ondelete="CASCADE")
    name: str
    description: str | None = None
    url: str | None = None
    start_date: date | None = None
    end_date: date | None = None

    user: UserProfile = Relationship(back_populates="projects")
    skills: list[Skill] = Relationship(back_populates="projects", link_model=ProjectSkill)


class Experience(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="userprofile.id", index=True, ondelete="CASCADE")
    company: str
    role: str
    location: str | None = None
    start_date: date
    end_date: date | None = None  # None = current job
    bullets: list[str] = Field(default_factory=list, sa_type=JSON)

    user: UserProfile = Relationship(back_populates="experiences")


class Education(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="userprofile.id", index=True, ondelete="CASCADE")
    institution: str
    degree: str | None = None  # e.g. "BSc", "MSc"
    field_of_study: str | None = None
    start_date: date | None = None
    end_date: date | None = None  # None = ongoing

    user: UserProfile = Relationship(back_populates="educations")
