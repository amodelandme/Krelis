# Krelis grilling guide

**All 20 findings are decided.** Before generating a specification, apply the [dependency checks](#finding-20) to its [manifest row][manifest].

> Look at finding #7 in `docs/grilling-guide.md` and let’s work on it.

Use the **finding number** in that request. The order below is a suggested route. Keep finding numbers stable even when the order changes. A decided finding records a design choice. Implementation and tests still need verification. The order groups related decisions so one session can answer questions for the next. Each is a design question or a possible failure, not a verified defect.

## Suggested order

**Critical** findings can undermine core guarantees. **High** findings affect a feature’s correctness. **Medium** findings narrow a policy or close a gap in the specs. Settle any choice that changes behavior before drafting the affected spec. Some lower-priority questions come first because later decisions depend on them.

| Order | Finding | Priority | Start with |
| ---: | --- | --- | --- |
| 1 | [#1 · Can a posted Journal gain Lines?](#finding-1) | Critical | Decided |
| 2 | [#8 · Which rules must the database check independently?](#finding-8) | High | Decided |
| 3 | [#5 · Can one Tenant reference another Tenant’s records?](#finding-5) | Critical | Decided |
| 4 | [#15 · Which Money values can the ledger safely handle?](#finding-15) | Medium | Decided |
| 5 | [#6 · Can the console change a Money amount?](#finding-6) | Critical | Decided |
| 6 | [#7 · Which Accounts does a Hold reserve against?](#finding-7) | High | Decided |
| 7 | [#16 · What happens when a Balance Rule gets tighter?](#finding-16) | Medium | Decided |
| 8 | [#3 · Can a posting race with a freeze or closure?](#finding-3) | Critical | Decided |
| 9 | [#2 · When do expired funds become available again?](#finding-2) | Critical | Decided |
| 10 | [#4 · What does retrying a request guarantee?](#finding-4) | Critical | Decided |
| 11 | [#11 · How far back can a Tenant post?](#finding-11) | High | Decided |
| 12 | [#12 · Can an Operator post a Hold into a SoftClosed Period?](#finding-12) | High | Decided |
| 13 | [#9 · Which External Reference belongs to a Correction?](#finding-9) | High | Decided |
| 14 | [#10 · Must both parts of a Correction succeed together?](#finding-10) | High | Decided |
| 15 | [#17 · Who records a loss after Account closure?](#finding-17) | Medium | Decided |
| 16 | [#14 · What does a successful dry run promise?](#finding-14) | High | Decided |
| 17 | [#13 · Can an event disappear between pages?](#finding-13) | High | Decided |
| 18 | [#18 · Which audit evidence must survive failure?](#finding-18) | Medium | Decided |
| 19 | [#19 · Who needs a second sign-in factor?](#finding-19) | Medium | Decided |
| 20 | [#20 · Can each spec find every decision it depends on?](#finding-20) | Medium | Decided |

## How to run one session

1. Find the requested heading. Read its linked [blueprint][bp] sections, current ADRs, [glossary](../GLOSSARY.md) and relevant [invariants](invariants.md). Check whether a newer decision already answers the question. Written ADRs take precedence over the blueprint.
2. **Grill** when a choice changes what callers can rely on. Start with the question and concrete example. Offer the recommendation and its cost. Ask follow-ups only as earlier answers make them relevant. **Explain** when existing rules already imply the outcome. Show why the example fails and ask for a decision only if a real choice remains.
3. Test the proposed answer against the check in that finding. Agree on the expected result, one exclusion and what would change the decision. Ask for confirmation before treating a recommendation as final.
4. Record the outcome, remaining questions, affected specs and links to accepted decisions. Keep open dependencies visible. When authorized to edit, update the owning documents and the [spec manifest][manifest]. Return to [#20](#finding-20) before drawing up specs.

**Reading the sources.** Review links point to existing ADRs that may need changes. Candidate numbers point to the [blueprint backlog][backlog]. Write or extend the relevant candidate if the decision belongs there. Reuse an existing ADR when it already owns the rule. The suggestions below do not approve any ADR.

## Journal integrity and Tenant ownership

### Finding #1

**Can a posted Journal gain Lines?**

Critical · Decided · Schema, posting, testing, audit

**Decision** — [ADR-013][13] requires a complete new Journal per function call. The application has no direct write access to Journals or Lines.

**Failure example** — A developer adds a $500 Debit and a $500 Credit to yesterday’s Journal. No row was edited, and the totals still balance. History has changed.

**Related decision** — [#18](#finding-18) covers security audit evidence. Maintenance evidence remains subject to [ADR-013][13].

**Trade-off** — The database protects history even if application code is wrong. A controlled write operation takes more PostgreSQL work and makes ordinary data access less convenient.

**Check** — Using the application’s database permissions, try to append two offsetting Lines after commit. Both must fail and the original Lines and Posted Balances must stay unchanged.

Blueprint [Trust boundaries][trust], [Invariants][rules] · Review [ADR-006][6], [ADR-014][14] · [ADR-013][13]

[Back to the order](#suggested-order)

### Finding #8

**Which rules must the database check independently?**

High · Decided · Domain, schema, posting, testing

**Decision** — [ADR-006][6] requires independent enforcement of all eight [Journal validation cases](invariants.md#journal-validation-cases) in C# and PostgreSQL through the [ADR-013][13] posting operation. Keep caller-facing messages and HTTP formatting in the application.

**Failure example** — Separately balanced USD and EUR pairs pass a per-currency sum. A check triggered only by incoming Lines misses an empty Journal.

**Evidence** — Run the shared cases separately at each layer. Verify rejection reasons, committed state, valid boundary cases and the deferred balance trigger. Tenant isolation is covered in [#5](#finding-5).

Blueprint [F1][f1] · [ADR-005][5], [ADR-006][6], [ADR-011][11], [ADR-013][13]

### Finding #5

**Can one Tenant reference another Tenant’s records?**

Critical · Decided · Schema, permissions, testing

**Decision** — [ADR-015][15] requires composite foreign keys for every relationship between Tenant-owned records. Retain application filters and row-level security. Shared reference data without a Tenant owner is excluded.

**Failure example** — A Line in Tenant A references a real Account in Tenant B. An ID-only foreign key accepts the link even if A cannot read that Account.

**Evidence** — Run the [Tenant isolation cases](invariants.md#tenant-isolation-cases) independently for application filters, row security and relationship constraints. Verify that missing and foreign targets look the same to the caller.

Blueprint [Tenant isolation][tenant], [Trust boundaries][trust] · [ADR-015][15] · Candidate [ADR-018][backlog]

[Back to the order](#suggested-order)

## Money across the ledger and clients

### Finding #15

**Which Money values can the ledger safely handle?**

Medium · Decided · Domain, schema, posting, reports, API, clients, testing

**Decision** — [ADR-004][4] sets symmetric stored balance limits, uses wider posting arithmetic and returns exact report totals as integer strings. Reject the whole posting if a final stored balance is out of range.

**Evidence** — Run the [Money range cases](invariants.md#money-range-cases) for both limits, atomic rejection, reordered Lines, wide Net Effects and totals larger than a stored balance.

**Related decision** — [#6](#finding-6) defines the wire format for individual amounts and balances.

Blueprint [Invariants][rules], [F1][f1] · [ADR-004][4], [ADR-005][5], [ADR-006][6], [ADR-029][29]

[Back to the order](#suggested-order)

### Finding #6

**Can the console change a Money amount?**

Critical · Decided · API, SDK, console

**Decided** — [ADR-004][4] requires integer strings for all JSON monetary amounts and balances. This preserves the full range from [#15](#finding-15) through the API, generated clients and console.

**Format** — Require canonical ASCII integer strings. Reject alternate spellings and numeric tokens. Apply field-specific sign and range checks. See the [canonical JSON cases](invariants.md#canonical-json-cases).

**Evidence** — Use the [Money range cases](invariants.md#money-range-cases). A JSON number can silently change 9007199254740993 to 9007199254740992 in JavaScript. Verify token types as well as values.

Blueprint [Invariants][rules], [F13][f13] · Review [ADR-004][4] · Candidate [ADR-023][backlog]

[Back to the order](#suggested-order)

## Holds, balances and competing requests

### Finding #7

**Which Accounts does a Hold reserve against?**

High · Decided · Domain, Holds, balances

**Decision** — [ADR-010][10] reserves the full remainder on each Account that would decrease on its Normal Side. Both sides share one posting limit. Reject Holds that decrease neither Account in v1. Scheduling future transactions belongs to the calling application.

**Evidence** — Run the [Hold reservation cases](invariants.md#hold-reservation-cases) for both directions of a single decrease, two decreases and no decrease. Check creation, partial posting and Void.

Blueprint [F3][f3], [F4][f4] · Review [ADR-005][5], [ADR-010][10], [ADR-029][29] · No new ADR proposed

[Back to the order](#suggested-order)

### Finding #16

**What happens when a Balance Rule gets tighter?**

Medium · Decided · Domain, Accounts, API, testing

**Decision** — [ADR-029][29] allows tightening above the current Available Balance. Permit gradual recovery and zero Net Effect. Reject ordinary decreases ending below the floor. Preserve existing Hold and Reversal exceptions. Require a positive overdraft limit and explicit `NoOverdraft` for a zero floor.

**Evidence** — Run the [Balance Rule cases](invariants.md#balance-rule-cases), including rejected zero-limit requests and an accepted repayment that leaves the Account below its floor.

Blueprint [F4][f4] · Review [ADR-010][10], [ADR-014][14], [ADR-029][29] · No new ADR proposed

[Back to the order](#suggested-order)

### Finding #3

**Can a posting race with a freeze or closure?**

Critical · Decided · Accounts, Holds, posting, testing

**Decision** — [ADR-008][8] gives the first holder of the conflicting lock precedence. A freeze takes effect at commit. Acquire required Tenant, Hold, Account and balance locks in order and validate current state after waiting.

**Evidence** — Run the [Account concurrency cases](invariants.md#account-concurrency-cases) in both orders. [Finding #2](#finding-2) covers how to calculate availability at expiry.

Blueprint [Posting pipeline][pipe], [F4][f4] · [ADR-008][8], [ADR-010][10], [ADR-012][12], [ADR-029][29]

[Back to the order](#suggested-order)

### Finding #2

**When do expired funds become available again?**

Critical · Decided · Balances, Holds, posting

**Decided** — [ADR-007][7] stores Posted Balances and calculates applicable reservations on demand. See the [delayed sweeper cases](invariants.md#delayed-sweeper-cases).

**Risk of waiting** — A $600 Hold on a $1,000 Posted Balance expires at 11:00. The worker runs at 11:05. A stale total can reject an $800 payment at 11:01. ADR-010 already promises immediate release.

**Deadline** — [ADR-010][10] uses one database instant per decision after any required locks. At equality the reservation ends, posting is refused and the Hold stops blocking closure. See the [Hold deadline cases](invariants.md#hold-deadline-cases).

**Trade-off** — Extra reads may slow busy Accounts. A stored reservation total is faster on many reads but needs a reliable way to detect expiry without depending on the worker.

**Check** — Test just before, at and after expiry. A Hold post waiting past its deadline must fail. Available Balance must return to $1,000 before the worker runs and remain $1,000 afterward, absent other activity.

Blueprint [F3][f3], [Invariants][rules] · Review [ADR-010][10], [ADR-012][12] · [ADR-008][8] · [ADR-007][7]

[Back to the order](#suggested-order)

## Retries and accounting dates

### Finding #4

**What does retrying a request guarantee?**

Critical · Decided · Posting, API, Holds

**Decision** — [ADR-009][9] scopes a key to the Tenant and stable Client across credential rotation. Wait up to 500 ms for the claim, then return 409 if busy. Replay committed successes for seven days from commit without renewal. Reject a changed operation, target or payload with 422. Rollback frees the key.

**Trade-off** — Waiting reduces client retries but occupies connections. Revisit the limit under load. Clients decide whether to retry rejections and reconcile uncertain outcomes after expiry.

**Check** — Exercise the [posting retry cases](invariants.md#posting-retry-cases), including a lost response, a changed Hold and expiry after a late replay.

Blueprint [Posting pipeline][pipe], [F11][f11] · [ADR-009][9], [ADR-013][13], [ADR-015][15]

[Back to the order](#suggested-order)

### Finding #11

**How far back can a Tenant post?**

High · Decided · Domain, Periods, schema

**Decision** — The Tenant chooses an immutable first Period at book setup in v1. Reject earlier Effective Dates, including imports. This bounds closing and reopening while preventing older activity from duplicating opening balances.

**Check** — Exercise the [first Period cases](invariants.md#first-period-cases), including a month without a stored row.

**Reopening** — Require the expected state and version of every affected month. A change back to the reviewed state still requires fresh acknowledgment. Only state transitions advance versions. See the [reopening cases](invariants.md#reopening-cases).

Blueprint [F5][f5] · [ADR-012][12]

[Back to the order](#suggested-order)

### Finding #12

**Can an Operator post a Hold into a SoftClosed Period?**

High · Decided · Holds, permissions, API

**Decision** — Every partial or final Hold post requires an Open Period for its Effective Date, even for an Operator who is also an Accountant. Creation, Void and expiry remain independent of Periods.

**Trade-off** — Late settlements cannot use the Accountant exception during review. The Hold API needs no additional reason field or authorization path.

**Check** — Exercise the [Hold Period cases](invariants.md#hold-period-cases) across roles and Period states. Verify a rejected Final Post leaves the reservation intact.

Blueprint [F3][f3], [F5][f5], [F12][f12] · Review [ADR-010][10], [ADR-012][12] · Candidate [ADR-018][backlog]

[Back to the order](#suggested-order)

## Corrections and simulations

### Finding #9

**Which External Reference belongs to a Correction?**

High · Decided · Corrections, schema, API

**Decision** — The client supplies distinct External References for the original, Reversal and replacement. Each remains unique within its Tenant and source. Krelis links both new Journals directly to the original so callers can retrieve the history.

**Trade-off** — Clients allocate more identifiers. Duplicate protection survives reversal and retry expiry without a shared case field or naming convention.

**Check** — Exercise the [Correction reference cases](invariants.md#correction-reference-cases). Finding #10 covers the transaction boundary.

Blueprint [F2][f2], [F6][f6] · Review [ADR-014][14] · [ADR-009][9] · Candidate [ADR-023][backlog]

[Back to the order](#suggested-order)

### Finding #10

**Must both parts of a Correction succeed together?**

High · Decided · Corrections, posting, API

**Decision** — Keep standalone Reversals. A Correction uses one command and one retry key to commit both Journals or neither. Apply ordinary replacement rules after the Reversal. Preserve the [distinct references](#finding-9) and return both IDs.

**Trade-off** — Locking all affected Accounts together costs more under contention. It prevents a failed replacement from leaving only a cancellation.

**Check** — Run the [atomic Correction cases](invariants.md#atomic-correction-cases), including failure after the first write and a race against a standalone Reversal.

Blueprint [F2][f2], [F4][f4] · Review [ADR-014][14], [ADR-029][29] · [ADR-009][9] · Candidate [ADR-023][backlog]

[Back to the order](#suggested-order)

### Finding #17

**Who records a loss after Account closure?**

Medium · Decided · Corrections, API

**Decision** — Keep closure permanent. If any original Account is Closed, reject the entire Reversal or Correction with a specific Closed Account error. The caller can submit a separate balanced Journal on eligible Accounts.

**Trade-off** — The consuming application must classify the shortfall and select recovery Accounts. Krelis preserves the original movement and never substitutes Accounts.

**Check** — Exercise the [closed Account recovery cases](invariants.md#closed-account-recovery-cases), including a balanced subset that would conceal omitted Lines.

Blueprint [F2][f2], [F4][f4] · Review [ADR-014][14], [ADR-029][29] · Candidate [ADR-023][backlog]

[Back to the order](#suggested-order)

### Finding #14

**What does a successful dry run promise?**

High · Decided · Posting, API, testing

**Decision** — Simulate the authorized live write path under the same locks. Force deferred checks before success, then roll back. Return projected balances or errors. Keep the key available for live submission. A dry run neither reserves funds nor guarantees later success.

**Trade-off** — Simulations can delay live postings. Rate-limit per Tenant in v1.

**Check** — Exercise the [dry run cases](invariants.md#dry-run-cases), including a deferred rejection and a competing payment after simulation.

Blueprint [Posting pipeline][pipe], [F11][f11] · Review [ADR-006][6] · [ADR-009][9] · Candidate [ADR-023][backlog]

[Back to the order](#suggested-order)

## Events, audit and access

### Finding #13

**Can an event disappear between pages?**

High · Decided · Events, API

**Decision** — Deliver committed events at least once. Use stable Event IDs for duplicate handling and separate Delivery Positions per Tenant. Cursors advance only through complete published ranges.

**Trade-off** — Publication adds latency and coordination. Consumers must handle repeats. Delivery follows publication order, with no promise of commit order.

**Check** — Exercise the [event delivery cases](invariants.md#event-delivery-cases) for late commits, rollback, concurrent publication, restart and Tenant isolation.

Blueprint [Event flow][events], [F7][f7] · [ADR-019][19]

[Back to the order](#suggested-order)

### Finding #18

**Which audit evidence must survive failure?**

Medium · Decided · Audit, schema, permissions, sign-in and posting

**Decision** — [ADR-021](adr/0021-audit-evidence.md) requires evidence before granting sign-in access and atomic evidence for listed changes. Compromised key revocation and emergency TenantAdmin suspension can commit with pending evidence. Reconcile once per operation.

Save security rejections separately so they survive rollback. Exclude routine validation failures alone. Route unattributed authentication failures to the restricted platform history. Deny access through outages, bound retries per attempt and alert on exhaustion.

Serialize each Tenant chain and the platform chain independently. Use the [versioned SHA-256 field order](adr/0021-audit-evidence.md#audit-record-format). The audit specification defines the exact byte encoding and publishes verification examples.

**Trade-off** — A single history per Tenant is easier to verify but can slow frequent writes. V1 accepts possible loss of rejection evidence during outages. [Revisit the entire finding after v1](adr/0021-audit-evidence.md#review-after-v1), prioritizing independent durable storage for security events.

**Check** — Run two audited actions together and verify one continuous history. Roll back a protected change and verify there is no success record. Check that a required rejection record survives once.

Blueprint [Invariants][rules], [F12][f12] · [ADR-015][15] · [ADR-021](adr/0021-audit-evidence.md)

[Back to the order](#suggested-order)

### Finding #19

**Who needs a second sign-in factor?**

Medium · Decided · Sign-in, permissions, console

**Decided** — [ADR-016](adr/0016-human-sign-in.md) requires a passkey or password plus TOTP for every human role, including Auditors. Service API keys remain separate.

**Recovery** — [Password and a saved code](adr/0016-human-sign-in.md#recovery-with-a-saved-code) allow replacement enrollment only. Consume the code immediately. Verify the replacement, revoke prior sessions, audit recovery and notify the owner.

**Assisted recovery** — [A different TenantAdmin](adr/0016-human-sign-in.md#tenantadmin-assisted-recovery) in the same Tenant must reauthenticate before approving the user’s request for restricted replacement enrollment. Require user verification, revoke prior sessions, audit every action and notify the owner.

**Administrator coverage** — [Require two active TenantAdmins](adr/0016-human-sign-in.md#minimum-tenantadmin-coverage) with independent credentials before onboarding completes. Block demotion or removal below two. V1 excludes platform-assisted recovery.

**Emergency suspension** — [Suspend a compromised peer](adr/0016-human-sign-in.md#emergency-suspension) after reauthentication with an audited reason. Revoke sessions immediately and notify both administrators. One active administrator may remain temporarily and enroll a replacement.

**Audit outage** — Commit [pending evidence](adr/0021-audit-evidence.md#emergency-suspension-evidence) with the suspension and reconcile exactly once. Enforce the suspension immediately.

**Identity verification** — The Tenant verifies identity. Require [audited attestation](adr/0016-human-sign-in.md#identity-verification) before granting single-use, time-limited recovery access. Keep identity documents and sensitive personal information out of Krelis.

**Authorization lifetime** — [Redeem once before 15 minutes elapse from approval](adr/0016-human-sign-in.md#authorization-lifetime). Reissue requires fresh authentication and attestation and replaces outstanding grants for that user within the Tenant.

**Matching** — [Enter the reference supplied during verification](adr/0016-human-sign-in.md#mandatory-request-matching), confirm the displayed user and Tenant, and audit the exact reference approved.

**Delivery** — Only the [originating browser session](adr/0016-human-sign-in.md#browser-bound-recovery) can redeem approval for its specific request. The displayed reference grants no access.

**Passkeys** — [Multiple passkeys](adr/0016-human-sign-in.md#passkey-only-recovery) are optional. Recommend a backup and explain assisted recovery after total passkey loss. Issue recovery codes only at password plus TOTP enrollment, even when passkeys are also present. Password removal permanently invalidates outstanding codes.

**Routine credential changes** — [Preserve a complete sign-in method](adr/0016-human-sign-in.md#routine-credential-changes). Verify a replacement before removing the last usable method. Recovery codes do not count.

**Reauthentication** — [Authenticate afresh for each sensitive change](adr/0016-human-sign-in.md#reauthentication-for-each-change) with an existing method. No reusable grace period applies. Listing registered methods requires no additional challenge.

**Session renewal** — [Revoke all prior sessions immediately](adr/0016-human-sign-in.md#session-renewal-after-routine-changes) after successful routine sensitive changes. Renew only the browser that reauthenticated and completed the change.

**Notifications** — [Restricted outbox events](adr/0019-event-delivery.md#restricted-security-notifications) carry opaque recipient references to the Tenant’s notification service. During [downstream outages](adr/0019-event-delivery.md#notification-outages), committed actions stay effective. Krelis supports resumption within retention. The Tenant monitors consumption and delivery, retries and escalates failures.

**Initial enrollment** — [Ordinary users](adr/0016-human-sign-in.md#initial-enrollment-for-ordinary-users) start a browser request. A same-Tenant administrator verifies identity, reauthenticates and confirms the match. Approval is single-use and expires after 15 minutes. Activate with audit evidence only after verification of a complete sign-in method.

**First two TenantAdmins** — [One-time platform provisioning](adr/0016-human-sign-in.md#initial-tenant-onboarding) covers verification of the organization and two designated administrators. Keep the Tenant pending until both enroll independently. Activation records evidence and permanently ends that authority. No platform recovery or financial access.

**Trade-off** — Uniform requirements reduce policy gaps. They add enrollment and recovery work even for read-only users.

**Check** — Check each human role against the same sign-in table. Include a recovery attempt and an existing session after credentials change. Verify that the machine path follows its own policy.

Blueprint [Trust boundaries][trust], [F12][f12] · [ADR-016](adr/0016-human-sign-in.md) · Candidates [ADR-017][backlog], [ADR-018][backlog]

[Back to the order](#suggested-order)

## Final source check

### Finding #20

**Can each spec find every decision it depends on?**

Medium · Decided · All specs

**Decided** — Check the [manifest][manifest] against the [decision register][backlog] before generating a spec. Cite every applicable Accepted ADR. Proposed, Superseded and Deferred decisions cannot supply required rules. A missing or unresolved dependency blocks the affected spec. Surface conflicts and continue independent work. See the [workflow](agents/workflow.md#specification-dependencies).

**Failure example** — Omitting [ADR-010][10] from the schema sources could lead to a unique constraint allowing only one Journal per Hold. Require a second partial post to succeed.

**Decided for v1.5** — [F8][f8] assigns each unmatched line to exactly one bucket. Recent covers 0–7 days, Outstanding covers 8–29 days and Long outstanding covers 30+ days. See the [boundary cases](invariants.md#reconciliation-aging-cases).

**Trade-off** — More links and statuses need upkeep. They prevent agents from silently choosing policy and let unrelated specs proceed while a decision is open.

**Check** — Trace each affected rule from the spec to an accepted source. Spot-check mixed currencies, stale reopening, expired Holds and failed Corrections. For v1.5, classify days 29, 30 and 31 exactly once each.

| Manifest row | Verify at least these sources |
| --- | --- |
| Schema | [010][10], [011][11], [014][14], [029][29] |
| Posting pipeline | [004][4], [005][5], [006][6], [010][10], [011][11], [029][29] |
| Hold lifecycle | [005][5], [011][11], [012][12], [029][29] |
| Events and outbox | [008][8], [009][9] |
| Testing | All written domain ADRs plus any new decisions that add checks |

Blueprint [Spec manifest][manifest], [ADR backlog][backlog], [F8][f8] · Review [ADR-010][10], [ADR-011][11], [ADR-012][12], [ADR-014][14], [ADR-029][29] · No new ADR proposed

[Back to the order](#suggested-order)

[4]: adr/0004-money-as-integer-minor-units.md
[5]: adr/0005-lines-as-positive-amount-plus-direction.md
[6]: adr/0006-balance-enforced-in-domain-and-database.md
[7]: adr/0007-balance-storage.md
[9]: adr/0009-posting-retries.md
[8]: adr/0008-account-lock-order.md
[10]: adr/0010-holds-with-multiple-partial-posts.md
[11]: adr/0011-one-currency-per-posting-account-and-journal.md
[12]: adr/0012-posted-time-effective-date-and-periods.md
[13]: adr/0013-posted-journals-are-immutable.md
[14]: adr/0014-corrections-by-full-reversal.md
[15]: adr/0015-tenant-isolation.md
[19]: adr/0019-event-delivery.md
[29]: adr/0029-account-structure-and-lifecycle.md
[bp]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md
[backlog]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#candidate-adr-backlog
[rules]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#domain-and-invariant-glossary
[events]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#event-flow
[pipe]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#posting-pipeline
[tenant]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#tenant-isolation
[trust]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#trust-boundaries
[f1]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f1-posting-engine-v1
[f2]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f2-reversals-and-corrections-v1
[f3]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f3-holds-with-multiple-partial-posts-v1
[f6]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f6-external-references-and-metadata-v1-schemas-in-v15
[f8]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f8-reconciliation-v15-split-matching-in-v2
[f11]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f11-developer-ergonomics-v1
[f12]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15
[retention]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#risks-and-open-items
[f4]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f4-accounts-and-lifecycle-v1-flags-extended-in-v15
[f5]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f5-accounting-periods-and-close-v1-roll-ups-in-v15
[f7]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15
[f13]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f13-console-views
[manifest]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#spec-generation-manifest
