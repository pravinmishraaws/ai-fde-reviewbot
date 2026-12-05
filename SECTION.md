# The FDE role, discovery and design (`02-design`)

No code yet. On real engagements, these documents decide whether the project succeeds.

## What's new
| File | What it is |
|---|---|
| `docs/client-brief.md` | The client's own words: the problem, 3 stakeholders, the worst-case rule, constraints, plus their community guidelines |
| `docs/discovery.md` | Who we talked to, the 7 discovery questions, and the use-case scorecard (why an agent, and why not full automation) |
| `docs/design.md` | **Signed off:** 4 success criteria with numbers, the autonomy rule, the architecture, and responsible AI |

## The three decisions that shape everything after this
1. **Pending first:** no review is public until it's approved.
2. **The AI may publish, but never remove.** Only a confident approve (≥ 0.9) goes live without a human, and that's enforced in code, not in the prompt.
3. **Success is measured with numbers** the client agreed to: 0 harmful reviews published, ≥ 90% / ≥ 90% / ≥ 85%.

## Try it
Role-play the sign-off. In Claude Code:
> You are Maria Keller, Head of Trust & Safety at BookReview (read docs/client-brief.md). Challenge my design in docs/design.md with your 6 hardest questions, one at a time. Don't accept vague answers.

**Next:** `git switch 03-agent`
