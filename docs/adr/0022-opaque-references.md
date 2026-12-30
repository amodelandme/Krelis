# Keep customer identity details outside the ledger

The consuming application keeps customer identity details and resolves opaque references for display and reporting. Ledger records may refer to a customer by an identifier such as `cust_8f92ab`. Names, email addresses, postal addresses and cardholder data are excluded throughout the ledger, including metadata, external references and free-text reasons. Keep the mapping outside Krelis.

## Trade-offs

This requires a lookup by the consuming application. Storing encrypted identity details or destroying individual encryption keys would bring sensitive data and key management into [immutable financial history](0013-posted-journals-are-immutable.md). An opaque reference may still be linkable to a person. Do not assume anonymity or that retention and erasure questions are resolved.

## Scope and evidence

In v1, document the caller's responsibility for supplied values. A valid reference plus an email address in a nested metadata field violates the policy even if the reference itself is opaque. Free-form JSON and text make automatic detection incomplete. Keep the v1 enforcement limits explicit in the API specification.

Verify that a posting with an opaque customer reference needs no customer profile and that ledger reads preserve the reference without enriching it with identity details. For v1.5, verify that a source schema rejects a field marked as personal and accepts the otherwise identical payload without that field.
