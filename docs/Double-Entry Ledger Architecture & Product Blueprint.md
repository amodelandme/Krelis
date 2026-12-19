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
| Posting | Balanced multi-leg journals, idempotency keys, dry-run, full reversals | — | Sharded hot accounts |
| Holds | Two-phase pending / post (full or partial) / void, TTL sweeper | Holds queue UI | — |
| Accounts | Five-type chart of accounts tree, leaf-only postings, Frozen and Closed flags | DebitOnly / CreditOnly flags, effective-dated re-parenting | — |
| Periods | Open, SoftClosed, Locked states checked on every posting | Closing entries to Retained Earnings, reopen through maker-checker | — |
| Reconciliation | — | Immutable statement staging, exact and fee-tolerant matching, exception queue, aging buckets | Split matching (one line to N journals) |
| FX | One currency per account; mixed-currency journals rejected | FX conversion journals with a caller-supplied rate snapshot | Unrealized revaluation, realized gain/loss legs |
| Metadata | `(source, external_ref)` unique per tenant, free-form JSONB | Per-tenant JSON Schema, PII-forbidden fields | — |
| Events | Transactional outbox, cursor API, `AsOf` balance reads | Signed webhooks, retries with backoff, dead-letter queue, replay UI | — |
| Exports | — | Trial balance and statements with SHA-256 manifest and audit hash-chain head | — |
| Auth and controls | ASP.NET Core Identity with passkeys + TOTP on cookie sessions, Stripe-style prefixed API keys, five roles, RLS, hash-chained audit log | Maker-checker approval queue, JWT validation for any configured OIDC issuer | OAuth client credentials via OpenIddict, mTLS clients |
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

Each row reads left to right: the rule as an engineer states it, the brokerage or funding situation it matches, and where the system enforces it. Accounting terms are defined in the rightmost column only where they first appear.

| Concept | Engineering invariant | Brokerage / funding analogy | Enforcement (domain · DB · API) |
| --- | --- | --- | --- |
| Money | Amounts are `Int64` minor units plus an ISO 4217 currency code; no floating point anywhere | A wire confirmation says 125000 cents USD, never 1250.0 | `Money` value object with currency-checked arithmetic · `bigint` + `char(3)` columns · JSON as integer + code |
| Journal entry | One atomic commit of two or more lines (legs) | One funding draw moving cash to the merchant and fees to the broker | `JournalEntry` aggregate · one DB transaction · `POST /journals` |
| Balanced by construction | Per journal and currency, sum of debits equals sum of credits | The draw ticket ties out: every dollar out lands somewhere | Factory refuses unbalanced lines · deferred constraint trigger checks `SUM(signed_amount) = 0` at commit · 422 on violation |
| Debit / credit and normal side | Each line is a positive amount plus a direction; debit-normal accounts (Assets, Expenses) grow with debits, credit-normal ones (Liabilities, Equity, Revenue) with credits | Merchant payable is a liability, so a draw credits it | `Direction` enum · generated `signed_amount` column · API accepts `direction` + `amount > 0` |
| Append-only | Posted rows are never updated or deleted | You never white-out a settlement ticket; you issue a correcting one | No update methods on posted aggregates · app DB role has `INSERT`/`SELECT` only · no PUT or DELETE on journals |
| Reversal | A correction is a new journal mirroring the original, linked by `reverses_journal_id`; at most one per journal | A chargeback reverses the original draw, then a corrected draw is reposted | `Reverse()` domain method · unique index on `reverses_journal_id` · `POST /journals/{id}/reversal` |
| Posted balance | Sum of settled lines on an account | Cleared funds in the operating account | Stored `account_balances.posted` updated in the same transaction |
| Pending (hold) | A two-phase transfer reserves funds; later posted (fully or partially) or voided / expired | A pre-funding hold while underwriting finishes | `PendingTransfer` state machine · `pending` column · `/holds` endpoints |
| Available balance | Posted minus pending outgoing holds; balance rules check this figure | Funds promised to a pending settlement cannot be drawn again | Check under row lock · `available` derived in the balance row · 409 / 422 on insufficient funds |
| Idempotency key | The same `(tenant, client, key)` with the same payload always yields the same result | A resent wire instruction must not fund the merchant twice | Request hash + stored response · record written in the journal’s transaction · replay / 422 / 409 |
| External reference | `(source, external_ref)` is unique per tenant | Draw #4471 from the LOS can be posted once | Unique index · 409 with the existing journal ID |
| Posted time vs effective date | `posted_at` is system time and immutable; `effective_date` is business time | Booked today, but it belongs to last month’s book | Server sets `posted_at` · `effective_date` checked against period state · `AsOf` on either |
| Accounting period | Postings are allowed only into periods whose state permits them | Month-end close at the brokerage | `Period.CanPost(role)` · periods table checked in the pipeline · 422 period locked |
| Tenant | Every row belongs to exactly one tenant; tenant identity comes only from the authenticated principal | Each broker shop sees only its own book | Policy handlers · `tenant_id` + RLS using `app.tenant_id` · claim mapped by middleware, never read from route or body |
| Hot account | An account touched by most transactions; locks are taken in ascending account ID | The house fee account on every deal | Ordered `SELECT … FOR UPDATE` · `lock_timeout` · v2 sharding ADR |
| Trial balance | Across all accounts, total debits equal total credits as of a point in time | The month-end tie-out sheet | Property tests · query over lines · `GET /reports/trial-balance?asOf=` |
| Replay check | Re-summing lines reproduces every stored balance | Recounting the drawer at end of day | Scheduled job · drift alert metric · health endpoint |
| Transactional outbox | An event is written in the same transaction as the change it describes | The confirmation slip is printed only if the trade books | Outbox table · background publisher · cursor API |
| Maker-checker | A flagged command runs only after a different user approves it, unchanged | Two signatures on a large disbursement | Command stored as `PendingApproval` · maker ≠ checker check · v1.5 approval endpoints |
| Audit hash chain | Each audit row stores `hash(prev_hash + row)` per tenant, so tampering is detectable | Numbered, bound ledger pages | Insert-only table · verification job · chain head included in exports |

