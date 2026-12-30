#!/usr/bin/env bash
# PreToolUse (Bash): block `git commit` when staged changes contain AWS credentials or the agent's .env.
input=$(cat)
# jq reads the tool call. Without it this hook cannot check anything, so it blocks commits rather than wave them through.
if ! command -v jq >/dev/null 2>&1; then
  if grep -qE 'git[[:space:]]+commit' <<<"$input"; then
    echo "Blocked: jq is not installed, so this hook cannot check the commit for secrets. Install jq (macOS: brew install jq; Ubuntu or WSL: sudo apt install jq) and try again." >&2
    exit 2
  fi
  exit 0
fi
cmd=$(jq -r '.tool_input.command // ""' <<<"$input")
[[ "$cmd" =~ git[[:space:]]+commit ]] || exit 0

if git diff --cached --name-only | grep -qE '^(agent/|backend/)?\.env$'; then
  echo "Blocked: a .env file is staged. It holds your local keys and settings. Unstage it: git restore --staged <file>" >&2
  exit 2
fi

if git diff --cached -U0 | grep -E '^\+' | grep -qE 'AKIA[0-9A-Z]{16}|aws_secret_access_key|aws_session_token'; then
  echo "Blocked: staged changes contain what looks like AWS credentials. Remove them before committing." >&2
  exit 2
fi
exit 0
