from typing import Literal

from cv_agent.models.agentic import ATSReview

MIN_SCORE = 80
MAX_REVIEW_ROUNDS = 3


def decide_next_step(
    review: ATSReview,
    review_count: int,
    interview_done: bool,
) -> Literal["approve", "rewrite", "interview", "stop"]:
    """Decide the next step based on the ATS review and the current workflow state."""
    needs_interview = bool(review.missing_from_profile) and not interview_done

    if review.score >= MIN_SCORE and not review.unsupported_claims and not needs_interview:
        return "approve"

    if review_count >= MAX_REVIEW_ROUNDS:
        return "stop"

    if review.unsupported_claims:
        return "rewrite"

    if needs_interview:
        return "interview"

    return "rewrite"