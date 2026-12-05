# Discovery: BookReview (week 1)

*Produced by the FDE during discovery, after reading `client-brief.md` and talking to the people involved.*

## Who we talked to, and what we learned
| Person | Role | What they told us |
|---|---|---|
| Maria Keller | Head of Trust & Safety (our sponsor) | "I need to explain every decision to an angry author." Signs off success criteria. |
| Tom & Aisha | Part-time moderators | ~200 new reviews a week. Most are fine and take a second. The hard 10% take most of the time. Afraid of being replaced. |
| Lena | Engineer (part-time) | Inherited the app. Will run whatever we build. Knows Node.js, not Python or AI. |
| The CEO | Budget owner | Wants "automation". Asks what it costs per month. |

## The questions we asked (use these on every engagement)
1. **Pain:** what goes wrong today, how often, and who notices first?
2. **Cost of the pain:** time, money, angry users, legal risk?
3. **What "good" looks like:** if this worked perfectly, what would be different in 3 months?
4. **Worst case:** what's the one mistake that would get this project cancelled?
   → *Maria: "Removing an honest negative review. Readers would call it censorship."*
5. **Who decides today, and who signs off on changes?**
6. **Data:** where is it, who owns it, and can it leave the account or the region?
7. **After we leave:** who runs it, and with what skills?

## Use-case scorecard
Each candidate is scored 1–5. **Risk counts against.** Score = value + feasibility − risk.

| Candidate | Value | Feasibility | Risk | Score | Decision |
|---|---|---|---|---|---|
| **AI pre-moderation with human review** | 5 | 4 | 2 | **7** | ✅ **Do it now** |
| Fully automatic moderation (AI removes reviews) | 5 | 4 | 5 | 4 | ❌ Breaks the worst-case rule |
| Reader Assistant (answers book questions) | 3 | 3 | 3 | 3 | Later (the capstone) |
| AI-written review summaries per book | 2 | 4 | 3 | 3 | Not now: nice to have |
| Block links with a regex | 3 | 5 | 1 | 7 | ✅ Quick win, **but** it only catches spam, not insults or spoilers |

**Lesson:** sometimes the answer is "a rule, not an agent". The regex scores as high as the agent but solves only one of the four problems. We recommend the agent, and the client keeps the option of a link filter later.
