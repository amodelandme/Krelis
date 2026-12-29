---
name: efcore-patterns
description: EF Core 10 + Npgsql rules for the ledger's data access - reads, the posting write path, row locks, tenant session, transactions, migrations and tests. Use when touching DbContext, queries, migrations or Krelis.Infrastructure.
user-invocable: false
---

# EF Core patterns for the ledger

These rules exist because the ledger is append-only, multi-tenant (RLS) and lock-ordered. Generic EF advice you already know is not repeated here. ADR numbers refer to the Architecture & Product Blueprint.

## Reads

- Project to a response type with `Select`. Projections are never tracked, so tracking is moot.
- When you must materialize entities for a read, add `AsNoTracking()`.
- Keep EF's default tracking. Do not set `QueryTrackingBehavior.NoTracking` globally: the write path loads rows to change them, and with global no-tracking a forgotten `Update()` silently saves nothing.

## Append-only (ADR-013, ADR-014)

- Use the protected posting function for every new Journal, including Reversals and Hold posts. Never insert directly into `journals` or `journal_lines`. The function updates Posted Balances. Avoid a second tracked write or stale balance reads.
- Never write `Update`, `Remove`, `ExecuteUpdate` or `ExecuteDelete` against journals, journal lines or audit rows. The app role has no UPDATE/DELETE grant, so it fails at runtime anyway.
- A correction is a new reversal journal, never an edit.
- Only `account_balances` (and state rows such as holds and outbox) are ever updated, and only inside the posting transaction.

## Tenant session (ADR-015)

`SET LOCAL` cannot take a bind parameter. Use `set_config(..., true)`, which is transaction-local and can be parameterized:

```csharp
await db.Database.ExecuteSqlAsync(
    $"SELECT set_config('app.tenant_id', {tenantId.ToString()}, true)", ct);
```

Run it first thing inside every transaction. Never concatenate the tenant ID into SQL.

## Posting transaction (ADR-008)

Follow the blueprint lock order. The following abbreviated example assumes a valid new request and shows the transaction boundary. Acquire the Tenant lock, check Periods in a separate statement and lock any applicable Hold before the ordered balance locks.

```csharp
await using var tx = await db.Database.BeginTransactionAsync(ct);
await SetTenantAsync(db, tenantId, ct);

// ... lock Tenant, check Periods, lock any Hold ...
var balances = await db.AccountBalances
    .FromSql($"""
        SELECT * FROM account_balances
        WHERE account_id = ANY({accountIds})
        ORDER BY account_id
        FOR UPDATE
        """)
    .AsNoTracking()
    .ToListAsync(ct);

// ... take Posted Time, build and validate the complete Journal ...
// ... call the posting function on this transaction, then stage idempotency and outbox rows ...

await db.SaveChangesAsync(ct);
await tx.CommitAsync(ct);      // no catch/rollback needed: disposing an uncommitted tx rolls back
```

- `FromSql` with an interpolated string is parameterized. Never use `FromSqlRaw` with string concatenation.
- Dry-run is the same code path ending in `RollbackAsync` instead of `CommitAsync`.
- If a retrying execution strategy is enabled, the whole block above goes inside `db.Database.CreateExecutionStrategy().ExecuteAsync(...)`, with the transaction begun inside the callback. Each retry re-runs everything, including the idempotency check.

## Mapping

- Money is `long` minor units plus a `char(3)` currency (ADR-004). Never map amounts to `decimal`, `double` or `numeric`.
- `signed_amount` is a stored generated column: `HasComputedColumnSql("...", stored: true)`.
- Use the `DbContext` directly. There is no generic repository (ADR-024).

## Migrations

- Create migrations with `dotnet ef migrations add`. Remove only unapplied ones with `dotnet ef migrations remove`. Never delete or rename an applied migration file.
- Add schema objects EF cannot model with `migrationBuilder.Sql(...)` in `Up()`, each with a matching `Down()`: RLS policies, the deferred balance trigger, GRANT/REVOKE, the protected posting function and the security-definer API-key lookup function.
- Migrations run as the migration role, never as the app role (ADR-013).
- Local runs: use Aspire's EF Core migrations integration. Aspire's API changes between major versions, so read the current page at aspire.dev (integrations → Entity Framework Core → Apply migrations) before writing AppHost code. Do not hand-roll a migration worker from memory.
- Deployment: a migration bundle (`dotnet ef migrations bundle`) or an idempotent script (`dotnet ef migrations script --idempotent`).

## Lifetime

- `DbContext` is scoped, one per request.
- Hosted services (outbox publisher, hold sweeper, replay check) create a scope per unit of work, or use `IDbContextFactory<T>`. Never hold a context across iterations.

## Tests (ADR-026)

- Always run against real PostgreSQL via Testcontainers.
- Never use the InMemory provider or SQLite: neither has RLS, triggers, generated columns or row locks, so tests would pass on behavior production does not have.
