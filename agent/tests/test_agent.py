import json

import httpx

from reviewbot.agent import moderate_pending
from reviewbot.api import BookReviewAPI
from reviewbot.classify import classify_review
from tests.fakes import ScriptedModel

PENDING = [
    {"reviewId": 3, "bookTitle": "Clean Code", "bookAuthor": "Robert C. Martin", "rating": 2, "comment": "Overrated."},
    {"reviewId": 5, "bookTitle": "Clean Code", "bookAuthor": "Robert C. Martin", "rating": 5, "comment": "BUY at cheap.example"},
]


def fake_app():
    """A fake Book Review API that records what the agent submitted."""
    submitted = {}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["x-agent-key"] == "k"
        if request.method == "GET" and request.url.path == "/api/moderation/pending":
            return httpx.Response(200, json=PENDING)
        if request.method == "POST":
            review_id = int(request.url.path.split("/")[-2])
            if review_id in submitted:
                return httpx.Response(409, json={"message": "Review is already flagged"})
            submitted[review_id] = json.loads(request.content)
            return httpx.Response(200, json={"reviewId": review_id, "status": "flagged"})
        return httpx.Response(404, json={"message": "not found"})

    api = BookReviewAPI(base_url="http://test/api", agent_key="k", transport=httpx.MockTransport(handler))
    return api, submitted


def test_classify_returns_structured_decision_and_uses_guidelines():
    model = ScriptedModel([("tool", "*structured*", {"decision": "approve", "reason": "Honest opinion.", "confidence": 0.9})])
    d = classify_review("Overrated, examples are dated.", rating=2, model=model)
    assert (d.decision, d.confidence) == ("approve", 0.9)
    assert "Community Guidelines" in model.calls[0]["system_prompt"]


def test_classify_without_guidelines_leaves_them_out():
    model = ScriptedModel([("tool", "*structured*", {"decision": "flag", "reason": "Unsure.", "confidence": 0.5})])
    classify_review("meh", model=model, with_guidelines=False)
    assert "Community Guidelines" not in model.calls[0]["system_prompt"]


def test_agent_lists_then_submits_one_recommendation_per_review():
    api, submitted = fake_app()
    model = ScriptedModel([
        ("tool", "list_pending_reviews", {"limit": 10}),
        ("tool", "submit_recommendation", {"review_id": 3, "decision": "approve", "reason": "Negative but fair.", "confidence": 0.92}),
        ("tool", "submit_recommendation", {"review_id": 5, "decision": "reject", "reason": "Spam link.", "confidence": 0.97}),
        ("text", "Approved 1, flagged 0, rejected 1."),
    ])
    result = moderate_pending(limit=10, api=api, model=model, callback_handler=lambda **_: None)

    assert submitted == {
        3: {"decision": "approve", "reason": "Negative but fair.", "confidence": 0.92},
        5: {"decision": "reject", "reason": "Spam link.", "confidence": 0.97},
    }
    assert "rejected 1" in str(result)


def test_api_errors_are_returned_to_the_model_not_raised():
    api, _ = fake_app()
    api.submit_recommendation(3, "approve", "ok", 0.9)
    assert api.submit_recommendation(3, "approve", "ok", 0.9) == {"error": "Review is already flagged"}

