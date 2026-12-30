# Generate both REST clients from one OpenAPI 3.1 contract

Implement the [v1 REST service](0001-deployment-shape.md) with ASP.NET Core Minimal APIs. Use one OpenAPI 3.1 document to generate the .NET client and the TypeScript client for the console. Keep handwritten .NET SDK helpers for API key authentication, idempotency keys and retries separate from generated files so regeneration preserves them. The console uses [browser sessions](0017-browser-sessions.md).

## Trade-offs

Minimal APIs keep endpoint definitions small. Controllers remain an alternative if endpoint organization becomes difficult. Generation reduces drift between clients at the cost of maintaining tooling and checking the contract against the running API. Defer gRPC until a concrete consumer needs it. Generator selection remains open.

## Acceptance evidence

- Regenerate both clients from the same document and build them with their consumers. Verify the actual request and response JSON for `"9007199254740993"` preserves the string type and every digit in both clients. Apply the [canonical money cases](../invariants.md#canonical-json-cases) even when both clients agree.
- Lose a successful posting response after commit. Within the [retry window](0009-posting-retries.md), verify the SDK resends the same instruction with the same key, recovers the original Journal ID and leaves exactly one Journal. After protection expires, an uncertain outcome requires reconciliation before resubmission.