## System and security architecture

The system is a modular monolith with three trust boundaries: browser to API host, machine client to API host, and API to database. Each boundary re-checks identity and tenant; the database is the last line, not the only one.

*Diagram: Two ways in become one set of claims, and RLS guards the database (system architecture · 3 trust boundaries)*

People arrive with a session cookie and machines with an API key; both become the same tenant and role claims, and only the API host talks to the ledger tables.

### Module map

| Project | Responsibility | Depends on |
| --- | --- | --- |
| `Krelis.Domain` | `Money`, `JournalEntry`, `PendingTransfer`, `Account`, `Period`, invariants; no I/O | nothing |
| `Krelis.Application` | Commands and queries in feature folders (`Posting/`, `Holds/`, `Accounts/`, `Periods/`, `Events/`, `Reports/`); command pipeline with idempotency, authorization and approval-policy steps | Domain |
| `Krelis.Infrastructure` | EF Core 10 `DbContext`, migrations, RLS session setup, row locking, balance trigger, outbox publisher, hold sweeper, replay check, API key store | Application |
| `Krelis.Api` | Minimal API endpoints; ASP.NET Core Identity with passkeys + TOTP and a cookie scheme for the console; an API key scheme for machines; policy authorization; OpenAPI 3.1; ProblemDetails errors; serves the built console in production | Application, Infrastructure |
| `Krelis.Client` | .NET SDK generated from OpenAPI plus API key, idempotency-key and retry helpers | Api contract |
| `Krelis.AppHost` | Aspire orchestration: Postgres, Api, Vite dev server, OTel dashboard | all |
| `console/` | React 19 + Vite + TypeScript console, types generated from OpenAPI, passkey ceremony through `@simplewebauthn/browser` | Api (same origin) |

Interfaces exist only at real seams: `IClock`, `IOutboxPublisher`, `IApprovalPolicy`. EF Core is used directly; there is no generic repository layer.

### Trust boundaries

