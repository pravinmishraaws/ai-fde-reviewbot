#!/usr/bin/env bash
# Copies the Terraform outputs ReviewBot needs into agentcore/agentcore.json.
# Run from anywhere after `terraform apply`:  infra/configure-agent.sh
set -euo pipefail
cd "$(dirname "$0")"
command -v jq >/dev/null 2>&1 || { echo "jq is not installed. Install it (macOS: brew install jq; Ubuntu or WSL: sudo apt install jq) and run this again." >&2; exit 1; }

api_url=$(terraform output -raw api_url)
role_arn=$(terraform output -raw agent_runtime_role_arn)
secret_id=$(terraform output -raw agent_key_secret_id)

cfg=../agentcore/agentcore.json
jq --arg url "$api_url" --arg role "$role_arn" --arg secret "$secret_id" '
  .runtimes[0].executionRoleArn = $role
  | .runtimes[0].envVars |= map(
      if .name == "BOOKREVIEW_API_URL" then .value = $url
      elif .name == "AGENT_KEY_SECRET_ID" then .value = $secret
      else . end)
' "$cfg" > "$cfg.tmp" && mv "$cfg.tmp" "$cfg"

echo "agentcore.json updated:"
echo "  BOOKREVIEW_API_URL = $api_url"
echo "  executionRoleArn   = $role_arn"
