# Deploying ReviewBot

Two tools, two jobs: **Terraform** builds the client's app and the IAM roles, and the **AgentCore CLI** deploys the agent.

## 0. Once
- `npm install -g @aws/agentcore@1.0.2` (Node 20+; the course was tested on CLI 1.0.2), Terraform 1.10+, AWS CLI logged in to the target account.
- The EC2 instance gets the app from this folder (zipped and uploaded to a private S3 bucket). To deploy from Git instead, set `app_repo_url` in `terraform.tfvars`.
- `cd agentcore/cdk && npm install`

## 1. Infrastructure
```bash
cd infra
terraform init
terraform plan        # or /tf-plan
terraform apply       # or /tf-apply  (~10 min, CloudFront is the slow part)
terraform output
```

## 2. The agent
1. Copy the Terraform outputs into the agent config: `infra/configure-agent.sh`
2. Check the eval passes (the deploy hook enforces it): `/eval` (`uv run reviewbot eval --repeat 3`)
3. From the project root:
```bash
agentcore deploy       # first time also bootstraps CDK in the account
agentcore status
agentcore invoke --runtime moderator --payload '{"limit": 20}'
agentcore logs runtime --since 30m
agentcore traces runtime list --since 30m
```

## 3. Try it
Open `site_url`, log in as `john@example.com` / `password123`, post a review. Then log in as the moderator
`mod@example.com` and open `/moderation`: ReviewBot's recommendation appears within seconds.

**The moderator password on AWS is not `moderator123`.** That one is public, so the live site gets its own random
password. Show it with:
```bash
cd infra && eval "$(terraform output -raw moderator_password_command)"
```

## Change the app or a key later
`terraform apply`, then `$(terraform output -raw update_command)`. The server and its database stay. If a plan says
`aws_instance.app must be replaced`, stop and read `docs/runbook.md`, part 6: the reviews are on that server.

## 4. Tear down
`/teardown` (or follow `.claude/skills/teardown/SKILL.md`).
