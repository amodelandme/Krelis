---
name: code-review
description: Independently review a change, PR or proposed test against its requirements. Challenge correctness and whether the evidence can actually detect defects.
---

# Review behavior and proof

Follow the [review boundary](../../../docs/agents/workflow.md) and [verification rules](../../../docs/agents/verification.md). Use a fresh context for independent review. If you built the change or inherited the builder’s reasoning, label the result self-review. Leave independent review pending.

Identify the accepted requirements, base and proposed state. For repository work, inspect the full diff, relevant untracked files and surrounding callers. Distinguish a design rehearsal from an executed check. Derive expected outcomes from the source before reading the builder’s conclusions. Report any uncertainty about scope.

## Behavior

Trace a user action, a plausible failure and any adjacent effects. Check accepted constraints, compatibility, rollback, authorization and scope where relevant. Cite a concrete location and scenario for each finding. Separate material defects from preferences. Do not invent findings.

## Evidence

**What defective implementation could still pass this test?** For each consequential claim identify a realistic mistake, the assertion that should catch it and any gap. Consider these questions selectively.

- Does the real caller reach the intended branch with valid setup? Does a positive control prove the setup works?
- Does the test require the correct outcome and exact failure reason? Could an unrelated exception pass?
- Is the expectation independent of the production calculation? Do mocks replace the guarantee?
- Are side effects and preserved state checked before cleanup can mask errors?
- Did the intended checks actually run against this revision? Look for skipped tests, narrowed filters, removed assertions and weakened thresholds.
- Can a controlled broken variant or original reproducer show the check fails for the right reason?

Rerun consequential checks when safe and possible. Keep experiments isolated. Never change the submitted work during review. State exactly what was and was not run.

## Verdict

Lead with request changes, evidence pending, or recommend approval. Rank by impact. For each issue give the claim, counterexample, evidence and smallest distinguishing check. Return confirmed defects to the builder for a lasting regression check. Require re-review of the changed evidence and affected behavior. Only the owner approves a merge.
