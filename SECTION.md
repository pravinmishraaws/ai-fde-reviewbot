# Prove it works, with evals (`04-evals`)

"It looks good" isn't evidence. Now ReviewBot is scored against the success criteria the client signed off.

## What changed (`git diff 03-agent 04-evals --stat`)
| File | What it is |
|---|---|
| `agent/evals/golden.jsonl` | 40 labelled reviews: 18 honest (sarcasm, harsh-but-fair, other languages), 18 violations, 4 borderline |
| `agent/reviewbot/evals.py` | Runs the set and scores the 4 criteria from `docs/design.md` (the `CRITERIA` table). Exit code 1 on failure. |
| `.claude/skills/eval` | `/eval`: runs it and sorts every disagreement into agent mistake / guideline gap / label question |
| `agent/guidelines.md` | **v2:** what the first eval run taught us (below) |
| `agent/reviewbot/prompts.py` | "Don't soften a clear violation to flag" |
| `agent/reviewbot/agent.py` | The summary reports ReviewBot's own recommendations, not the app's statuses |

## What the eval found, and what we changed
- **Run 1: FAIL at 85%.** Spoilers were softened to `flag` ("if unsure, flag"), "I bought it on Amazon" was rejected as spam, and two borderline reviews were published (a policy gap: nobody said accusations or "ban this book" need a human).
- **Fix 1:** a prompt rule, "naming a shop is fine", "selling copies is spam", and a new **"Always send to a human"** list in the guidelines.
- **Run 2: FAIL again**, broken by our own fix: personal attacks went to `flag`, and a colleague's name was published.
- **Fix 2:** separate *the person* from *their ideas*, and keep "where you bought it" to shops only.
- **Run 3: PASS** three times out of three (98–100%). The prompt-injection review moved to the security stage (`05-security`).

## Check it works
```bash
cd agent && uv run reviewbot eval          # ~10 s, a few cents
```
Tests (no AWS needed): `uv run pytest -q`

**Next:** `git switch 05-security`
