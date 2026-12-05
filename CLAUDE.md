# Book Review App + ReviewBot

The client's app (Book Review App) and the AI moderation agent we deploy into it (ReviewBot).
This is the course project for the AI FDE crash course.

## Layout
- `backend/`: Express + Sequelize API (MySQL, or SQLite with `DB_DIALECT=sqlite`). Tests: `cd backend && npm test`
- `frontend/`: Next.js app. Moderators see `/moderation`.
- `agent/`: ReviewBot, Python + Strands Agents on Amazon Bedrock. Tests: `cd agent && uv run pytest -q`
- `infra/` (Terraform) and `agentcore/` (AgentCore CLI): the AWS deployment. Steps in `infra/README.md`.
- `docs/`: the engagement documents: `client-brief.md` → `discovery.md` → `design.md` (signed-off success criteria + autonomy rule).
- Skills: `/run-agent`, `/eval`
- Hooks (`.claude/settings.json`): block commits with AWS keys or `.env`, and block `agentcore deploy` without a passing eval

## How moderation works
1. Every new review is saved as `pending` and isn't public.
2. The agent calls `GET /api/moderation/pending` and `POST /api/moderation/reviews/:id/recommendation` with the `x-agent-key` header.
3. `backend/src/moderationPolicy.js` decides the outcome. Only `approve` with confidence ≥ `AUTO_APPROVE_MIN_CONFIDENCE` is published automatically. Everything else is `flagged` for a human.
4. Moderators (`isModerator`) approve or reject in `/moderation`.

## Rules (non-negotiable)
- The agent talks to the API only. Never give it database credentials or SQL tools.
- The agent never sees user IDs, names or emails. Keep `toAgentView` in `moderationController.js` minimal.
- Business rules (what gets published) live in backend code, not in the prompt.
- The model judges ONE review per call and has no tools (`agent/reviewbot/agent.py`). Don't give it API tools again; code calls the API.
- Untrusted review text always goes through `review_prompt()` with defenses on (tagged, `<` and `>` neutralized). New attacks go into `agent/evals/attacks.jsonl`.
- Local settings live in `.env` at the project root, never in `agent/`. Everything in `agent/` is zipped and uploaded by `agentcore deploy`.
- The model is Claude on Amazon Bedrock only. Don't add other model providers.
- Run both test suites after any change to moderation code.
- Run `/eval` after any change to the prompt, guidelines or model. Never edit golden labels just to make an eval pass.

## Local demo logins
- Reader: `john@example.com` / `password123`
- Moderator: `mod@example.com` / `moderator123`
