# Temporary specification inputs

These are the former blueprint feature and architecture notes. They include proposed details alongside summaries of accepted rules. Moving text grants no approval. Follow the [migration steps](../agents/workflow.md#controlled-requirement-migration) and the [manifest](README.md) before using it. Check the [decision register](../adr/README.md) and [invariants](../invariants.md) for authoritative sources.

## Inputs by specification

Each feature appears once below. Use only the relevant clauses for the named specification and release. The API contract also owns the shared endpoint conventions at the start of the notes.

| Specification | Review for | Source notes |
| --- | --- | --- |
| `domain-model-spec.md` | Domain rules, amounts and states | [F1](#f1-posting-engine-v1), [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F9](#f9-fx-and-multi-currency-v15-revaluation-in-v2), [Module map](#module-map), [Domain and storage](#domain-and-storage) |
| `schema-spec.md` | Storage, relationships and constraints | [F1](#f1-posting-engine-v1), [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F6](#f6-external-references-and-metadata-v1-schemas-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Module map](#module-map), [Trust boundaries](#trust-boundaries), [Tenant isolation](#tenant-isolation), [Domain and storage](#domain-and-storage), [Operational checks](#operational-checks) |
| `posting-pipeline-spec.md` | Posting, locking, retry and simulation | [F1](#f1-posting-engine-v1), [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F6](#f6-external-references-and-metadata-v1-schemas-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F11](#f11-developer-ergonomics-v1), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Trust boundaries](#trust-boundaries), [Tenant isolation](#tenant-isolation), [Posting pipeline](#posting-pipeline), [Event flow](#event-flow), [Domain and storage](#domain-and-storage) |
| `holds-lifecycle-spec.md` | Reservations, settlement and expiry | [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [Tenant isolation](#tenant-isolation), [Posting pipeline](#posting-pipeline) |
| `authn-spec.md` | Enrollment, recovery, sessions and keys | [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Module map](#module-map), [Trust boundaries](#trust-boundaries) |
| `authz-policy-spec.md` | Permissions, Tenant boundaries and approval | [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F11](#f11-developer-ergonomics-v1), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Trust boundaries](#trust-boundaries), [Tenant isolation](#tenant-isolation) |
| `api-contract-spec.md` | Shared endpoint conventions, requests and errors | [F1](#f1-posting-engine-v1), [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F6](#f6-external-references-and-metadata-v1-schemas-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F11](#f11-developer-ergonomics-v1), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Module map](#module-map), [Trust boundaries](#trust-boundaries), [Posting pipeline](#posting-pipeline), [Event flow](#event-flow), [Contract and reporting](#contract-and-reporting) |
| `events-outbox-spec.md` | Publication, balances and notifications | [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Module map](#module-map), [Posting pipeline](#posting-pipeline), [Event flow](#event-flow) |
| `audit-observability-spec.md` | Audit records, redaction and metrics | [F2](#f2-reversals-and-corrections-v1), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F11](#f11-developer-ergonomics-v1), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [Module map](#module-map), [Trust boundaries](#trust-boundaries), [Event flow](#event-flow), [Operational checks](#operational-checks) |
| `testing-spec.md` | Cross-feature evidence and fixtures | [F1](#f1-posting-engine-v1), [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F6](#f6-external-references-and-metadata-v1-schemas-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F9](#f9-fx-and-multi-currency-v15-revaluation-in-v2), [F11](#f11-developer-ergonomics-v1), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [F13](#f13-console-views), [Module map](#module-map), [Trust boundaries](#trust-boundaries), [Tenant isolation](#tenant-isolation), [Posting pipeline](#posting-pipeline), [Event flow](#event-flow), [Domain and storage](#domain-and-storage), [Contract and reporting](#contract-and-reporting), [Operational checks](#operational-checks) |
| `ui-console-spec.md` | Sign-in, navigation and five views | [F1](#f1-posting-engine-v1), [F2](#f2-reversals-and-corrections-v1), [F3](#f3-holds-with-multiple-partial-posts-v1), [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F11](#f11-developer-ergonomics-v1), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [F13](#f13-console-views), [Module map](#module-map), [Trust boundaries](#trust-boundaries), [Contract and reporting](#contract-and-reporting) |
| `hardening-v1_5-spec.md` | Later-tier inputs only, with v2 work deferred | [F4](#f4-accounts-and-lifecycle-v1-flags-extended-in-v15), [F5](#f5-accounting-periods-and-close-v1-roll-ups-in-v15), [F6](#f6-external-references-and-metadata-v1-schemas-in-v15), [F7](#f7-events-outbox-and-point-in-time-reads-v1-webhooks-in-v15), [F8](#f8-reconciliation-v15-split-matching-in-v2), [F9](#f9-fx-and-multi-currency-v15-revaluation-in-v2), [F10](#f10-exports-and-evidence-v15), [F12](#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15), [F13](#f13-console-views), [Trust boundaries](#trust-boundaries), [Posting pipeline](#posting-pipeline), [Event flow](#event-flow), [Operational checks](#operational-checks) |

## Feature notes

Each feature lists its rules, data, API surface and tier. Endpoints are under `/v1`; errors are RFC 9457 ProblemDetails with a stable `code`.

### F1 Posting engine (v1)

- **Journal validation** — Apply the [Journal validation cases](../invariants.md#journal-validation-cases) independently in C# and PostgreSQL to every new Journal, including Hold posts, Reversals and replacements.
- **Write access** — Submit each complete Journal through the posting function, including Hold posts. Never append Lines to a posted Journal (ADR-013).
- **Rules for ordinary Journals:** 2 to 100 lines; amounts `> 0`; all lines in a journal share one currency; non-frozen, non-closed posting accounts only; balanced per currency; idempotency key required.
- **Data:** `journals` (id, tenant\_id, idempotency\_key, source, external\_ref, effective\_date, posted\_at, reverses\_journal\_id, replaces\_journal\_id, metadata jsonb); `journal_lines` (journal\_id, account\_id, direction, amount, currency, signed\_amount generated); `account_balances` (account\_id, posted, pending\_debits, pending\_credits, version).
- **API:** `POST /journals`, `POST /journals?dryRun=true`, `GET /journals/{id}`, `GET /journals?account=&from=&to=`.
- **Concurrency:** under `READ COMMITTED`, take `FOR SHARE` on the tenant before ordered `FOR UPDATE` locks on balances. A financial row lock timeout returns 503 with `Retry-After`.

### F2 Reversals and corrections (v1)

- **Write access** — Post each Reversal and replacement Journal through the same function as F1. Preserve the original and all its Lines.
- **Rules:** full reversal only; at most one reversal per original journal; a reversal cannot be reversed; the reversal’s effective date is the original’s if that period is `Open`, otherwise the first day of the earliest `Open` period after it; balance rules are skipped, so a reversal can overdraw an account; refused if any account is closed; a reason is required and audited.
- **Recovery after closure.** If any original Account is Closed, reject the entire Reversal or Correction with a specific Closed Account error. Preserve all Lines and balances. The caller classifies the shortfall and may submit a separate balanced Journal through F1 on eligible Accounts. Krelis never reopens or substitutes Accounts. See [ADR-014](../adr/0014-corrections-by-full-reversal.md#recovery-after-account-closure).
- **Atomic Correction.** Require an Accountant with an audited reason and permission to post the replacement. Use the Reversal rules above, then apply ordinary posting rules to the replacement using its caller-supplied Effective Date and the balances after the Reversal. Commit both Journals or neither. See [ADR-014](../adr/0014-corrections-by-full-reversal.md#atomic-corrections).
- **References.** The client supplies distinct External References for the original, Reversal and replacement. Link the Reversal and replacement separately to the original Journal within the same Tenant. Preserve the original. See [ADR-014](../adr/0014-corrections-by-full-reversal.md#external-references-and-correction-history).
- **API.** `POST /journals/{id}/reversal` requires a reason and the caller’s External Reference for the Reversal. `POST /journals/{id}/correction` takes one Idempotency Key, the reason, the Reversal reference and the replacement instruction with its own reference. Return both new Journal IDs and replay both on an identical protected retry. Expose both related Journal IDs from the original when present.

### F3 Holds with multiple partial posts (v1)

- **Lifecycle.** A hold starts `Pending`. A post that leaves a Reserved Remainder moves it to `PartiallyPosted` or keeps it there. A Final Post or a post consuming the entire Reserved Remainder ends it as `Posted`. Void and expiry end either active state as `Voided` or `Expired`.
- **Eligibility.** Reject a Hold if neither Account would decrease on its Normal Side. Reserve the full remainder on every decreasing Account, with one shared posting limit. Never count a future increase as available. Scheduling belongs to the calling application. See [ADR-010](../adr/0010-holds-with-multiple-partial-posts.md).
- **Guarantee.** Fix the Original Hold Amount at creation for two Posting Accounts, one to debit and one to credit. Check the balance rule only at creation. Creation, Void and expiry require no Period check. Each partial or final post requires an Open Period for its Effective Date, even for callers with both Operator and Accountant permissions. A freeze on either Account blocks posting.
- **Posting.** Under lock on the hold and affected balances, require a positive amount no greater than the Reserved Remainder (Original Hold Amount minus Cumulative Amount Posted). Commit each linked Journal, Cumulative Amount Posted, balance changes and outbox event together, including repeated partial posts. Every other transition also writes an outbox event. Reversing a journal never replenishes or reopens the hold.
- **Release.** A Final Post, Void or expiry releases only the unused Reserved Remainder. Prior journals stand. The required TTL is at most 30 days from creation and never extends. Use [one database instant per decision](../adr/0010-holds-with-multiple-partial-posts.md#expiry-decision), after any required locks. At or after the deadline the remainder stops counting against availability, the Hold stops blocking closure and Hold posts are refused, even before the sweeper records `Expired` with `actor = system`.
- **API.** `POST /holds`, `POST /holds/{id}/post` (`amount`, `effectiveDate`, `isFinal`), `POST /holds/{id}/void`, `GET /holds?state=`.

### F4 Accounts and lifecycle (v1, flags extended in v1.5)

- **Account Type:** Asset, Liability, Equity, Revenue or Expense, each with a Normal Side. In the tree defined by `parent_id`, each child has its parent’s Account Type. Account Kind is fixed at creation. Posting Accounts accept Lines in one currency. Summary Accounts have no currency and report one total per currency.
- **Balance Rule:** `None`, `NoOverdraft` or `OverdraftLimit(n)`, checked against available balance under lock, only when the Net Effect of a Journal or a new Hold lowers it. Require a strictly positive limit in Minor Units. Reject zero and negative limits. Use `NoOverdraft` for a zero floor. A TenantAdmin may set a floor above current availability. Audit the change and allow gradual recovery or zero Net Effect. See [ADR-029](../adr/0029-account-structure-and-lifecycle.md#balance-rule-changes).
- **Flags:** v1 `Frozen` (posting accounts only; blocks ordinary Journals, new Holds and posting of existing Holds; reversals, voids and expiry allowed) and `Closed` (terminal; needs zero Posted Balance and no Active Holds (unexpired `Pending` or `PartiallyPosted` Holds) on either side, or for a summary account, all children closed). v1.5 adds `DebitOnly`, `CreditOnly` and effective-dated re-parenting.
- **API:** `POST /accounts`, `GET /accounts/tree`, `POST /accounts/{id}/freeze`, `/unfreeze`, `/close`.

### F5 Accounting periods and close (v1, roll-ups in v1.5)

- **States:** `Open` (any caller authorized to post), `SoftClosed` (ordinary Journals require an Accountant and a reason, Hold installments prohibited), `Locked` (no postings). Reopening a locked period needs TenantAdmin in v1 and maker-checker in v1.5.
- **First Period.** At book setup the Tenant chooses its earliest calendar month, fixed in v1. Reject earlier Effective Dates even for imports. Apply closing and reopening from this boundary, including months without rows. See [ADR-012](../adr/0012-posted-time-effective-date-and-periods.md#first-period).
- **Rules:** a Period is a calendar month. Within the book it defaults to `Open` unless covered by a close. Backdating requires an eligible Period. Reject future Effective Dates in the Tenant’s time zone (default UTC). Only ended months can be closed. Closing a month closes every earlier one at least as far. Reopening requires explicit acknowledgment of the target and every later month that must change to Open. Validate the exact months, expected states and expected versions under the tenant lock and reopen them atomically. On mismatch, return the current requirements for review without changing any months.
- **Period versions.** Increment each affected month’s version once per committed state change, including indirect changes. Preserve versions across reopening. Journal postings leave versions unchanged. See [ADR-012](../adr/0012-posted-time-effective-date-and-periods.md#period-state-versions).
- **Coordination (ADR-012).** Soft close, lock and reopen take `FOR UPDATE` on the same tenant row that postings lock `FOR SHARE`. Under `READ COMMITTED`, read current periods in a separate statement after acquiring the lock, then validate and write before releasing it at commit or rollback. This works even for months without stored rows. Postings can share the lock, but period changes and postings must wait for each other.
- **v1.5:** period-end hooks post closing Journals that move Revenue and Expense into Retained Earnings.
- **API:** `GET /periods`, `POST /periods/{id}/soft-close`, `/lock`, `/reopen`. Return each month’s state and version in the Period listing. For reopen, the path identifies the earliest month and the request body lists each affected month with its expected state and version.

### F6 External references and metadata (v1, schemas in v1.5)

- **Rules:** `(tenant_id, source, external_ref)` unique; reuse for a new instruction returns 409 with the existing Journal ID, even after reversal or retry expiry. A protected identical retry replays the original success under ADR-009. The [opaque reference policy](../adr/0022-opaque-references.md) applies to external references, free-form JSONB metadata and reasons. Callers must exclude personal details, including in nested fields.
- **v1.5:** per-tenant JSON Schema per `source` validates dimensions and rejects fields flagged as PII.
- **API:** `GET /journals?source=&externalRef=`.

### F7 Events, outbox and point-in-time reads (v1, webhooks in v1.5)

- **Restricted events.** [Security notifications](../adr/0019-event-delivery.md#restricted-security-notifications) use the transactional outbox and require permission separate from financial event access. Include the Event ID, action, occurrence timestamp and opaque recipient references.

- **Events.** `GET /events?after={cursor}&limit=` returns at-least-once delivery in Tenant publication order. The Cursor advances only through the returned page. Consumers save progress after processing and handle repeats by Event ID. Within retention, resuming must never skip a committed event. Publication order does not guarantee commit order.
- **Balances.** `GET /accounts/{id}/balance?asOf=&basis=posted|effective`.
- **v1.5:** webhook subscriptions with HMAC-signed payloads, exponential backoff, a dead-letter queue and a replay endpoint.

### F8 Reconciliation (v1.5, split matching in v2)

- **Staging:** statement files land as immutable `statement_lines` with a file hash; re-importing the same file is a no-op.
- **Matching:** exact (amount, date window, reference), then fee-tolerant (±N minor units with the difference posted to a configured fee account).
- **Exceptions.** Unmatched lines go to a queue. Assign each unmatched line to exactly one [aging bucket](../invariants.md#reconciliation-aging-cases) by age in days. Recent covers 0–7 days, Outstanding covers 8–29 days and Long outstanding covers 30+ days.
- **v2:** split matching, one statement line to many journals.

### F9 FX and multi-currency (v1.5, revaluation in v2)

- **v1:** one currency per Posting Account and per Journal, permanently; mixed-currency journals rejected.
- **v1.5:** `POST /fx-conversions` posts two balanced journals, one per currency, through FX clearing accounts. They are linked and carry a rate snapshot (rate, source, timestamp) supplied by the caller. The ledger never fetches rates.
- **v2:** unrealized revaluation runs and realized gain/loss lines.

### F10 Exports and evidence (v1.5)

- Trial balance and account statements as of a date, as CSV and JSON. Aggregate exactly per currency, even beyond the stored balance range. Return all JSON report totals as decimal integer strings in Minor Units with currency (ADR-004).
- Each export includes a manifest with SHA-256 per file and the audit hash-chain head at export time, so a third party can verify it.
- Retention: financial records are kept 7+ years. Opaque references may remain linkable to people. Assess retention and erasure requirements separately.

### F11 Developer ergonomics (v1)

- **Dry run.** Rate-limit `POST /journals?dryRun=true` per Tenant in v1. Use the live authorization, locks, financial checks and database writes, including deferred validation. Return before and projected after balances on success or applicable errors on failure. Roll back all writes, including posting events and retry records. The key remains available for live submission. A successful simulation reserves no funds and cannot guarantee future success.
- **Posting retries.** Retain committed successes for seven days from commit for every Tenant. Replay never extends the window. Clients retain keys, decide whether to retry rejected instructions and reconcile uncertain payments before resubmitting after expiry.
- **Idempotency introspection:** Only within the authorized Tenant and Client, `GET /idempotency/{key}` returns status, request hash and the stored response.
- **Fixtures:** funding draw with fee split, chargeback reversal, hold with partial post and expiry, and a hot-account concurrency burst.

### F12 Authentication, authorization and maker-checker (v1, approvals in v1.5)

- **People:** ASP.NET Core Identity in the API host. Every human role uses [a passkey (WebAuthn) or a password plus TOTP](../adr/0016-human-sign-in.md). SMS is excluded. Lock out after repeated failures. Sessions are `HttpOnly` cookies with a short sliding lifetime; changing the security stamp revokes them.
- **Initial enrollment.** For [ordinary users](../adr/0016-human-sign-in.md#initial-enrollment-for-ordinary-users), a same-Tenant administrator verifies identity, reauthenticates and approves the matched browser request. Only the originating session can redeem approval once within 15 minutes. Verify a passkey or password plus TOTP before activating the account with its audit evidence.
- **Routine credential changes.** Require [fresh authentication for each sensitive change](../adr/0016-human-sign-in.md#reauthentication-for-each-change) using an existing passkey or password plus TOTP. No grace period applies. Listing registered methods needs no new challenge. Preserve [one complete, verified sign-in method](../adr/0016-human-sign-in.md#routine-credential-changes) even during concurrent changes. Verify a replacement before removing the last usable method. Recovery codes do not count.
- **Session renewal.** After every successful routine sensitive credential change, [invalidate all prior sessions immediately](../adr/0016-human-sign-in.md#session-renewal-after-routine-changes) on every node. Only the reauthenticated browser that completed the change receives a fresh session. Recovery and emergency suspension follow their own rules.
- **Passkeys.** Users may register [multiple passkeys without a password](../adr/0016-human-sign-in.md#passkey-only-recovery). Any remaining passkey permits normal sign-in. For passkey-only users, the console recommends a backup passkey and explains that total passkey loss requires TenantAdmin-assisted recovery.
- **Saved-code recovery.** [ADR-016](../adr/0016-human-sign-in.md#recovery-with-a-saved-code) requires a password and a single-use code. Issue codes only at password plus TOTP enrollment, including when passkeys are also registered. Store only hashes and invalidate all outstanding codes on password removal. Consume a valid code on verification of the pair and require a verified replacement authenticator before normal access. Revoke existing sessions, audit completion and notify the owner.
- **Security notifications.** [ADR-016](../adr/0016-human-sign-in.md#security-notifications) targets the owner after recovery and both administrators on emergency suspension. Krelis [retains events and supports resumption within retention](../adr/0019-event-delivery.md#notification-outages). The Tenant resolves opaque references, monitors consumption and delivery, retries and escalates failures. Downstream outages never reverse committed actions. V1 has no final delivery acknowledgment.
- **Tenant onboarding.** An authorized [platform operator](../adr/0016-human-sign-in.md#initial-tenant-onboarding) verifies the organization and its first two designated administrators before creation of a pending Tenant. Each administrator independently enrolls and verifies credentials in their own browser session. Activate with audit evidence and permanently expire that Tenant’s provisioning authority. It grants no financial access, credential selection or recovery powers. Require [two active TenantAdmins](../adr/0016-human-sign-in.md#minimum-tenantadmin-coverage) with independent credentials before completion. Reject demotion or removal below two. V1 excludes platform-assisted recovery, leaving simultaneous lockout a risk.
- **Emergency suspension.** A freshly authenticated TenantAdmin can [suspend a compromised peer](../adr/0016-human-sign-in.md#emergency-suspension) with an audited reason, immediately revoking the target’s sessions and notifying both administrators. One active administrator may remain temporarily and enroll a replacement. If the audit append fails, commit [pending evidence](../adr/0021-audit-evidence.md#deferred-audit-evidence) with the suspension and reconcile once per suspension ID.
- **Assisted recovery.** After self-service options are exhausted, the user starts a [browser-bound request](../adr/0016-human-sign-in.md#browser-bound-recovery). A different TenantAdmin in the same Tenant must reauthenticate and approve that specific request. The administrator must [enter the reference communicated by the user](../adr/0016-human-sign-in.md#mandatory-request-matching) and explicitly confirm the displayed user and Tenant before approval. Audit the approved reference. The reference alone grants no access. Only the originating session can redeem approval for restricted replacement enrollment. Require the user to verify the replacement, revoke prior sessions, audit every action and notify the owner. Self-approval is forbidden.
- **Identity verification.** The Tenant verifies the requester under its internal procedures. Require [audited administrator attestation](../adr/0016-human-sign-in.md#identity-verification) before issuing a [single-use authorization valid for 15 minutes from approval](../adr/0016-human-sign-in.md#authorization-lifetime). Reissue requires fresh authentication and attestation and invalidates prior outstanding grants for that user in the Tenant. Retain no identity documents or sensitive personal information.
- **Machines:** prefixed API keys, `lk_{env}_{keyId}_{secret}` with a 256-bit random secret, shown once. Stored as SHA-256 (fast hashing is correct for high-entropy keys); compared with `CryptographicOperations.FixedTimeEquals`. Keys carry tenant, scopes, expiry and last-used time; rotation allows an overlap window. Both credentials identify the same Client throughout rotation. The prefix lets secret scanners spot leaked keys.
- **Key cache:** validated keys are cached in HybridCache with a 30-second local expiry. Invalidation does not reach other servers’ in-memory caches, so revocation takes effect within that window on every node. This is a stated revocation guarantee, not a hidden gap.
- **Embedders (v1.5):** JWT bearer validation for any configured OIDC issuer, mapping its claims to the same tenant and roles.
- **Roles:** TenantAdmin (accounts, users, periods, API keys), Accountant (manual journals, reversals), Operator (Holds, installments in Open Periods only), Auditor (read-only, redacted), Service (posting API through API key scopes).
- **Authorization:** [ADR-018](../adr/0018-authorization-model.md) denies access by default. ASP.NET Core policy handlers check roles, applicable scopes and resource context. Derive the Tenant only from the authenticated principal and retain database row-level security.
- **Audit.** [ADR-021](../adr/0021-audit-evidence.md#successful-actions-in-v1) requires redacted evidence before granting sign-in access and in the same transaction as Tenant activation, ordinary enrollment activation, completed saved-code recovery, each successful assisted recovery action, API key creation or routine revocation, role and Period changes, Account freezes and unfreezes, Balance Rule changes, Reversals and Corrections. Ordinary Journal postings and Hold operations need no separate success entry. Save [security rejections](../adr/0021-audit-evidence.md#rejected-attempts) separately so they survive rollback.
- **Platform security history.** Record authentication failures without a trusted Tenant only in a separate append-only, redacted, tamper-evident history readable only by authorized platform security personnel. See [ADR-021](../adr/0021-audit-evidence.md#audit-scopes).
- **Compromised API keys.** An authorized revocation proceeds if the normal audit append fails. The 30-second enforcement window still applies. Commit pending evidence alongside the revocation. A worker reconciles it once per revocation ID after recovery. See [ADR-021](../adr/0021-audit-evidence.md).
- **Maker-checker (v1.5):** a policy marks commands that need approval (manual journals over a threshold, reversals, freezes, period reopen). They are stored unchanged as `PendingApproval` and executed on approval by a different user.
- **Metrics:** `auth.failures`, `auth.lockouts`, `auth.mfa_challenges`, `auth.api_key_rejections`, plus ledger metrics `ledger.postings`, `ledger.lock_wait_ms`, `ledger.idempotent_replays`, `ledger.balance_drift`.
- **Passkey screens:** no React template exists for Identity passkeys (the built-in screens ship only in the Blazor template). The console builds sign-in, passkey management and TOTP enrollment from shadcn/ui primitives, with `@simplewebauthn/browser` for the browser ceremony.

### F13 Console views

- **Look:** dark-first, editorial; `tabular-nums` on every amount; one shared minor-unit formatter; hairline borders; Geist or Inter. Stack: React 19, Vite, TypeScript strict, Tailwind v4, TanStack Query and Router, shadcn/ui on Radix.
- **v1 views:** Auth and MFA gate with a clearly bounded demo tenant/role switcher; Ledger Health + Trial Balance (tie-out status, drift check, as-of picker); chart of accounts tree with roll-ups; Journal Inspector with lineage and a reversal drawer; Sandbox Simulator over dry-run.
- **v1.5 views:** Holds queue; Maker-Checker queue; Audit / Reconciliation diff.

## Architecture notes

### Module map

| Project | Responsibility | Depends on |
| --- | --- | --- |
| `Krelis.Domain` | `Money`, `Journal`, `Hold`, `Account`, `Period`, invariants; no I/O | nothing |
| `Krelis.Application` | Commands and queries in feature folders (`Posting/`, `Holds/`, `Accounts/`, `Periods/`, `Events/`, `Reports/`); command pipeline with idempotency, authorization and approval-policy steps | Domain |
| `Krelis.Infrastructure` | EF Core 10 `DbContext`, migrations, RLS session setup, row locking, Journal posting function, balance trigger, outbox publisher, hold sweeper, replay check, API key store | Application |
| `Krelis.Api` | Minimal API endpoints; ASP.NET Core Identity with passkeys or password plus TOTP and a cookie scheme for the console; an API key scheme for machines; policy authorization; OpenAPI 3.1; ProblemDetails errors; serves the built console in production | Application, Infrastructure |
| `Krelis.Client` | .NET SDK generated from OpenAPI plus API key, idempotency-key and retry helpers | Api contract |
| `Krelis.AppHost` | Aspire orchestration: Postgres, Api, Vite dev server, OTel dashboard | Runtime orchestration only, no service project references |
| `console/` | React 19 + Vite + TypeScript console, TypeScript client generated from OpenAPI 3.1, passkey ceremony through `@simplewebauthn/browser` | Api (same origin) |

Interfaces exist only at real seams: `IClock`, `IOutboxPublisher`, `IApprovalPolicy`. Infrastructure uses [EF Core 10 with targeted SQL](../adr/0003-data-access.md) directly, without a generic repository layer.

### Trust boundaries

1. **Browser → API host.** People sign in with ASP.NET Core Identity: passkey, or password plus TOTP. The [same-origin session](../adr/0017-browser-sessions.md) uses an `HttpOnly`, `Secure`, `SameSite=Strict` cookie. JavaScript receives no access or refresh token. The API serves the built console from the same origin; in development the Vite dev server proxies to it. CSP, HSTS and anti-forgery checks apply here.
2. **Machine client → API host.** Integrators send a Stripe-style API key (`lk_test_…` / `lk_live_…`). The API looks up the key by its embedded ID, compares SHA-256 hashes in constant time, and maps the key’s tenant and scopes to the same claims a person would get. JWT validation for any configured OIDC issuer comes in v1.5, so embedders can bring their own identity provider.
3. **API → PostgreSQL.** Each transaction runs `SET LOCAL app.tenant_id` and the app role sees only its tenant through RLS. The app role can read authorized Journals and Lines and execute the posting function. It cannot write directly to either table or update or delete audit rows. The posting function runs as a dedicated, narrowly privileged owner under `SECURITY DEFINER` and remains subject to Tenant RLS ([ADR-013](../adr/0013-posted-journals-are-immutable.md)). API key lookup happens before the tenant is known, so it runs through a narrow security-definer function rather than bypassing RLS broadly. A separate migration role owns the schema.

### Tenant isolation

- Tenant identity comes only from the authenticated principal, whether a cookie session or an API key. Route values and request bodies never set it.
- Every tenant-owned table has a non-null `tenant_id` and an RLS policy `USING (tenant_id = current_setting('app.tenant_id')::uuid)`.
- Application queries also filter by tenant, so RLS is defence in depth rather than the only filter.
- [ADR-015](../adr/0015-tenant-isolation.md) requires every reference between Tenant-owned records to include the source row’s Tenant ID in a composite foreign key to a unique target pair. Treat foreign targets like missing targets. Verify the [Tenant isolation cases](../invariants.md#tenant-isolation-cases).
- An integration test signs in as tenant A and asserts that every tenant-B endpoint and query returns 404 or zero rows.

### Posting pipeline

The transaction steps apply to every Journal, including Reversals and Hold posts. For a Correction, claim one key, check both dates and lock the union of affected Accounts and balances before either write. Run steps 10 and 11 for each Journal in order, with one posting event per Journal and one stored response for the command. Commit once. Hold all row locks through commit or rollback (ADR-012).

1. Authenticate, resolve tenant and roles, and run the endpoint’s policy.
2. Validate the command shape for the operation. Each resulting Journal must have 2 to 100 Lines, positive amounts, one known currency and only Posting Accounts.
3. Begin a `READ COMMITTED` transaction and set `app.tenant_id` before accessing retry records.
4. Claim the key for this Tenant and authenticated Client before financial work. Wait up to 500 ms for a competing claim, then return retryable 409 if still busy. For an unexpired success, compare operation, target and payload. Replay a match or return 422 on mismatch. After rollback the next claimant may proceed. See [ADR-009](../adr/0009-posting-retries.md).
5. Apply the [financial command approval policy](../adr/0020-command-approval.md). In v1 continue to normal validation without a second approver. In v1.5, if approval is required, store the unchanged command as `PendingApproval` and return 202.
6. Lock the tenant row with `SELECT … FOR SHARE` before reading any period state.
7. In a separate statement, read the first Period and current Period states. Resolve the reversal date when applicable. Reject Effective Dates before the first Period. Check the Period for `effective_date`, the operation, the caller’s permissions and any required reason. Hold installments require Open.
8. Follow [ADR-008](../adr/0008-account-lock-order.md). For a Hold post lock the Hold first after the Tenant. Lock all affected Accounts in ascending Account ID order, then all affected balance rows in ascending Account ID order under `lock_timeout`. Recheck current flags, rules, balances and applicable Hold state under lock.
9. Once all balance locks are held, call `clock_timestamp()` once for `posted_at`. Reuse that instant for every Hold deadline and availability check in this posting. Convert that instant to the tenant’s time zone (default UTC) and reject any `effective_date` later than that calendar date. Avoid `now()` and `CURRENT_TIMESTAMP` because they return the transaction start time.
10. Apply [ADR-004](../adr/0004-money-as-integer-minor-units.md) in C# and PostgreSQL. Use wide exact sums and reject the whole posting if any final stored balance is outside ±9223372036854775807 Minor Units. Build the `Journal` in the domain. Complete the application checks in the eight [Journal validation cases](../invariants.md#journal-validation-cases) and apply the Account flags and Balance Rules for the operation.
11. Call the posting function with the complete new Journal. PostgreSQL independently enforces the same eight rules (ADR-006). The function inserts the Journal and its Lines and updates Posted Balances. Persist the idempotency record and outbox event in the same transaction.
12. For live posting, commit with deferred balance checks per Journal and currency. For a dry run, explicitly run all pending deferred checks after the final write. Roll back on success or failure before returning projected balances or errors. See [ADR-006](../adr/0006-balance-enforced-in-domain-and-database.md#dry-runs).

### Event flow

Each outbox event commits with its change. An `IHostedService` finds committed unpublished events, including late commits, and assigns separate Delivery Positions per Tenant. Publish only complete durable ranges. Keep Event IDs stable across retries and restarts. See [ADR-019](../adr/0019-event-delivery.md).

`AsOf` balance reads sum lines up to a `posted_at` or `effective_date` cutoff, so the stored balance is never needed for history. A journal can commit after a report runs with a `posted_at` before its cutoff. Posted-time reads therefore guarantee neither commit order nor an exact reconstruction of what readers saw at the cutoff.

## Additional specification inputs

These details came from the former blueprint glossary. Confirm each proposal against accepted sources during drafting.

### Domain and storage

- Review currency-checked `Money` arithmetic, a `Direction` enum, a `Reverse()` operation and the absence of update methods on posted aggregates. A Journal is the record, posting is the operation, and a database transaction determines which changes commit together.
- Proposed storage includes `bigint` amounts, `char(3)` currency codes, `account_balances.posted`, a unique index on the original Journal targeted by `reverses_journal_id` and uniqueness on `(tenant_id, source, external_ref)`. Check the [Tenant isolation rules](../adr/0015-tenant-isolation.md) when specifying keys.
- A hot Account participates in many concurrent postings. Exercise the [ordered locks](../adr/0008-account-lock-order.md) under contention and measure the effect of the financial lock timeout.

### Contract and reporting

- Review `direction` and positive `amount` on Lines, no Journal PUT or DELETE operations, and HTTP 422 for an unbalanced Journal or a Locked Period. The insufficient-funds response remains open in the [manifest](README.md#open-dependencies).
- Review `GET /reports/trial-balance?asOf=` over posted Lines. Test that Debits equal Credits separately for every Tenant and currency at the cutoff. Offsetting mismatches across groups must fail even when the combined totals match.

### Operational checks

- Review scheduled Posted Balance replay, a drift alert metric and a health endpoint. Recompute reservations separately from Active Holds.
- Review an insert-only audit table and verification job for Tenant and platform chains. The v1.5 export proposal includes the Tenant chain head.
