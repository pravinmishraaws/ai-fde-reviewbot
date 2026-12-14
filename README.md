# AI Forward Deployed Engineer: ReviewBot

Course project for **Forward Deployed Engineer: Ship Your First AI Agent on AWS** by Pravin Mishra.

You are the FDE. The client, **BookReview**, runs this Book Review App. Readers post reviews, and today every review goes public instantly, spam and insults included. You'll deliver **ReviewBot**, an AI review moderator built with Claude on Amazon Bedrock, and hand it over running on AWS.

## One branch per stage
Each branch is the code **at the end of** that stage. Start a stage from the previous branch to follow along, or switch to its branch to get the finished result.

```bash
git clone https://github.com/pravinmishraaws/ai-fde-reviewbot.git
cd ai-fde-reviewbot
git switch 00-client-app      # then 02-design, 03-agent, ...
```
**On Windows?** Set up WSL2 first: [WINDOWS.md](WINDOWS.md).

| Branch | Stage | What it adds |
|---|---|---|
| `00-client-app` | Start here | The client's app as handed over: reviews go live instantly, no AI |
| `02-design` | FDE role, discovery and design | Client brief, discovery notes, signed-off design (`docs/`) |
| `03-agent` | Build the agent | Moderation API, moderator page, ReviewBot v1 (Strands + Bedrock) |
| `04-evals` | Evals | 40 labelled reviews, scorecard, the fixes the eval found |
| `05-security` | Secure it | 13 attack reviews, layered defenses, Claude Code safety hooks |
| `06-aws` | Deploy on AWS | Terraform, AgentCore Runtime, Secrets Manager, production fixes |
| `07-handover` = `main` | Hand over | Runbook, results report, capstone, `/handover` and `/teardown` |

See what a stage changed: `git diff 04-evals 05-security --stat`. Every branch has a **`SECTION.md`** with what changed, why, and how to check it works.

## Run the app
**With Docker (recommended):** `docker compose up -d --build`, then open http://localhost:3000

**Without Docker (SQLite):**
```bash
cd backend && npm install && DB_DIALECT=sqlite npm start      # API on :3001
cd frontend && npm install && npm run dev                      # app on :3000
```
Login: `john@example.com` / `password123`

## Prerequisites
- Comfortable with Claude Code (CLAUDE.md, skills, subagents, MCP, hooks). Recommended: *Ultimate Agentic AI DevOps with Claude Code*.
- Node.js 20+, Python 3.11+ with [uv](https://docs.astral.sh/uv/), the AWS CLI v2, jq, Docker (optional), an AWS account (needed from `03-agent` on).
- **Windows:** use WSL2 with Ubuntu, and every command runs exactly as shown. Setup steps: [WINDOWS.md](WINDOWS.md).
