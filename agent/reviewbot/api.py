"""Thin client for the Book Review App's moderation API. The agent's only way into the client's system."""

import httpx

from . import config


class BookReviewAPI:
    def __init__(self, base_url: str = config.BOOKREVIEW_API_URL, agent_key: str | None = None, transport=None):
        self._http = httpx.Client(
            base_url=base_url,
            headers={"x-agent-key": agent_key if agent_key is not None else config.agent_api_key()},
            timeout=10,
            transport=transport,
        )

    def list_pending(self, limit: int = 10) -> list[dict]:
        res = self._http.get("/moderation/pending", params={"limit": limit})
        res.raise_for_status()
        return res.json()

    def submit_recommendation(self, review_id: int, decision: str, reason: str, confidence: float) -> dict:
        res = self._http.post(
            f"/moderation/reviews/{review_id}/recommendation",
            json={"decision": decision, "reason": reason, "confidence": confidence},
        )
        if res.status_code in (400, 404, 409):
            # Tell the model what went wrong instead of crashing the run
            return {"error": res.json().get("message", res.text)}
        res.raise_for_status()
        return res.json()
