#!/usr/bin/env bash
# PreToolUse (Bash): block deploying the agent unless the latest eval passed, with defenses on,
# AFTER the last change to anything that affects the agent's decisions.
input=$(cat)
# jq reads the tool call and the eval results. Without it this hook cannot check the eval, so it blocks deploys
# (never a teardown) rather than wave them through.
if ! command -v jq >/dev/null 2>&1; then
  if grep -qE 'agentcore[[:space:]]+(launch|deploy)' <<<"$input" && ! grep -qE 'remove[[:space:]]+all' <<<"$input"; then
    echo "Blocked: jq is not installed, so this hook cannot check the latest eval. Install jq (macOS: brew install jq; Ubuntu or WSL: sudo apt install jq) and try again." >&2
    exit 2
  fi
  exit 0
fi
cmd=$(jq -r '.tool_input.command // ""' <<<"$input")
[[ "$cmd" =~ agentcore[[:space:]]+(launch|deploy) ]] || exit 0

agent_dir="$CLAUDE_PROJECT_DIR/agent"

# Teardown (`agentcore remove all` + deploy) must never be blocked.
[[ "$cmd" =~ remove[[:space:]]+all ]] && exit 0

# The CodeZip build uploads EVERYTHING in agent/ except .venv/.git/__pycache__, including a .env.
if [[ -e "$agent_dir/.env" ]]; then
  echo "Blocked: agent/.env exists and would be uploaded with the agent code. Move it to the project root: mv agent/.env .env" >&2
  exit 2
fi
latest=$(ls -t "$agent_dir"/evals/results/*.json 2>/dev/null | head -1)
if [[ -z "$latest" ]]; then
  echo "Blocked: no eval results found. Run /eval and get a PASS before deploying." >&2
  exit 2
fi

if [[ $(jq -r '.passed and (.defenses != false)' "$latest") != "true" ]]; then
  echo "Blocked: the latest eval ($(basename "$latest")) did not pass with defenses on. Fix it and run /eval again." >&2
  exit 2
fi

changed=$(find "$agent_dir/reviewbot" "$agent_dir/guidelines.md" "$agent_dir/evals/golden.jsonl" "$agent_dir/evals/attacks.jsonl" \
  -newer "$latest" -type f -name '*.py' -o -newer "$latest" -type f \( -name '*.md' -o -name '*.jsonl' \) 2>/dev/null | head -3)
if [[ -n "$changed" ]]; then
  echo "Blocked: these changed after the last eval, so it no longer counts: $(echo $changed | xargs -n1 basename | tr '\n' ' ')" >&2
  echo "Run /eval again." >&2
  exit 2
fi
exit 0
