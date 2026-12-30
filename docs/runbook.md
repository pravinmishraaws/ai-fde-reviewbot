# ReviewBot runbook

For the BookReview operations team. Everything you need to run, check and fix ReviewBot without the FDE.

## What it is, in one paragraph
Every new review is saved as **pending** (not public). The backend asks **ReviewBot** (an AI agent on Amazon Bedrock AgentCore Runtime) to moderate. ReviewBot reads each pending review against `agent/guidelines.md` and recommends **approve / flag / reject**. The backend decides what happens: a confident approve (≥ 0.9) is published, and **everything else goes to a human** in `/moderation`. ReviewBot can never hide a review on its own.

```
Reader → CloudFront → EC2 (frontend, API, MySQL) → AgentCore Runtime (ReviewBot) → Claude Haiku 4.5 on Bedrock
                                ↑                         │
                                └── recommendations ──────┘  (x-agent-key from Secrets Manager)
```

## Where things are
| Thing | Where |
|---|---|
| Site / moderator queue | `https://<cloudfront>/` and `/moderation` (login `mod@example.com`; `terraform output -raw moderator_password_command` prints the command that shows the password) |
| Agent runtime | AgentCore runtime `ReviewBot_default_moderator`, eu-central-1 |
| Community guidelines (the agent's rules) | `agent/guidelines.md` |
| Publish rule (confidence threshold) | `backend/src/moderationPolicy.js`, env `AUTO_APPROVE_MIN_CONFIDENCE` |
| Agent key | Secrets Manager `reviewbot/agent-api-key` |
| Login signing key, database and moderator passwords | Secrets Manager `reviewbot/app` |
| Infrastructure | `infra/` (Terraform), `agentcore/` (AgentCore CLI) |

## Daily checks (2 minutes)
1. **Queue size:** open `/moderation`. A growing queue means more work for moderators. If *everything* is pending with no AI recommendation, ReviewBot isn't running (see incident 1).
2. **Errors:** `agentcore logs runtime --since 24h --level error` should be empty.
3. **Cost:** Cost Explorer, filter tag `Project=reviewbot`. Expect ≈ $0.002 per review plus ≈ $1.15/day of infrastructure.

## Common incidents
### 1. Reviews stay "pending", with no AI recommendation
Nothing is lost: pending reviews are simply not public. Moderators can still approve or reject them by hand.
- `agentcore status`: is the runtime `deployed`?
- `agentcore logs runtime --since 1h --level error`. Common causes:
  - `AccessDeniedException` on Bedrock: the model or permission changed. Check the `reviewbot-agent-runtime-role` policy.
  - `401 Invalid agent key`: the key was changed but the app still has the old one (see incident 3, step 2).
- On the server (`aws ssm start-session --target <instance-id>`): `cd /opt/app && docker compose logs backend | grep ReviewBot`
- Moderate the backlog by hand: `agentcore invoke --runtime moderator --payload '{"limit": 50}'`

### 2. A bad review was published automatically
1. A moderator rejects it in `/moderation`. Published reviews can still be rejected through `POST /api/moderation/reviews/:id/decision`.
2. Find ReviewBot's reason in the logs: `agentcore logs runtime --since 24h --query "#<review-id>"`.
3. **Add the review to `agent/evals/golden.jsonl`** (or `attacks.jsonl` if it was an attack) with the right label.
4. Fix the guideline wording, run `uv run reviewbot eval --repeat 3`, and redeploy only when it passes.
5. **Short-term safety valve:** raise `AUTO_APPROVE_MIN_CONFIDENCE` (e.g. to `0.97`) so fewer reviews auto-publish while you fix it.

### 3. Rotate the agent key (suspected leak, or every 90 days)
1. Make the new key: `cd infra && terraform apply -replace=random_password.agent_api_key`
2. Give it to the app: `$(terraform output -raw update_command)`. It takes a few minutes; check that it worked (see "Updates and backups"). Until it is done, ReviewBot gets `401 Invalid agent key` and new reviews stay pending. Nothing is lost.

The server and its database stay. ReviewBot reads the key on every run, so it needs no redeploy.

This works for the agent key only. Do not replace the database or moderator passwords this way: the database keeps the old ones, so the app or the moderator could no longer log in.

### 4. Change the rules
Edit `agent/guidelines.md` → `uv run reviewbot eval --repeat 3` → if it passes, `agentcore deploy`. The deploy hook blocks deploys without a passing eval after the change.

### 5. Change the model
Set `BEDROCK_MODEL_ID` in `agentcore/agentcore.json` **and** `bedrock_model_id` in Terraform (the IAM policy allows one model). Run the eval with the new model first: newer isn't automatically better (Haiku 5.5 was 2× slower here).

## Updates and backups
**The reviews live in MySQL on the server's own disk. A new server starts with an empty database.**

**New app code:** `cd infra && terraform apply` uploads it, then `$(terraform output -raw update_command)` starts it on the same server. The reviews stay.

**Did the update work?** The update command prints an id. This must say `Success`; if it does not, the old version is still running:
`aws ssm list-command-invocations --region eu-central-1 --command-id <id> --details --query 'CommandInvocations[0].[Status,CommandPlugins[0].Output]' --output text`

**Read every plan before you say yes.** If it says `aws_instance.app must be replaced`, stop: the reviews would be lost. Must it happen anyway? First save the server's disk, and wait until the snapshot says `completed`:
`aws ec2 create-snapshots --region eu-central-1 --instance-specification InstanceId=$(terraform output -raw instance_id) --description "before new server"`

- Getting the reviews back from a snapshot is manual work: make a volume from it, attach it to the new server, and copy the MySQL data over. Practise it before you need it.
- `terraform destroy` does not delete snapshots, and they cost a little every month. Delete them yourself when you no longer need them.

For a real client, the next step is a managed database (Amazon RDS) with automatic backups.

## Ownership after handover
| Area | Owner |
|---|---|
| Community guidelines and labels in the eval set | BookReview Trust & Safety |
| Moderator queue | BookReview moderators |
| Infrastructure, deploys, key rotation | BookReview platform team |
| Agent code and prompt | BookReview engineering (the FDE is available for 30 days) |
