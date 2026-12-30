# Support PostgreSQL in v1 and keep ledger rules portable

PostgreSQL is the only supported database in v1. Its native controls let us enforce financial rules independently of application code. Supporting a second engine now would require another set of migrations, enforcement mechanisms and integration tests.

## Boundary

Keep Domain and Application independent of the database provider. Express what a posting must guarantee in ledger terms. Keep provider types, SQL, migrations and database error translation in Infrastructure. For example, Application can require that a posting observe a competing freeze after it commits. Infrastructure implements the [lock order](0008-account-lock-order.md) and [Period protocol](0012-posted-time-effective-date-and-periods.md). Passing a PostgreSQL exception or lock clause through an Application contract would violate this boundary.

Use the [controlled posting function](0013-posted-journals-are-immutable.md), [independent validation and deferred checks](0006-balance-enforced-in-domain-and-database.md) and [Tenant isolation](0015-tenant-isolation.md) as decided. A common ORM alone cannot establish these guarantees. Leave the data access tooling to ADR-003. Defer a provider selection layer until there is a second implementation to support.

## Evidence and future support

Check project dependencies and Application contracts for provider leakage. Exercise the guards against PostgreSQL with the application role. For example, bypass C# validation and submit otherwise valid Journals through the posting function. A balanced pair must commit. A pair out by one Minor Unit must fail without changing balances or retaining a Journal. Separately verify the deferred check as required by ADR-006.

Revisit when a concrete deployment needs another engine. Before claiming support, review affected ADRs, document equivalent enforcement and run the same behavioral cases plus engine-specific checks on each database. Preserving this boundary still leaves provider-specific work.
