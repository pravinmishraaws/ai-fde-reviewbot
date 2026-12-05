---
name: handover
description: Build or refresh the client handover pack (docs/runbook.md and docs/results-report.md) from real eval results and the live deployment. Use before the handover meeting.
disable-model-invocation: true
---

# Build the handover pack

Every number in the pack must come from a real run, never from memory or an estimate dressed up as a fact.

1. **Fresh evidence:**
   - `cd agent && uv run reviewbot eval --repeat 3` → save the scorecard numbers.
   - `agentcore status` → the runtime name and state.
   - `agentcore logs runtime --since 7d | grep "moderated"` → reviews moderated and tokens, to compute the cost per review
     (Haiku 4.5: check the current Bedrock price per million input/output tokens).
   - The moderator queue size: `GET /api/moderation/queue` as a moderator.
2. **Update `docs/results-report.md`:** the success-criteria table, the cost, and the date. Keep it to one page, for a non-technical reader.
3. **Known limits must be honest.** List every production mistake and what was done about it, plus anything not tested. Never drop a limit to make the report look better.
4. **Update `docs/runbook.md`** if names, commands or thresholds changed (check against `infra/` and `agentcore/agentcore.json`).
5. **Show the user** a short diff of what changed in both files and anything you couldn't verify.
