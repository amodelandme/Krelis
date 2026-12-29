# Corrections are full reversals, at most one per journal

Posted Journals are never edited. Never append Lines to the original. Post each Reversal and replacement Journal through the complete Journal operation in [ADR-013](0013-posted-journals-are-immutable.md). A Reversal is a new Journal that mirrors every Line of the original with the opposite Direction. A Correction is a Reversal followed by a new Journal recording the correct movement. An original Journal can have at most one Reversal. A Reversal cannot itself be reversed.

## Atomic Corrections

A caller can request a standalone Reversal to cancel a movement. When the caller requests a Correction, commit the full Reversal and replacement together or neither. Separate commits could leave the recorded amount at zero if the replacement fails or the client disconnects. The guarantee covers the ledger only. External transfers remain the caller’s responsibility.

Require an Accountant, an audited reason and authorization for the replacement. Use [one Idempotency Key](0009-posting-retries.md) for the entire command. Return both new Journal IDs on success and replay both on an identical protected retry.

1. Check both Effective Dates under the same [Period protocol](0012-posted-time-effective-date-and-periods.md). Assign the Reversal date under the rules below. Apply ordinary Period rules to the caller’s replacement date.
2. Acquire locks for the union of affected Accounts and balances in [ADR-008 order](0008-account-lock-order.md) before writing either Journal. Keep them through the transaction. A Correction can therefore hold more locks than a standalone Reversal.
3. Post the Reversal with its existing exemptions. Apply ordinary posting rules to the replacement, including Frozen and Closed Account checks. Evaluate [Balance Rules](0029-account-structure-and-lifecycle.md) against availability after the Reversal, before and after applying the replacement.
4. Validate each complete Journal independently. Commit both Journals, their Lines, links, balance changes, posting events and one stored command response together. Any failure rolls back all these changes. The original Journal still counts.

See the [atomic Correction cases](../invariants.md#atomic-correction-cases).

## External References and Correction history

The client supplies a distinct External Reference for each instruction, including a standalone Reversal. Within a Tenant and source, the original, Reversal and replacement each retain their own reference. Reversing a Journal never frees its reference. This protects against duplicate instructions even after [retry protection](0009-posting-retries.md) expires.

Link the Reversal and the replacement directly to the original Journal by ID, with separate relationships for each role. Enforce [Tenant ownership](0015-tenant-isolation.md) on both links. From the original, callers must be able to find both related Journals without changing the original or interpreting reference strings.

Sharing a reference across a business case would weaken duplicate protection. Clients must allocate distinct references, but can group related instructions in their own systems. V1 requires no case identifier or naming convention. See the [Correction reference cases](../invariants.md#correction-reference-cases).

## Recovery after Account closure

[Closure is permanent](0029-account-structure-and-lifecycle.md). If any original Line names a Closed Account, reject the entire Reversal with a specific Closed Account error. A Correction containing that Reversal also fails in full. Never omit Lines, reopen Accounts or redirect a posting. A balanced subset would still misrepresent the original movement.

The consuming application decides whether the shortfall represents a recoverable debt, a loss or another classification under the Tenant’s policy. It can submit a separate ordinary balanced Journal on eligible Accounts with its own External Reference and Idempotency Key. Krelis applies the usual posting rules and never chooses substitute Accounts. The original remains unreversed.

See the [closed Account recovery cases](../invariants.md#closed-account-recovery-cases).

## Considered Options

- **Partial reversals**: fewer journals for small fixes, but finding what remains of a journal means adding up every reversal of it.
- **Reversing a reversal**: allows undoing a mistaken reversal, but creates chains. Repost the original as a new journal instead.
- **Reversals subject to the balance rule**: keeps "never overdrawn" absolute, but a chargeback on an account already emptied could not be recorded.

## Consequences

- **Reversals skip the balance rule** and can overdraw an account. The loss is real and the book must show it. In return, a reversal needs the Accountant role and an audited reason.
- Reversals are allowed on frozen accounts and refused if any account is closed.
- A reversal takes the original's effective date if that month is `Open`. Otherwise it takes the first day of the earliest open month after it. `SoftClosed` does not count as open here.
- Each post against a hold creates a separate journal. A Reversal cancels only that Journal’s effect. The Hold’s Cumulative Amount Posted and Reserved Remainder stay unchanged. The Reversal never reopens a Hold.
