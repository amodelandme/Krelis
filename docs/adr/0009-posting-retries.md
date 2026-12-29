# Replay successful postings for seven days from commit

A caller can lose confirmation after a payment commits. In v1, an authorized retry can recover the original response without another posting. Seven days covers weekend outages while bounding storage. Every Tenant gets the same window and replay never renews it.

## Scope and outcome

Authenticate and authorize each attempt. Establish [Tenant context](0015-tenant-isolation.md) before accessing retry records. Scope claims, stored results and lookups to the Tenant, stable Client and Idempotency Key. Independent Clients can generate the same key. Credential rotation preserves the Client so a retry cannot become a second payment just because the API key changed.

Claim the key exclusively before taking [financial locks](0008-account-lock-order.md). Two callers must never both proceed on a missing record. Wait up to 500 ms for a competing claim. If still blocked, return retryable 409 without performing financial work. This limit applies only to the claim.

After acquiring the claim, check for a protected success. Compare the operation, target and payload. Replay the original response on a match. Return 422 on any mismatch, including an identical body sent to another Hold. Neither path changes the ledger.

With no protected success, apply the normal posting rules. Commit the response and request identity [with the Journal](0013-posted-journals-are-immutable.md). Rollback leaves no retry record. A waiting caller can then proceed and must validate against current state.

An [atomic Correction](0014-corrections-by-full-reversal.md#atomic-corrections) uses one key for both Journals. Compare the Correction operation, original Journal ID and full caller payload, including both new External References, reason and replacement details. Replay the stored result with both IDs. A standalone Reversal is a different operation.

A [dry run](0006-balance-enforced-in-domain-and-database.md#dry-runs) never consumes an unused key or stores a replayable success. A subsequent live submission with that key must perform its own checks. A stored live response cannot establish that a simulation passed against current state.

## Consequences

Waiting can spare a client another round trip compared with immediate conflict. Waiting duplicates occupy connections. Revisit the limit if load tests show pool exhaustion or slower unrelated postings.

Clients retain their keys and decide whether to retry business rejections. An instruction rejected for insufficient funds can succeed after a deposit. After seven days clients must reconcile uncertain outcomes before resubmitting. An absent record cannot prove failure. Expiring retry protection leaves Journals and External Reference rules intact.

See [posting retry cases](../invariants.md#posting-retry-cases).
