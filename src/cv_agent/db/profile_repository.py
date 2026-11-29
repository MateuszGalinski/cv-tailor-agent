"""Database access. Converts between table models (models/db.py) and application models (models/profile.py).

Functions take a Session from the caller and never create one. Writes commit their own changes.
Errors are raised as RepositoryError subclasses; callers (tools, API routes) decide how to present them.
"""
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, func, select

from cv_agent.models.profile import (
    EducationData, ExperienceData, ProfileData, ProjectData, SkillData,
)
from cv_agent.models.db import Education, Experience, Project, Skill, UserProfile, UserSkill


class RepositoryError(Exception):
    pass

class NotFound(RepositoryError):
    pass

class AlreadyExists(RepositoryError):
    pass


def get_or_create_skill(session: Session, name: str) -> Skill:
    """Look up a skill in the shared catalog (case-insensitive), creating it if missing."""
    name = name.strip()
    skill = session.exec(select(Skill).where(func.lower(Skill.name) == _norm(name))).first()
    if skill is None:
        skill = Skill(name=name)
        session.add(skill)
        session.flush()  # so the next lookup of the same name in this session finds it
    return skill


def load_profile(session: Session, user_id: int) -> ProfileData:
    """Return the user's full profile as the agents see it."""
    user = session.get(UserProfile, user_id)
    if user is None:
        raise NotFound(f"User {user_id} not found")

    return ProfileData(
        **user.model_dump(exclude={"id"}),
        skills=[SkillData(name=us.skill.name, level=us.level) for us in user.skills],
        projects=[
            ProjectData(**p.model_dump(exclude={"id", "user_id"}), skills=[s.name for s in p.skills])
            for p in user.projects
        ],
        experiences=[ExperienceData(**e.model_dump(exclude={"id", "user_id"})) for e in user.experiences],
        educations=[EducationData(**e.model_dump(exclude={"id", "user_id"})) for e in user.educations],
    )


def create_profile(session: Session, data: ProfileData) -> int:
    """Create a new user from a full profile. Returns the new user's id."""
    try:
        # Resolve every skill name up front, before building the user's objects
        all_names = [s.name for s in data.skills] + [n for p in data.projects for n in p.skills]
        catalog = {_norm(n): get_or_create_skill(session, n) for n in all_names}

        user = UserProfile(**data.model_dump(exclude={"skills", "projects", "experiences", "educations"}))
        user.projects = [
            Project(**p.model_dump(exclude={"skills"}), skills=[catalog[k] for k in dict.fromkeys(_norm(n) for n in p.skills)])  # dedupe, keep order
            for p in data.projects
        ]
        user.experiences = [Experience(**e.model_dump()) for e in data.experiences]
        user.educations = [Education(**e.model_dump()) for e in data.educations]

        session.add(user)
        session.flush()  # assigns user.id, needed to build the UserSkill link rows

        user_id = _require_id(user.id)
        user.skills = [
            UserSkill(user_id=user_id, skill_id=_require_id(catalog[_norm(s.name)].id), level=s.level)
            for s in data.skills
        ]
        session.commit()
    except IntegrityError as e:
        session.rollback()
        raise AlreadyExists(f"A user with email '{data.email}' already exists, or the profile lists a skill twice") from e

    return user_id


def _norm(name: str) -> str:
    return name.strip().lower()


def _require_id(id_: int | None) -> int:
    """Narrow a table model's id after flush; it is only None before the row is written."""
    if id_ is None:
        raise RuntimeError("Row has no id; it must be flushed before its id is used")
    return id_
