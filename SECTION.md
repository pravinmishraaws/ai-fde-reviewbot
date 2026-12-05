# Hand over and keep going (`07-handover` = `main`)

A handover is a transfer of **ownership**, not a goodbye.

## What changed (`git diff 06-aws 07-handover --stat`)
| File | For | What it is |
|---|---|---|
| `docs/runbook.md` | The client's ops team | Daily checks, 5 common incidents with exact commands, key rotation, who owns what |
| `docs/results-report.md` | The client (one page) | Results vs. *their* success criteria, cost per review, **known limits with no spin**, next steps |
| `.claude/skills/handover` | You | `/handover` reruns the eval, reads the live deployment and refreshes both documents. Every number comes from a real run. |
| `.claude/skills/teardown` | You | `/teardown` deletes everything and checks nothing is left running |
| `CAPSTONE.md` | You | **Your turn:** a Reader Assistant for the same client, using the same 6 steps on your own |

## Before you finish
```bash
/handover        # in Claude Code: refresh the pack from real numbers
/teardown        # delete the AWS demo; check Cost Explorer tomorrow
```

## Where to go next
The capstone (`CAPSTONE.md`), then pick one real problem at work and ship something small that works.
