# Competing operations lock the same Account before deciding

In v1 the first transaction to acquire the conflicting Account lock can finish first. A freeze takes effect at commit. It does not cancel an in-flight posting that already holds the lock. Request arrival time gives no priority. A waiting operation must validate against the state left by the winner, including when the winner rolls back.

## Lock order

Under `READ COMMITTED`, acquire the resources the operation needs in this order. Keep locks until commit or rollback.

1. **Tenant.** Preserve the [Period protocol](0012-posted-time-effective-date-and-periods.md). Postings take `FOR SHARE` and read Periods in a separate statement after locking. Period changes take `FOR UPDATE`.
2. **Existing Hold.** Lock the Hold being posted, voided or expired. A new Hold has no existing row to lock.
3. **Accounts.** Lock all affected Account rows in ascending Account ID order, independent of Line order or transfer direction. Use mutually exclusive locks for competing decisions on the same Account.
4. **Balances.** After all Account locks, lock affected balance rows `FOR UPDATE` in ascending Account ID order.

Ordinary postings, Reversals, Hold creation and transitions, freeze, unfreeze, closure and Balance Rule changes must coordinate on the same affected Accounts. For child creation and Summary Account closure the shared row is the parent. Checking for Active Holds or children during closure must not introduce a later lock on an earlier resource.

After waiting, read current Account flags, Balance Rules, balances, Hold state and child membership as applicable in fresh statements under the locks. Recheck Hold deadlines after waiting. Preserve the [posting clock](0012-posted-time-effective-date-and-periods.md) and the [operation-specific exceptions](0029-account-structure-and-lifecycle.md). A stale pre-lock read cannot authorize a write.

## Consequences

This trades additional waiting on busy Accounts for a predictable decision point. A consistent order prevents opposite transfers from taking Account locks in reverse order. Giving a freeze priority over an in-flight posting would require cancellation coordination. Revisit if fraud controls require intervention before a freeze commits.

Exercise the [concurrency cases](../invariants.md#account-concurrency-cases) in both orders.
