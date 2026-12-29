# Money is an integer count of minor units plus a currency

An amount is an `Int64` count of the currency's smallest unit (cents for USD) and an ISO 4217 code. Integers add up exactly, and they leave no scale or rounding choice for each caller to get wrong. Reject mixed currencies and never let arithmetic wrap.

## Range and aggregation

Let `M = 9223372036854775807` Minor Units. Line amounts range from 1 through M. Stored balances range from −M through M inclusive. Excluding `Int64.MinValue` makes every balance safe to negate for [Normal Side display](0005-lines-as-positive-amount-plus-direction.md).

For posting, widen before adding. Use `Int128` in C# and exact wider arithmetic in PostgreSQL for Journal totals, each Account’s Net Effect and the final balance calculation. Add signed Line changes to the opening balance using the same sign convention throughout. The [100-Line limit](0006-balance-enforced-in-domain-and-database.md) bounds any such sum by 101 × M in magnitude. Check every final stored balance before narrowing. Reject the whole operation if any final balance falls outside the range. Reordering Lines must preserve the outcome.

Report totals can cover many Journals. Aggregate exactly per currency without imposing the stored balance limit. Return every report total as a JSON string of decimal integer Minor Units with its currency, including totals that fit in `Int64`. Preserve the sign and every digit through the API, SDK and console. See the [Money range cases](../invariants.md#money-range-cases).

## JSON representation

Exchange every monetary amount and balance as a decimal integer string in Minor Units in both directions, including small values and report totals. Declare these fields as strings in OpenAPI. Reject JSON number tokens for monetary inputs. Both generated clients and the console must preserve every digit and sign during parsing, formatting and serialization.

Standard JavaScript JSON parsing can silently round the number `9007199254740993` to `9007199254740992`. A browser-specific cap would reduce the supported ledger range. Strings require explicit conversion but preserve the range without changing storage. Use one canonical spelling per value. The entire decoded string must be `0` or a sequence of ASCII digits starting with 1–9, optionally preceded by a single ASCII minus sign for a negative value. Reject noncanonical input without trimming or normalizing it. This excludes negative zero, leading zeros, plus signs, whitespace, separators, decimal points and exponents.

Apply each field’s sign and range rules separately. A Line amount must be positive, a stored balance may be zero or negative within its symmetric range, and a report total may exceed it. The console may format values for people. Its API payloads must follow the [canonical JSON cases](../invariants.md#canonical-json-cases).

## Considered Options

- **Checked Int64 sums** can reject a valid Journal in one Line order and accept it in another. Wider intermediates add conversion checks but keep posting independent of order.
- **Capping report totals at M** could prevent reporting on a valid ledger. Exact strings require clients to handle large integers.

- A **decimal-backed Money value object** could enforce currency precision through centralized validation. Integer minor units provide a stronger representational guarantee by making fractional minor units impossible to store. The trade-off is a bounded monetary range and the inability to represent sub-minor-unit balances. Reconsider this decision if the ledger must maintain balances at finer precision.
- **Currency exponents in a database table**: editable without a release, but `Krelis.Domain` has no I/O and exponents almost never change.

## Consequences

- Currencies differ in decimal places (JPY 0, USD 2, KWD 3). A static table in `Krelis.Domain` covers all active ISO 4217 currencies, and an unknown code is refused.
- The exponent is used only to parse and display amounts, never in ledger arithmetic. `125000` means $1,250.00 in USD but ¥125,000 in JPY.
