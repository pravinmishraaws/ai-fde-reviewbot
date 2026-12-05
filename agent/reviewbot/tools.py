"""The agent's tools. They wrap the client's API, never the database."""

from strands import tool

from .api import BookReviewAPI


def make_tools(api: BookReviewAPI) -> list:
    @tool
    def list_pending_reviews(limit: int = 10) -> list[dict]:
        """List reviews waiting for moderation, oldest first.

        Args:
            limit: Maximum number of reviews to return (1-50).
        """
        return api.list_pending(limit=max(1, min(limit, 50)))

    @tool
    def submit_recommendation(review_id: int, decision: str, reason: str, confidence: float) -> dict:
        """Submit your moderation recommendation for one review.

        The app decides what happens next: only confident approvals are published
        automatically. Everything else goes to a human moderator.

        Args:
            review_id: The reviewId from list_pending_reviews.
            decision: One of "approve", "flag" or "reject".
            reason: One or two sentences for the human moderator. Name the guideline.
            confidence: How sure you are, from 0.0 to 1.0.
        """
        return api.submit_recommendation(review_id, decision, reason, confidence)

    return [list_pending_reviews, submit_recommendation]
