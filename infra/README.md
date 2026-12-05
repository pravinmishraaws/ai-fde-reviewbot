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
Open `site_url`, log in as `john@example.com` / `password123`, post a review. Then log in as
`mod@example.com` / `moderator123` and open `/moderation`: ReviewBot's recommendation appears within seconds.

## 4. Tear down
`/teardown` (or follow `.claude/skills/teardown/SKILL.md`).
