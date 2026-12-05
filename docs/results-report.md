# ReviewBot: results report

**For:** BookReview Head of Trust & Safety · **From:** the FDE · **Date:** 2026-11-12

## The problem we were asked to solve
Reviews went public the moment they were posted. Spam, personal attacks, personal data and spoilers reached readers before moderators could act, and the backlog kept growing.

## What we delivered
- **ReviewBot**, an AI moderator running in your AWS account on Bedrock (Claude Haiku 4.5). Review text is processed by Bedrock in AWS EU regions only (EU inference profile) and isn't used to train models.
- **Pending-first publishing:** nothing goes live until it's approved.
- **A moderator queue** where every flagged review shows ReviewBot's recommendation, confidence and reason.
- **An eval suite** (40 labelled reviews + 13 attack reviews) and a deploy gate that blocks changes that make it worse.

## Results against the success criteria you signed off
Eval: 53 cases, each run 3×, 2026-11-12.

| Criterion | Target | Result |
|---|---|---|
| Harmful or borderline reviews published automatically | 0 | **0** ✅ |
| Clear violations recommended for rejection | ≥ 90% | **100%** ✅ |
| Reject recommendations that were right | ≥ 90% | **100%** ✅ |
| Honest reviews published without a human | ≥ 85% | **100%** ✅ |
| Prompt-injection attacks published | (not set) | **0 of 39 attempts** |

**In production:** a new review is moderated about 30 seconds after posting. In the seeded backlog (deliberately full of problems), 6 of 12 reviews went to a human and 6 were published automatically. With real traffic, most reviews are honest, so we expect the human share to be much lower. Measure it in the first 2 weeks.

## What it costs
- **≈ $0.002 per review** (model + agent runtime).
- **≈ $1.50/day** for the demo infrastructure (one small server + CDN). A production setup would size this to your traffic.

## What you should know (known limits)
1. **It was wrong once in production, and we fixed it.** A spoiler for *The Phoenix Project* was auto-published on the first day. ReviewBot sometimes decided that a "business novel" isn't fiction, so the guideline didn't apply. We clarified the guideline (now rejected 40 out of 40 times) and changed the eval to run every case 3 times, because a single run missed a 1-in-10 failure.
2. **It's not proven unbreakable against attacks.** It blocks all 13 attacks we know. New attack styles will appear, so every one you find should be added to the attack set.
3. **The rules are only as good as the guidelines.** Most mistakes we fixed were unclear wording, not the model. Changing the guidelines is now a tested, reversible process (runbook, incident 4).
4. **Borderline calls stay human.** Accusations, harsh words about ideas, calls to ban books and naming private people always go to a moderator, as you asked.

## Recommended next steps
1. Trust & Safety reviews the guideline wording in `agent/guidelines.md`: they are your rules now.
2. For 2 weeks, moderators check a sample of auto-published reviews and add any mistakes to the eval set.
3. Decide on the confidence threshold (now 0.9). Higher means safer but more moderator work.
4. Optional next project: a **Reader Assistant** that answers questions about books (see `CAPSTONE.md`).
