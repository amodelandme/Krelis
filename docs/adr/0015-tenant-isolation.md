# Relationships stay within one Tenant

Krelis shares a PostgreSQL schema across Tenants. Derive the caller’s Tenant from the authenticated principal, filter application queries by Tenant and enforce row-level security (RLS) using transaction-local Tenant context. Every relationship between Tenant-owned records must also enforce common ownership through a composite foreign key.

## Decision

Every Tenant-owned row has a non-null `tenant_id`. Use that same column in every outgoing reference to another Tenant-owned record. For example, a Line must satisfy both of these constraints.

```sql
FOREIGN KEY (tenant_id, journal_id) REFERENCES journals (tenant_id, id),
FOREIGN KEY (tenant_id, account_id) REFERENCES accounts (tenant_id, id)
```

Make each referenced pair unique. Existing single-column primary keys can stay. Require IDs for mandatory links. An optional link such as a parent Account may be absent, but any supplied ID must match within the row’s Tenant. Shared reference data without a Tenant owner is outside this rule.

## Considered options

An ID alone can identify a real Account in another Tenant. [PostgreSQL foreign key checks bypass RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), so a query that hides that Account cannot establish ownership of a stored link. [Composite foreign keys](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK) protect the relationship even when application validation is skipped.

## Consequences

Wider keys and indexes add storage and write costs. Keep database diagnostics internal. A caller must receive the same observable failure for an inaccessible target in another Tenant as for a missing target. Verify each protection separately using the [Tenant isolation cases](../invariants.md#tenant-isolation-cases).