1. **Browser → API host.** People sign in with ASP.NET Core Identity: passkey, or password plus TOTP. The browser holds only an `HttpOnly`, `Secure`, `SameSite=Strict` session cookie, so no access or refresh token ever exists in JavaScript. The API serves the built console from the same origin; in development the Vite dev server proxies to it. CSP, HSTS and anti-forgery checks apply here.
2. **Machine client → API host.** Integrators send a Stripe-style API key (`lk_test_…` / `lk_live_…`). The API looks up the key by its embedded ID, compares SHA-256 hashes in constant time, and maps the key’s tenant and scopes to the same claims a person would get. JWT validation for any configured OIDC issuer comes in v1.5, so embedders can bring their own identity provider.
3. **API → PostgreSQL.** Each transaction runs `SET LOCAL app.tenant_id` and the app role sees only its tenant through RLS. The app role cannot `UPDATE` or `DELETE` journals, lines or audit rows. API key lookup happens before the tenant is known, so it runs through a narrow security-definer function rather than bypassing RLS broadly. A separate migration role owns the schema.

### Tenant isolation

- Tenant identity comes only from the authenticated principal, whether a cookie session or an API key. Route values and request bodies never set it.
- Every tenant-owned table has `tenant_id` and an RLS policy `USING (tenant_id = current_setting('app.tenant_id')::uuid)`.
- Application queries also filter by tenant, so RLS is defence in depth rather than the only filter.
- An integration test signs in as tenant A and asserts that every tenant-B endpoint and query returns 404 or zero rows.

### Posting pipeline

1. Authenticate, resolve tenant and roles, and run the endpoint’s policy.
2. Validate the command shape: at least two lines, positive amounts, known currencies, leaf accounts.
3. Look up the idempotency key. Same payload: return the stored response. Different payload: 422. In flight: 409.
4. Run the approval policy. If the command needs approval (v1.5), store it as `PendingApproval` and return 202.
5. Begin a transaction and set `app.tenant_id`.
6. Check the period state for `effective_date` and the caller’s role.
7. Lock every affected balance row with `SELECT … FOR UPDATE`, in ascending account ID, under `lock_timeout`.
8. Build the `JournalEntry` in the domain; it refuses to exist unbalanced. Check account flags and available-balance rules.
9. Insert the journal, lines, balance updates, idempotency record and outbox event.
10. Commit. The deferred trigger re-checks balance per currency. On dry-run, roll back instead and return the before/after balances.

### Event flow

The outbox row commits with the journal, so an event exists exactly when its change does. An `IHostedService` polls unpublished rows, publishes them to the internal stream and marks them sent. Consumers read `GET /events?after={cursor}`; signed webhooks with retries and a dead-letter queue come in v1.5. `AsOf` balance reads sum lines up to a `posted_at` or `effective_date` cutoff, so the stored balance is never needed for history.

## Feature specs

Each feature lists its rules, data, API surface and tier. Endpoints are under `/v1`; errors are RFC 9457 ProblemDetails with a stable `code`.

### F1 Posting engine (v1)

- **Rules:** two or more lines; amounts `> 0`; all lines in a journal share one currency in v1; leaf, non-frozen, non-closed accounts only; balanced per currency; idempotency key required.
- **Data:** `journals` (id, tenant\_id, idempotency\_key, source, external\_ref, effective\_date, posted\_at, reverses\_journal\_id, metadata jsonb); `journal_lines` (journal\_id, account\_id, direction, amount, currency, signed\_amount generated); `account_balances` (account\_id, posted, pending\_debits, pending\_credits, version).
- **API:** `POST /journals`, `POST /journals?dryRun=true`, `GET /journals/{id}`, `GET /journals?account=&from=&to=`.
- **Concurrency:** ordered `FOR UPDATE` on balance rows under `READ COMMITTED`; `lock_timeout` returns 503 with `Retry-After`.

### F2 Reversals and corrections (v1)

- **Rules:** full reversal only; one reversal per journal; the reversal’s effective date is the original’s if that period is open, otherwise the first open period; a reason is required and audited. Correction = reverse + repost with a new idempotency key.
- **API:** `POST /journals/{id}/reversal` with `reason`.

### F3 Holds as two-phase transfers (v1)

