# Each posting account and each journal has exactly one currency

A posting account's currency is fixed at creation, and every line in a journal shares one currency. Each balance is then a single number, and "debits equal credits" needs no exchange rate. This is permanent, not a v1 shortcut: a currency conversion is two linked journals, one per currency, through FX clearing accounts.

## Considered Options

- **Multi-currency Posting Accounts**: fewer accounts, but a balance becomes a set of numbers, and every lock, rule and report must handle that.
- **Mixed-currency journals that balance per currency**: one journal per conversion, but every reader of a journal must then handle several currencies.

## Consequences

- A business holding USD and CAD has two cash accounts. They can share a summary account, which shows one total per currency.
