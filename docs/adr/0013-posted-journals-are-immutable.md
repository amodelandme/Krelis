# Posted Journals are immutable

A posted Journal keeps its original fields and its exact set of Lines. No one may add, change or remove a Line after posting. Adding a $500 Debit and a $500 Credit would change history even though every original row survives and the [balance check](0006-balance-enforced-in-domain-and-database.md) still passes.

## Decision

The application submits one complete new Journal to a PostgreSQL posting function. The function creates the Journal and all its Lines and applies the corresponding Posted Balance changes. It cannot attach Lines to an existing Journal. Retrying a committed request may return the stored response without writing again.

Ordinary Journals, Hold posts, Reversals and replacement Journals use this same operation. Keep the Journal, Lines, balance changes, idempotency record and outbox event in one transaction. Keep domain validation and the independent deferred balance check. Correct mistakes through [ADR-014](0014-corrections-by-full-reversal.md).

## Database permissions

- Give the application role permission to read authorized rows and execute the posting function. Deny direct writes to `journals` and `journal_lines`, including `INSERT`, `UPDATE`, `DELETE` and `TRUNCATE`. Check effective privileges, including role memberships.
- Use `SECURITY DEFINER` with a dedicated owner that has only the permissions needed for posting. The application cannot assume this role. Keep table ownership and migration rights separate. The function owner must remain subject to Tenant row-level security and must have no right to bypass it.
- Use a trusted `search_path` with `pg_temp` last. Qualify database objects by schema. Revoke default `PUBLIC` execution and grant execution to the application role in the transaction that creates the function. See [PostgreSQL function security](https://www.postgresql.org/docs/current/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY).

## Considered options

- Application checks alone leave other SQL paths open.
- Revoking only `UPDATE` and `DELETE` still permits the balanced pair above.
- Guarded direct inserts can work, but the database must distinguish construction from a later append. A single operation keeps that distinction out of application writes.

## Consequences

EF Core calls a PostgreSQL function for posting. This adds migration and integration testing work. A caller can still submit an invalid Journal, so PostgreSQL must independently enforce [all eight Journal rules](0006-balance-enforced-in-domain-and-database.md).

Test migrations on a separate copy. Restrict production migrations to a separate role and reviewed changes. Record maintenance activity in an audit trail the migration role cannot erase. Routine maintenance excludes rewriting financial history. V1 accepts residual risk from unrestricted administrators. Stronger controls and the trigger for revisiting them remain open.

## Acceptance checks

Run against PostgreSQL using the actual application role.

1. Post and commit a valid Journal J1 through the function. Verify its Lines and both Posted Balances. Post a separate valid J2 through the same function and confirm J1 is unchanged.
2. Snapshot J1, every field of its Lines and the affected Posted Balances. Attempt a direct insert of a valid offsetting pair into J1 in one statement. Require a permission error. Test direct Journal insertion and direct updates and deletes on both tables separately.
3. Attempt to append through the function using J1 as the destination. Require rejection. If the function generates the destination internally, verify callers cannot select J1 as the destination.
4. After each failed attempt, roll back and read committed state in a fresh transaction. Compare the original Journal, the exact Lines including multiplicity, and both Posted Balances with the snapshot.
5. Run the [Journal validation cases](../invariants.md#journal-validation-cases) through the function, including the separate check for deferred balance enforcement.
