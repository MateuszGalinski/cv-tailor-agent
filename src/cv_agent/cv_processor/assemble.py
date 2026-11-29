"""Merge a profile with the LLM's tailoring into a CVDocument.

Facts (names, dates, companies, contact details) always come from the profile.
This is also the guardrail: items and skills that aren't in the profile are dropped.
"""
import logging
from datetime import date

from cv_agent.models.agentic import CVTailoring
from cv_agent.models.cv import CVDocument, CVExperience, CVHeader, CVProject
from cv_agent.models.profile import ExperienceData, ProfileData, ProjectData

log = logging.getLogger(__name__)


def assemble_cv(profile: ProfileData, tailoring: CVTailoring) -> CVDocument:
    """Build the finished CV: the LLM's choices and wording, with every fact taken from the profile."""
    return CVDocument(
        header=CVHeader(**profile.model_dump(include={"full_name", "headline", "email", "phone", "location", "links"})),
        summary=tailoring.summary,
        skills=_keep_known(tailoring.skills, [s.name for s in profile.skills]),
        experiences=_experiences(profile, tailoring),
        projects=_projects(profile, tailoring),
        educations=sorted(
            profile.educations,
            key=lambda e: e.end_date or e.start_date or date.max,  # ongoing/undated first
            reverse=True,
        ),
        languages=profile.languages,
        certifications=profile.certifications,
    )


def _experiences(profile: ProfileData, tailoring: CVTailoring) -> list[CVExperience]:
    """Build the CV's experiences from the LLM's selection, using the profile as the source of truth.

    The LLM only returns which experiences to include (by company and role) and reworded bullets.
    Each selection is looked up in the profile to:
    - fact-check: experiences that don't exist in the profile are dropped (hallucination guard);
    - enhance: company, role, location and dates are taken from the profile, not from the LLM.
    Repeated selections are kept once. Result is sorted newest first.
    """
    by_key: dict[tuple[str, str], ExperienceData] = {
        (_norm(e.company), _norm(e.role)): e for e in profile.experiences
    }
    result_deduped: dict[tuple[str, str], CVExperience] = {}
    for item in tailoring.experiences:
        key = (_norm(item.company), _norm(item.role))
        source = by_key.get(key)
        if source is None:
            log.warning("Dropped experience not in profile: %s at %s", item.role, item.company)
            continue
        result_deduped.setdefault(key, CVExperience(
            **source.model_dump(exclude={"bullets"}),
            bullets=item.bullets or source.bullets,
        ))
    return sorted(result_deduped.values(), key=lambda e: e.start_date, reverse=True)


def _projects(profile: ProfileData, tailoring: CVTailoring) -> list[CVProject]:
    """Build the CV's projects from the LLM's selection, using the profile as the source of truth.

    The LLM only returns which projects to include (by name), a tailored description and skills to highlight.
    Each selection is looked up in the profile to:
    - fact-check: projects that don't exist in the profile are dropped, and highlighted skills
      are limited to skills the project actually used (hallucination guard);
    - enhance: the name's original spelling and the URL are taken from the profile.
    Repeated selections are kept once, in the LLM's relevance order.
    """
    by_name: dict[str, ProjectData] = {_norm(p.name): p for p in profile.projects}
    result_deduped: dict[str, CVProject] = {}
    for item in tailoring.projects:
        key = _norm(item.name)
        source = by_name.get(key)
        if source is None:
            log.warning("Dropped project not in profile: %r", item.name)
            continue
        result_deduped.setdefault(key, CVProject(
            name=source.name,
            url=source.url,
            description=item.description,
            skills=_keep_known(item.highlighted_skills, source.skills),
        ))
    return list(result_deduped.values())


def _keep_known(names: list[str], allowed: list[str]) -> list[str]:
    """Keep only names present in `allowed` (case-insensitive), using the profile's spelling, without repeats."""
    canonical = {_norm(a): a for a in allowed}
    kept: dict[str, str] = {}
    for name in names:
        key = _norm(name)
        if key in canonical:
            kept.setdefault(key, canonical[key])
        else:
            log.warning("Dropped skill not in profile: %r", name)
    return list(kept.values())


def _norm(text: str) -> str:
    return text.strip().lower()
