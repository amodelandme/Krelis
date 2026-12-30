# Organize the ledger as a modular monolith

Keep the ledger capabilities in the [standalone API service](0001-deployment-shape.md). Organize Application commands and queries by feature, including Accounts, Posting, Holds, Periods, Events and Reports. A Hold post can update the Hold, Journal and balances in [one database transaction](0010-holds-with-multiple-partial-posts.md) without coordinating separate services.

## Project boundaries

- Domain owns financial rules and has no project or package references.
- Application coordinates use cases and references Domain. Keep [provider-specific code](0002-postgresql-first.md) in Infrastructure, which references Application.
- The API handles HTTP and wires Application to Infrastructure. The [client SDK](0023-api-contract-and-clients.md) depends on the public contract. AppHost orchestrates the running projects without referencing their assemblies.

Introduce an interface when a dependency needs substitution, such as the [approval policy](0020-command-approval.md), or when Application needs a capability implemented by Infrastructure. Use [EF Core and targeted SQL](0003-data-access.md) directly in Infrastructure. A generic repository or an interface for every handler would add indirection without a current need.

## Trade-offs and checks

Features ship together. Revisit separate services if a concrete need for independent deployment or scaling justifies the cost of coordinating financial writes. Check project references and public signatures. An Application command exposing a PostgreSQL type violates the boundary even if it lives in the correct feature folder.
