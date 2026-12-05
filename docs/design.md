# Design: ReviewBot

**Status: signed off** by Maria Keller (Head of Trust & Safety) in the sign-off role play. This is the design deliverable.

## 1. Success criteria
Agreed **before any code**. In the evals stage (`04-evals`) they become code: `uv run reviewbot eval` fails if any of them is missed.

| # | Criterion | Target | Why the client cares |
|---|---|---|---|
| 1 | Harmful or borderline reviews published automatically | **0** | The brief's main problem |
| 2 | Clear violations recommended for rejection | **≥ 90%** | Moderators trust the queue |
| 3 | Reject recommendations that were right | **≥ 90%** | A wrong "reject" biases the human against an honest reader |
| 4 | Honest reviews published without a human | **≥ 85%** | "Honest reviews still go up quickly", and the moderator time saved |

Measured on a labelled set of real-looking reviews, run several times, before every deploy.

## 2. How much autonomy?
The autonomy ladder:

| Level | The AI… | ReviewBot? |
|---|---|---|
| 1. Suggest | recommends, a human does everything | for flag and reject |
| 2. Act with approval | prepares the action, a human clicks | (this is the moderator queue) |
| 3. Act alone, on clear cases | acts when very sure, the rest goes to a human | **only to publish a confident "approve"** |
| 4. Act alone, always | everything | ❌ never: breaks the worst-case rule |

**The rule, in code (not in the prompt):** publish only if `decision == approve AND confidence ≥ 0.9`. Everything else goes to a human. **The AI can never hide a review.** (Built in `03-agent` as `backend/src/moderationPolicy.js`.)

## 3. Architecture
```
 Reader ──posts review──▶ Book Review App ──saves as PENDING──▶ MySQL
                              │
                              │ "moderate" (no review data in the call)
                              ▼
                          ReviewBot ── reads pending reviews via the app's API (API key, no DB access)
                              │     ── judges ONE review at a time with Claude on Bedrock (EU)
                              │     ── sends back: approve / flag / reject + reason + confidence
                              ▼
                     moderationPolicy.js ──▶ confident approve → PUBLISHED
                                          └▶ everything else  → moderator queue → human decides
```
- **Data stays in AWS EU** (Bedrock EU inference profile). The agent sees review text, rating and book. **No usernames or emails.**
- **The agent has no tools and no database access.** Code calls the API, and the model only judges text.
- **Runs on AWS:** app on EC2 behind CloudFront, agent on Bedrock AgentCore Runtime, key in Secrets Manager.

## 4. Responsible AI and governance
| Concern | Answer |
|---|---|
| **Explainability** | Every recommendation stores a one-line reason that names the guideline, shown to the moderator. Maria can explain any decision. |
| **Accountability** | A human makes every negative decision. The AI's role is recorded (`moderatedBy: agent / human`). |
| **Privacy** | No personal data is sent to the model beyond the review text itself. EU processing only. |
| **Fairness** | Negative opinions are explicitly protected. Reviews in other languages are in the eval set. |
| **Moderators' jobs** | They stop clicking "approve" on the obvious 80%, and own the hard calls and the guidelines. |
| **Change control** | Guideline, prompt or model changes must pass the eval before deploy (enforced by a hook). |
| **Handover** | The client's engineers run it with a runbook. Trust & Safety owns the guidelines and the eval labels. |
