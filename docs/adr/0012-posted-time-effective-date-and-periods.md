# Journals carry a posted time and an effective date, and periods govern the effective date

Posted Time (`posted_at`) is the immutable instant the database records for a Journal. Effective Date (`effective_date`) is the calendar date the Journal counts for. The caller supplies this date except for a Reversal, when the ledger assigns it under [ADR-014](0014-corrections-by-full-reversal.md). Keeping both lets a late item land in the right month while still showing when it was really booked.

## First Period

When opening its book, each Tenant chooses the first calendar month it covers. Allow for planned historical imports. This choice is immutable in v1, independent of registration and the first Journal. Reject every Effective Date before the first day of that month, including dates supplied by a later import. Extending history could double-count activity already included in opening balances.

Every calendar month starting with the first Period participates in the close and reopen rules, even without a stored row. Earlier months are outside the book. See the [first Period cases](../invariants.md#first-period-cases).

A Period controls which Effective Dates are accepted.

| State | Who can post |
| --- | --- |
| `Open` | Any role allowed to post |
| `SoftClosed` | Accountant with a reason for ordinary Journals. [Hold installments](0010-holds-with-multiple-partial-posts.md#period-eligibility) require Open even with both roles. |
| `Locked` | Nobody |

Months close forwards. An earlier month can never be more open than a later one, because posting to February would change March's opening balance.

## Reopening periods

Reopening a month makes it Open. Changing January can move February’s opening balance, so February cannot stay locked. The caller must explicitly acknowledge every month that will change. In v1, reopening any Locked month requires a TenantAdmin.

One request names the earliest month to reopen and lists each affected month with its expected state and version. The list must match exactly the SoftClosed and Locked months from the target onward, including the target. Months already Open need no acknowledgment. Apply all changes in one transaction. Under the Tenant lock, compare the exact list, states and versions. If any differ, change nothing and return the current months, states and versions for fresh review. Never silently expand the request.

For example, an admin selects January through May. If another admin locks June before validation, reject the request. Reopening January now requires acknowledging June too.

### Period state versions

Increment each Period’s version once per committed state transition, including changes caused by closing a later month or reopening a range. Preserve the version across a return to Open, even when the default state could otherwise be inferred. An unchanged month keeps its version. Posting a Journal alone never increments it.

Checking only the state would accept a review of January at Locked version 5 after another administrator reopened and relocked it at version 7. Reject that stale request even if nobody posted during the interval. This protects review of Period transitions. It does not certify that balances stayed unchanged. See the [reopening cases](../invariants.md#reopening-cases).

## Coordinating postings and period changes

Under PostgreSQL `READ COMMITTED`, lock the tenant row before reading period states. Use a separate statement after acquiring the lock to read the current states. Hold the lock until commit or rollback, even when the month has no stored period row.

- Every journal posting takes `FOR SHARE` and checks the effective period and the caller’s permissions. Concurrent postings can share this lock.
- Every soft close, lock and reopen takes `FOR UPDATE` on the same tenant row. This prevents a period change between a posting’s permission check and commit.

Lock the Tenant first. Follow [ADR-008](0008-account-lock-order.md) for the remaining locks in order, taking any required Hold and Account locks before balance locks.

## Database clock and effective date

After acquiring all affected balance locks, call PostgreSQL’s `clock_timestamp()` once to set `posted_at`. Do not use `now()` or `CURRENT_TIMESTAMP`. Both return the transaction start time, which can precede a wait for another posting to finish.

Convert that same instant to the tenant’s time zone (default UTC) to determine today’s calendar date. Reject any later `effective_date`. Posting updates stored balances immediately, so a future credit could otherwise become spendable early.

## Historical queries

A posted-time query filters committed journals by `posted_at`. A journal can commit after a report runs even though its timestamp falls before the report cutoff. Posted time therefore guarantees neither commit order nor an exact reconstruction of what a reader could see at that instant.

## Considered Options

- **System time only**: backdating is impossible, so late items land in the wrong month.
- **Full bitemporal history**: also versions the effective date, which append-only journals with reversals do not need.
- **Closing each month independently**: simpler to store, but lets a closed month's opening balance move.
- **Automatically reopen later months**: fewer steps, but an administrator can unintentionally allow new postings in months already signed off.
- **Reopen one month per request, latest first**: preserves ordering, but an interrupted sequence can leave later months open without enabling the intended correction.
- **Custom fiscal calendars**: out of scope for v1.

## Consequences

- Within the book, a month defaults to `Open` unless a Period change covers it. A missing row cannot override a later month’s closure.
- Closing a month closes every earlier month at least as far. Only months that have ended can be closed, so the current month is always open.
- Explicit acknowledgment adds work for long ranges. Clients can offer one checkbox per affected month and a single submission.
- A period change may wait for in-flight postings in the same tenant. While it holds the tenant lock, new postings for that tenant must wait.
