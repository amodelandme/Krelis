---
name: diagnosing-bugs
description: Isolate a reported defect, intermittent failure or performance regression and preserve a reliable reproducer as a lasting check.
---

# From symptom to repeatable evidence

Follow [verification and corrections](../../../docs/agents/verification.md). Confirm the intended behavior and collect the smallest safe failing example. Protect user data. Use a disposable fixture and the real caller or dependency where the guarantee lives.

1. Establish one repeatable signal. Record starting revision, setup, input, command, expected and observed outcome. For timing issues record environment, repeated measurements and a baseline. For concurrency prefer controlled ordering over sleeps.
2. Minimize one variable at a time. Keep a positive control. If the issue will not reproduce, report attempts and the next discriminating observation. Avoid speculative fixes.
3. Rank credible causes. Predict different observations for the leading alternatives. Use the cheapest discriminating experiment first. Update the explanation as evidence changes. Remove temporary instrumentation you introduced.
4. For authorized fixes, convert the reproducer to a durable check at the boundary that failed. Demonstrate failure for the right reason, fix the cause and rerun the check and affected suite. Verify it is discovered. If diagnosis only, give the reproducer and evidence without changing the code.
5. Report cause, confidence, observed results, remaining gaps and review status using the [shared report](../../../docs/agents/workflow.md). Escalate changed requirements and material risks.
