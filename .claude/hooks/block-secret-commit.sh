#!/usr/bin/env bash
# PreToolUse (Bash): block `git commit` when staged changes contain AWS credentials or the agent's .env.
cmd=$(jq -r '.tool_input.command // ""')
[[ "$cmd" =~ git[[:space:]]+commit ]] || exit 0

if git diff --cached --name-only | grep -qE '^(agent/)?\.env$'; then
  echo "Blocked: a .env file is staged. It holds your local keys and settings. Unstage it: git restore --staged <file>" >&2
  exit 2
fi

if git diff --cached -U0 | grep -E '^\+' | grep -qE 'AKIA[0-9A-Z]{16}|aws_secret_access_key|aws_session_token'; then
  echo "Blocked: staged changes contain what looks like AWS credentials. Remove them before committing." >&2
  exit 2
fi
exit 0
