# Krelis invariants

[Money](#money-and-journals) · [Accounts](#accounts-and-balances) · [Holds](#holds) · [Reversals](#reversals) · [Periods](#time-and-periods) · [Posting](#posting-and-retries) · [Isolation](#isolation-and-audit) · [v1.5](#v15)

These are v1 design requirements unless marked otherwise. Implementation and test coverage are unverified. Written ADRs take precedence over the [blueprint][bp]. A **candidate** number links to the backlog until its ADR exists. See the [glossary](../GLOSSARY.md) for terms.

## Money and Journals

| Check | Invariant | Source |
| --- | --- | --- |
| Amount | Store whole `Int64` minor units and a known ISO 4217 code. Use the currency exponent only for parsing and display. | [ADR-004][4] |
| JSON | Exchange every monetary amount and balance as a canonical integer string in Minor Units. Preserve sign and digits through both generated clients and the console. | [ADR-004][4] · [Cases](#canonical-json-cases) |
| Arithmetic | Reject mixed currencies. Use exact wide sums and reject the whole posting if any final stored balance exceeds the symmetric range. Never wrap or use floating point. | [ADR-004][4] · [Blueprint][rules] |
| Line | Each Line belongs to one Journal and one Posting Account. Amount > 0. Direction is Debit or Credit. | [ADR-005][5] · [F1][f1] |
| Signs | Generate `signed_amount` in the database. Debits are positive and Credits negative for every Account type, including stored balances. | [ADR-005][5] |
| Normal Side | API and console show Asset and Expense as debit-normal. Negate stored balances for Liability, Equity and Revenue. Preserve overdrafts. | [ADR-005][5] · [Blueprint][rules] |
| Currency | All Lines and their Posting Accounts share one currency per Journal. Separately balanced currency groups still cannot share a Journal. | [ADR-011][11] |
| Size | Commit all 2–100 Lines of a Journal together or none. | [ADR-006][6] · [F1][f1] |
| Balance | Debits equal Credits per Journal and currency. The factory rejects imbalance. A deferred database trigger checks again at commit. | [ADR-006][6] |
| History | Preserve the posted Journal and its exact set of Lines. Never add, change or remove a Line after posting. | [ADR-013][13] · [ADR-014][14] |
| Posting access | The application submits complete new Journals through the posting function. It cannot write directly to `journals` or `journal_lines`. | [ADR-013][13] |
| Trial Balance | At any cutoff, total Debits equal total Credits within each Tenant and currency. | [ADR-006][6] · [Blueprint][rules] |

### Canonical JSON cases

Use [ADR-004][4] for OpenAPI, API validation and serialization, both generated clients and the console. Check the full decoded string before conversion. For each invalid input, send raw JSON to the API so a client cannot silently normalize it first. Keep the rest of the request valid and require a validation failure for that field with no posting.

| Case | Examples | Expected result |
| --- | --- | --- |
| Positive Line amount | `"125000"`, `"9223372036854775807"` | Accept with otherwise valid balances. Reject `"0"`, `"-125000"` and `"9223372036854775808"` for this field. |
| Signed balance | `"0"`, `"-125000"`, `"-9223372036854775807"` | Preserve each spelling. Exclude `"-9223372036854775808"` from stored balances. |
| Alternate spellings | `"00125000"`, `"+125000"`, `"125000.00"`, `"1.25e5"`, `"125,000"`, `" 125000 "`, `"125000\n"`, `"１２５０００"`, `""` | Reject each. Use `"125000"` as a passing control. |
| Zero and signs | `"-0"`, `"00"`, `"-01"` | Reject even in the signed format where `"0"` and `"-1"` are valid. Exercise the codec directly for output-only fields. |
| Wrong JSON type | `125000` | Reject the number even though it is exactly representable. |

Also run the [Money range cases](#money-range-cases) to catch rounding and accidental limits on report totals.

### Money range cases

Under [ADR-004][4], let `M = 9223372036854775807` Minor Units. Use one currency, open Posting Accounts without overdraft restrictions and fresh fixtures for each order. Use stored signs and debit-normal Account A in the ordering and Net Effect cases. Exercise posting in C# and independently through the PostgreSQL posting function.

| Guarantee | Example | Required observation |
| --- | --- | --- |
| Symmetric limits | Start a credit-normal Account at zero. Post a Credit of M, then in a separate fixture a Debit of M, each with an offsetting Line. | Commit stored balances −M and +M respectively. Display +M and −M on the Normal Side, preserving every digit. |
| Atomic range rejection | From +M add a Debit of 1. From −M add a Credit of 1. Use a fresh offsetting Account at zero in each case. | Reject both for range, including −9223372036854775808 which fits the storage type. Verify [rejection evidence](#journal-validation-cases) and unchanged balances for both Accounts. Reverse the movements inward by 1 as passing controls. |
| Order independence | From zero, post signed Lines A +M, A +1, A −1, B −M. Repeat with the middle two Lines swapped. | Both commit with A at +M and B at −M. The first order reaches M + 1 temporarily. Both Debit and Credit totals exceed M. |
| Wide Net Effect | Start A at −1. Post A +M, A +1, B −M and C −1 with B and C initially zero. | Commit A at +M, B at −M and C at −1. Narrowing A’s Net Effect before adding its opening balance would fail. |
| JSON round trip | Send USD amounts `"125000"` and `"9007199254740993"` through each generated client. Read back the amounts and a negative balance of `"-9007199254740993"`. | Inspect raw request and response token types and exact digits. Verify the console shows the large amount with cents 93 and preserves every digit on submission. Reject unquoted numeric inputs even for 125000. |
| Exact reports | In a fresh ledger post two balanced Journals of M and 2 using four distinct Accounts. Read the Trial Balance after each. | Both Debit and Credit totals must be JSON strings, first `"9223372036854775807"` then `"9223372036854775809"`. Verify currency and every digit through SDK and console. A signed report subtotal of −(M + 2) must preserve its minus sign. |

### Journal validation cases

[ADR-006][6] requires **each rule at both layers**. Use the same cases in the domain model, schema, posting pipeline and testing specs. Record application and database results separately for every row.

- **C#** — Exercise the domain factory or the application operation that resolves Accounts. Require the relevant validation failure before calling the posting function. An HTTP parsing error alone proves nothing about these checks.
- **PostgreSQL** — Bypass C# and call the [posting function][13] as the application role in the correct Tenant. Use valid, open Accounts and fresh request identifiers. Direct table writes test permissions instead. Attempt commit if the call succeeds.

Start with two different USD Posting Accounts A and B. Debit A and Credit B by 100 minor units each. Repeat with EUR Accounts as a valid single-currency control. For each change below, keep unrelated inputs valid and require rejection for the stated rule.

| Rule | Invalid case | What the test must distinguish |
| --- | --- | --- |
| Minimum 2 Lines | Submit zero Lines, then one Debit alone. | Require evidence of the minimum count check. A lone Debit also fails balance, so an imbalance alone cannot prove the minimum. |
| Maximum 100 Lines | Debit 100 distinct USD Accounts by 1 each and Credit another by 100. | All 101 Lines balance. Accept 99 Debits of 1 and one Credit of 99. |
| Positive amount | Set both amounts to zero, then both to −100. | Each pair sums to zero. Reject both and accept a pair of 1 each. |
| Valid Direction | Replace Credit with an unsupported direction. | Reject the direction even if treating every non-Debit as Credit would balance the Journal. |
| One currency | Combine the valid USD and EUR pairs in one Journal. | Each pair balances and matches its Accounts. Accept the pairs as separate Journals. |
| Existing Posting Accounts only | Replace B with a missing Account, then with a Summary Account. | Distinguish missing and non-posting targets. A Summary Account also lacks a currency. Check Account kind independently. |
| Matching Account currency | Keep both Lines in USD and target an existing EUR Posting Account for the Credit. | The Lines agree with each other. Check against the stored Account currency. |
| Equal totals | Debit 100 and Credit 99 in USD. | Both Lines are valid individually. Require an imbalance failure and verify the deferred check below. |

If the input type excludes an invalid value, verify that restriction at construction or conversion. When several checks overlap, isolate the specific check before claiming coverage. If currency comes solely from Accounts, demonstrate how the representation prevents a Line from contradicting its Account and still exercise the mixed Journal.

**Positive controls.** Require acceptance in C# and a successful database commit. Read back the exact Lines, including multiplicity, and the Posted Balance changes. For the USD pair expect +100 on A and −100 on B in stored units. For the 100-Line case expect +1 on each debited Account and −99 on the credited Account.

**Deferred balance check.** Show that an unbalanced write reaches the deferred trigger and fails at commit. An earlier rejection establishes only that the posting path rejects imbalance. If necessary, isolate the trigger in a disposable PostgreSQL test fixture. Keep the application role's grants unchanged.

**Rejection evidence.** Assert the specific validation error or database diagnostic before cleanup. A generic exception or unchanged snapshot after rollback cannot establish rejection. After failure, clear the failed transaction and read committed state in a fresh transaction. Compare Journals, exact Lines and affected Posted Balances with the pre-call snapshot. In posting pipeline tests also verify no successful idempotency record or posting event survives. A function-only test cannot prove atomicity for writes made by the application.

## Accounts and balances

| Check | Invariant | Source |
| --- | --- | --- |
| Tree | Only Summary Accounts group children. Each child has its parent’s type. Type, kind, currency and parent stay fixed in v1. | [ADR-029][29] |
| Kind | Posting Accounts accept Lines in one fixed currency. Summary Accounts accept no Lines, have no currency and report separate totals per currency. | [ADR-029][29] · [ADR-011][11] |
| Posted Balance | Replaying committed Lines must reproduce each stored Posted Balance exactly. | [Blueprint][rules] · [ADR-007][7] |
| Available Balance | Start with Posted Balance on the Normal Side. Calculate reservations on demand. Subtract each Active Hold’s Reserved Remainder if posting it would decrease that Account’s balance. Never count a future increase. | [ADR-010][10] · [Blueprint][rules] |
| Balance Rule | Under lock, check the resulting Available Balance only if a new Hold or the Net Effect of a Journal lowers it. Floors are unrestricted (`None`), zero (`NoOverdraft`) or −n (`OverdraftLimit(n)` with n strictly positive). | [ADR-029][29] |
| Exceptions | Reversals and posts against existing Holds skip the Balance Rule. TenantAdmin changes are audited and apply prospectively. | [ADR-029][29] · [ADR-010][10] · [ADR-014][14] |
| Frozen | Only Posting Accounts can freeze. Block ordinary Journals, new Holds and Hold posts. Allow Reversals, Void, expiry and unfreezing. | [ADR-029][29] |
| Closure | A Posting Account needs zero Posted Balance and no active Holds on either side. A Summary Account needs every child Closed. Closure is permanent and bars all new activity, including Reversals. | [ADR-029][29] |

### Balance Rule cases

Exercise [ADR-029][29] with open USD Accounts and eligible offsetting Lines. Use independent fixtures. Verify both the operation result and committed state.

- **API and domain.** On creation and update, accept `NoOverdraft` and `OverdraftLimit` with limit `"1"` (one cent). Reject `"0"` and `"-1"` specifically for a nonpositive limit. Verify no Account was created or that the previous rule remains unchanged. A successful response that substitutes `NoOverdraft` fails this check.
- **Tightening.** As TenantAdmin change an Account with −$1,000 available under a $5,000 overdraft limit to `NoOverdraft`. Verify the stored rule, audit record and unchanged balances. Reject a new $1 decrease through either an ordinary Journal or a new Hold. Verify the Balance Rule failure and no financial changes.
- **Net Effect.** From that same −$1,000 starting point, combine −$500 and +$700 on the Account in one balanced Journal. Accept both Line orders and verify −$800 available. Repeat with −$500 and +$500 and verify a committed Journal with −$1,000 still available. Unchanged balances alone cannot prove acceptance.
- **Exact floor.** With $100 available under `NoOverdraft`, allow a $100 decrease and reject $100.01. With a one-cent overdraft limit, allow $100.01 and reject $100.02.
- **Existing guarantees.** With $100 posted and a $500 overdraft limit, reserve $300 against the Account, then switch to `NoOverdraft`. Honor the existing Hold in full. Verify −$200 posted, zero reserved and −$200 available. Separately reverse an eligible $200 deposit after its funds have been spent down to zero. Allow the Reversal to leave −$200 under `NoOverdraft` ([ADR-010][10], [ADR-014][14]).

## Holds

| Check | Invariant | Source |
| --- | --- | --- |
| Creation | Reserve a fixed amount between one debit and one credit Posting Account. Start `Pending`. Require at least one decrease on the Normal Side. Check the Balance Rule and reserve the full amount on every decreasing Account. No Period check yet. | [ADR-010][10] · [F3][f3] |
| Capacity | For an Active Hold, Reserved Remainder = Original Hold Amount − Cumulative Amount Posted. Each post must be positive and ≤ the remainder, even under concurrency. | [ADR-010][10] |
| Installment | Lock the Hold, Accounts and balances in [ADR-008 order][8] before checking capacity. Each post creates a separate linked Journal. Its Effective Date must fall in an Open Period for both partial and final posts, regardless of additional permissions. Either Account being Frozen blocks the post. | [ADR-010][10] · [ADR-012][12] |
| Partial | A non-final post below the remainder leaves the unused amount reserved and the Hold `PartiallyPosted`. | [ADR-010][10] |
| Final | A Final Post or a post consuming the Reserved Remainder ends the Hold as `Posted`. Release any unused amount. | [ADR-010][10] |
| Deadline | Require a TTL of at most 30 days from creation. Never extend it. Sample one database instant per decision after any required locks. At or after expiry, reject Hold posts, release the remainder and ignore the Hold for closure even before the sweeper runs. | [ADR-010][10] |
| Release | Void and expiry end active Holds as `Voided` or `Expired`. Earlier Journals stand. Terminal Holds reserve nothing and accept no posts. | [ADR-010][10] |
| Atomicity | Commit each linked Journal, Cumulative Amount Posted, balances and outbox event together. Every other Hold transition also writes an event. | [ADR-010][10] · [F3][f3] |

### Hold Period cases

Use an unexpired Hold with 100 minor units reserved, eligible Accounts and an otherwise valid Effective Date. Repeat each case on a fresh fixture with a 40-unit partial post and a 40-unit Final Post. Vary only the permissions and the state of the Effective Date’s Period.

| Permissions | Open | SoftClosed | Locked |
| --- | --- | --- | --- |
| Operator | Accept | Reject for Period | Reject for Period |
| Accountant alone | No Hold permission | No Hold permission | No Hold permission |
| Operator and Accountant | Accept | Reject for Period | Reject for Period |

- On success verify one linked Journal for 40 and the exact balance changes. A partial post leaves 60 reserved. A Final Post releases the remaining 60.
- On rejection verify the relevant denial and read fresh committed state. The Hold status, cumulative amount, reservation, deadline, balances and Journals remain unchanged. No posting event or successful retry record appears.
- Post one installment while the previous month is Open, then soft-close that month. With both roles, reject another installment dated in that month even when submitted in the current Open month. Preserve the first Journal. An authorized ordinary Journal with a reason can still post in the SoftClosed month.
- Verify creation, Void and expiry operate independently of Period closure.

### Hold deadline cases

Use controlled decision times on either side of the deadline and exactly at equality. Run each observation in a fresh fixture with the sweeper paused. Repeat for Pending and PartiallyPosted Holds. For availability and posting use $1,000 posted and $600 remaining on a decreasing Account. For closure use an otherwise eligible zero-balance Account on the increasing side of the Hold.

| Decision time | Available before posting | Post remaining $600 | Close increasing Account |
| --- | --- | --- | --- |
| Just before expiry | $400 | Accept once | Reject for Active Hold |
| Exactly at expiry | $1,000 | Reject as expired | Allow |
| Just after expiry | $1,000 | Reject as expired | Allow |

Exercise equality deterministically with a fixed time in the rule test. Separately, in PostgreSQL, start a Hold post before expiry and observe it waiting on the last required balance lock. Release the lock after expiry but before lock timeout. Require an expiry rejection with no new Journal, balance change or change to Cumulative Amount Posted. Repeat with the lock released in time and verify one successful post. Check that both Accounts use the same decision instant as `posted_at` on success.

### Delayed sweeper cases

Use a $1,000 Posted Balance under NoOverdraft with one $600 reservation expiring at 11:00. Delay the sweeper until 11:05. Verify [ADR-007][7] with independent fixtures.

- At 10:59 verify $400 available. At 11:01 verify $1,000 available while the Hold still reads Pending. Run the sweeper and verify Expired, one expiry event and unchanged $1,000 availability.
- An otherwise valid $800 payment must fail at 10:59 and succeed at 11:01. After posting, verify $200 posted and available both before and after the sweeper runs.
- Repeat the read case with a PartiallyPosted Hold whose remaining reservation is $600 and another $100 reservation that stays active. Expect $300 before expiry and $900 afterward, including after the sweeper runs.

### Hold reservation cases

Use distinct open USD Posting Accounts in the same Tenant with `NoOverdraft`, no other Holds and a valid TTL. Start the Debit Account at $6,000 and the Credit Account at $10,000 on their Normal Sides. Request a $3,000 Hold. Each pair below shows Available Balances in dollars, Debit Account first. For accepted cases post $1,000 without marking it final, then Void the remainder.

| Debit Account → Credit Account | At creation | After partial post | After Void |
| --- | --- | --- | --- |
| Cash (Asset) → Customer Deposits (Liability) | Reject, keep 6,000 / 10,000 | — | — |
| Accounts Payable (Liability) → Loan Payable (Liability) | 3,000 / 10,000 | 3,000 / 11,000 | 5,000 / 11,000 |
| Travel Expense (Expense) → Cash (Asset) | 6,000 / 7,000 | 7,000 / 7,000 | 7,000 / 9,000 |
| Accounts Payable (Liability) → Cash (Asset) | 3,000 / 7,000 | 3,000 / 7,000 | 5,000 / 9,000 |

- **Neither decreases.** Assert rejection specifically because there is nothing to reserve. Verify no Hold, reservation, Journal or Hold creation event persists. In a separate fixture the same Debit and Credit must succeed as an otherwise valid ordinary Journal.
- **One or both decrease.** Verify one Pending Hold, unchanged Posted Balances and no Journal at creation. Each decreasing Account reserves $3,000, then $2,000, then zero. An increasing Account reserves zero throughout. The partial post creates exactly one Journal and leaves one shared $2,000 remainder. Void preserves that Journal and both Posted Balances.
- **Both decrease.** After the partial post, reject a $2,001 draw even though each Account has $2,000 reserved. Verify both reservations remain intact. Separately repeat creation with only one Account at $2,999, trying each side in turn. Require a Balance Rule rejection and no reservation on either Account. At $3,000 on both sides creation must succeed.

## Reversals

| Check | Invariant | Source |
| --- | --- | --- |
| Full mirror | Link to the original Journal. Keep every Account, amount and currency. Swap every Direction. A balanced subset still fails. | [ADR-014][14] |
| One per original | At most one Reversal may target a Journal, even concurrently. Enforce uniqueness on the original Journal reference. | [ADR-014][14] · [Blueprint][rules] |
| No chains | Reject a target whose own `reverses_journal_id` is non-null. To correct a mistaken Reversal, post a new Journal. | [ADR-014][14] |
| Permission | Require an Accountant and an audited reason. Allow Frozen Accounts and skip the Balance Rule even if an overdraft results. If **any** original Account is Closed, reject the entire Reversal or Correction with a specific Closed Account error. | [ADR-014][14] · [ADR-029][29] |
| Effective Date | Keep the original date if its Period is Open. Otherwise use the first day of the earliest later Open month. Skip SoftClosed months. | [ADR-014][14] · [ADR-012][12] |
| Hold link | Reverse only the selected installment. Never reduce the Cumulative Amount Posted, restore the Reserved Remainder or reopen the Hold. | [ADR-014][14] · [ADR-010][10] |
| Correction | Use one Idempotency Key and one transaction for the full Reversal and replacement. Apply ordinary replacement checks after the Reversal. The client supplies three distinct External References. Both new Journals link to the original within the same Tenant. | [ADR-014][14] · [F2][f2] |

### Closed Account recovery cases

1. Post a four-Line Journal in one currency. Debit A 100 and credit B 100, then debit C 60 and credit D 60, all in minor units. Start with zero balances and no Holds. In a separate Journal debit D 60 and credit C 60. Close C and D at zero. Keep A and B eligible.
2. As an authorized Accountant with a reason, request a full Reversal. In a fresh fixture request a Correction with an otherwise valid replacement using only eligible Accounts. In both cases require the specific Closed Account error. The A and B pair balances by itself, so a balance check alone would miss an incomplete Reversal.
3. In a fresh transaction compare all Journals, Lines and Posted Balances with the snapshot after closure. C and D remain Closed. Verify no Reversal or replacement link, substitute Journal, posting event or successful retry record was added.
4. Separately submit a valid balanced ordinary Journal using caller-selected eligible Accounts and fresh identifiers. Verify only the requested movement posts and the original remains unreversed.

### Atomic Correction cases

Use an authorized Accountant with an audited reason and distinct External References. Inspect committed state in a fresh transaction.

- **Success and replay.** Correct 10,000 to 8,000 minor units. Verify the two new linked Journals independently, their exact Lines, two posting events, one retry record and a net movement of 8,000. Lose the response and retry. Require the same two IDs and unchanged counts. Change only the replacement amount under the same key and require 422.
- **Rollback after a write.** Make the replacement fail after the Reversal has been written inside the transaction, for example by injecting a failure at the second posting call. Verify the first write occurred before the failure. Neither new Journal, its Lines, links, posting events nor a successful retry record may survive. Compare all balances to the pre-call snapshot. The original 10,000 still counts.
- **Frozen Account.** Freeze an Account used by both Journals. Require the Correction to fail specifically on replacement eligibility and leave the original intact. An authorized standalone Reversal of that original must still succeed. A caller without replacement authorization cannot complete a Correction.
- **Balance order.** A NoOverdraft Account with no reservations has 20 available after a payment of 100. Reversing it restores 120. A replacement payment of 80 must succeed and leave 40. From the same initial fixture, a replacement of 121 must fail and leave 20. Check the replacement against the post-Reversal balance in both cases.
- **Dates.** Lock the original month. Verify the Reversal uses the first day of the earliest later Open month and the replacement uses a distinct eligible caller date. Repeat with a Locked replacement date and require no new Journals.
- **Concurrent cancellation.** Race an authorized standalone Reversal against a Correction of the same original with different keys and references. In both winning orders, verify exactly one Reversal and a replacement only when the Correction wins.

### Correction reference cases

- For one Tenant and source, record an original payment of 10,000 minor units, its full Reversal and a replacement of 8,000. Use unrelated references `A17`, `Q42` and `B98` without shared metadata. Look up the original by source and reference. From it find exactly the correct Reversal and replacement IDs, verify both links back to the original and confirm each reference resolves to its own Journal. Verify the original Lines are unchanged and the net payment is 8,000.
- Repeat an identical successful request within the retry window. Expect the original success and IDs, with no fourth Journal or extra posting event. Separately submit a new instruction with a fresh key and the original reference after reversal and again after retry expiry. Expect 409 with the original Journal ID and unchanged balances.
- Reject a Reversal missing its External Reference. In separate fixtures, attempt each link to a foreign Tenant’s Journal and verify rejection without disclosing that Journal. Allow the same reference under another source or Tenant.

## Time and Periods

| Check | Invariant | Source |
| --- | --- | --- |
| Posted Time | After all balance locks, call database `clock_timestamp()` once. Store that immutable instant as `posted_at`. | [ADR-012][12] |
| Future dates | Derive today from that same instant in the Tenant’s time zone (default UTC). Reject later Effective Dates. | [ADR-012][12] |
| First Period | The Tenant chooses its earliest month at book setup. It is immutable in v1. Reject earlier Effective Dates, including imports. | [ADR-012][12] |
| Period access | Within the book, default to Open only when no close applies. Include months without stored rows. SoftClosed permits ordinary Journals only for an Accountant with a reason. It prohibits Hold installments. Locked accepts nobody. | [ADR-012][12] |
| Closing | Close only ended months. An earlier month can never be more open than a later month. Close earlier months at least as far. | [ADR-012][12] |
| Reopening | Acknowledge exactly the target and all later non-Open months with expected states and versions. Any Locked month requires TenantAdmin. Reopen all atomically or return current requirements without changes. | [ADR-012][12] |
| Coordination | Under `READ COMMITTED`, lock the Tenant first. Postings take `FOR SHARE`, Period changes take `FOR UPDATE`. Read Periods in a separate statement after locking. Hold locks until commit or rollback. | [ADR-012][12] |
| As-of reads | Sum committed Lines by Posted Time or Effective Date cutoff. Posted Time gives neither commit order nor a guarantee of what was visible at the cutoff. | [ADR-012][12] · [Events][events] |

### First Period cases

Open a book in April 2026 with January 2026 as its first Period. Use otherwise valid postings and an authorized caller.

- Before any posting, reject December 31, 2025 for the date boundary. Accept January 1, 2026 while Open. Verify the boundary remains January after a later attempt to import December activity. A rejection must leave no Journal, balance change or posting event.
- Start with no February row. Lock March after it ends. Verify January, February and March are Locked and reject a February posting. Reopening January as TenantAdmin requires exactly those three months, each expected Locked with its current version. Omit February and verify none change. Submit the complete list and verify all three reopen together. December remains outside the book.

### Reopening cases

- Lock January through March. Have one TenantAdmin review all three. In a separate transaction another TenantAdmin reopens March alone, then locks it again in a subsequent transaction without posting. Only March’s version advances, by two. Submit the original January request. The month list and states still match. Require rejection, the current list with all states and versions, and no changes to any month. After fresh review, resubmit with the current versions and verify all three open atomically, each version advancing once.
- Repeat with current versions but an incorrect expected state for February. Require the same atomic rejection. This catches a check that compares versions alone.
- Close March over previously Open January and February. Verify each month’s version advances once, including months that had no stored row. Post an authorized ordinary Journal with a reason in a SoftClosed month and verify its version stays unchanged.

## Posting and retries

| Check | Invariant | Source |
| --- | --- | --- |
| Lock order | Acquire required locks in order. Tenant, existing Hold, all Accounts by ascending ID, then balances by ascending Account ID. Read current state under lock. See [ADR-008][8]. Financial row lock timeout returns 503 with `Retry-After`. | [ADR-012][12] · [Pipeline][pipe] · [F1][f1] |
| Atomic posting | Journal, Lines, balance changes, idempotency record and outbox event commit together. A rollback leaves none of those changes. | [Pipeline][pipe] · [ADR-019][19] |
| Idempotency | Require a key per Tenant and stable Client. Wait up to 500 ms for the claim, then return 409 if still busy. For seven days from commit replay matching operation, target and payload or return 422 on mismatch. Replay never extends protection. | [Pipeline][pipe] · [ADR-009][9] · [F11][f11] |
| External reference | Within one Tenant, each `(source, external_ref)` pair is unique. Reuse for another instruction returns 409 with the existing Journal ID, including after reversal or retry expiry. A protected identical retry replays success. | [F6][f6] |
| Dry run | Use live authorization, locks and posting checks. Force deferred checks before success. Always roll back, leaving no reservation or consumed key. Rate-limit per Tenant. | [ADR-006][6] · [ADR-009][9] · [F11][f11] |
| Events | Each committed change has an outbox record. A rolled-back change produces no event. Deliver at least once in publication order per Tenant. Resume by Delivery Position and recognize duplicates by stable Event ID. | [Events][events] · [ADR-019][19] |

### Security notification cases

For [ADR-019](adr/0019-event-delivery.md#restricted-security-notifications), interleave financial events with both recovery paths and emergency suspension. Use separate consumers with financial-only and notification-only permissions, a page size of one and independent restarts. Verify each receives all and only its authorized events, even when the other consumer has advanced. A foreign Tenant or unauthorized consumer must gain no access by presenting another consumer’s Cursor.

Inspect the Event ID, action, occurrence time and opaque recipient references. Verify only the owner is targeted for completed recovery and both administrators for suspension, even before deferred audit reconciliation. Exclude contact details, credentials and audit payloads. Confirm rollback produces no event and redelivery preserves the Event ID. Test the Tenant service boundary separately from end-user receipt.

**Consumer outage.** Save a notification consumer’s returned Cursor and stop polling. Suspend a compromised administrator. Before resuming, verify the committed outbox record, immediate rejection of the target’s existing session and denial of fresh sign-in. Resume from the saved Cursor within retention. Match the notification to its original Event ID and intended recipients. Simulate a failed downstream delivery and verify the suspension remains effective without a delivery acknowledgment. Repeat with completed recovery and verify the replacement remains usable while old sessions remain revoked.

### Event delivery cases

Use independent transactions, explicit synchronization and a page limit of one. Resume only from Cursors the API actually returned. Compare the observed Event IDs with the committed changes after publication catches up. Repeats are allowed.

- **Late commit.** Pause A after assigning outbox ID 100. Commit B with ID 101, publish it and save the Cursor after B. Commit A. Require A to appear on resumption, even if the consumer saw an empty page while A was pending.
- **Rollback.** Repeat but roll A back. Publish another event C. A must never appear and the abandoned ID must not block C.
- **Publisher race.** Pause one publisher before making its assigned position durable. Attempt later publication for the same Tenant concurrently. No returned Cursor may pass an unresolved earlier position. Release the first publisher and verify both events remain reachable across pages.
- **Restart.** Interrupt publication before durability and again after publication but before acknowledgment in separate runs. Restart and resume. Require eventual delivery of every committed event, unchanged IDs on repeats and no rolled-back event. Replay a page after a consumer crash before saving progress and check a deduplicating consumer applies each effect once.
- **Isolation.** Interleave two Tenants with overlapping position ranges. Check each stream against its own committed changes. Advancing one must never skip or expose events in the other.

### Dry run cases

Exercise the Journal endpoint against PostgreSQL. After each simulation, inspect a fresh transaction. Compare Journals, Lines, Posted and Available Balances, reservations, outbox and retry records to the pre-call snapshot. Check the actual response as well. An unchanged ledger alone could mean the simulation skipped posting entirely.

- **Deferred rejection.** In an isolated test database, use a test-only deferred constraint trigger that rejects a designated otherwise valid posting with a distinctive diagnostic. Confirm the live write reaches commit and fails there. Require the same diagnostic from the simulation before rollback. Verify the real balance trigger separately in the [Journal validation cases](#journal-validation-cases).
- **Projection and key reuse.** With 100 available, no Holds and a zero floor, simulate a payment of 75. Require before 100 and projected after 25, plus the corresponding counterparty change. Submit live with the same unused key and reference. Verify one new Journal, actual balances matching the projection and one posting event.
- **Changed state.** Repeat from 100. After simulation, commit a competing payment of 40. Verify 60 remains available. The live payment of 75 must fail the Balance Rule. This catches both an unintended reservation and a replay of simulated success.
- **Access and locking.** Compare live and simulated denials for an unauthorized caller and a Frozen Account separately. Have a concurrent transaction freeze the Account while holding its lock. Observe the simulation wait, then commit the freeze within the lock budget. Require rejection against the new state. Exclude the competing transaction’s own changes from the rollback comparison.

### Posting retry cases

Exercise [ADR-009][9] with authorized callers and valid inputs. Use independent PostgreSQL transactions and observe actual contention before releasing the winner. Check for the original success response so a duplicate External Reference error cannot pass as a replay.

| Case | Evidence |
| --- | --- |
| Lost success | Commit while a matching retry waits within budget. Drop the first response and retry again with a rotated credential. Compare original status, body and Journal ID. In fresh committed state verify one Journal, exact Lines and balance deltas, and one posting event. |
| Busy key | Hold the claim beyond 500 ms. Check that the duplicate waited and returned retryable 409 without posting. Commit the winner and verify a later replay. Exercise a financial row lock timeout separately for 503. |
| Rollback | Roll back the claimant after writes. Check that no changes survive and the waiting caller can post once. Separately reject for insufficient funds, deposit funds and retry the same key successfully. |
| Mismatch | Vary only the target between two eligible Holds with identical bodies. Also vary operation or payload separately. Require 422 and unchanged Holds, Journals, balances and events. The original request still replays. |
| Scope | Reuse a key independently across Clients in one Tenant and across Tenants. Each caller retrieves only its own result. |
| Expiry | With a controlled clock, distinguish commit from request arrival. Replay just before seven days. Verify the original window ends at seven days even if cleanup is late. The original Journal remains. |

### Account concurrency cases

Test [ADR-008][8] against PostgreSQL with two independent transactions. Start from a fresh fixture in each order. Pause the winner after it acquires the contested lock, start the competitor and observe it blocked by the winner before releasing the winner. Use explicit synchronization with a bounded wait. A sleep, timeout or sequential execution cannot establish contention.

| Operations A and B | A commits first | B commits first |
| --- | --- | --- |
| A freezes an Account. B attempts an ordinary posting, new Hold or existing Hold post in separate cases. | Reject B as Frozen. An existing reservation remains intact. | B succeeds once, then A freezes the Account. Preserve B’s effects. |
| A closes an eligible zero-balance Account. B posts a deposit. | Reject B as Closed. | Reject A for the new nonzero balance. |
| A closes an eligible zero-balance Account. B creates a valid Hold naming it as the increasing side. | Reject B as Closed. | Reject A for an Active Hold even though the Posted Balance remains zero and this side reserves nothing. |
| A closes a Summary Account with only Closed children. B adds an open child. | Reject B because the parent is Closed. | Reject A because an open child exists. |
| A sets NoOverdraft. B makes an ordinary withdrawal from zero allowed under the previous limit. | Reject B under the new floor. | B succeeds and A may tighten the rule without changing the negative balance. |
| A voids an Active Hold. B posts its full remainder before expiry. | Reject B and release the reservation once. | Reject A. Preserve the single linked Journal and consumed remainder. |

- For every run assert the specific outcome of each operation. Read committed state in a fresh transaction. Check flags, parent and child records, exact Journals and Lines, balances, Hold status and remainder, and outbox effects as applicable. A rejected write must leave no financial effects.
- Roll back a blocking freeze and verify the waiting eligible posting succeeds. For an expiring Hold, delay the post across the deadline while it waits for an Account lock. Require rejection even before the expiry worker runs. Verify subsequent expiry releases no funds twice.
- For opposite transfers between Accounts 100 and 200, verify each attempts Account 100 before 200 and both Account locks precede balance locks in the same order. Exercise each transfer as the waiter. Require both valid transfers to commit once. Matching final balances alone could hide two missing Journals.

## Isolation and audit

| Check | Invariant | Source |
| --- | --- | --- |
| Tenant | Derive Tenant identity only from the authenticated principal. Every tenant-owned row belongs to one Tenant. Enforce isolation in queries and through row-level security with transaction-local Tenant context. | [Isolation][tenant] · [ADR-015][15] |
| Ownership | Every link between Tenant-owned rows uses the referencing row’s own Tenant ID in a composite foreign key. | [ADR-015][15] · [Cases](#tenant-isolation-cases) |
| Access | Deny by default. Apply the same Tenant and role policies to people and machines. Auditors get read-only, redacted access. Service access is limited by key scopes. | [F12][f12] · [Candidate 018][backlog] |
| Sessions | Use same-origin, Secure, HttpOnly, SameSite=Strict cookies. Keep access and refresh tokens out of JavaScript. Every human role requires a passkey or password plus TOTP. Service API keys follow a separate policy. | [Trust boundaries][trust] · [F12][f12] · [ADR-016 cases](adr/0016-human-sign-in.md#acceptance-cases) · [Candidate 017][backlog] |
| API keys | Show secrets once, store only hashes and compare in constant time. Enforce revocation on every node within 30 seconds. A failed normal audit append cannot block authorized [compromised key revocation](adr/0021-audit-evidence.md). Commit pending evidence with the revocation and reconcile exactly once per revocation ID. | [F12][f12] · [Proposed machine credentials under 016][backlog] |
| Privacy | Use opaque references. Keep personal and cardholder data out of the ledger, including metadata. | [F6][f6] · [Summary][summary] · [Candidate 022][backlog] |
| Reauthentication | Require an existing verified passkey or password plus TOTP afresh for each sensitive credential change, including recovery code regeneration. No reuse across actions or targets. Listing methods requires only an authenticated session. | [ADR-016 cases](adr/0016-human-sign-in.md#reauthentication-cases) |
| Session renewal | After a successful routine sensitive credential change, reject every prior session for that user immediately across all nodes. Issue a fresh session only to the reauthenticated browser that made the change. | [ADR-016 cases](adr/0016-human-sign-in.md#session-renewal-cases) |
| Initial enrollment | Require same-Tenant identity verification, administrator reauthentication and request matching. Only the initiating browser session may redeem approval once before 15 minutes elapse. Activate ordinary users only after verifying a complete method and committing activation with audit evidence. | [ADR-016 cases](adr/0016-human-sign-in.md#initial-enrollment-cases) |
| Routine credential changes | Keep at least one verified passkey or a complete password and TOTP pair, even under concurrent changes. Pending enrollment and recovery codes do not count. | [ADR-016 cases](adr/0016-human-sign-in.md#credential-change-cases) |
| Passkeys | Allow multiple passkeys per user without requiring a password. If a passwordless user loses all passkeys, require TenantAdmin-assisted recovery. A recovery code alone grants no access. | [ADR-016 cases](adr/0016-human-sign-in.md#passkey-cases) |
| Saved-code recovery | Issue codes only at password plus TOTP enrollment, with or without passkeys. Store only hashes. Password removal permanently invalidates outstanding codes. A password and one unused code permit replacement enrollment only. Consume the code on verification. Require a verified replacement before normal access, revoke existing sessions, audit recovery and notify the owner. | [ADR-016 cases](adr/0016-human-sign-in.md#recovery-cases) |
| Initial Tenant onboarding | A platform operator verifies the organization and two designated administrators. Keep the Tenant pending until both independently verify credentials in their own browser sessions. Activate with audit evidence and permanently end provisioning for that Tenant. No financial access, credential selection or recovery privileges. | [ADR-016 cases](adr/0016-human-sign-in.md#onboarding-cases) |
| TenantAdmin minimum | Require two distinct active TenantAdmins with independent credentials to complete onboarding. Reject demotions and removals that would leave fewer than two in that Tenant, even concurrently. | [ADR-016 cases](adr/0016-human-sign-in.md#coverage-cases) |
| Emergency suspension | Require fresh TenantAdmin authentication and an audited reason to suspend a compromised peer. Revoke the target’s sessions immediately, block sign-in and notify both administrators. Allow one remaining active administrator to restore coverage. Never suspend the last active administrator. On audit append failure, commit pending evidence with suspension and [reconcile once per suspension ID](adr/0021-audit-evidence.md#emergency-suspension-acceptance-example). | [ADR-016 cases](adr/0016-human-sign-in.md#suspension-cases) |
| Assisted recovery | After self-service options run out, the user starts a [browser-bound request](adr/0016-human-sign-in.md#browser-bound-recovery). A different TenantAdmin in the same Tenant must reauthenticate to approve it. Only the originating session can redeem approval. The displayed reference grants no access. Require audited attestation of Tenant identity checks before issuing a single-use authorization for replacement enrollment and verification only. Require verification, revoke the user’s prior sessions, audit each action and notify the owner. | [ADR-016 cases](adr/0016-human-sign-in.md#assisted-recovery-cases) |
| Recovery request matching | Require the TenantAdmin to enter the user’s displayed reference and confirm the associated user and Tenant. Approve only the matched request and audit its reference. | [ADR-016](adr/0016-human-sign-in.md#mandatory-request-matching) |
| Security notifications | Commit restricted events with recovery completion and emergency suspension. Downstream outages cannot reverse the action. Support resumption within retention. Tenants monitor consumption and delivery, retry and escalate failures. Financial event access alone is insufficient. | [Cases](#security-notification-cases) |
| Assisted recovery expiry | Reject redemption at or after approval plus 15 minutes. Reissue requires fresh administrator authentication and attestation and invalidates all outstanding grants for that user in that Tenant. | [ADR-016](adr/0016-human-sign-in.md#authorization-lifetime) |
| Successful actions | Commit redacted evidence before granting sign-in access. Commit it atomically with ordinary enrollment activation, completed saved-code recovery, each successful assisted recovery action, key creation and routine revocation, role and Period changes, freezes and unfreezes, Balance Rule changes, Reversals and Corrections. Ordinary Journal postings and Hold operations need no separate success entry. | [ADR-021 cases](adr/0021-audit-evidence.md#acceptance-cases-for-successful-actions) |
| Audit | Serialize appends independently per Tenant and on the separate platform chain. Rollback preserves the previous head. See [concurrency cases](adr/0021-audit-evidence.md#concurrency-cases). The app cannot edit or delete audit rows. | [F12][f12] · [Trust boundaries][trust] · [ADR-021](adr/0021-audit-evidence.md) |
| Audit format | Hash the versioned fields in [ADR-021 order](adr/0021-audit-evidence.md#audit-record-format) with SHA-256. Preserve occurrence and recording times separately. The previous hash is the final input field. | [ADR-021](adr/0021-audit-evidence.md) |
| Audit scopes | Route by trusted Tenant identity. Authentication failures without one go only to the separate append-only, redacted, tamper-evident platform history. Only authorized platform security personnel may read it. | [ADR-021](adr/0021-audit-evidence.md#audit-scopes) |
| Rejection outages | Always deny unauthorized access. Bound evidence retries, deduplicate by attempt ID and alert on exhaustion. Separate attempts receive distinct IDs. V1 accepts possible evidence loss. | [ADR-021 outage cases](adr/0021-audit-evidence.md#rejection-evidence-during-outages) |
| Rejections | Save failed sign-ins, invalid or revoked key use, permission denials and detected cross-Tenant attempts in a separate transaction that survives rollback. Exclude ordinary business and format failures alone. | [ADR-021 cases](adr/0021-audit-evidence.md#acceptance-cases) |

### Tenant isolation cases

For [ADR-015][15], inventory every relationship between Tenant-owned tables in the schema spec. For each one, record the local and referenced columns and test the migrated schema. Include at least these cases.

| Relationship | Valid control in Tenant A | Change only the target to one in Tenant B |
| --- | --- | --- |
| Line → Account | Open USD Posting Account | Same kind, currency and status |
| Line → Journal | New Journal in A | New Journal in B, keeping the Account in A |
| Account → parent | Summary Account of the child’s type | Summary Account of that same type |
| Hold → Accounts | Two eligible Posting Accounts | Replace each endpoint in a separate case |
| Journal → Hold | Post against an Active Hold with sufficient remainder | Equivalent Active Hold in B |
| Reversal → original Journal | Eligible, unreversed Journal | Eligible, unreversed Journal in B |
| Posted Balance → Account | Account without a balance row in the fixture | Equivalent Account without a balance row in B |

1. **Application filters.** Verify Tenant scoping in the application query independently of RLS, for example by inspecting the emitted predicate and bound Tenant. Exercise authenticated requests for A with B’s ID and with an unused ID. Require equivalent public status, error code and response content apart from request-specific values. Compare empty results for filtered lists. Expose no foreign data or constraint details.
2. **Row security.** Query the base tables without application filters as the actual application role with A’s transaction context. See A’s authorized rows and no B rows. Repeat as B to prove the fixtures exist. For permitted writes test attempts to set the row’s own Tenant to B. Direct writes forbidden by [ADR-013][13] prove grants alone.
3. **Foreign keys.** In an isolated PostgreSQL fixture with the migrated constraints intact, use a fixture writer allowed to reach the constraint. Keep the source Tenant A and both target rows present. Commit the valid control. In an independent case require a foreign key violation naming the expected constraint for the B target. An authorization failure, application rejection or unrelated constraint failure cannot prove this rule. Verify a root Account can omit its parent. Keep production and application grants unchanged.
4. **Preserved state.** Capture the rejection before cleanup. In fresh transactions compare both Tenants’ records with their pre-attempt snapshots, including Lines, Posted Balances, Hold remainders and Reversal links where applicable. No rejected operation may commit a financial change in either Tenant.

## v1.5

| Check | Planned invariant | Source |
| --- | --- | --- |
| Approval | Execute a flagged command unchanged only after a different user approves it. | [F12][f12] · [Candidate 020][backlog] |
| FX | Use two linked, balanced Journals through clearing Accounts, one per currency. Preserve the caller’s rate, source and timestamp. | [ADR-011][11] · [F9][f9] |
| Reconciliation | Staged statement Lines are immutable. Reimporting the same file has no effect. Post tolerated differences to the configured fee Account. Count each unmatched line in [exactly one aging bucket](#reconciliation-aging-cases). | [F8][f8] |
| Evidence | Include each file’s SHA-256 and the audit chain head at export time. Retain financial records for at least seven years. | [F10][f10] · [ADR-021](adr/0021-audit-evidence.md) |

### Reconciliation aging cases

For [F8][f8], supply seven distinct unmatched lines with the ages below. Inspect membership by line ID, since one omission and one duplicate could cancel out in the total.

| Bucket | Age in days | Expected sample ages |
| --- | --- | --- |
| Recent | 0–7 | 0, 7 |
| Outstanding | 8–29 | 8, 29 |
| Long outstanding | 30+ | 30, 31, 365 |

Require each sample ID exactly once across all buckets. When the 29-day line reaches day 30, verify that it leaves Outstanding and appears once in Long outstanding.

[4]: adr/0004-money-as-integer-minor-units.md
[5]: adr/0005-lines-as-positive-amount-plus-direction.md
[6]: adr/0006-balance-enforced-in-domain-and-database.md
[7]: adr/0007-balance-storage.md
[9]: adr/0009-posting-retries.md
[8]: adr/0008-account-lock-order.md
[10]: adr/0010-holds-with-multiple-partial-posts.md
[11]: adr/0011-one-currency-per-posting-account-and-journal.md
[12]: adr/0012-posted-time-effective-date-and-periods.md
[13]: adr/0013-posted-journals-are-immutable.md
[14]: adr/0014-corrections-by-full-reversal.md
[15]: adr/0015-tenant-isolation.md
[19]: adr/0019-event-delivery.md
[29]: adr/0029-account-structure-and-lifecycle.md
[bp]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md
[backlog]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#candidate-adr-backlog
[rules]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#domain-and-invariant-glossary
[events]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#event-flow
[pipe]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#posting-pipeline
[tenant]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#tenant-isolation
[trust]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#trust-boundaries
[summary]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#executive-summary
[f1]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f1-posting-engine-v1
[f2]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f2-reversals-and-corrections-v1
[f3]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f3-holds-with-multiple-partial-posts-v1
[f6]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f6-external-references-and-metadata-v1-schemas-in-v15
[f8]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f8-reconciliation-v15-split-matching-in-v2
[f9]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f9-fx-and-multi-currency-v15-revaluation-in-v2
[f10]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f10-exports-and-evidence-v15
[f11]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f11-developer-ergonomics-v1
[f12]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#f12-authentication-authorization-and-maker-checker-v1-approvals-in-v15
[retention]: Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#risks-and-open-items