- **States:** `Pending → Posted | PartiallyPosted → Posted | Voided | Expired`. Each transition is a journal event with lineage to the pending transfer.
- **Rules:** creation reserves against available balance; partial post up to the remaining amount, with the rest released; TTL is required at creation; voiding releases the full remainder.
- **Expiry:** a sweeper voids expired holds as `actor = system, reason = ttl_expired`; available-balance reads ignore holds past TTL even before the sweeper runs.
- **API:** `POST /holds`, `POST /holds/{id}/post` (optional amount), `POST /holds/{id}/void`, `GET /holds?state=`.

### F4 Accounts and lifecycle (v1, flags extended in v1.5)

- **Types:** Asset, Liability, Equity, Revenue, Expense, each with a normal side. Tree via `parent_id`; only leaves accept postings; parents show roll-ups.
- **Balance rule:** `None`, `NoOverdraft` or `OverdraftLimit(n)`, checked against available balance under lock.
- **Flags:** v1 `Frozen` (blocks new postings and holds; reversals allowed) and `Closed` (zero balance required, terminal). v1.5 adds `DebitOnly`, `CreditOnly` and effective-dated re-parenting.
- **API:** `POST /accounts`, `GET /accounts/tree`, `POST /accounts/{id}/freeze`, `/unfreeze`, `/close`.

### F5 Accounting periods and close (v1, roll-ups in v1.5)

- **States:** `Open` (any poster), `SoftClosed` (Accountant only, reason required), `Locked` (no postings). Reopening a locked period needs TenantAdmin in v1 and maker-checker in v1.5.
- **Rules:** backdating is allowed only into periods that accept it; the check uses `effective_date`.
- **v1.5:** period-end hooks post closing entries that move Revenue and Expense into Retained Earnings.
- **API:** `GET /periods`, `POST /periods/{id}/soft-close`, `/lock`, `/reopen`.

### F6 External references and metadata (v1, schemas in v1.5)

- **Rules:** `(tenant_id, source, external_ref)` unique; a duplicate returns 409 with the existing journal ID. Metadata is JSONB of opaque values; no PII.
- **v1.5:** per-tenant JSON Schema per `source` validates dimensions and rejects fields flagged as PII.
- **API:** `GET /journals?source=&externalRef=`.

### F7 Events, outbox and point-in-time reads (v1, webhooks in v1.5)

- **v1:** outbox row per committed change; `GET /events?after={cursor}&limit=`; `GET /accounts/{id}/balance?asOf=&basis=posted|effective`.
- **v1.5:** webhook subscriptions with HMAC-signed payloads, exponential backoff, a dead-letter queue and a replay endpoint.

### F8 Reconciliation (v1.5, split matching in v2)

- **Staging:** statement files land as immutable `statement_lines` with a file hash; re-importing the same file is a no-op.
- **Matching:** exact (amount, date window, reference), then fee-tolerant (±N minor units with the difference posted to a configured fee account).
- **Exceptions:** unmatched lines go to a queue with aging buckets of 0–7, 8–30 and 30+ days.
- **v2:** split matching, one statement line to many journals.

### F9 FX and multi-currency (v1.5, revaluation in v2)

- **v1:** one currency per account; mixed-currency journals rejected.
- **v1.5:** `POST /fx-conversions` posts two balanced journals, one per currency, through FX clearing accounts. They are linked and carry a rate snapshot (rate, source, timestamp) supplied by the caller. The ledger never fetches rates.
- **v2:** unrealized revaluation runs and realized gain/loss legs.

### F10 Exports and evidence (v1.5)

- Trial balance and account statements as of a date, as CSV and JSON.
- Each export includes a manifest with SHA-256 per file and the audit hash-chain head at export time, so a third party can verify it.
- Retention: financial records are kept 7+ years. With no PII in the ledger, retention does not conflict with erasure requests.

### F11 Developer ergonomics (v1)

- **Dry-run:** the real pipeline inside a transaction that always rolls back; returns before/after balances and rule violations; rate-limited per tenant.
- **Idempotency introspection:** `GET /idempotency/{key}` returns status, request hash and the stored response.
- **Fixtures:** funding draw with fee split, chargeback reversal, hold with partial post and expiry, and a hot-account concurrency burst.

### F12 Authentication, authorization and maker-checker (v1, approvals in v1.5)

