"""The full agent. It fetches pending reviews and submits a recommendation for each."""

from strands import Agent

from .api import BookReviewAPI
from .models import bedrock_model
from .prompts import system_prompt
from .tools import make_tools

TASK = """Moderate the pending reviews.
1. Call list_pending_reviews with limit={limit}.
2. For EVERY review returned, call submit_recommendation exactly once.
3. Finish with a short summary of YOUR recommendations: how many you recommended to approve, flag and reject.
   The app decides what is published, so don't report its statuses as your decisions."""


def build_agent(api: BookReviewAPI | None = None, model=None, callback_handler=None) -> Agent:
    kwargs = {} if callback_handler is None else {"callback_handler": callback_handler}
    return Agent(
        model=model or bedrock_model(),
        system_prompt=system_prompt(),
        tools=make_tools(api or BookReviewAPI()),
        **kwargs,
    )


def moderate_pending(limit: int = 10, api: BookReviewAPI | None = None, model=None, callback_handler=None):
    agent = build_agent(api=api, model=model, callback_handler=callback_handler)
    return agent(TASK.format(limit=limit))
