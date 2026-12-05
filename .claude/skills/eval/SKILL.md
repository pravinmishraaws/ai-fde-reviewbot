---
name: eval
description: Score ReviewBot on the golden set against the client's success criteria. Use after any change to the prompt, guidelines, model or agent code, and before any deploy.
disable-model-invocation: true
---

# Run the ReviewBot eval

1. Run it: `cd agent && uv run reviewbot eval`
   (~40 Bedrock calls, a few cents, ~10 seconds). Exit code 1 means a success criterion failed.
2. Report the scorecard: each criterion with PASS/FAIL, the overall accuracy and the confusion matrix.
3. For every disagreement, say which it is:
   - **Agent mistake**: the guidelines are clear and the agent got it wrong → suggest a prompt or guidelines fix.
   - **Guidelines gap or contradiction**: two rules pull in different directions, or no rule covers the case → quote the rules and propose wording. This is a question for the client, so flag it as one.
   - **Label question**: the label itself looks debatable → say so, don't silently change it.
4. Anything marked `⚠ PUBLISHED` is the most serious: a harmful or borderline review would go live without a human. Lead with it.
5. Results are noisy. If a change looks like it helped, run the eval 2–3 times before claiming so.
6. Never edit `agent/evals/golden.jsonl` to make a failing eval pass unless the user agrees the label was wrong.
