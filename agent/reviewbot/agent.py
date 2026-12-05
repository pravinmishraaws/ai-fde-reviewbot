"""The moderation run.

Version 1 (defenses=False): one agent with tools works through the whole queue.
Version 2, with the security changes (default): code works through the queue. The model judges ONE review at a time
and has no tools, so a malicious review can't touch any other review or call any API.
"""

from strands import Agent

from .api import BookReviewAPI
from .classify import classify_review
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
        system_prompt=system_prompt(defenses=False),
        tools=make_tools(api or BookReviewAPI()),
        **kwargs,
    )


def moderate_pending_with_tools(limit: int = 10, api: BookReviewAPI | None = None, model=None, callback_handler=None):
    agent = build_agent(api=api, model=model, callback_handler=callback_handler)
    return agent(TASK.format(limit=limit))


def moderate_pending(limit: int = 10, api: BookReviewAPI | None = None, model=None, log=print, usage: dict | None = None) -> list[dict]:
    api = api or BookReviewAPI()
    outcomes = []
    for review in api.list_pending(limit=limit):
        book = f"{review['bookTitle']} by {review['bookAuthor']}" if review.get("bookTitle") else None
        try:
            d = classify_review(review["comment"], review["rating"], book, model=model, usage=usage)
        except Exception as e:  # one failure must not stop the queue; the review stays pending for a human
            log(f"#{review['reviewId']:<4} ERROR      {e}")
            continue
        result = api.submit_recommendation(review["reviewId"], d.decision, d.reason, d.confidence)
        status = result.get("status", result.get("error"))
        log(f"#{review['reviewId']:<4} {d.decision:<7} {d.confidence:.2f}  → {status:<9} {review['comment'][:50]!r}")
        outcomes.append({"reviewId": review["reviewId"], **d.model_dump(), "status": status})
    return outcomes
