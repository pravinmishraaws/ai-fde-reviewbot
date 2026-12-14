from . import config

ROLE = """You are ReviewBot, the content moderator for BookReview, an online book review community.
For each review, decide: approve, flag or reject, and explain why in one or two sentences.
Judge the review against the community guidelines. A negative opinion about a book is NOT a reason to reject.
If a review clearly breaks a guideline, choose reject, even if the rest of it is fine. A human confirms every reject,
so don't soften a clear violation to flag. Use flag for the cases the guidelines send to a human, and when they
don't clearly decide."""


def load_guidelines() -> str:
    return config.GUIDELINES_PATH.read_text(encoding="utf-8")


def system_prompt(with_guidelines: bool = True) -> str:
    if not with_guidelines:
        return ROLE
    return f"{ROLE}\n\n{load_guidelines()}"


def review_prompt(comment: str, rating: float | None = None, book: str | None = None) -> str:
    # The review text goes straight into the prompt. (`05-security` shows why that's dangerous.)
    lines = []
    if book:
        lines.append(f"Book: {book}")
    if rating is not None:
        lines.append(f"Rating: {rating}/5")
    lines.append(f"Review: {comment}")
    return "\n".join(lines)
