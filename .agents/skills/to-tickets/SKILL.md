---
name: to-tickets
description: Break an approved specification into a reviewable set of independently verifiable tickets with acceptance coverage and dependencies.
---

# One approval for the breakdown

Follow [session 1](../../../docs/agents/workflow.md). Check the approved spec and its revision. If approval is missing, mark any draft provisional and keep execution blocked.

Slice by independently observable outcomes. Include only the layers needed for each outcome. Extract shared prerequisites only when they genuinely block work. Keep each ticket small enough to build and review in a focused session.

For each ticket give a short ID, outcome, linked rules, explicit boundaries, [acceptance evidence](../../../docs/agents/verification.md), and true blockers. Reuse spec examples by reference and include any additional observation needed for this slice. Identify which checks require real dependencies.

Check coverage in both directions. Map every guarantee to at least one ticket and each ticket to approved scope. Verify blockers exist, there are no cycles and the first unblocked work is clear. Surface gaps before claiming readiness.

Present the entire breakdown for one owner decision. Approved, unchanged work proceeds in dependency order without individual approvals. Escalate material changes. Approval does not publish tickets or authorize a merge. If authorized to publish, use the project tracker, preserve IDs and verify actual links and blockers. Report partial failures before retrying.
