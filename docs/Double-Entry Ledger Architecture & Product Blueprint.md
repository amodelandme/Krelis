# Double-Entry Ledger: Architecture & Product Blueprint

Dec 18, 2026 · @Jose Rodriguez-Marrero

## Executive summary

The ledger is a multi-tenant, append-only double-entry service in .NET 10 on PostgreSQL, with a React + Vite console. It guarantees that money cannot be created, lost or double-spent, and that history cannot be edited. Both rules are enforced in domain code and again in the database.

- **Goal order:** portfolio piece first, embeddable second. Clean seams, no stability promise to outside consumers in v1.
- **Shape:** standalone REST service plus a thin .NET client SDK. Library mode (in-process NuGet) is deferred to v2; `Krelis.Domain` stays dependency-free so it can become that package.
- **Budget:** solo, part-time, about 8–10 weeks for Core v1.
- **Positioning:** designed with SOC 2-style controls (audit trail, least privilege, change approval). PCI DSS is out of scope by design because no cardholder data enters the ledger. No PII is stored; only opaque references.
- **License and delivery:** Apache 2.0. Runs locally with one `dotnet run` through .NET Aspire; a recorded walkthrough ships with v1.

### Scope tiers

| Area | Core v1 | Hardening v1.5 | Pluggable v2 |
| --- | --- | --- | --- |
| Posting | Balanced multi-line journals, idempotency keys, dry-run, full reversals, atomic Corrections | — | Sharded hot accounts |
| Holds | Multiple partial posts, final post, void and TTL sweeper | Holds queue UI | — |
| Accounts | Five-type chart of accounts tree, posting and summary accounts, Frozen and Closed flags | DebitOnly / CreditOnly flags, effective-dated re-parenting | — |
| Periods | Open, SoftClosed, Locked states checked on every posting | Closing Journals to Retained Earnings, reopen through maker-checker | — |
| Reconciliation | — | Immutable statement staging, exact and fee-tolerant matching, exception queue, aging buckets | Split matching (one line to N journals) |
| FX | One currency per Posting Account; mixed-currency journals rejected | FX conversion journals with a caller-supplied rate snapshot | Unrealized revaluation, realized gain/loss lines |
| Metadata | `(source, external_ref)` unique per tenant, free-form JSONB | Per-tenant JSON Schema, PII-forbidden fields | — |
| Events | Transactional outbox, cursor API, `AsOf` balance reads | Signed webhooks, retries with backoff, dead-letter queue, replay UI | — |
| Exports | — | Trial balance and statements with SHA-256 manifest and audit hash-chain head | — |
| Auth and controls | ASP.NET Core Identity with passkeys or password plus TOTP on cookie sessions, Stripe-style prefixed API keys, five roles, RLS, hash-chained audit log | Maker-checker approval queue, JWT validation for any configured OIDC issuer | OAuth client credentials via OpenIddict, mTLS clients |
| API | REST minimal APIs, OpenAPI 3.1, .NET SDK, generated TypeScript client | — | gRPC, in-process library mode |
| Console | Auth gate, Ledger Health + Trial Balance, chart of accounts tree, Journal Inspector + reversal drawer, Sandbox Simulator | Holds queue, Maker-Checker queue, Audit / Reconciliation diff | — |
| Operations | Aspire AppHost, OpenTelemetry, GitHub Actions CI with Testcontainers | Hosted demo with ephemeral tenants and nightly reset | — |

### Definition of done for v1

- Every core invariant has a property-based test, and CI passes on GitHub Actions with Testcontainers.
- A published concurrency result: postings per second and p99 latency on one hot account, with zero balance drift.
- README with an architecture diagram, trust boundaries and a 5-minute quickstart.
- ADR-001 onward written, with the v1.5 and v2 backlog listed.
- The five console views polished and shown in a 3-minute demo video.

## Domain and invariant glossary

Each row reads left to right: the rule as an engineer states it, the brokerage or funding situation it matches, and where the system enforces it. Use the [glossary](../GLOSSARY.md) for domain terms. A Journal is the record, posting is the operation, and a database transaction is the unit of commit or rollback.

