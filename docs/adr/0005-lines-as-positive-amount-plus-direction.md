# Lines store a positive amount and a direction

A line has an amount greater than zero and a `Direction` of debit or credit. The database derives `signed_amount` from them as a generated column. Callers never have to know a sign convention, and a flipped sign cannot get in as a valid-looking amount.

In `signed_amount` and in stored balances, **debit is positive and credit is negative**, for every account type. A balanced journal therefore sums to zero, and so does the whole book.

## Considered Options

- **A single signed integer**: one column fewer, but the meaning of the sign lives in each caller's head.
- **Balances stored on the account's normal side**: friendlier to read in SQL, but the book no longer sums to zero without looking up each account's type.

## Consequences

The API and console show balances on the account's normal side. A merchant payable of $500 is stored as `-50000` and shown as `50000`.
