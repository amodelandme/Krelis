---
name: to-spec
description: Draft a concise specification from agreed decisions and examples. Use after design and before splitting implementation work into tickets.
---

# From decisions to a specification

Use [session 1](../../../docs/agents/workflow.md). Recheck the relevant accepted decisions and project map. Distinguish what is decided from what was merely discussed. Report unresolved contradictions with links. Do not fill gaps with defaults that change behavior.

Draft in the project’s existing format. Include only what helps a fresh builder and reviewer.

- **Outcome** — Actor, harm, intended behavior and exclusions.
- **Rules** — Link each material guarantee to its authority. Include compatibility, permissions and recovery where relevant. Assign short stable references for ticket coverage.
- **Acceptance evidence** — Apply the [example format](../../../docs/agents/verification.md) for each guarantee. Name the interface and independently derived expectations. Identify how apparent success could hide failure.
- **Open decisions** — Name the impact and who must decide. Mark affected work blocked.

Check that a reader without the design conversation can tell correct behavior from a convincing failure. Track approval by scope and revision. Approval of a rule covers only that rule. Proposed examples or tickets in the same file remain proposals until accepted. Return the draft for owner approval unless already approved unchanged. Keep publication and readiness separate. When approval and scope permit, continue with ticket preparation in the same session.
