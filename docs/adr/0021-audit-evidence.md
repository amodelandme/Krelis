# Audit evidence

## Successful actions in v1

Commit redacted security audit evidence in the same transaction as each of these changes.

- Tenant activation after [initial onboarding](0016-human-sign-in.md#initial-tenant-onboarding)
- Account activation after [ordinary initial enrollment](0016-human-sign-in.md#initial-enrollment-for-ordinary-users)
- Completed [saved-code recovery](0016-human-sign-in.md#recovery-with-a-saved-code) and every successful [TenantAdmin-assisted recovery action](0016-human-sign-in.md#tenantadmin-assisted-recovery)
- API key creation and routine revocation
- Role and accounting Period changes
- Account freezes, unfreezes and Balance Rule changes
- Reversals and Corrections, including the required reason

For a successful sign-in, commit the evidence before granting access. If the audit write fails, grant no session. For the listed changes, roll back the entire operation on audit failure. This can interrupt privileged operations during an outage, but preserves evidence of who exercised authority.

Compromised API key revocation and emergency TenantAdmin suspension use the deferred evidence rule below. Ordinary Journal postings and ordinary Hold operations rely on their financial records and require no separate success entry in the security history. Security denials still follow the rejection rules.

### Acceptance cases for successful actions

For each required action, first verify a valid request succeeds with matching redacted evidence. Repeat with equivalent fresh state and force only the audit append to fail. Confirm the fault was reached. Inspect committed state from a fresh transaction for no change and no success record. For a Correction, check both Journals and balances. For sign-in, verify no issued credential can access a protected resource. Also force a business rollback after an audit append and verify the success entry disappears.

With only the security audit append unavailable, verify an authorized ordinary posting and an ordinary Hold creation each commit their expected financial effects without a separate security success record.

## Assisted recovery evidence

Record the [verification attestation](0016-human-sign-in.md#identity-verification) with the recovery authorization. Use the verifying TenantAdmin as actor, the affected user as target and the attestation time as occurrence time. Include the verification method, reason and [approved request reference](0016-human-sign-in.md#mandatory-request-matching) in the existing reason and redacted details field. Exclude identity documents, sensitive personal information and authorization secrets.

## Emergency suspension evidence

Record the actor, target and redacted reason for [emergency TenantAdmin suspension](0016-human-sign-in.md#emergency-suspension). If the normal append fails, commit pending evidence with the suspension. Immediately invalidate the target’s sessions, deny new sign-ins and notify both administrators without waiting for reconciliation. Fresh authentication and authorization remain mandatory.

## Accepted scope · Compromised API keys

An authorized TenantAdmin can revoke a compromised API key even when the normal Tenant audit append fails. Rolling back revocation would leave the compromised credential usable for the duration of the outage. Keep authorization, Tenant isolation and the [30-second enforcement window](../invariants.md#isolation-and-audit).

Revocation still requires redacted audit evidence. The history may temporarily be incomplete. It does not guarantee success if the key state itself cannot be saved.

## Deferred audit evidence

Only compromised API key revocation and emergency TenantAdmin suspension qualify. When the normal append is unavailable, commit the action and pending evidence together in PostgreSQL. Store the Tenant, action, actor, target key or user ID, original occurrence time, redacted reason, unique revocation or suspension ID and pending status. Exclude credential secrets.

A background worker appends the evidence to the Tenant’s chain after recovery and clears pending status. Use the action’s stable ID to ensure retries produce exactly one entry per operation. Preserve the original time even when other audit entries precede reconciliation.

This requires a worker and allows temporary gaps without introducing an independent emergency service in v1. If PostgreSQL cannot commit the combined write, Krelis cannot guarantee the action or report success.

## Rejected attempts

Record rejected assisted recovery actions, failed sign-ins, invalid or revoked API key use, permission denials and detected cross-Tenant access attempts. Save redacted evidence in a separate transaction so rollback of the attempted operation cannot erase it. Exclude secrets. Preserve [Tenant isolation](0015-tenant-isolation.md) and the identical caller-visible failure for missing and inaccessible targets. Never infer Tenant ownership from a submitted identifier.

Insufficient available balance, unbalanced Journals and malformed requests alone produce no security audit entry. Operational metrics or logs can capture these routine failures without obscuring access violations. An independent security denial still qualifies.

### Rejection evidence during outages

Always deny unauthorized access, including when audit storage is unavailable. In both audit scopes, retry saving redacted evidence within a bounded retry budget. Reuse one attempt ID across internal persistence retries and deduplicate by that ID. Each separate incoming attempt gets a fresh ID, even when the credentials and request are identical.

If persistence remains unconfirmed after the budget is exhausted, emit a redacted operational alert. V1 accepts that evidence may be lost during prolonged outages. The alert signals a possible gap and cannot reconstruct the event. This policy applies only to rejection evidence.

Exercise both scopes. Lose the acknowledgement after a committed append and retry. Verify one entry for that ID. Submit an identical second attempt and verify a distinct entry. Keep storage unavailable through the retry limit and verify denial, bounded attempts and an alert without secrets. Confirm that retries stop.

### Audit scopes

Route events with a trusted Tenant identity to that Tenant’s history. When authentication fails without a trusted Tenant identity, record the failure only in a separate platform security history. A caller-supplied Tenant ID cannot establish attribution. This preserves evidence without letting callers inject entries into another Tenant’s history.

Both histories are append-only, redacted and tamper-evident. Restrict platform history reads to authorized platform security personnel. Tenant roles alone grant no platform access. This requires separate storage and access controls.

### Acceptance cases

Submit a failed sign-in with an unknown username and a fabricated API key in separate attempts, each claiming Tenant A. Verify one redacted platform record per attempt and no matching Tenant entries. Confirm an authorized platform security reader can see both records while a TenantAdmin and an Auditor cannot. For a permission denial by an authenticated Tenant A user, verify the entry appears only in Tenant A’s history.

Use an eligible Journal and a valid reason. Deny an Operator’s Reversal and inspect committed state from a fresh transaction. Require one redacted denial, no success entry and no Reversal. Verify an authorized Accountant can reverse the same Journal. Separately exercise each required denial category and check that submitted credentials never appear in evidence.

Submit an otherwise authorized payment exceeding the available balance, an unbalanced Journal and a malformed request separately. Verify each intended rejection and no security audit entry for those attempts. Compare caller-visible results for a foreign and a missing target without disclosing ownership.

## Chain ordering

Serialize appends within each Tenant’s chain and independently within the platform security chain. Each append extends the latest committed head in its own scope. A rollback leaves the head unchanged. Concurrent writers cannot commit two successors to the same head. Deferred revocations and suspensions follow the same rule when reconciled.

Independent chains avoid a global queue. Busy scopes can still experience contention. Measure waiting under load and revisit if it impairs throughput. Preserve [ADR-008 lock order](0008-account-lock-order.md) when coordinating with financial writes.

### Concurrency cases

Pause one append before commit. Start another for a different event in the same scope with no shared business locks. Confirm it reaches the contention point. Commit the first and verify both entries appear exactly once in a single continuous chain from the original head. Repeat with the first rolled back and verify the second extends the original head directly. Exercise both Tenant and platform histories.

While Tenant A is paused, require Tenant B and the platform chain to advance independently. While the platform chain is paused, require a Tenant append to complete. Check the final links and heads in each scope. A global lock could pass the continuity check alone.

## Audit record format

Both scopes use SHA-256 over the deterministic encoding of these fields in this order for v1.

1. Format version
2. Event ID
3. Scope and Tenant ID (Tenant ID absent for platform events)
4. Sequence number within the chain
5. Occurred timestamp
6. Recorded timestamp
7. Actor ID when known
8. Action
9. Target reference
10. Outcome (success or rejection)
11. Reason code and redacted details
12. Previous hash

The occurred time describes the action. The recorded time describes its append to the chain. A deferred revocation preserves both even if other events entered the chain first. Store the resulting hash alongside the record. Keep the encoding rules for each historical version available so later schema changes preserve independent verification.

The audit and observability specification owns the exact byte encoding and published verification examples. Specify how to represent absent values, timestamps, structured details and the first link. Include expected bytes and digests for both scopes and a deferred revocation with distinct timestamps. Check that changing either timestamp alone invalidates verification against the original digest.

## Review after v1

Revisit all of [finding #18](../grilling-guide.md#finding-18) in a later Krelis release. Prioritize independent durable storage for security events so evidence can survive a primary audit store outage. Evaluate outage and recovery tests, observed evidence gaps, contention and operating cost. Reassess mandatory actions, emergency revocations, rejection handling, retries and alerting, Tenant and platform access, chain ordering and record format together. The release and storage technology remain open.

## Emergency suspension acceptance example

After fresh authentication, force the suspension audit append to fail and confirm the fault was reached. In a fresh transaction verify the suspension and exactly one pending record. Before restoring the chain, check both existing sessions and a fresh sign-in are denied, the initiating administrator retains access and [restricted notification events](0016-human-sign-in.md#security-notifications) cover both administrators. After restoring the chain, interrupt reconciliation after an append attempt and retry. Verify one entry with the original suspension ID, actor, target, reason and occurrence time, a continuous chain and no pending work for that ID.

Separately force the combined write to roll back. Verify no committed suspension, pending evidence or success response. Confirm an ordinary role change still rolls back when its audit append fails.

## Compromised key acceptance example

Authenticate with the key on two nodes. Force only the normal audit append to fail and verify the fault was reached during authorized revocation. Check committed revocation from a fresh transaction and verify both nodes reject the key within 30 seconds of commit while another valid key still works. An unauthorized caller must leave a separate active key usable under the same outage.

Before recovery, verify the pending fields against the request and confirm no secret was stored in the evidence. Restore the chain, interrupt the worker after its append attempt, then restart and retry. Verify exactly one matching entry with the original actor, time and reason, a continuous chain and no pending work for this ID. Force a rollback of the combined write separately and verify neither change persists and the caller receives no success confirmation.
