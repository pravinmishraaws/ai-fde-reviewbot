# Build the agent (`03-agent`)

ReviewBot v1 works end to end on your laptop: new reviews wait as **pending**, ReviewBot recommends, and a human decides.

## What changed (`git diff 02-design 03-agent --stat`)
**In the client's app** (an FDE changes code they didn't write):
| File | Change |
|---|---|
| `backend/src/models/Review.js` | `status` (pending / approved / flagged / rejected) plus the AI's decision, reason and confidence |
| `backend/src/moderationPolicy.js` | **The autonomy rule from the design, as code:** only a confident approve (≥ 0.9) is published |
| `backend/src/controllers/moderationController.js`, `routes/moderationRoutes.js` | Agent endpoints (API key) and moderator endpoints (JWT + `isModerator`) |
| `backend/src/controllers/reviewController.js` | New reviews start as `pending`, and only `approved` ones are public |
| `frontend/src/app/moderation/page.js` | The moderator queue: AI recommendation, confidence, reason, Approve / Reject |
| `backend/test/moderation.test.js` | 6 API tests (no MySQL needed) |

**New: `agent/` (ReviewBot v1, Python + Strands Agents + Claude Haiku 4.5 on Bedrock)**
| File | What it does |
|---|---|
| `reviewbot/classify.py` | Classify one review with a structured output |
| `reviewbot/tools.py`, `api.py` | Tools over the app's API, not the database |
| `guidelines.md`, `prompts.py` | The client's rules are the context |
| `reviewbot/agent.py` | The agent works through the whole queue with its tools |

Plus `CLAUDE.md` and the `/run-agent` skill.

## Check it works
```bash
cp .env.example .env
docker compose up -d --build                  # or SQLite: cd backend && DB_DIALECT=sqlite npm start
cd agent && uv sync
uv run reviewbot classify "Honestly overrated, the examples are dated." --rating 2
uv run reviewbot classify "The ending: Bill turns IT around and becomes COO" --book "The Phoenix Project" --no-guidelines
uv run reviewbot run --limit 20
```
Then log in as `mod@example.com` / `moderator123` and open http://localhost:3000/moderation.
Tests (no AWS needed): `cd backend && npm test` · `cd agent && uv run pytest -q`

**Known gaps, on purpose:** we haven't *measured* how good it is (next: `04-evals`), and review text goes straight into the prompt (fixed in `05-security`).

**Next:** `git switch 04-evals`
