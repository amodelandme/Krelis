# Deploy Krelis as a standalone REST service in v1

Consumers call the service directly or through a thin .NET SDK. The service enforces authorization and ledger rules even when callers bypass the SDK. Consumers need no access to the [ledger application database role](0013-posted-journals-are-immutable.md).

## Trade-offs and future support

An in-process NuGet library avoids a network hop and a separate service to operate, but shares the caller's process and privileges. Supporting both in v1 would require testing both deployment models and deciding which responsibilities an embedding host takes on.

Plan to add library mode alongside the service after v1. Keep `Krelis.Domain` dependency-free. Before shipping library mode, define how the host handles authorization and database access.

## API contract evidence

Send a valid posting directly over HTTP with a valid read-only credential. Verify denial with no new Journal or balance change. Repeat from the same initial state with posting permission and verify success, both over direct HTTP and through the SDK. This catches a service that rejects every direct request.
