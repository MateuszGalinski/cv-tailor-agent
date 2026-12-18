import os
from collections.abc import Iterator

import cv_agent.models.db  # noqa: F401  (registers the tables on SQLModel.metadata)

from dotenv import load_dotenv
from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///db.sqlite3")

engine = create_engine(DATABASE_URL)

if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _connection_record):
        # SQLite ignores foreign keys (and ondelete="CASCADE") unless this is set per connection
        dbapi_connection.execute("PRAGMA foreign_keys=ON")


def init_db() -> None:
    """Create all tables that don't exist yet. Replace with Alembic migrations once the schema settles."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    """Yield a session; use as a FastAPI dependency (Depends(get_session)).
    In scripts and agents, use `with Session(engine) as session:` directly."""
    with Session(engine) as session:
        yield session

if __name__ == "__main__":
    from datetime import date

    from cv_agent.db.profile_repository import AlreadyExists, create_profile
    from cv_agent.models.enums import Seniority, SkillLevel
    from cv_agent.models.profile import EducationData, ExperienceData, ProfileData, ProjectData, SkillData

    init_db()

    # Sample user for running the agents locally
    sample = ProfileData(
        full_name="Alex Example",
        email="alex@example.com",
        phone="+48 600 000 000",
        location="Warsaw, Poland",
        headline="Backend developer",
        summary="CS master's student building backend services and LLM-based tools in Python.",
        target_seniority=Seniority.JUNIOR,
        links={"github": "https://github.com/alex-example", "linkedin": "https://linkedin.com/in/alex-example"},
        languages={"Polish": "native", "English": "C1"},
        certifications=["AWS Certified Cloud Practitioner"],
        skills=[
            SkillData(name="Python", level=SkillLevel.ADVANCED),
            SkillData(name="FastAPI", level=SkillLevel.INTERMEDIATE),
            SkillData(name="PostgreSQL", level=SkillLevel.INTERMEDIATE),
            SkillData(name="Docker", level=SkillLevel.INTERMEDIATE),
            SkillData(name="Git", level=SkillLevel.ADVANCED),
            SkillData(name="LangChain", level=SkillLevel.INTERMEDIATE),
            SkillData(name="React", level=SkillLevel.BEGINNER),
        ],
        projects=[
            ProjectData(
                name="cv-agent",
                description="Multi-agent system that scrapes job offers and tailors CVs to them.",
                url="https://github.com/alex-example/cv-agent",
                start_date=date(2026, 3, 1),
                skills=["Python", "LangChain", "FastAPI", "Docker"],
            ),
            ProjectData(
                name="expense-tracker",
                description="Web app for tracking shared expenses with a REST API and React frontend.",
                start_date=date(2025, 1, 1),
                end_date=date(2025, 6, 1),
                skills=["Python", "FastAPI", "PostgreSQL", "React"],
            ),
        ],
        experiences=[
            ExperienceData(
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
        educations=[
            EducationData(
                institution="Warsaw University of Technology",
                degree="MSc",
                field_of_study="Computer Science",
                start_date=date(2025, 10, 1),
            ),
            EducationData(
                institution="Warsaw University of Technology",
                degree="BSc",
                field_of_study="Computer Science",
                start_date=date(2021, 10, 1),
                end_date=date(2025, 2, 1),
            ),
        ],
    )

    with Session(engine) as session:
        try:
            user_id = create_profile(session, sample)
            print(f"Created sample user with id {user_id}")
        except AlreadyExists:
            print(f"Sample user {sample.email} already exists")
