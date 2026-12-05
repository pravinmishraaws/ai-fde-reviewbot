"""AgentCore Runtime entrypoint.

Invoke with a payload like {"limit": 20}. ReviewBot moderates up to `limit` pending reviews
and returns what it decided, plus the tokens it used so we can work out the cost per review.
"""

from bedrock_agentcore.runtime import BedrockAgentCoreApp

from reviewbot.agent import moderate_pending
from reviewbot.api import BookReviewAPI

app = BedrockAgentCoreApp()
log = app.logger


@app.entrypoint
def invoke(payload, context):
    limit = max(1, min(int((payload or {}).get("limit", 20)), 50))
    usage = {"inputTokens": 0, "outputTokens": 0}

    outcomes = moderate_pending(limit=limit, api=BookReviewAPI(), log=log.info, usage=usage)

    reviews = len(outcomes)
    log.info(f"moderated {reviews} reviews, tokens in={usage['inputTokens']} out={usage['outputTokens']}")
    return {"moderated": reviews, "outcomes": outcomes, "usage": usage}


if __name__ == "__main__":
    app.run()
