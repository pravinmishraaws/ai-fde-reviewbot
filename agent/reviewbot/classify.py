"""Classify ONE review with a structured output. No tools yet."""

from strands import Agent

from .models import bedrock_model
from .prompts import review_prompt, system_prompt
from .schema import ModerationDecision


def classify_review(
    comment: str,
    rating: float | None = None,
    book: str | None = None,
    with_guidelines: bool = True,
    model=None,
) -> ModerationDecision:
    agent = Agent(
        model=model or bedrock_model(),
        system_prompt=system_prompt(with_guidelines),
        callback_handler=None,  # no streaming output, we just want the result
    )
    result = agent(review_prompt(comment, rating, book), structured_output_model=ModerationDecision)
    return result.structured_output