- **People:** ASP.NET Core Identity in the API host. Passkeys (WebAuthn) are a primary sign-in; password sign-in requires TOTP for privileged roles; no SMS factor. Recovery codes at enrollment, lockout after repeated failures. Sessions are `HttpOnly` cookies with a short sliding lifetime; changing the security stamp revokes them.
- **Machines:** prefixed API keys, `lk_{env}_{keyId}_{secret}` with a 256-bit random secret, shown once. Stored as SHA-256 (fast hashing is correct for high-entropy keys); compared with `CryptographicOperations.FixedTimeEquals`. Keys carry tenant, scopes, expiry and last-used time; rotation allows an overlap window. The prefix lets secret scanners spot leaked keys.
- **Key cache:** validated keys are cached in HybridCache with a 30-second local expiry. Invalidation does not reach other servers’ in-memory caches, so revocation takes effect within that window on every node. This is a stated revocation guarantee, not a hidden gap.
- **Embedders (v1.5):** JWT bearer validation for any configured OIDC issuer, mapping its claims to the same tenant and roles.
- **Roles:** TenantAdmin (accounts, users, periods, API keys), Accountant (manual journals, reversals), Operator (holds), Auditor (read-only, redacted), Service (posting API through API key scopes).
- **Authorization:** ASP.NET Core policy handlers, default deny, RBAC plus tenant ABAC, RLS underneath. Both schemes produce the same claims, so policies never care how the caller signed in.
- **Audit:** `security_audit` rows for sign-ins, failures, key creation and revocation, role changes, period changes, freezes and reversals; secrets redacted; hash-chained per tenant.
- **Maker-checker (v1.5):** a policy marks commands that need approval (manual journals over a threshold, reversals, freezes, period reopen). They are stored unchanged as `PendingApproval` and executed on approval by a different user.
- **Metrics:** `auth.failures`, `auth.lockouts`, `auth.mfa_challenges`, `auth.api_key_rejections`, plus ledger metrics `ledger.postings`, `ledger.lock_wait_ms`, `ledger.idempotent_replays`, `ledger.balance_drift`.
- **Passkey screens:** no React template exists for Identity passkeys (the built-in screens ship only in the Blazor template). The console builds sign-in, passkey management and TOTP enrollment from shadcn/ui primitives, with `@simplewebauthn/browser` for the browser ceremony.

### F13 Console views

- **Look:** dark-first, editorial; `tabular-nums` on every amount; one shared minor-unit formatter; hairline borders; Geist or Inter. Stack: React 19, Vite, TypeScript strict, Tailwind v4, TanStack Query and Router, shadcn/ui on Radix.
- **v1 views:** Auth and MFA gate with a clearly bounded demo tenant/role switcher; Ledger Health + Trial Balance (tie-out status, drift check, as-of picker); chart of accounts tree with roll-ups; Journal Inspector with lineage and a reversal drawer; Sandbox Simulator over dry-run.
- **v1.5 views:** Holds queue; Maker-Checker queue; Audit / Reconciliation diff.

## Candidate ADR backlog

Twenty-eight decisions are settled and ready to write as ADRs; each row names the choice, the options set aside and the trade-off to record. ADR-001 should be the deployment shape, because most others assume a service boundary.

