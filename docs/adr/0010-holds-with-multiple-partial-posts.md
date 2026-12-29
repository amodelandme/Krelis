# Holds reserve funds and support multiple partial posts

A Hold reserves a fixed Original Hold Amount between two Posting Accounts. The number of installments and the amount of each installment may be unknown at creation. Each post creates a separate immutable Journal linked to the same Hold.

```text
Pending or PartiallyPosted
  ├── post less than the remainder, keep the rest ──► PartiallyPosted
  ├── post the remainder or mark a post final ──────► Posted
  ├── void ────────────────────────────────────────► Voided
  └── TTL passes ──────────────────────────────────► Expired
```

For an Active Hold, the Reserved Remainder equals the Original Hold Amount minus the Cumulative Amount Posted. A Hold that has ended reserves nothing. Holds and Journals use the same [on-demand reservation calculation](0007-balance-storage.md) under lock.

## Reservation at creation

Evaluate the intended Debit and Credit independently on each Account’s Normal Side. Reject a new Hold in v1 if neither balance would decrease. Such a Hold would reserve nothing. Applications that schedule future transactions own that workflow. This restriction applies only to creating a Hold. An ordinary Journal may increase both balances.

Check the Balance Rule on each decreasing Account under lock. Reserve the full amount on each such Account or reject the entire request. Both Accounts can decrease, but there is only one Hold and one shared limit on cumulative posts. See the [reservation cases](../invariants.md#hold-reservation-cases).

## Period eligibility

In v1, every partial or final Hold post requires an Open [Period](0012-posted-time-effective-date-and-periods.md) for the caller’s Effective Date. Check each installment independently. Even a caller with both Operator and Accountant permissions cannot settle a Hold in a SoftClosed or Locked month.

This keeps operational settlements out of months under accounting review. It limits late settlement without adding a reason field or a special authorization path. Revisit if historical settlement during review becomes necessary.

Reject the installment without changing the Hold, its reservation or its deadline. Creation, Void and expiry do not post Journals and require no Period check. See the [Hold Period cases](../invariants.md#hold-period-cases).

## Expiry decision

A Hold is Active only when its status is `Pending` or `PartiallyPosted` and `decision_time < expires_at`. At equality or later, an outstanding Hold reserves nothing, cannot be posted and no longer blocks Account closure, even before the sweeper records `Expired`. Earlier posts stand.

Use one database timestamp per decision across all affected Accounts and Holds. For a balance read, capture it once for the read. For writes, sample `clock_timestamp()` once after acquiring all [required locks](0008-account-lock-order.md). A Journal posting reuses the [posting instant](0012-posted-time-effective-date-and-periods.md) for this check. Request arrival and transaction start can precede a lock wait and cannot establish eligibility.

## Considered Options

- **One post per hold.** Simple when the final bill is known. Replacing the hold after each installment requires a fresh balance check that can fail even in a single transaction.
- **Several independent holds.** Works when the installments are known upfront. It cannot guarantee a single pool of funds for unpredictable payments.
- **A separate holds subsystem with its own balance logic.** Two sources of truth for available balance can disagree.
- **Holds as journals.** Every Posted Balance calculation would have to exclude pending amounts. Changing journal state would break the append-only rule.
- **Multi-line holds.** Each partial post would need a rule for splitting the amount across lines. Post fee splits as a separate journal.

## Consequences

- **A hold is a guarantee.** Check the balance rule at creation. Each post draws against the original guarantee, even if a reversal or a tighter rule means posting will overdraw the account. Freezing either account blocks further posts but still allows void and expiry.
- Posting $600 of a $1,000 hold leaves $400 reserved unless the caller marks the post final. A Final Post releases the unused $400. Posting the entire remainder always ends the hold.
- Each post must be positive and at most the Reserved Remainder. Lock the Hold, both Accounts and their balance rows in [ADR-008 order](0008-account-lock-order.md) before checking the remainder. Void and expiry follow the same order. Commit the journal, hold and balance changes together. Concurrent posts must never exceed the Original Hold Amount in total.
- For each Posting Account, check whether posting the Hold would decrease its balance on the Normal Side. Only then does the Reserved Remainder reduce Available Balance. A future increase contributes nothing to Available Balance.
- Void and expiry release only the remainder. Earlier journals stand. Reversing a linked journal never reduces the Cumulative Amount Posted, replenishes the hold or reopens it (ADR-014).
- A TTL is required at creation, at most 30 days. Partial posts never extend it. Apply the [expiry decision](#expiry-decision) at the original deadline.
