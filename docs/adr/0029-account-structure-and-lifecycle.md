# Accounts are created as posting or summary accounts, and stay that way

The chart of accounts is a tree. An account's kind is chosen at creation: a posting account takes lines, and a summary account only groups others. If a leaf were simply "an account with no children", adding a child to an account with postings would strand its balance on a parent. Every posting would also have to check for children being added at the same moment.

A child has the same Account Type as its parent (Asset under Asset). Account Type, Account Kind, currency and parent cannot change in v1.

Each posting account has a balance rule, checked against available balance under lock: `None`, `NoOverdraft` or `OverdraftLimit(n)`.

## Balance Rule changes

`OverdraftLimit(n)` requires a strictly positive number of Minor Units and sets the floor at −n. Reject zero and negative limits on creation and update. Require `NoOverdraft` for a zero floor. This gives each policy one representation and avoids silently changing a caller’s request. Apply the [canonical JSON format](0004-money-as-integer-minor-units.md#json-representation) to the limit.

A TenantAdmin may raise the floor above the current Available Balance. The audited change preserves existing balances and Holds. For each Account, compare Available Balance before and after the complete ordinary Journal or new Hold under lock. Reject for this rule only if availability decreases **and** ends below the floor. Allow a partial recovery, no change or a decrease ending exactly at the floor. See the [Balance Rule cases](../invariants.md#balance-rule-cases).

## Considered Options

- **Leaf status worked out from the tree**: one field fewer, with the problems above.
- **Checking the balance rule on every journal**: simpler to state, but an overdrawn account would refuse the deposit that partly repays it.

## Concurrency

Follow [ADR-008](0008-account-lock-order.md) for Account changes and competing operations. After acquiring the parent lock, child creation checks that the parent remains open and Summary Account closure checks all current children.

## Consequences

- The balance rule is checked only when a Journal's Net Effect on an Account, or a new hold, lowers its available balance. Two exceptions skip it: reversals (ADR-014) and posting an existing hold (ADR-010).
- A TenantAdmin can change the balance rule. The change is audited and affects only later journals and holds.
- `Frozen` is reversible. It blocks ordinary Journals, new holds and the posting of existing holds. Reversals, voids and expiry still work. Only posting accounts can be frozen.
- `Closed` is final. A posting account needs a zero posted balance and no Active Holds on either side of a transfer (unexpired `Pending` or `PartiallyPosted` Holds); a summary account needs every child closed. Nothing can be added to a closed account, including reversals. The caller chooses eligible Accounts for any [separate recovery Journal](0014-corrections-by-full-reversal.md#recovery-after-account-closure).
- Summary accounts have no currency and show one total per currency.
