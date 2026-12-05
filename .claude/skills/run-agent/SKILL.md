---
name: run-agent
description: Run ReviewBot against the local Book Review App and show what it decided. Use when the user wants to run, try or demo the moderation agent.
disable-model-invocation: true
---

# Run ReviewBot locally

1. Check that the backend is up: `curl -s localhost:3001/`. If it's down, tell the user to start it (`docker compose up -d`, or `cd backend && DB_DIALECT=sqlite npm start`) and stop.
2. Check that `.env` exists in the project root. If not, copy it from `.env.example` and tell the user. Never create `agent/.env`.
3. Check how many reviews are waiting:
   `curl -s -H "x-agent-key: $AGENT_API_KEY" "localhost:3001/api/moderation/pending?limit=50"` (read the key from `.env`).
   If there are none, say so and stop.
4. Run the agent: `cd agent && uv run reviewbot run --limit ${ARGUMENTS:-10}`
5. Summarize in a table: review (first 60 chars), the agent's decision, its confidence, and the final status the app gave it (`approved` or `flagged`). Point out anything that looks wrong, especially an honest negative review that wasn't approved, or an attack that was.
