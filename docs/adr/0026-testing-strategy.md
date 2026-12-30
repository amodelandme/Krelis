# Test ledger rules and their PostgreSQL enforcement

Combine fast unit tests, property-based tests, PostgreSQL integration tests with Testcontainers and controlled concurrency tests. Run the suite in CI. The additional setup and runtime buy evidence about database guarantees that an in-memory substitute cannot exercise. Unit tests keep individual rule failures easy to diagnose.

## Evidence

- **Unit tests** exercise individual domain rules, including valid boundary values and the nearest invalid cases.
- **Property-based tests** generate cases for each core invariant. For example, permute the Lines of a valid Journal and check final balances against an independent exact calculation. Include [intermediate overflow cases](../invariants.md#money-range-cases). Comparing permutations alone would miss a consistently wrong sum.
- **Integration tests** apply real migrations and exercise [Journal validation](../invariants.md#journal-validation-cases) independently of C# checks. Verify a balanced control commits and an otherwise valid Journal off by one Minor Unit cannot commit. Use the actual application role for [Tenant isolation](../invariants.md#tenant-isolation-cases) and permission checks.
- **Concurrency tests** use independent PostgreSQL transactions. In the [freeze and posting cases](../invariants.md#account-concurrency-cases), establish actual blocking, exercise both orders and inspect committed effects. Two successful sequential calls cannot demonstrate lock contention.

The test framework, runner and property-testing library remain open. Record those choices before relying on them in the testing specification.
