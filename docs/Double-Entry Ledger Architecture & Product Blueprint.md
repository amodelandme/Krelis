# Double-Entry Ledger: Architecture & Product Blueprint

Dec 18, 2026 · @Jose Rodriguez-Marrero

**Product baseline approved on 2026-12-30.** Approval covers purpose, release scope and direction.

## Where to find decisions

This blueprint owns Krelis’s purpose, release scope and product direction. Use it to decide which capabilities belong in a release.

| Question | Authoritative source |
| --- | --- |
| Which architecture did we choose and why? | [ADRs by capability](#adrs-by-capability) · [Decision register](adr/README.md) |
| What does a domain term mean? | [Glossary](../GLOSSARY.md) |
| What must always hold? | [Invariants](invariants.md) |
| How must a feature behave and how do we verify it? | Approved specifications own detailed behavior, contracts and acceptance criteria. Use the [manifest](specs/README.md) to locate the relevant specification and its dependencies. |
| How should agents work and obtain approvals? | [Agent instructions](../AGENTS.md) and [workflow](agents/workflow.md) |

## Executive summary

The ledger is a multi-tenant, append-only double-entry service in .NET 10 on PostgreSQL, with a React + Vite console. The design calls for domain and database checks against unbalanced postings, double spending and edits to posted history.

- **Priority:** [Portfolio first, embeddable second](adr/0028-scope-and-positioning.md). V1 makes no API stability promise to external consumers.
- **Shape:** standalone REST service plus a thin .NET client SDK. Plan to add in-process NuGet support alongside the service after v1. Keep `Krelis.Domain` dependency-free.
- **Database:** [PostgreSQL only in v1](adr/0002-postgresql-first.md). Keep Domain and Application provider-independent and isolate database-specific persistence in Infrastructure.
- **Budget:** solo, part-time, about 8–10 weeks for Core v1.
- **Positioning:** designed with SOC 2-style controls (audit trail, least privilege, change approval). Exclude cardholder data. Make no SOC 2 certification, PCI DSS compliance or formal scope claims. Use [opaque customer references](adr/0022-opaque-references.md) and keep identity details outside the ledger.
- **License and delivery:** Apache 2.0. Target a [single local startup command](adr/0025-local-orchestration-and-telemetry.md) through Aspire AppHost; a recorded walkthrough ships with v1.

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
| Auth and controls | Passkeys or password plus TOTP, browser sessions, scoped API keys, five roles, Tenant isolation and audit evidence | Maker-checker approval queue, JWT validation for any configured OIDC issuer | OAuth client credentials via OpenIddict, mTLS clients |
| API | REST minimal APIs, OpenAPI 3.1, .NET SDK, generated TypeScript client | — | gRPC, in-process library mode |
| Console | Auth gate, Ledger Health + Trial Balance, chart of accounts tree, Journal Inspector + reversal drawer, Sandbox Simulator | Holds queue, Maker-Checker queue, Audit / Reconciliation diff | — |
| Operations | Aspire AppHost, OpenTelemetry, GitHub Actions CI with Testcontainers | Hosted demo with ephemeral tenants and nightly reset | — |

**Deferred** — Hot-account sharding, FX revaluation and library-mode packaging are v2 topics. Reconciliation matching, webhook signing and hosted demo hardening are deferred from v1 to v1.5. Their designs remain open.

### Definition of done for v1

- Every core invariant has a property-based test, and CI passes on GitHub Actions with Testcontainers.
- A published concurrency result: postings per second and p99 latency on one hot account, with zero balance drift.
- README with an architecture diagram, trust boundaries and a 5-minute quickstart.
- ADR-001 onward written, with the v1.5 and v2 backlog listed.
- The five console views polished and shown in a 3-minute demo video.

## ADRs by capability

Start with the relevant row. Check the [decision register](adr/README.md) for status and follow the linked ADRs for scope and dependencies.

| Working on | ADRs |
| --- | --- |
| Product scope and deployment | [028](adr/0028-scope-and-positioning.md), [001](adr/0001-deployment-shape.md) |
| Code structure and persistence | [024](adr/0024-modular-monolith.md), [002](adr/0002-postgresql-first.md), [003](adr/0003-data-access.md) |
| Money, Lines and currency | [004](adr/0004-money-as-integer-minor-units.md), [005](adr/0005-lines-as-positive-amount-plus-direction.md), [006](adr/0006-balance-enforced-in-domain-and-database.md), [011](adr/0011-one-currency-per-posting-account-and-journal.md) |
| Accounts and balances | [029](adr/0029-account-structure-and-lifecycle.md), [007](adr/0007-balance-storage.md), [008](adr/0008-account-lock-order.md) |
| Posting, concurrency and retries | [006](adr/0006-balance-enforced-in-domain-and-database.md), [008](adr/0008-account-lock-order.md), [009](adr/0009-posting-retries.md), [012](adr/0012-posted-time-effective-date-and-periods.md), [013](adr/0013-posted-journals-are-immutable.md), [020](adr/0020-command-approval.md) |
| Holds and settlement | [010](adr/0010-holds-with-multiple-partial-posts.md), [007](adr/0007-balance-storage.md), [008](adr/0008-account-lock-order.md), [012](adr/0012-posted-time-effective-date-and-periods.md), [029](adr/0029-account-structure-and-lifecycle.md) |
| Periods and closing | [012](adr/0012-posted-time-effective-date-and-periods.md), [008](adr/0008-account-lock-order.md), [018](adr/0018-authorization-model.md), [020](adr/0020-command-approval.md) |
| Reversals and Corrections | [014](adr/0014-corrections-by-full-reversal.md), [009](adr/0009-posting-retries.md), [013](adr/0013-posted-journals-are-immutable.md), [021](adr/0021-audit-evidence.md) |
| Tenant isolation and access | [015](adr/0015-tenant-isolation.md), [016](adr/0016-human-sign-in.md), [017](adr/0017-browser-sessions.md), [018](adr/0018-authorization-model.md) |
| Approvals and audit evidence | [020](adr/0020-command-approval.md), [021](adr/0021-audit-evidence.md), [018](adr/0018-authorization-model.md) |
| Customer references and privacy | [022](adr/0022-opaque-references.md), [015](adr/0015-tenant-isolation.md) |
| Events and notifications | [019](adr/0019-event-delivery.md), [016](adr/0016-human-sign-in.md), [021](adr/0021-audit-evidence.md) |
| REST API and SDK | [001](adr/0001-deployment-shape.md), [023](adr/0023-api-contract-and-clients.md), [004](adr/0004-money-as-integer-minor-units.md), [009](adr/0009-posting-retries.md) |
| Console and browser sessions | [027](adr/0027-console-stack.md), [017](adr/0017-browser-sessions.md), [023](adr/0023-api-contract-and-clients.md) |
| Local startup, telemetry and testing | [025](adr/0025-local-orchestration-and-telemetry.md), [026](adr/0026-testing-strategy.md) |

## System and security architecture

The [v1 service](adr/0024-modular-monolith.md) has two entry paths. Solid arrows cross trust boundaries at runtime. Dashed arrows point from each .NET project to the project it references.

```mermaid
flowchart TB
    browser["Browser · React console"] -->|Session cookie| api
    machine["Machine · Krelis.Client or direct REST"] -->|API key| api
    subgraph service["Ledger service"]
        api["Krelis.Api"]
        infra["Krelis.Infrastructure"]
        app["Krelis.Application"]
        domain["Krelis.Domain"]
        api -.-> infra
        api -.-> app
        infra -.-> app
        app -.-> domain
    end
    infra -->|Tenant context| db[("PostgreSQL · Row-level security")]
```

The API derives the Tenant from the authenticated principal. Neither client needs ledger database credentials. [Krelis.AppHost](adr/0025-local-orchestration-and-telemetry.md) coordinates local startup outside the request path.

## Risks and open items

The largest risk is scope creep past the 8–10 week v1 budget; the tier table is the guard, and anything not in the v1 column waits.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Scope creep into v1.5 features | v1 never ships | Tier table is binding; review scope changes separately |
| Hot-account lock contention | Throughput ceiling on fee and clearing accounts | Measure in the concurrency test; publish the number; sharding ADR for v2 |
| Deferred trigger cost at high line counts | Slower commits on large journals | Journals capped at 100 lines; benchmark 2, 10 and 100 |
| Administrator lockout | All TenantAdmins could lose access together | [Require two independently enrolled administrators](adr/0016-human-sign-in.md#minimum-tenantadmin-coverage). V1 has no platform recovery path. Emergency suspension can temporarily leave one active administrator without a recovery peer. |
| Security event loss | Rejection evidence can be lost during a prolonged outage | Deny access, retry within a bound using the same attempt ID and alert on exhaustion. [Review the audit evidence design after v1](adr/0021-audit-evidence.md#review-after-v1), prioritizing independent durable security event storage. |
| Privileged maintenance | An unrestricted administrator could rewrite history | Test migrations separately, review production changes, restrict migration access and keep audit evidence outside the migration role’s control. Stronger administrator controls deferred beyond v1. |
| RLS misconfiguration | Cross-tenant read | App-layer tenant filter plus the tenant isolation integration test in CI |
| Passkey UI built by hand | No React template exists for Identity passkeys; WebAuthn edge cases cost time | Use @simplewebauthn/browser for the browser ceremony and the .NET 10 Blazor template’s passkey flow as the reference |
| Hash-chain write serialization | Audit inserts queue within each Tenant or platform chain | [Serialize each chain independently](adr/0021-audit-evidence.md#chain-ordering) and measure contention under load |
