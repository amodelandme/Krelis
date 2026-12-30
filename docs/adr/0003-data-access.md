# Use EF Core 10 with targeted SQL

Use EF Core 10 in Infrastructure for routine queries, persistence and migrations. Use explicit SQL for operations that need precise PostgreSQL behavior, including transaction-local [Tenant context](0015-tenant-isolation.md), [ordered locking](0008-account-lock-order.md) and the [posting function](0013-posted-journals-are-immutable.md). Parameterize values and keep provider details inside [Infrastructure](0002-postgresql-first.md).

## Transaction boundary

For a posting, run EF Core and explicit SQL on the same connection in the same transaction. Keep the Tenant context and locks effective through completion. The posting function owns Journal, Line and Posted Balance writes. EF Core must never write those changes a second time from tracked entities.

## Acceptance evidence

On PostgreSQL, confirm the posting function succeeded inside the transaction, then force the outbox write to fail. From a fresh transaction verify there is no new Journal, Line, balance change, replayable success or outbox event for the posting. Retry the same request without the fault and verify exactly one complete posting commits. An error response alone could hide an independently committed Journal.

## Alternatives

Dapper alone would require hand-written SQL for routine operations. Using both tools would add a second mapping approach without a demonstrated need. Revisit if profiling identifies a material bottleneck that targeted SQL with EF Core cannot resolve.