| Concept | Engineering invariant | Brokerage / funding analogy | Enforcement (domain · DB · API) |
| --- | --- | --- | --- |
| Money | Amounts are `Int64` minor units plus an ISO 4217 currency code; no floating point anywhere | A wire confirmation says 125000 cents USD, never 1250.0 | `Money` value object with currency-checked arithmetic · `bigint` + `char(3)` columns · symmetric balance range · all JSON amounts and balances as [canonical integer strings](invariants.md#canonical-json-cases) in Minor Units (ADR-004) |
| Journal | Record all 2 to 100 Lines together in one database transaction | One funding draw moving cash to the merchant and fees to the broker | `Journal` aggregate · one DB transaction · `POST /journals` |
| Balanced by construction | Per journal and currency, sum of debits equals sum of credits | The draw ticket ties out: every dollar out lands somewhere | Factory refuses unbalanced lines · deferred constraint trigger checks `SUM(signed_amount) = 0` at commit · 422 on violation |
| Debit / credit and normal side | Each line is a positive amount plus a direction; debit-normal accounts (Assets, Expenses) grow with debits, credit-normal ones (Liabilities, Equity, Revenue) with credits | Merchant payable is a liability, so a draw credits it | `Direction` enum · generated `signed_amount` column, debit positive · API accepts `direction` + `amount > 0` |
| Append-only | A posted Journal keeps its original fields and exact set of Lines. No additions, edits or removals | You never white-out a settlement ticket; you issue a correcting one | No update methods on posted aggregates · app calls the complete Journal posting function with no direct writes to either table (ADR-013) · no PUT or DELETE on journals |
| Reversal | A Reversal mirrors every Line of the original Journal and links to it through `reverses_journal_id`. Each Journal permits at most one Reversal. A Reversal cannot itself be reversed | A Reversal cancels the original draw in the ledger | `Reverse()` domain method · unique index on `reverses_journal_id` · `POST /journals/{id}/reversal` |
| Correction | A full Reversal and replacement Journal that commit together | Reverse an incorrect draw and post the correct amount | F2 · one Idempotency Key for both Journals |
| Posted Balance | Sum of posted Lines on one Posting Account | Total recorded in the operating Account | Stored `account_balances.posted` updated in the same transaction |
| Hold | A fixed amount reserved for one or more posts, with any unused remainder released on final post, void or expiry | A pre-funding hold while underwriting finishes | `Hold` state machine · reserved amounts · `/holds` endpoints |
| Available Balance | From Posted Balance on the Normal Side, subtract the Reserved Remainder of each Active Hold whose post would decrease that Account’s balance. Reversals and posts against existing Holds skip the Balance Rule | Funds promised to a pending settlement cannot be drawn again | Check under row lock · [on-demand reservation sum](adr/0007-balance-storage.md) · 409 / 422 on insufficient funds |
| Idempotency key | Within a Tenant and Client, identify one operation, target and payload for seven days from commit | Recover a lost payment response without posting twice | [ADR-009](adr/0009-posting-retries.md) |
| External Reference | `(source, external_ref)` is unique per tenant | Draw #4471 from the LOS can be posted once | Unique index · 409 with the existing journal ID |
| Posted Time and Effective Date | `posted_at` is an immutable database timestamp and `effective_date` is a business calendar date, never in the future | Booked today, but it belongs to last month’s book | `clock_timestamp()` after balance locks · `effective_date` checked against period state · `AsOf` on either |
| Period | A Journal’s Effective Date must fall in a Period that permits the operation. An earlier month is never more open than a later one | Month-end close at the brokerage | Check operation and permissions · period check under a shared tenant row lock · 422 period locked |
| Tenant | Every Tenant-owned row belongs to exactly one tenant; tenant identity comes only from the authenticated principal | Each broker shop sees only its own book | Policy handlers · `tenant_id` + RLS using `app.tenant_id` · claim mapped by middleware, never read from route or body |
| Hot account | An account touched by most transactions; locks are taken in ascending account ID | The house fee account on every deal | Ordered `SELECT … FOR UPDATE` · `lock_timeout` · v2 sharding ADR |
| Trial Balance | Within each Tenant and currency, total Debits equal total Credits at the selected cutoff | The month-end tie-out sheet | Property tests · query over lines · `GET /reports/trial-balance?asOf=` |
| Replay check | Replaying posted Lines reproduces each stored Posted Balance. Active Holds determine the Reserved Remainders separately | Recounting the drawer at end of day | Scheduled job · drift alert metric · health endpoint |
| Transactional outbox | An event is written in the same transaction as the change it describes | The confirmation slip is printed only if the trade books | Outbox table · background publisher · cursor API |
| Maker-checker | A flagged command runs only after a different user approves it, unchanged | Two signatures on a large disbursement | Command stored as `PendingApproval` · maker ≠ checker check · v1.5 approval endpoints |
| Audit hash chain | Each Tenant or platform entry stores the SHA-256 digest of its [versioned fields in fixed order](adr/0021-audit-evidence.md#audit-record-format), ending with the previous hash | Numbered, bound ledger pages | Insert-only table · verification job · Tenant chain head included in exports |

## System and security architecture

The system is a modular monolith with three trust boundaries: browser to API host, machine client to API host, and API to database. Each boundary re-checks identity and tenant; the database is the last line, not the only one.

*Diagram: Two ways in become one set of claims, and RLS guards the database (system architecture · 3 trust boundaries)*

People arrive with a session cookie and machines with an API key; both become the same tenant and role claims, and only the API host talks to the ledger tables.

### Module map

| Project | Responsibility | Depends on |
| --- | --- | --- |
| `Krelis.Domain` | `Money`, `Journal`, `Hold`, `Account`, `Period`, invariants; no I/O | nothing |
| `Krelis.Application` | Commands and queries in feature folders (`Posting/`, `Holds/`, `Accounts/`, `Periods/`, `Events/`, `Reports/`); command pipeline with idempotency, authorization and approval-policy steps | Domain |
| `Krelis.Infrastructure` | EF Core 10 `DbContext`, migrations, RLS session setup, row locking, Journal posting function, balance trigger, outbox publisher, hold sweeper, replay check, API key store | Application |
| `Krelis.Api` | Minimal API endpoints; ASP.NET Core Identity with passkeys or password plus TOTP and a cookie scheme for the console; an API key scheme for machines; policy authorization; OpenAPI 3.1; ProblemDetails errors; serves the built console in production | Application, Infrastructure |
| `Krelis.Client` | .NET SDK generated from OpenAPI plus API key, idempotency-key and retry helpers | Api contract |
| `Krelis.AppHost` | Aspire orchestration: Postgres, Api, Vite dev server, OTel dashboard | all |
| `console/` | React 19 + Vite + TypeScript console, types generated from OpenAPI, passkey ceremony through `@simplewebauthn/browser` | Api (same origin) |

Interfaces exist only at real seams: `IClock`, `IOutboxPublisher`, `IApprovalPolicy`. EF Core is used directly; there is no generic repository layer.

### Trust boundaries

1. **Browser → API host.** People sign in with ASP.NET Core Identity: passkey, or password plus TOTP. The browser holds only an `HttpOnly`, `Secure`, `SameSite=Strict` session cookie, so no access or refresh token ever exists in JavaScript. The API serves the built console from the same origin; in development the Vite dev server proxies to it. CSP, HSTS and anti-forgery checks apply here.
2. **Machine client → API host.** Integrators send a Stripe-style API key (`lk_test_…` / `lk_live_…`). The API looks up the key by its embedded ID, compares SHA-256 hashes in constant time, and maps the key’s tenant and scopes to the same claims a person would get. JWT validation for any configured OIDC issuer comes in v1.5, so embedders can bring their own identity provider.
3. **API → PostgreSQL.** Each transaction runs `SET LOCAL app.tenant_id` and the app role sees only its tenant through RLS. The app role can read authorized Journals and Lines and execute the posting function. It cannot write directly to either table or update or delete audit rows. The posting function runs as a dedicated, narrowly privileged owner under `SECURITY DEFINER` and remains subject to Tenant RLS ([ADR-013](adr/0013-posted-journals-are-immutable.md)). API key lookup happens before the tenant is known, so it runs through a narrow security-definer function rather than bypassing RLS broadly. A separate migration role owns the schema.

### Tenant isolation

- Tenant identity comes only from the authenticated principal, whether a cookie session or an API key. Route values and request bodies never set it.
- Every tenant-owned table has a non-null `tenant_id` and an RLS policy `USING (tenant_id = current_setting('app.tenant_id')::uuid)`.
- Application queries also filter by tenant, so RLS is defence in depth rather than the only filter.
- [ADR-015](adr/0015-tenant-isolation.md) requires every reference between Tenant-owned records to include the source row’s Tenant ID in a composite foreign key to a unique target pair. Treat foreign targets like missing targets. Verify the [Tenant isolation cases](invariants.md#tenant-isolation-cases).
- An integration test signs in as tenant A and asserts that every tenant-B endpoint and query returns 404 or zero rows.

### Posting pipeline

The transaction steps apply to every Journal, including Reversals and Hold posts. For a Correction, claim one key, check both dates and lock the union of affected Accounts and balances before either write. Run steps 10 and 11 for each Journal in order, with one posting event per Journal and one stored response for the command. Commit once. Hold all row locks through commit or rollback (ADR-012).

1. Authenticate, resolve tenant and roles, and run the endpoint’s policy.
2. Validate the command shape for the operation (F1–F3). Each resulting Journal must have 2 to 100 Lines, positive amounts, one known currency and only Posting Accounts.
3. Begin a `READ COMMITTED` transaction and set `app.tenant_id` before accessing retry records.
4. Claim the key for this Tenant and authenticated Client before financial work. Wait up to 500 ms for a competing claim, then return retryable 409 if still busy. For an unexpired success, compare operation, target and payload. Replay a match or return 422 on mismatch. After rollback the next claimant may proceed. See [ADR-009](adr/0009-posting-retries.md).
5. Apply the approval policy. If the command needs approval (v1.5), store it as `PendingApproval` and return 202.
6. Lock the tenant row with `SELECT … FOR SHARE` before reading any period state.
7. In a separate statement, read the first Period and current Period states. Resolve the reversal date when applicable. Reject Effective Dates before the first Period. Check the Period for `effective_date`, the operation, the caller’s permissions and any required reason. Hold installments require Open.
8. Follow [ADR-008](adr/0008-account-lock-order.md). For a Hold post lock the Hold first after the Tenant. Lock all affected Accounts in ascending Account ID order, then all affected balance rows in ascending Account ID order under `lock_timeout`. Recheck current flags, rules, balances and applicable Hold state under lock.
9. Once all balance locks are held, call `clock_timestamp()` once for `posted_at`. Reuse that instant for every Hold deadline and availability check in this posting. Convert that instant to the tenant’s time zone (default UTC) and reject any `effective_date` later than that calendar date. Avoid `now()` and `CURRENT_TIMESTAMP` because they return the transaction start time.
10. Apply [ADR-004](adr/0004-money-as-integer-minor-units.md) in C# and PostgreSQL. Use wide exact sums and reject the whole posting if any final stored balance is outside ±9223372036854775807 Minor Units. Build the `Journal` in the domain. Complete the application checks in the eight [Journal validation cases](invariants.md#journal-validation-cases) and apply the Account flags and Balance Rules for the operation.
11. Call the posting function with the complete new Journal. PostgreSQL independently enforces the same eight rules (ADR-006). The function inserts the Journal and its Lines and updates Posted Balances. Persist the idempotency record and outbox event in the same transaction.
12. For live posting, commit with deferred balance checks per Journal and currency. For a dry run, explicitly run all pending deferred checks after the final write. Roll back on success or failure before returning projected balances or errors. See [ADR-006](adr/0006-balance-enforced-in-domain-and-database.md#dry-runs).

### Event flow

Each outbox event commits with its change. An `IHostedService` finds committed unpublished events, including late commits, and assigns separate Delivery Positions per Tenant. Publish only complete durable ranges. Keep Event IDs stable across retries and restarts. See [ADR-019](adr/0019-event-delivery.md).

`AsOf` balance reads sum lines up to a `posted_at` or `effective_date` cutoff, so the stored balance is never needed for history. A journal can commit after a report runs with a `posted_at` before its cutoff. Posted-time reads therefore guarantee neither commit order nor an exact reconstruction of what readers saw at the cutoff.

## Feature specs

Each feature lists its rules, data, API surface and tier. Endpoints are under `/v1`; errors are RFC 9457 ProblemDetails with a stable `code`.

### F1 Posting engine (v1)

- **Journal validation** — Apply the [Journal validation cases](invariants.md#journal-validation-cases) independently in C# and PostgreSQL to every new Journal, including Hold posts, Reversals and replacements.
- **Write access** — Submit each complete Journal through the posting function, including Hold posts. Never append Lines to a posted Journal (ADR-013).
- **Rules for ordinary Journals:** 2 to 100 lines; amounts `> 0`; all lines in a journal share one currency; non-frozen, non-closed posting accounts only; balanced per currency; idempotency key required.
- **Data:** `journals` (id, tenant\_id, idempotency\_key, source, external\_ref, effective\_date, posted\_at, reverses\_journal\_id, replaces\_journal\_id, metadata jsonb); `journal_lines` (journal\_id, account\_id, direction, amount, currency, signed\_amount generated); `account_balances` (account\_id, posted, pending\_debits, pending\_credits, version).
- **API:** `POST /journals`, `POST /journals?dryRun=true`, `GET /journals/{id}`, `GET /journals?account=&from=&to=`.
- **Concurrency:** under `READ COMMITTED`, take `FOR SHARE` on the tenant before ordered `FOR UPDATE` locks on balances. A financial row lock timeout returns 503 with `Retry-After`.

### F2 Reversals and corrections (v1)

- **Write access** — Post each Reversal and replacement Journal through the same function as F1. Preserve the original and all its Lines.
- **Rules:** full reversal only; at most one reversal per original journal; a reversal cannot be reversed; the reversal’s effective date is the original’s if that period is `Open`, otherwise the first day of the earliest `Open` period after it; balance rules are skipped, so a reversal can overdraw an account; refused if any account is closed; a reason is required and audited.
- **Recovery after closure.** If any original Account is Closed, reject the entire Reversal or Correction with a specific Closed Account error. Preserve all Lines and balances. The caller classifies the shortfall and may submit a separate balanced Journal through F1 on eligible Accounts. Krelis never reopens or substitutes Accounts. See [ADR-014](adr/0014-corrections-by-full-reversal.md#recovery-after-account-closure).
- **Atomic Correction.** Require an Accountant with an audited reason and permission to post the replacement. Use the Reversal rules above, then apply ordinary posting rules to the replacement using its caller-supplied Effective Date and the balances after the Reversal. Commit both Journals or neither. See [ADR-014](adr/0014-corrections-by-full-reversal.md#atomic-corrections).
- **References.** The client supplies distinct External References for the original, Reversal and replacement. Link the Reversal and replacement separately to the original Journal within the same Tenant. Preserve the original. See [ADR-014](adr/0014-corrections-by-full-reversal.md#external-references-and-correction-history).
- **API.** `POST /journals/{id}/reversal` requires a reason and the caller’s External Reference for the Reversal. `POST /journals/{id}/correction` takes one Idempotency Key, the reason, the Reversal reference and the replacement instruction with its own reference. Return both new Journal IDs and replay both on an identical protected retry. Expose both related Journal IDs from the original when present.

### F3 Holds with multiple partial posts (v1)

- **Lifecycle.** A hold starts `Pending`. A post that leaves a Reserved Remainder moves it to `PartiallyPosted` or keeps it there. A Final Post or a post consuming the entire Reserved Remainder ends it as `Posted`. Void and expiry end either active state as `Voided` or `Expired`.
- **Eligibility.** Reject a Hold if neither Account would decrease on its Normal Side. Reserve the full remainder on every decreasing Account, with one shared posting limit. Never count a future increase as available. Scheduling belongs to the calling application. See [ADR-010](adr/0010-holds-with-multiple-partial-posts.md).
- **Guarantee.** Fix the Original Hold Amount at creation for two Posting Accounts, one to debit and one to credit. Check the balance rule only at creation. Creation, Void and expiry require no Period check. Each partial or final post requires an Open Period for its Effective Date, even for callers with both Operator and Accountant permissions. A freeze on either Account blocks posting.
- **Posting.** Under lock on the hold and affected balances, require a positive amount no greater than the Reserved Remainder (Original Hold Amount minus Cumulative Amount Posted). Commit each linked Journal, Cumulative Amount Posted, balance changes and outbox event together, including repeated partial posts. Every other transition also writes an outbox event. Reversing a journal never replenishes or reopens the hold.
- **Release.** A Final Post, Void or expiry releases only the unused Reserved Remainder. Prior journals stand. The required TTL is at most 30 days from creation and never extends. Use [one database instant per decision](adr/0010-holds-with-multiple-partial-posts.md#expiry-decision), after any required locks. At or after the deadline the remainder stops counting against availability, the Hold stops blocking closure and Hold posts are refused, even before the sweeper records `Expired` with `actor = system`.
- **API.** `POST /holds`, `POST /holds/{id}/post` (`amount`, `effectiveDate`, `isFinal`), `POST /holds/{id}/void`, `GET /holds?state=`.

### F4 Accounts and lifecycle (v1, flags extended in v1.5)

- **Account Type:** Asset, Liability, Equity, Revenue or Expense, each with a Normal Side. In the tree defined by `parent_id`, each child has its parent’s Account Type. Account Kind is fixed at creation. Posting Accounts accept Lines in one currency. Summary Accounts have no currency and report one total per currency.
- **Balance Rule:** `None`, `NoOverdraft` or `OverdraftLimit(n)`, checked against available balance under lock, only when the Net Effect of a Journal or a new Hold lowers it. Require a strictly positive limit in Minor Units. Reject zero and negative limits. Use `NoOverdraft` for a zero floor. A TenantAdmin may set a floor above current availability. Audit the change and allow gradual recovery or zero Net Effect. See [ADR-029](adr/0029-account-structure-and-lifecycle.md#balance-rule-changes).
- **Flags:** v1 `Frozen` (posting accounts only; blocks ordinary Journals, new Holds and posting of existing Holds; reversals, voids and expiry allowed) and `Closed` (terminal; needs zero Posted Balance and no Active Holds (unexpired `Pending` or `PartiallyPosted` Holds) on either side, or for a summary account, all children closed). v1.5 adds `DebitOnly`, `CreditOnly` and effective-dated re-parenting.
- **API:** `POST /accounts`, `GET /accounts/tree`, `POST /accounts/{id}/freeze`, `/unfreeze`, `/close`.

### F5 Accounting periods and close (v1, roll-ups in v1.5)

- **States:** `Open` (any caller authorized to post), `SoftClosed` (ordinary Journals require an Accountant and a reason, Hold installments prohibited), `Locked` (no postings). Reopening a locked period needs TenantAdmin in v1 and maker-checker in v1.5.
- **First Period.** At book setup the Tenant chooses its earliest calendar month, fixed in v1. Reject earlier Effective Dates even for imports. Apply closing and reopening from this boundary, including months without rows. See [ADR-012](adr/0012-posted-time-effective-date-and-periods.md#first-period).
- **Rules:** a Period is a calendar month. Within the book it defaults to `Open` unless covered by a close. Backdating requires an eligible Period. Reject future Effective Dates in the Tenant’s time zone (default UTC). Only ended months can be closed. Closing a month closes every earlier one at least as far. Reopening requires explicit acknowledgment of the target and every later month that must change to Open. Validate the exact months, expected states and expected versions under the tenant lock and reopen them atomically. On mismatch, return the current requirements for review without changing any months.
- **Period versions.** Increment each affected month’s version once per committed state change, including indirect changes. Preserve versions across reopening. Journal postings leave versions unchanged. See [ADR-012](adr/0012-posted-time-effective-date-and-periods.md#period-state-versions).
- **Coordination (ADR-012).** Soft close, lock and reopen take `FOR UPDATE` on the same tenant row that postings lock `FOR SHARE`. Under `READ COMMITTED`, read current periods in a separate statement after acquiring the lock, then validate and write before releasing it at commit or rollback. This works even for months without stored rows. Postings can share the lock, but period changes and postings must wait for each other.
- **v1.5:** period-end hooks post closing Journals that move Revenue and Expense into Retained Earnings.
- **API:** `GET /periods`, `POST /periods/{id}/soft-close`, `/lock`, `/reopen`. Return each month’s state and version in the Period listing. For reopen, the path identifies the earliest month and the request body lists each affected month with its expected state and version.

### F6 External references and metadata (v1, schemas in v1.5)

- **Rules:** `(tenant_id, source, external_ref)` unique; reuse for a new instruction returns 409 with the existing Journal ID, even after reversal or retry expiry. A protected identical retry replays the original success under ADR-009. Metadata is JSONB of opaque values; no PII.
- **v1.5:** per-tenant JSON Schema per `source` validates dimensions and rejects fields flagged as PII.
- **API:** `GET /journals?source=&externalRef=`.

### F7 Events, outbox and point-in-time reads (v1, webhooks in v1.5)

- **Restricted events.** [Security notifications](adr/0019-event-delivery.md#restricted-security-notifications) use the transactional outbox and require permission separate from financial event access. Include the Event ID, action, occurrence timestamp and opaque recipient references.

- **Events.** `GET /events?after={cursor}&limit=` returns at-least-once delivery in Tenant publication order. The Cursor advances only through the returned page. Consumers save progress after processing and handle repeats by Event ID. Within retention, resuming must never skip a committed event. Publication order does not guarantee commit order.
- **Balances.** `GET /accounts/{id}/balance?asOf=&basis=posted|effective`.
- **v1.5:** webhook subscriptions with HMAC-signed payloads, exponential backoff, a dead-letter queue and a replay endpoint.

### F8 Reconciliation (v1.5, split matching in v2)

- **Staging:** statement files land as immutable `statement_lines` with a file hash; re-importing the same file is a no-op.
- **Matching:** exact (amount, date window, reference), then fee-tolerant (±N minor units with the difference posted to a configured fee account).
- **Exceptions.** Unmatched lines go to a queue. Assign each unmatched line to exactly one [aging bucket](invariants.md#reconciliation-aging-cases) by age in days. Recent covers 0–7 days, Outstanding covers 8–29 days and Long outstanding covers 30+ days.
- **v2:** split matching, one statement line to many journals.

### F9 FX and multi-currency (v1.5, revaluation in v2)

- **v1:** one currency per Posting Account and per Journal, permanently; mixed-currency journals rejected.
- **v1.5:** `POST /fx-conversions` posts two balanced journals, one per currency, through FX clearing accounts. They are linked and carry a rate snapshot (rate, source, timestamp) supplied by the caller. The ledger never fetches rates.
- **v2:** unrealized revaluation runs and realized gain/loss lines.

### F10 Exports and evidence (v1.5)

- Trial balance and account statements as of a date, as CSV and JSON. Aggregate exactly per currency, even beyond the stored balance range. Return all JSON report totals as decimal integer strings in Minor Units with currency (ADR-004).
- Each export includes a manifest with SHA-256 per file and the audit hash-chain head at export time, so a third party can verify it.
- Retention: financial records are kept 7+ years. With no PII in the ledger, retention does not conflict with erasure requests.

### F11 Developer ergonomics (v1)

- **Dry run.** Rate-limit `POST /journals?dryRun=true` per Tenant in v1. Use the live authorization, locks, financial checks and database writes, including deferred validation. Return before and projected after balances on success or applicable errors on failure. Roll back all writes, including posting events and retry records. The key remains available for live submission. A successful simulation reserves no funds and cannot guarantee future success.
- **Posting retries.** Retain committed successes for seven days from commit for every Tenant. Replay never extends the window. Clients retain keys, decide whether to retry rejected instructions and reconcile uncertain payments before resubmitting after expiry.
- **Idempotency introspection:** Only within the authorized Tenant and Client, `GET /idempotency/{key}` returns status, request hash and the stored response.
- **Fixtures:** funding draw with fee split, chargeback reversal, hold with partial post and expiry, and a hot-account concurrency burst.

### F12 Authentication, authorization and maker-checker (v1, approvals in v1.5)

- **People:** ASP.NET Core Identity in the API host. Every human role uses [a passkey (WebAuthn) or a password plus TOTP](adr/0016-human-sign-in.md). SMS is excluded. Lock out after repeated failures. Sessions are `HttpOnly` cookies with a short sliding lifetime; changing the security stamp revokes them.
- **Initial enrollment.** For [ordinary users](adr/0016-human-sign-in.md#initial-enrollment-for-ordinary-users), a same-Tenant administrator verifies identity, reauthenticates and approves the matched browser request. Only the originating session can redeem approval once within 15 minutes. Verify a passkey or password plus TOTP before activating the account with its audit evidence.
- **Routine credential changes.** Require [fresh authentication for each sensitive change](adr/0016-human-sign-in.md#reauthentication-for-each-change) using an existing passkey or password plus TOTP. No grace period applies. Listing registered methods needs no new challenge. Preserve [one complete, verified sign-in method](adr/0016-human-sign-in.md#routine-credential-changes) even during concurrent changes. Verify a replacement before removing the last usable method. Recovery codes do not count.
- **Session renewal.** After every successful routine sensitive credential change, [invalidate all prior sessions immediately](adr/0016-human-sign-in.md#session-renewal-after-routine-changes) on every node. Only the reauthenticated browser that completed the change receives a fresh session. Recovery and emergency suspension follow their own rules.
- **Passkeys.** Users may register [multiple passkeys without a password](adr/0016-human-sign-in.md#passkey-only-recovery). Any remaining passkey permits normal sign-in. For passkey-only users, the console recommends a backup passkey and explains that total passkey loss requires TenantAdmin-assisted recovery.
- **Saved-code recovery.** [ADR-016](adr/0016-human-sign-in.md#recovery-with-a-saved-code) requires a password and a single-use code. Issue codes only at password plus TOTP enrollment, including when passkeys are also registered. Store only hashes and invalidate all outstanding codes on password removal. Consume a valid code on verification of the pair and require a verified replacement authenticator before normal access. Revoke existing sessions, audit completion and notify the owner.
- **Security notifications.** [ADR-016](adr/0016-human-sign-in.md#security-notifications) targets the owner after recovery and both administrators on emergency suspension. Krelis [retains events and supports resumption within retention](adr/0019-event-delivery.md#notification-outages). The Tenant resolves opaque references, monitors consumption and delivery, retries and escalates failures. Downstream outages never reverse committed actions. V1 has no final delivery acknowledgment.
- **Tenant onboarding.** An authorized [platform operator](adr/0016-human-sign-in.md#initial-tenant-onboarding) verifies the organization and its first two designated administrators before creation of a pending Tenant. Each administrator independently enrolls and verifies credentials in their own browser session. Activate with audit evidence and permanently expire that Tenant’s provisioning authority. It grants no financial access, credential selection or recovery powers. Require [two active TenantAdmins](adr/0016-human-sign-in.md#minimum-tenantadmin-coverage) with independent credentials before completion. Reject demotion or removal below two. V1 excludes platform-assisted recovery, leaving simultaneous lockout a risk.
- **Emergency suspension.** A freshly authenticated TenantAdmin can [suspend a compromised peer](adr/0016-human-sign-in.md#emergency-suspension) with an audited reason, immediately revoking the target’s sessions and notifying both administrators. One active administrator may remain temporarily and enroll a replacement. If the audit append fails, commit [pending evidence](adr/0021-audit-evidence.md#deferred-audit-evidence) with the suspension and reconcile once per suspension ID.
- **Assisted recovery.** After self-service options are exhausted, the user starts a [browser-bound request](adr/0016-human-sign-in.md#browser-bound-recovery). A different TenantAdmin in the same Tenant must reauthenticate and approve that specific request. The administrator must [enter the reference communicated by the user](adr/0016-human-sign-in.md#mandatory-request-matching) and explicitly confirm the displayed user and Tenant before approval. Audit the approved reference. The reference alone grants no access. Only the originating session can redeem approval for restricted replacement enrollment. Require the user to verify the replacement, revoke prior sessions, audit every action and notify the owner. Self-approval is forbidden.
- **Identity verification.** The Tenant verifies the requester under its internal procedures. Require [audited administrator attestation](adr/0016-human-sign-in.md#identity-verification) before issuing a [single-use authorization valid for 15 minutes from approval](adr/0016-human-sign-in.md#authorization-lifetime). Reissue requires fresh authentication and attestation and invalidates prior outstanding grants for that user in the Tenant. Retain no identity documents or sensitive personal information.
- **Machines:** prefixed API keys, `lk_{env}_{keyId}_{secret}` with a 256-bit random secret, shown once. Stored as SHA-256 (fast hashing is correct for high-entropy keys); compared with `CryptographicOperations.FixedTimeEquals`. Keys carry tenant, scopes, expiry and last-used time; rotation allows an overlap window. Both credentials identify the same Client throughout rotation. The prefix lets secret scanners spot leaked keys.
- **Key cache:** validated keys are cached in HybridCache with a 30-second local expiry. Invalidation does not reach other servers’ in-memory caches, so revocation takes effect within that window on every node. This is a stated revocation guarantee, not a hidden gap.
- **Embedders (v1.5):** JWT bearer validation for any configured OIDC issuer, mapping its claims to the same tenant and roles.
- **Roles:** TenantAdmin (accounts, users, periods, API keys), Accountant (manual journals, reversals), Operator (Holds, installments in Open Periods only), Auditor (read-only, redacted), Service (posting API through API key scopes).
- **Authorization:** ASP.NET Core policy handlers, default deny, RBAC plus tenant ABAC, RLS underneath. Both schemes produce the same claims, so policies never care how the caller signed in.
- **Audit.** [ADR-021](adr/0021-audit-evidence.md#successful-actions-in-v1) requires redacted evidence before granting sign-in access and in the same transaction as Tenant activation, ordinary enrollment activation, completed saved-code recovery, each successful assisted recovery action, API key creation or routine revocation, role and Period changes, Account freezes and unfreezes, Balance Rule changes, Reversals and Corrections. Ordinary Journal postings and Hold operations need no separate success entry. Save [security rejections](adr/0021-audit-evidence.md#rejected-attempts) separately so they survive rollback.
- **Platform security history.** Record authentication failures without a trusted Tenant only in a separate append-only, redacted, tamper-evident history readable only by authorized platform security personnel. See [ADR-021](adr/0021-audit-evidence.md#audit-scopes).
- **Compromised API keys.** An authorized revocation proceeds if the normal audit append fails. The 30-second enforcement window still applies. Commit pending evidence alongside the revocation. A worker reconciles it once per revocation ID after recovery. See [ADR-021](adr/0021-audit-evidence.md).
- **Maker-checker (v1.5):** a policy marks commands that need approval (manual journals over a threshold, reversals, freezes, period reopen). They are stored unchanged as `PendingApproval` and executed on approval by a different user.
- **Metrics:** `auth.failures`, `auth.lockouts`, `auth.mfa_challenges`, `auth.api_key_rejections`, plus ledger metrics `ledger.postings`, `ledger.lock_wait_ms`, `ledger.idempotent_replays`, `ledger.balance_drift`.
- **Passkey screens:** no React template exists for Identity passkeys (the built-in screens ship only in the Blazor template). The console builds sign-in, passkey management and TOTP enrollment from shadcn/ui primitives, with `@simplewebauthn/browser` for the browser ceremony.

### F13 Console views

- **Look:** dark-first, editorial; `tabular-nums` on every amount; one shared minor-unit formatter; hairline borders; Geist or Inter. Stack: React 19, Vite, TypeScript strict, Tailwind v4, TanStack Query and Router, shadcn/ui on Radix.
- **v1 views:** Auth and MFA gate with a clearly bounded demo tenant/role switcher; Ledger Health + Trial Balance (tie-out status, drift check, as-of picker); chart of accounts tree with roll-ups; Journal Inspector with lineage and a reversal drawer; Sandbox Simulator over dry-run.
- **v1.5 views:** Holds queue; Maker-Checker queue; Audit / Reconciliation diff.

## Candidate ADR backlog

Use this register to check decision status. A written Accepted ADR takes precedence over the blueprint within its approved scope. A candidate number or mention in a feature description does not establish approval. Carry open details separately, including the identity provider choice under ADR-016.

| Status | Meaning for specifications |
| --- | --- |
| Proposed | Awaiting owner approval. Cannot supply a required rule. |
| Accepted | Approved scope may guide specifications and implementation planning. Specification, ticket and merge approvals remain separate. |
| Superseded | Replaced by a later decision. Follow the linked replacement and check its status. |
| Deferred | Deliberately postponed. Exclude from current scope or resolve before proceeding if required. |

| ID | Status | Title | Decision | Options considered | Trade-off / open question |
| --- | --- | --- | --- | --- | --- |
| ADR-001 | Proposed | Deployment shape | Standalone REST service + .NET SDK | NuGet library; both | Network hop and ops cost vs a real trust boundary; library mode kept possible via `Krelis.Domain` |
| ADR-002 | Proposed | Database | PostgreSQL only | Provider-agnostic EF; SQL Server | Lock-in vs RLS, deferred triggers, row locks |
| ADR-003 | Proposed | Data access | EF Core 10 with targeted raw SQL | Dapper; hybrid | One model vs fine control; profile before optimizing |
| [ADR-004](adr/0004-money-as-integer-minor-units.md) | Accepted | Money representation | Symmetric `Int64` balances, wide posting sums, exact report totals | `decimal`; signed amounts | Static currency exponent table in `Krelis.Domain` (JPY 0, KWD 3) |
| [ADR-005](adr/0005-lines-as-positive-amount-plus-direction.md) | Accepted | Line representation | Positive amount + direction, generated signed column | Single signed `Int64` | Extra column vs clearer reads and no sign bugs |
| [ADR-006](adr/0006-balance-enforced-in-domain-and-database.md) | Accepted | Journal validation | Eight rules in C# and PostgreSQL, including deferred balance enforcement | Domain only; DB only | Two sets of checks and tests protect against application defects |
| [ADR-007](adr/0007-balance-storage.md) | Accepted | Balance storage | Stored Posted Balances with replay checks and on-demand reservation sums | Stored reservation totals | Extra reads avoid stale totals during sweeper delays |
| [ADR-008](adr/0008-account-lock-order.md) | Accepted | Concurrency | `READ COMMITTED`, Tenant → Hold → ordered Accounts → ordered balances, first conflicting lock wins | Optimistic version retry; `SERIALIZABLE` | Lower peak throughput on hot rows vs no retry storms; v2 sharding |
| [ADR-009](adr/0009-posting-retries.md) | Accepted | Posting retries | Tenant, stable Client and key, atomic success record, seven days from commit | Immediate conflict, Tenant-wide keys, permanent retention | A 500 ms wait can consume connections under load |
| [ADR-010](adr/0010-holds-with-multiple-partial-posts.md) | Accepted | Holds model | One hold with multiple partial posts and a fixed expiry | Separate holds subsystem with its own balance logic | More states vs one source of truth |
| [ADR-011](adr/0011-one-currency-per-posting-account-and-journal.md) | Accepted | Currency scope | One currency per Posting Account and per Journal | Mixed-currency Posting Accounts | More accounts vs simple per-currency checks |
| [ADR-012](adr/0012-posted-time-effective-date-and-periods.md) | Accepted | Time model | `posted_at` + `effective_date`; ordered monthly closes and explicit atomic reopening | System time only; full bitemporal | Two date semantics to explain vs defensible backdating |
| [ADR-013](adr/0013-posted-journals-are-immutable.md) | Accepted | Append-only guarantee | One complete Journal per posting function call. No direct application writes to Journals or Lines | Application checks alone, insert-only grants, guarded inserts | PostgreSQL-specific persistence protects the entire posted Journal |
| [ADR-014](adr/0014-corrections-by-full-reversal.md) | Accepted | Corrections | Standalone full Reversal or atomic Reversal and replacement, at most one Reversal per original | Partial reversals, separate commits | More locks prevent half-finished Corrections |
| [ADR-015](adr/0015-tenant-isolation.md) | Accepted | Tenancy | Shared schema, application filters, RLS and composite foreign keys | Separate schemas or databases, ID-only references | Wider indexes enforce common ownership |
| [ADR-016](adr/0016-human-sign-in.md) | Accepted | Human sign-in and onboarding | Passkey or password plus TOTP, browser-bound enrollment, recovery and session rules. Provider and machine credential design remain Proposed. | Keycloak; OpenIddict token server; Entra / Auth0 | About a week more work and a hand-built passkey UI vs no extra infrastructure and visible .NET security work; no custom crypto and no homemade token issuer |
| ADR-017 | Proposed | Browser auth | Same-origin cookie session on the API host; no BFF, no tokens in the browser | Separate BFF with YARP; SPA with PKCE tokens | Console and API share one origin (Vite proxy in dev) vs no tokens ever exist in the browser |
| ADR-018 | Proposed | Authorization model | Five roles, policy handlers, tenant from the authenticated principal only | Claims-only; external policy engine (OPA) | Coarse roles vs simplicity; role set may grow |
| [ADR-019](adr/0019-event-delivery.md) | Accepted | Event delivery | At least once, stable Event IDs and per-Tenant publication positions | Paging by outbox ID, direct publish | Publisher coordination and repeated delivery for safe resumption |
| ADR-020 | Proposed | Approval seam | Commands as objects with an approval policy hook | Approval as separate workflow service | Pipeline indirection vs maker-checker without rewrites |
| [ADR-021](adr/0021-audit-evidence.md) | Accepted | Audit evidence | Append-only Tenant and platform chains with versioned SHA-256 records | Plain log table; external log service | Contention within each chain and possible loss of rejection evidence during outages |
| ADR-022 | Proposed | PII policy | No PII in the ledger; opaque references only | Encrypt PII; crypto-shredding | Host apps must join for display vs no erasure conflict |
| ADR-023 | Proposed | API style | REST minimal APIs, OpenAPI 3.1, generated clients | gRPC; both | Larger payloads vs easy embedding and demos |
| ADR-024 | Proposed | Code structure | Modular monolith, feature folders, interfaces only at seams | Clean Architecture layers with repositories; microservices | Fewer abstractions to swap vs less ceremony |
| ADR-025 | Proposed | Local orchestration and telemetry | .NET Aspire AppHost + OpenTelemetry | docker-compose only | Aspire learning curve vs one-command start and built-in dashboard |
| ADR-026 | Proposed | Testing strategy | Testcontainers + property-based invariant tests + concurrency tests | Unit tests with in-memory DB | Slower CI vs testing real RLS, triggers and locks; CsCheck vs FsCheck open; test framework (xUnit v3, MSTest or TUnit) and runner (VSTest or Microsoft.Testing.Platform) open |
| ADR-027 | Proposed | Console stack | React 19, Vite, TS strict, Tailwind v4, TanStack, shadcn/ui | Next.js; MUI | No SSR vs a light SPA served from the API’s origin |
| ADR-028 | Proposed | Scope and positioning | Portfolio-first tiers; SOC 2-style controls; PCI out of scope | Claim SOC 2 / PCI alignment | Less marketing gloss vs credibility with reviewers |
| [ADR-029](adr/0029-account-structure-and-lifecycle.md) | Accepted | Account structure and lifecycle | Posting or summary kind fixed at creation; balance rule, freeze and close semantics | Leaf status derived from the tree | One more field vs no stranded balances |

**Deferred** — Hot-account sharding, FX revaluation and library-mode packaging are v2 topics. Reconciliation matching, webhook signing and hosted demo hardening are deferred from v1 to v1.5. Their designs remain open.

## Spec generation manifest

After blueprint approval, use the order below as a guide and continue independent work when a dependency is blocked. Before generating a specification, [check its dependencies](agents/workflow.md#specification-dependencies) against the [decision register](#candidate-adr-backlog). Trace each material rule and its acceptance evidence to the applicable Accepted ADRs. Check the source text for open questions and conflicts, including those within an Accepted ADR. Update the row if scope or dependencies change.

Only Accepted sources authorize rules. The proposed column records dependencies that still need decisions. A required missing, unapproved or conflicting decision blocks the affected specification. Surface it to the owner and continue independent specifications. An empty proposed column does not by itself establish readiness.

| Order | File | Covers | Accepted ADRs | Proposed dependencies | Tier |
| --- | --- | --- | --- | --- | --- |
| 1 | `domain-model-spec.md` | `Money`, `Journal`, `Hold`, `Account`, `Period` aggregates, invariants, error codes | 004, 005, 006, 007, 009, 010, 011, 012, 013, 014, 015, 029 | — | v1 |
| 2 | `schema-spec.md` | Pending Tenant activation and provisioning expiry, immutable first Period per Tenant, persistent Period state versions, multiple Journals per Hold, Tenant-scoped Correction links, Event IDs and Delivery Positions, tables, columns, indexes, inventory of composite foreign keys by Tenant, generated columns, deferred trigger, posting function, ownership, grants, migration role, RLS policies, Tenant and platform audit chains | 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 019, 021, 029 | 002 | v1 |
| 3 | `posting-pipeline-spec.md` | Command pipeline steps, complete Journal submission, locking order, dry-run, period checks, standalone Reversals, atomic Corrections, error mapping, atomic Reversal and Correction evidence | 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 019, 021, 029 | 003, 020 | v1 |
| 4 | `holds-lifecycle-spec.md` | State machine, [Hold reservation cases](invariants.md#hold-reservation-cases), [Hold Period cases](invariants.md#hold-period-cases), partial post, TTL sweeper, [delayed sweeper cases](invariants.md#delayed-sweeper-cases) | 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 019, 029 | — | v1 |
| 5 | `authn-spec.md` | Identity setup, first two TenantAdmins, browser-bound initial enrollment and activation, uniform human sign-in, per-change reauthentication and preservation of a verified method, multiple passkeys per user, TOTP enrollment, passkey-only recovery, recovery code issuance and invalidation, saved-code and browser-bound assisted recovery with mandatory request matching, verification attestation and expiring single-use authorizations, restricted security notifications, cookie session lifetime, immediate revocation and renewal after routine changes, stable Client identity, API key format, hashing, scopes and rotation, sign-in evidence and deferred evidence for compromised key revocation and emergency suspension | 009, 015, 016, 019, 021 | 016 provider and machine credentials, 017 | v1 |
| 6 | `authz-policy-spec.md` | Role and permission matrix including Hold Period eligibility and Correction permissions, one-time platform provisioning authority, TenantAdmin minimum at onboarding and during role changes, emergency suspension, initial enrollment and assisted recovery permissions, policy handlers, Tenant claim mapping, query filters, RLS session setup, approval policy hook, restricted notification access, platform history access and rejection evidence | 010, 012, 014, 015, 016, 019, 021, 029 | 018, 020 | v1 |
| 7 | `api-contract-spec.md` | Endpoints, positive overdraft limits, canonical monetary strings in OpenAPI requests and responses, request and response shapes, dry run projections and errors, idempotency headers, retry scope and expiry, versioned Period reopening, Correction references and history, specific Closed Account error, permission-aware event pagination and resumption, ProblemDetails codes, equivalent errors for missing and foreign targets, OpenAPI conventions, SDK | 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 019, 021, 029 | 001, 018, 023 | v1 |
| 8 | `events-outbox-spec.md` | Outbox, restricted security notifications and outage resumption, ordered publication, restart recovery, Cursor retention, `AsOf` reads and v1.5 webhook appendix | 004, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 019, 021 | — | v1 |
| 9 | `audit-observability-spec.md` | Security and maintenance audit events, redaction rules, rejection retries and alerts, deferred revocation and suspension evidence, versioned chain encoding and verification examples, OTel metrics and traces, replay check | 007, 008, 009, 012, 013, 014, 015, 016, 019, 021, 029 | 025 | v1 |
| 10 | `testing-spec.md` | [Balance Rule cases](invariants.md#balance-rule-cases), [Hold reservation cases](invariants.md#hold-reservation-cases), [Hold Period cases](invariants.md#hold-period-cases), [Canonical JSON cases](invariants.md#canonical-json-cases), [Money range cases](invariants.md#money-range-cases), [Journal validation cases](invariants.md#journal-validation-cases) at both layers, property-based invariants, Journal immutability and role tests from ADR-013, [Account concurrency cases](invariants.md#account-concurrency-cases), [Closed Account recovery cases](invariants.md#closed-account-recovery-cases), [Atomic Correction cases](invariants.md#atomic-correction-cases), [Correction reference cases](invariants.md#correction-reference-cases), [First Period cases](invariants.md#first-period-cases), [Dry run cases](invariants.md#dry-run-cases), [Tenant onboarding cases](adr/0016-human-sign-in.md#onboarding-cases), [Security notification cases](invariants.md#security-notification-cases), [Event delivery cases](invariants.md#event-delivery-cases), [Posting retry cases](invariants.md#posting-retry-cases), concurrency tests (posting during close, [reopening cases](invariants.md#reopening-cases), independent postings), tenant-local midnight and future dates, timestamp after lock waits, fixtures, [Tenant isolation cases](invariants.md#tenant-isolation-cases), audit failure and chain concurrency cases, CI pipeline | 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 019, 021, 029 | 026 | v1 |
| 11 | `ui-console-spec.md` | Design tokens, exact monetary string formatting and submission, five v1 views, independent first TenantAdmin enrollments, credential change challenges, passkey management, backup guidance and last-method removal checks, TOTP, enrollment and recovery requests, reference matching and approval screens, same-origin session handling, demo context bounds | 004, 005, 006, 007, 009, 011, 012, 013, 014, 015, 016, 021, 029 | 017, 018, 023, 027 | v1 |
| 12 | `hardening-v1_5-spec.md` | Maker-checker queue, reconciliation with [aging boundary cases](invariants.md#reconciliation-aging-cases), FX conversion, metadata schemas, exports, webhooks, hosted demo | 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 019, 021, 029 | 018, 020, 022 | v1.5 |

**Open dependencies** — Event retention and expired Cursor behavior affect the API and outbox specifications. Keep the v1.5 webhook appendix separate from v1 delivery. The v1.5 hardening specification still needs the deferred matching, webhook signing and hosted demo designs. See [finding #20](grilling-guide.md#finding-20) for the source checks.

## Risks and open items

- Define the event retention window and the API response for a Cursor older than retained history.

The largest risk is scope creep past the 8–10 week v1 budget; the tier table is the guard, and anything not in the v1 column waits.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Scope creep into v1.5 features | v1 never ships | Tier table is binding; new ideas go to the ADR backlog |
| Hot-account lock contention | Throughput ceiling on fee and clearing accounts | Measure in the concurrency test; publish the number; sharding ADR for v2 |
| Deferred trigger cost at high line counts | Slower commits on large journals | Journals capped at 100 lines; benchmark 2, 10 and 100 |
| Administrator lockout | All TenantAdmins could lose access together | [Require two independently enrolled administrators](adr/0016-human-sign-in.md#minimum-tenantadmin-coverage). V1 has no platform recovery path. Emergency suspension can temporarily leave one active administrator without a recovery peer. |
| Security event loss | Rejection evidence can be lost during a prolonged outage | Deny access, retry within a bound using the same attempt ID and alert on exhaustion. [Revisit all of finding #18 after v1](adr/0021-audit-evidence.md#review-after-v1), prioritizing independent durable security event storage. |
| Privileged maintenance | An unrestricted administrator could rewrite history | Test migrations separately, review production changes, restrict migration access and keep audit evidence outside the migration role’s control. Stronger administrator controls deferred beyond v1. |
| RLS misconfiguration | Cross-tenant read | App-layer tenant filter plus the tenant isolation integration test in CI |
| Passkey UI built by hand | No React template exists for Identity passkeys; WebAuthn edge cases cost time | Use @simplewebauthn/browser for the browser ceremony and the .NET 10 Blazor template’s passkey flow as the reference |
| Hash-chain write serialization | Audit inserts queue within each Tenant or platform chain | [Serialize each chain independently](adr/0021-audit-evidence.md#chain-ordering) and measure contention under load |

**Open items to settle while writing specs**

- Define physical cleanup of expired retry records and the commit-time measurement for the fixed seven-day guarantee. Specify request comparison and how console sessions map to a stable Client.
- Property-testing library: CsCheck or FsCheck.
- Test framework and runner (ADR-026): xUnit v3, MSTest or TUnit, on VSTest or Microsoft.Testing.Platform.
