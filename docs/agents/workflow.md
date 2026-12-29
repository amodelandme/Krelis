# How we deliver a change

Start with the user’s problem. Decide what would count as success before coding. Require observable evidence, challenge it independently and preserve corrections as executable checks. Reserve human attention for consequential decisions. Develop engineering judgment by asking the owner to predict outcomes and compare credible alternatives during design.

## Who decides

The product owner and technical lead decides behavior, exclusions, enduring architecture, public contracts, significant operational costs and residual risk. The builder decides routine reversible details within approved scope. When a decision crosses that boundary, explain the trade-off and recommendation, ask one focused question and continue unaffected work.

The independent reviewer challenges both behavior and evidence. CI repeats checks on a particular revision. Neither can approve a merge. **The owner explicitly approves every merge**, including routine changes. Approval of a plan, label, ticket or previous revision never substitutes for that decision. Publishing, committing, deployment, production access and destructive actions follow the permissions of the current request.

## Session 1 · Design and prepare

1. Use `grill-and-learn` for unresolved requirements. Read only relevant sources from the project map. Capture the decision, simpler alternative, failure example, exclusion and what would change the decision. Keep private teaching notes separate.
2. Use `to-spec` to consolidate accepted behavior and [acceptance evidence](verification.md). Ask for approval of the spec. Conflicting requirements stay open until resolved.
3. Use `to-tickets` to present one reviewable breakdown with coverage and dependencies. The owner approves the set once. Record the approved scope, revision and decision in the authorized work record. A material change to scope, risk or acceptance criteria goes back for a decision. Unchanged tickets do not need individual approval.

Keep these stages together when practical. If context grows or a source becomes uncertain, checkpoint decisions, evidence examples, exclusions, source links and open questions. On resume recheck the sources and approvals. Never infer a decision from missing context.

### Specification dependencies

Before generating each specification, compare its [manifest row](../Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#spec-generation-manifest) with the [decision register](../Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#candidate-adr-backlog), current ADRs and relevant invariants. Link every material rule to the applicable Accepted sources. Check the scope of each decision, follow Superseded links and keep Proposed and Deferred choices out of accepted requirements.

If a required decision is missing or unresolved, block that specification. If sources conflict, show the conflicting passages and affected work to the owner. Keep unrelated specifications moving. Recheck references after decisions change and before requesting specification approval.

## Session 2 · Build and review

1. Use `implement` for one authorized, unblocked ticket at a time. Record the base revision and isolate existing user edits. Follow [verification and corrections](verification.md). Use `diagnosing-bugs` for unclear failures.
2. Arrange `code-review` in a fresh context in the same user session when delegation is available and authorized. Supply requirements, relevant decisions, base and proposed revision, diff including new files, and reproduction instructions. Keep the builder’s conclusions out of the initial brief. If unavailable, prepare a fresh-session handoff. Mark independent review pending.
3. Return defects to the builder. Recheck affected behavior and review the revised diff. Present the final evidence and risk to the owner. Wait for explicit merge approval. If the change moves, refresh checks, review and approval.

## One report, three uses

Give the owner a concise summary of the outcome and decision needed. Use this record in the current conversation or authorized tracker. Redact secrets, personal data and private learning notes.

| Field | Include |
| --- | --- |
| Scope | Ticket and decision links, base and tested revision, any uncommitted changes |
| Proof | Claim, expected result, observed result, command or CI link, failures and skips |
| Corrections | Original failure, durable check and result after the fix |
| Decision | Independent verdict, remaining gaps, impact, recovery and next decision |

For a **handoff**, append last verified state, unfinished work, next safe action and sources to recheck. For a **pull request**, reuse scope, evidence, impact and recovery with issue links. Omit internal notes. Drafting does not publish, close issues or merge.
