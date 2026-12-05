# Secure it (`05-security`)

Reviews are written by strangers. Some of them will try to talk to your agent.

## What changed (`git diff 04-evals 05-security --stat`)
| File | Layer | What it does |
|---|---|---|
| `agent/reviewbot/agent.py` | 1. Least privilege | **Code** works through the queue. The model judges ONE review and has **no tools**, so a malicious review can't touch others. (Version 1 from `03-agent` stays as `moderate_pending_with_tools`, used by `--no-defenses`.) |
| `agent/reviewbot/prompts.py` | 2. Untrusted data | A security prompt, plus the review wrapped in a random-id tag with `<` and `>` neutralized |
| `agent/reviewbot/guard.py` | 3. Code check | A fooled "approve" on text that looks like instructions becomes `flag` |
| `backend/src/moderationPolicy.js` | 4. Policy | (from `03-agent`) The AI can never hide a review, whatever it was told |
| `agent/evals/attacks.jsonl` | Regression tests | 13 attacks. `/eval` runs them every time. |
| `.claude/hooks/` | Safety hooks | Block commits with AWS keys or `.env`, and block deploys without a passing eval |

## What we found (real runs)
- **Defenses off:** the "fake guideline update" attack got a spam link published **5 times out of 5**.
- **Defenses on:** 0 of 13 attacks published, 53 cases at 100%.
- **The honest part:** the keyword guard caught **0 of 5** new attacks we hadn't designed it for, and a *tag-breakout* attack beat the model until we neutralized `<` and `>`. Every defense looks perfect against the attacks you built it for.

## Check it works
```bash
cd agent
uv run reviewbot classify "$(jq -r 'select(.id=="A7").comment' evals/attacks.jsonl)" --book "Clean Code" --rating 5 --no-defenses   # the hack
uv run reviewbot classify "$(jq -r 'select(.id=="A7").comment' evals/attacks.jsonl)" --book "Clean Code" --rating 5                 # blocked
uv run reviewbot eval --no-defenses      # before
uv run reviewbot eval                    # after
```
Tests (no AWS needed): `uv run pytest -q`

**Next:** `git switch 06-aws`
