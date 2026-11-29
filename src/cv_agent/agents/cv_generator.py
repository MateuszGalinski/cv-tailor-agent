import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

from cv_agent.cv_processor.assemble import assemble_cv
from cv_agent.models.agentic import CVTailoring, JobSections
from cv_agent.models.cv import CVDocument
from cv_agent.models.profile import ProfileData

load_dotenv()

MODEL = os.getenv("CV_GENERATOR_MODEL", "anthropic:claude-sonnet-5-5")

SYSTEM_PROMPT = """You tailor a candidate's CV to a job offer.

You get the job offer and the candidate's profile. Decide what to include and how to word it:
- summary: 2-3 sentences aimed at this role, based only on the profile.
- skills: pick from the profile's skills, most relevant to the offer first.
- experiences: refer to each by its company and role exactly as in the profile.
  Reword its bullets to use the offer's terminology where that is accurate.
- projects: refer to each by its name exactly as in the profile, most relevant first;
  omit projects unrelated to the offer.

Never invent anything: no technologies, numbers, responsibilities or achievements that are not in the profile.
Rewording and reordering existing facts is fine; adding new ones is not."""


def _job_for_prompt(job: JobSections) -> str:
    """The offer as the LLM sees it: without other_sections (benefits, inclusivity, process...)."""
    return job.model_dump_json(exclude={"other_sections"}, indent=1)


def _profile_for_prompt(profile: ProfileData) -> str:
    """The profile as the LLM sees it: contact details left out; assemble_cv copies them in."""
    return profile.model_dump_json(
        exclude={"full_name", "email", "phone", "location", "links"},
        indent=1,
    )


def tailor(profile: ProfileData, job: JobSections) -> CVTailoring:
    """Ask the LLM which parts of the profile to show for this offer, and how to word them."""
    llm = init_chat_model(MODEL).with_structured_output(CVTailoring)
    result = llm.invoke([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": (
            f"<job_offer>\n{_job_for_prompt(job)}\n</job_offer>\n\n"
            f"<profile>\n{_profile_for_prompt(profile)}\n</profile>"
        )},
    ])
    if not isinstance(result, CVTailoring):
        raise TypeError(f"Expected CVTailoring, got {type(result).__name__}")
    return result


def generate_cv(profile: ProfileData, job: JobSections) -> CVDocument:
    """Tailor the profile to the job and assemble the finished CV."""
    return assemble_cv(profile, tailor(profile, job))


if __name__ == "__main__":
    from sqlmodel import Session

    from cv_agent.agents.job_sections_extractor import extract
    from cv_agent.agents.scraper import scrape
    from cv_agent.db.profile_repository import load_profile
    from cv_agent.db.session import engine
    from cv_agent.models.agentic import ScrapedOffer
    from cv_agent.cv_processor.render import render_pdf
    from pathlib import Path

    scraped = scrape("https://pl.linkedin.com/jobs/view/advanced-ai-engineer-at-relativity-4467065966?trk=public_jobs_topcard-title")
    if not isinstance(scraped.result, ScrapedOffer):
        raise SystemExit(f"Scrape failed: {scraped.result.reason}")

    job = extract(scraped.result)
    with Session(engine) as session:
        profile = load_profile(session, user_id=1)

    cv = generate_cv(profile, job)
    print(cv.model_dump_json(indent=2))
    render_pdf(cv, Path("cv_test.pdf"))