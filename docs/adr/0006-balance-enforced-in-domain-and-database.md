# Journal validation in the application and database

The `Journal` factory refuses to build a journal whose debits and credits differ. A deferred constraint trigger checks at commit that `signed_amount` sums to zero per journal and currency. The domain gives callers a clear error; the trigger means a bad deploy or a stray script cannot unbalance the book.

A balanced pair of extra Lines can change a posted Journal without changing its total. [ADR-013](0013-posted-journals-are-immutable.md) prevents additions after posting.

## Decision

For every new Journal, the C# domain and application together enforce the same eight rules as PostgreSQL. Require at least two Lines, at most 100 Lines, positive amounts, Debit or Credit directions, one currency, existing Posting Accounts only, matching Account currencies and equal Debit and Credit totals. Resolve Account facts from stored records. Keep HTTP formatting and caller-facing validation messages in the application.

The [posting function](0013-posted-journals-are-immutable.md) receives the complete Journal. Enforce these rules independently through that operation, database constraints and the deferred balance trigger. Count the submitted Lines even when there are none. A trigger on Line insertion alone never sees an empty Journal. Two currency groups can each balance while violating the [single currency rule](0011-one-currency-per-posting-account-and-journal.md).

Use the [Journal validation cases](../invariants.md#journal-validation-cases) for both layers.

## Dry runs

A successful Journal dry run means the authorized posting passed all applicable checks against the state observed under the live posting locks. Execute the same write path through the final database writes. Explicitly force all pending deferred checks, including the balance trigger, before reporting success. Rolling back alone could skip a check that would reject a live commit.

Always roll back the simulation transaction before returning the result. Return before and projected after balances on success or the applicable errors on failure. Persist no Journal, Lines, balance change, outbox event or [retry result](0009-posting-retries.md). A dry run reserves no funds. A later live submission must validate again and can fail if conditions change.

Sharing the write path avoids divergence from live validation. It costs database work and can briefly delay other postings, so rate-limit dry runs per Tenant in v1. See the [dry run cases](../invariants.md#dry-run-cases).

## Considered Options

- **Domain only**: any code path that skips the factory can corrupt the book.
- **Database only**: errors arrive at commit, too late for a useful message, and the domain cannot be tested without PostgreSQL.

## Consequences

- Maintaining two implementations costs extra checks and tests. Exercise both against the same examples to detect drift.
- The trigger is deferred because a journal is unbalanced while its lines are still being inserted.
- Both layers enforce the 100-Line limit. This bounds the number of Lines the trigger must check per Journal. Reassess the cost before raising the limit. Lowering it would break callers.