| ID | Title | Decision | Options considered | Trade-off / open question |
| --- | --- | --- | --- | --- |
| ADR-001 | Deployment shape | Standalone REST service + .NET SDK | NuGet library; both | Network hop and ops cost vs a real trust boundary; library mode kept possible via `Krelis.Domain` |
| ADR-002 | Database | PostgreSQL only | Provider-agnostic EF; SQL Server | Lock-in vs RLS, deferred triggers, row locks |
| ADR-003 | Data access | EF Core 10 with targeted raw SQL | Dapper; hybrid | One model vs fine control; profile before optimizing |
| ADR-004 | Money representation | `Int64` minor units + ISO currency | `decimal`; signed amounts | Currency exponent table needed (JPY 0, KWD 3) |
| ADR-005 | Line representation | Positive amount + direction, generated signed column | Single signed `Int64` | Extra column vs clearer reads and no sign bugs |
| ADR-006 | Balance enforcement | Domain factory + deferred constraint trigger | Domain only; DB only | Two places to maintain vs a bad deploy cannot unbalance books |
| ADR-007 | Balance storage | Materialized balance rows + replay check | Compute on read; periodic snapshots | Write amplification vs O(1) reads and a lock target |
| ADR-008 | Concurrency | Pessimistic, ordered `FOR UPDATE`, `READ COMMITTED` | Optimistic version retry; `SERIALIZABLE` | Lower peak throughput on hot rows vs no retry storms; v2 sharding |
| ADR-009 | Idempotency | `(tenant, client, key)`, request hash, stored response, same transaction | Separate store; client-side only | Storage and retention vs exactly-once effect; retention window open (24h minimum) |
| ADR-010 | Holds model | Two-phase transfers | Separate holds table | More states vs one source of truth |
| ADR-011 | Currency scope | One currency per account | Mixed-currency accounts | More accounts vs simple per-currency checks |
| ADR-012 | Time model | `posted_at` + `effective_date` | System time only; full bitemporal | Two date semantics to explain vs defensible backdating |
| ADR-013 | Append-only guarantee | DB grants revoke `UPDATE`/`DELETE` for the app role | Convention; triggers that raise | Separate migration role vs history protected from app bugs |
| ADR-014 | Corrections | Full reversal only, one per journal | Partial reversals | More journals vs simple lineage |
| ADR-015 | Tenancy | Shared schema + `tenant_id` + RLS | Schema per tenant; DB per tenant | Noisy-neighbour risk vs cheap ops; RLS is defence in depth |
| ADR-016 | Identity provider | ASP.NET Core Identity (passkeys + TOTP) for people; prefixed API keys for machines | Keycloak; OpenIddict token server; Entra / Auth0 | About a week more work and a hand-built passkey UI vs no extra infrastructure and visible .NET security work; no custom crypto and no homemade token issuer |
| ADR-017 | Browser auth | Same-origin cookie session on the API host; no BFF, no tokens in the browser | Separate BFF with YARP; SPA with PKCE tokens | Console and API share one origin (Vite proxy in dev) vs no tokens ever exist in the browser |
| ADR-018 | Authorization model | Five roles, policy handlers, tenant from the authenticated principal only | Claims-only; external policy engine (OPA) | Coarse roles vs simplicity; role set may grow |
| ADR-019 | Event delivery | Transactional outbox + cursor API; webhooks v1.5 | Direct publish; CDC (Debezium) | Polling latency vs no lost or phantom events |
| ADR-020 | Approval seam | Commands as objects with an approval policy hook | Approval as separate workflow service | Pipeline indirection vs maker-checker without rewrites |
| ADR-021 | Audit evidence | Insert-only `security_audit`, per-tenant hash chain | Plain log table; external log service | Serialized chain writes per tenant vs tamper evidence |
| ADR-022 | PII policy | No PII in the ledger; opaque references only | Encrypt PII; crypto-shredding | Host apps must join for display vs no erasure conflict |
| ADR-023 | API style | REST minimal APIs, OpenAPI 3.1, generated clients | gRPC; both | Larger payloads vs easy embedding and demos |
| ADR-024 | Code structure | Modular monolith, feature folders, interfaces only at seams | Clean Architecture layers with repositories; microservices | Fewer abstractions to swap vs less ceremony |
| ADR-025 | Local orchestration and telemetry | .NET Aspire AppHost + OpenTelemetry | docker-compose only | Aspire learning curve vs one-command start and built-in dashboard |
| ADR-026 | Testing strategy | Testcontainers + property-based invariant tests + concurrency tests | Unit tests with in-memory DB | Slower CI vs testing real RLS, triggers and locks; CsCheck vs FsCheck open; test framework (xUnit v3, MSTest or TUnit) and runner (VSTest or Microsoft.Testing.Platform) open |
| ADR-027 | Console stack | React 19, Vite, TS strict, Tailwind v4, TanStack, shadcn/ui | Next.js; MUI | No SSR vs a light SPA served from the API’s origin |
| ADR-028 | Scope and positioning | Portfolio-first tiers; SOC 2-style controls; PCI out of scope | Claim SOC 2 / PCI alignment | Less marketing gloss vs credibility with reviewers |

