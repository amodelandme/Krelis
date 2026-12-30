# How we deliver a change

Start with the user’s problem. Decide what would count as success before coding. Require observable evidence, challenge it independently and preserve corrections as executable checks. Reserve human attention for consequential decisions. Develop engineering judgment by asking the owner to predict outcomes and compare credible alternatives during design.

## Who decides

The product owner and technical lead decides behavior, exclusions, enduring architecture, public contracts, significant operational costs and residual risk. The builder decides routine reversible details within approved scope. When a decision crosses that boundary, explain the trade-off and recommendation, ask one focused question and continue unaffected work.

The independent reviewer challenges both behavior and evidence. CI repeats checks on a particular revision. Neither can approve a merge. **The owner explicitly approves every merge**, including routine changes. Approval of a plan, label, ticket or previous revision never substitutes for that decision. Publishing, committing, deployment, production access and destructive actions follow the permissions of the current request.

## Session 1 · Design and prepare

1. Check the [capability map](../Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#adrs-by-capability) and [decision register](../adr/README.md). Explain the outcome when accepted rules already settle it. Use `grill-and-learn` for unresolved requirements. Read only relevant sources from the project map. Capture the decision, simpler alternative, failure example, exclusion and what would change the decision. Keep private teaching notes separate.
2. Use `to-spec` and the [migration steps](#controlled-requirement-migration) to consolidate accepted behavior and [acceptance evidence](verification.md). Ask for approval of the spec. Conflicting requirements stay open until resolved.
3. Use `to-tickets` to present one reviewable breakdown with coverage and dependencies. The owner approves the set once. Record the approved scope, revision and decision in the authorized work record. A material change to scope, risk or acceptance criteria goes back for a decision. Unchanged tickets do not need individual approval.

Keep these stages together when practical. If context grows or a source becomes uncertain, checkpoint decisions, evidence examples, exclusions, source links and open questions. On resume recheck the sources and approvals. Never infer a decision from missing context.

### Specification dependencies

| Status | Meaning for specifications |
| --- | --- |
| Proposed | Awaiting owner approval. Cannot supply a required rule. |
| Accepted | Approved scope may guide specifications and implementation planning. Specification, ticket and merge approvals remain separate. |
| Superseded | Replaced by a later decision. Follow the linked replacement and check its status. |
| Deferred | Deliberately postponed. Exclude from current scope or resolve before proceeding if required. |

Before generating each specification, compare its [manifest row](../specs/README.md) with the [decision register](../adr/README.md), current ADRs and relevant invariants. Link every material rule to the applicable Accepted sources. Check the scope of each decision, follow Superseded links and keep Proposed and Deferred choices out of accepted requirements.

If a required decision is missing or unresolved, block that specification. If sources conflict, show the conflicting passages and affected work to the owner. Keep unrelated specifications moving. Recheck references after decisions change and before requesting specification approval.

### Controlled requirement migration

1. **Before drafting**, use the [input index](../specs/requirements.md#inputs-by-specification) for the manifest row. Check shared clauses and release tiers. Link to existing ADRs, glossary definitions and invariants instead of copying them. Treat unmatched behavior as a proposal. Put unresolved decisions and affected specs in the [manifest](../specs/README.md).
2. **At specification review**, account for each relevant clause by feature ID or source heading and subject. Point to the draft rule and acceptance case, an existing authority, a later tier or an open decision. Show any omission or conflict to the owner. Keep the source through review.
3. **After owner approval**, check the approved revision against that coverage before preparing tickets. For a shared clause, link each approved section alongside the input. Replace the clause with those links only after every affected spec covers it or the owner explicitly changes scope. Keep deferred clauses visible. Redirect incoming links, check the index and manifest, and report what moved and what remains. Remove the temporary file and its workflow references only when no inputs or incoming links remain.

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
