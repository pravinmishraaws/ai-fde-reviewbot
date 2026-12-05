# Deploy on AWS (`06-aws`)

ReviewBot moves from your laptop to AWS: the app on EC2 behind CloudFront, the agent on Amazon Bedrock AgentCore Runtime, and a new review moderated about 30 seconds after posting.

## What changed (`git diff 05-security 06-aws --stat`)
| File | What it does |
|---|---|
| `infra/*.tf` | Terraform: VPC, EC2 (Docker Compose), Elastic IP, CloudFront (free HTTPS), Secrets Manager key, **two least-privilege IAM roles** |
| `infra/user_data.sh.tftpl` | Boots the app on EC2 (and never traces the secret: see below) |
| `agentcore/agentcore.json` | The AgentCore CLI config: our `agent/` code, our IAM role, PUBLIC network, no Memory, no Gateway |
| `infra/configure-agent.sh` | Copies the Terraform outputs into `agentcore.json` |
| `agent/main.py` | The AgentCore entrypoint (`BedrockAgentCoreApp`) |
| `agent/reviewbot/config.py` | The agent key comes from Secrets Manager in AWS |
| `backend/src/agentTrigger.js` | A new review starts ReviewBot (fire-and-forget: if the agent is down, the review just stays pending) |
| `agent/guidelines.md` | **The production fix:** spoilers in *any* book that tells a story |
| `agent/reviewbot/evals.py` | `--repeat N` + an "inconsistent cases" report |

## Deploy it
See **`infra/README.md`**. In short:
```bash
cd infra && terraform init && terraform apply      # ~10 min; a little over a dollar a day while running, at the time of writing (check current pricing)
./configure-agent.sh
cd .. && (cd agent && uv run reviewbot eval --repeat 3) && agentcore deploy
```
**Tear it down when you're done** (`07-handover` adds a `/teardown` skill for this): `agentcore remove all --yes && agentcore deploy --yes`, then `terraform destroy`.

## What production taught us (real deploy)
1. **The boot script died silently:** `curl | grep -m1` plus `set -o pipefail`. Read the boot log (`aws ec2 get-console-output`) before guessing.
2. **We leaked the agent key into the EC2 console log** with `set -x`. Fixed with `set +x` around the secret, then **rotated** the key (`terraform apply -replace=random_password.agent_api_key`).
3. **The CLI's zip deploy uploads `.env`** from the agent folder. Local settings live in the project root, and the deploy hook blocks `agent/.env`.
4. **The runtime name** is `<project>_<target>_<runtime>` (`ReviewBot_default_moderator`). Confirm with `agentcore status`.
5. **A spoiler was published although the eval passed.** It failed about 1 time in 10, because the model decided a "business novel" isn't fiction. Fixed in the guidelines (now 40 out of 40), and the eval now runs cases several times.

**Next:** `git switch 07-handover`