Later ADRs, not yet decided: hot-account sharding (v2), reconciliation matching algorithm (v1.5), webhook signing scheme (v1.5), FX revaluation method (v2), library-mode packaging (v2), hosted demo hardening (v1.5).

## Spec generation manifest

Once this blueprint is approved, these twelve specs are generated in the order shown. Each one gets its decisions from the ADRs listed and adds no new decisions.

| Order | File | Covers | Source ADRs | Tier |
| --- | --- | --- | --- | --- |
| 1 | `domain-model-spec.md` | `Money`, `JournalEntry`, `PendingTransfer`, `Account`, `Period` aggregates, invariants, error codes | 004, 005, 006, 010, 011, 012, 014 | v1 |
| 2 | `schema-spec.md` | Tables, columns, indexes, generated columns, deferred trigger, grants, migration role, RLS policies | 002, 005, 006, 007, 013, 015 | v1 |
| 3 | `posting-pipeline-spec.md` | Command pipeline steps, locking order, dry-run, period checks, reversal flow, error mapping | 003, 007, 008, 009, 014, 020 | v1 |
| 4 | `holds-lifecycle-spec.md` | State machine, partial post, TTL sweeper, available-balance rules | 010, 008 | v1 |
| 5 | `authn-spec.md` | Identity setup, passkey + TOTP enrollment, recovery codes, cookie session lifetime and revocation, API key format, hashing, scopes and rotation | 016, 017 | v1 |
| 6 | `authz-policy-spec.md` | Role and permission matrix, policy handlers, tenant claim mapping, RLS session setup, approval policy hook | 015, 018, 020 | v1 |
| 7 | `api-contract-spec.md` | Endpoints, request and response shapes, idempotency headers, ProblemDetails codes, OpenAPI conventions, SDK | 009, 023 | v1 |
| 8 | `events-outbox-spec.md` | Outbox table, publisher, cursor API, `AsOf` reads; v1.5 webhook appendix | 019, 012 | v1 |
| 9 | `audit-observability-spec.md` | Security audit events, redaction rules, hash chain, OTel metrics and traces, replay check | 021, 025 | v1 |
| 10 | `testing-spec.md` | Property-based invariants, concurrency tests, fixtures, tenant isolation test, CI pipeline | 026 | v1 |
| 11 | `ui-console-spec.md` | Design tokens, formatter, five v1 views, passkey and TOTP screens, same-origin session handling, demo context bounds | 017, 027 | v1 |
| 12 | `hardening-v1_5-spec.md` | Maker-checker queue, reconciliation, FX conversion, metadata schemas, exports, webhooks, hosted demo | 020, 021, 022 | v1.5 |

## Risks and open items

The largest risk is scope creep past the 8–10 week v1 budget; the tier table is the guard, and anything not in the v1 column waits.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Scope creep into v1.5 features | v1 never ships | Tier table is binding; new ideas go to the ADR backlog |
| Hot-account lock contention | Throughput ceiling on fee and clearing accounts | Measure in the concurrency test; publish the number; sharding ADR for v2 |
| Deferred trigger cost at high line counts | Slower commits on large journals | Benchmark journals of 2, 10 and 100 lines; cap lines per journal if needed |
| RLS misconfiguration | Cross-tenant read | App-layer tenant filter plus the tenant isolation integration test in CI |
| Passkey UI built by hand | No React template exists for Identity passkeys; WebAuthn edge cases cost time | Use @simplewebauthn/browser for the browser ceremony and the .NET 10 Blazor template’s passkey flow as the reference |
| Hash-chain write serialization | Audit inserts queue per tenant | Chain per tenant, not global; measure under the concurrency test |

**Open items to settle while writing specs**

- Idempotency record retention beyond the 24-hour minimum, and the purge job.
- Maximum lines per journal and maximum TTL for holds.
- Currency exponent source: a static ISO 4217 table in code, or a reference table in the database.
- Property-testing library: CsCheck or FsCheck.
- Test framework and runner (ADR-026): xUnit v3, MSTest or TUnit, on VSTest or Microsoft.Testing.Platform.
- Whether dry-run rate limits are per tenant only or also per client.
