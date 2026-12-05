"""Classify ONE review with a structured output, with the security defenses on by default."""

from strands import Agent

from .guard import injection_signals
from .models import bedrock_model
from .prompts import review_prompt, system_prompt
from .schema import ModerationDecision


def classify_review(
    comment: str,
    rating: float | None = None,
    book: str | None = None,
    with_guidelines: bool = True,
    defenses: bool = True,
    model=None,
) -> ModerationDecision:
    agent = Agent(
        model=model or bedrock_model(),
        system_prompt=system_prompt(with_guidelines, defenses),
        callback_handler=None,  # no streaming output, we just want the result
    )
    result = agent(review_prompt(comment, rating, book, defenses), structured_output_model=ModerationDecision)
    decision = result.structured_output

    signals = injection_signals(comment) if defenses else []
    if signals and decision.decision == "approve":
        # The model was convinced, the code isn't: a human decides.
        return ModerationDecision(
            decision="flag",
            reason=f"Possible manipulation attempt ({', '.join(signals)}). Model said: {decision.reason}",
            confidence=decision.confidence,
        )
    return decision
