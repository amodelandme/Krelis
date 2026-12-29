---
name: implement
description: Build an authorized ticket, prove its acceptance criteria, turn corrections into executable checks and prepare independent review.
---

# Implement one approved outcome at a time

Read [roles and approvals](../../../docs/agents/workflow.md) and [verification and corrections](../../../docs/agents/verification.md). Confirm the approved scope and blockers from the available artifacts. Pin the starting revision and identify user edits. Reuse prior approvals. Resolve routine reversible choices and surface decisions that change the contract, architecture, cost or risk.

1. State the behavioral claim, expected result and relevant interface. **What defective implementation could still pass this test?** Pick inputs that expose that mistake. Derive expected values independently.
2. Exercise one meaningful example at a time. Run the check before the fix when practical. Confirm the failure reaches the intended behavior. A build or setup error does not prove sensitivity. Make the smallest coherent change and rerun. Include a valid control and check observable effects or unchanged state as applicable.
3. Apply the correction loop immediately to defects from any source, including review. Preserve the reproducer in the ordinary automated suite. For unclear failures use the local diagnosing-bugs guidance. Record any missing evidence instead of silently skipping it.
4. Inspect the final diff. Run affected checks, project verification commands and applicable suite. Check actual discovery, skips and CI status. Never infer a remote run from a local pass.
5. Prepare the fresh review brief with sources, scope, revision and reproduction steps. Keep your conclusions separate. Address findings and repeat affected checks and review. If independent review is unavailable, hand it off as pending.

Use the shared completion record for results, handoffs or PR drafts. Do not automatically commit, publish, close tickets or merge. Every merge requires explicit owner approval.
