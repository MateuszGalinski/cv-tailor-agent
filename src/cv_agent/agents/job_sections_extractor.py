import os

from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

from cv_agent.models.agentic import JobSections, ScrapedOffer, ScrapeFailed

load_dotenv()

MODEL = os.getenv("EXTRACTOR_MODEL", "anthropic:claude-haiku-5-5")

SYSTEM_PROMPT = """Split the job offer into sections.
Fill responsibilities, requirements, nice_to_have, seniority and tech_stack when the offer has them.
Put a short description of what the company or team does into company_context.
Put every other section (benefits, about us, salary, process, ...) into other_sections.
Apart from company_context, copy wording from the offer; don't summarize or invent anything.
If the offer doesn't separate requirements from nice-to-haves, put them all in requirements."""

def extract(offer: ScrapedOffer) -> JobSections:
    """Split a scraped job offer into sections."""
    llm = init_chat_model(MODEL).with_structured_output(JobSections)
    result = llm.invoke([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": offer.text},
    ])

    if not isinstance(result, JobSections):
        raise TypeError(f"Expected JobSections, got {type(result).__name__}")
    return result

if __name__ == "__main__":
    from cv_agent.agents.scraper import scrape

    # scraped = scrape("https://www.linkedin.com/jobs/view/software-engineer-backend-at-plaid-4410261275?trk=public_jobs_topcard-title")
    scraped = scrape("https://www.linkedin.com/jobs/view/4467078088/")

    match scraped.result:
        case ScrapedOffer() as offer:
            print(extract(offer))
        case ScrapeFailed(reason=reason):
            print(f"Scrape failed: {reason}")