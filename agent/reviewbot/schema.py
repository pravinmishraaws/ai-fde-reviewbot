from typing import Literal

from pydantic import BaseModel, Field


class ModerationDecision(BaseModel):
    """The agent's recommendation for one review."""

    decision: Literal["approve", "flag", "reject"] = Field(
        description="approve = follows the guidelines, reject = clearly breaks them, flag = unsure, needs a human"
    )
    reason: str = Field(description="One or two sentences a moderator can read in five seconds. Name the guideline.")
    confidence: float = Field(ge=0, le=1, description="How sure you are, from 0.0 to 1.0")
