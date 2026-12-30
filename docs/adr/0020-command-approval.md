# Check approval requirements before executing financial commands

Represent financial instructions as command objects. In v1 the application calls an approval policy that requires no second approver. This adds one decision point now so v1.5 can pause a command without introducing a separate workflow service or redesigning each handler.

For new postings, check the policy after [authorization](0018-authorization-model.md) and [retry handling](0009-posting-retries.md), before financial locks and writes. Continue through all normal validation. An approval cannot grant permission or override a financial rule. Existing [human enrollment and recovery approvals](0016-human-sign-in.md) remain independent.

## Scope and evidence

In v1, verify a valid new posting reaches the policy and commits once without a pending record. An identical protected retry must replay the result. A posting to a Locked Period must still fail without a financial change. In a pipeline test, substitute a policy requiring approval and verify execution stops before any financial write. This detects a handler that skips the policy even when every production command can proceed.

The approval queue and endpoints belong to v1.5. A flagged command must remain unchanged and wait for a different user to approve it. Recheck applicable permissions and financial rules at execution. Leave the trigger rules, pending-request retries and approval lifecycle to the v1.5 specification.
