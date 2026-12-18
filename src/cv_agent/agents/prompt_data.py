"""Prepare shared input data for CV review and rewriting."""

from cv_agent.models.agentic import JobSections
from cv_agent.models.cv import CVDocument
from cv_agent.models.profile import ProfileData


def job_for_prompt(job: JobSections) -> str:
    """The job offer without sections irrelevant to CV review and rewriting."""
    return job.model_dump_json(exclude={"other_sections"}, indent=1)


def profile_for_prompt(profile: ProfileData) -> str:
    """The candidate's profile without personal contact details and project URLs."""
    return profile.model_dump_json(
        exclude={
            "full_name": True,
            "email": True,
            "phone": True,
            "location": True,
            "links": True,
            "projects": {"__all__": {"url"}},
        },
        indent=1,
    )


def cv_for_prompt(cv: CVDocument) -> str:
    """The generated CV without personal contact details and project URLs."""
    return cv.model_dump_json(
        exclude={
            "header": {"full_name", "email", "phone", "location", "links"},
            "projects": {"__all__": {"url"}},
        },
        indent=1,
    )