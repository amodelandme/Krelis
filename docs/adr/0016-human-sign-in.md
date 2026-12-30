# Human sign-in in v1

## Decision

Every TenantAdmin, Accountant, Operator and Auditor signs in with a passkey or with a password plus a valid time-based one-time password (TOTP). A passkey suffices on its own. A password alone never grants a human session. Service authentication stays on the separate scoped API key path.

Read-only access can expose financial information. A common rule keeps coverage stable when roles change. It adds enrollment and recovery work for every human role. Revisit if a role needs a different control and its risks can be addressed explicitly.

## Acceptance cases

Exercise each role separately through the API. With an enrolled user, verify that a valid passkey without TOTP and a valid password with a valid TOTP each establish a session that can reach an authorized resource. Use fresh clients for each attempt. With the same valid password, omit TOTP and then supply an invalid code in separate attempts. Verify neither client can reach that resource, even if it receives an intermediate challenge cookie. Check [sign-in evidence](0021-audit-evidence.md) before access.

Verify a Service can use a valid scoped API key for a permitted operation without a human challenge and cannot use it to establish a human session.

## Initial enrollment for ordinary users

A new human user starts enrollment in their browser for an inactive account created by a TenantAdmin. An existing TenantAdmin in the same Tenant verifies the person’s identity, reauthenticates and [matches the request reference](#mandatory-request-matching). The administrator confirms the user and Tenant before approving that specific enrollment.

Approval issues a single-use authorization to the originating browser session for first credential enrollment only. Apply the [15-minute redemption window](#authorization-lifetime) from approval. The reference alone grants no access. This reuses the assisted recovery checks without distributing temporary passwords or emailing credentials.

Activate the account only after the user enrolls and verifies a passkey or a password plus TOTP. Commit activation and [redacted enrollment evidence](0021-audit-evidence.md#successful-actions-in-v1) together. Apply the existing recovery code issuance rules. The [first two TenantAdmins](#initial-tenant-onboarding) use a separate onboarding process.

### Initial enrollment cases

- Exercise both sign-in methods with separate new users. Verify that request creation, approval and incomplete credential setup each leave the account inactive and protected resources inaccessible. After verification, check active status, matching enrollment evidence and normal sign-in. Confirm only password plus TOTP enrollment issues recovery codes.
- Reject approval without fresh authentication or a confirmed match. Try a different Tenant’s administrator and substitute a second request for the same user. Neither can authorize enrollment.
- Verify another browser cannot redeem the authorization using the reference. Reject reuse and redemption exactly 15 minutes after approval. A valid earlier redemption in the original session must permit enrollment.
- Force only the activation audit append to fail after credential verification. Verify the fault was reached and inspect committed state from a fresh transaction. Require an inactive account, no success record and no normal sign-in.

## Routine credential changes

Preserve at least one complete, verified sign-in method throughout routine credential changes. A verified passkey qualifies on its own. A password and verified TOTP together qualify as one method. Neither component alone, a pending enrollment nor a recovery code counts. Enroll and verify a replacement before removing the last usable method. This prevents accidental lockout while allowing a user to keep a single method.

### Reauthentication for each change

Require fresh authentication with an existing verified passkey or the current password plus TOTP for each routine sensitive change. This covers registering or removing a passkey, changing or removing a password, replacing or disabling TOTP and regenerating recovery codes. A user can view the list of registered methods in an authenticated session without another challenge.

Authorize only the specific change and target. There is no reusable grace period. An active session alone cannot authorize a change, even immediately after sign-in. Verifying a new credential does not prove control of an existing one. The extra prompts limit what someone with a stolen session can change. Initial enrollment and recovery have separate rules.

### Session renewal after routine changes

After each successful [sensitive change](#reauthentication-for-each-change), immediately invalidate every prior session for that user, including the session that performed the change. Issue a fresh session only to the browser that reauthenticated and completed the change. Other devices must sign in again. The new session grants no reusable authorization for another credential change. Recovery and emergency suspension retain their separate rules.

This preserves access for the verified browser while invalidating copies of its old session credential. Enforce revocation on the first subsequent protected request on every API node.

### Session renewal cases

For each listed change, establish sessions in browsers A and B for the same user and a control session for another user. Verify all can reach an authorized resource. Retain a copy of A’s pre-change session credential in an isolated test client. Reauthenticate and complete the change in A.

Immediately verify A received a different credential that works. Replay A’s previous credential and B’s credential independently against each node before ordinary expiry. Both must fail, including on a node that previously accepted them. Verify the control user retains access. Checking only that A received a new cookie would miss a still-valid copy of the old one.

### Reauthentication cases

- For each listed change, use an otherwise eligible user with a fresh session. Verify the API allows listing methods but rejects the change without reauthentication and preserves existing credentials. Repeat with fresh authentication and verify the intended change succeeds. Exercise both supported authentication paths.
- With three verified passkeys, authenticate to remove one. Try substituting another target or regenerating recovery codes for a user eligible to do so. Neither change may succeed with that authorization.
- With password plus TOTP, regenerate recovery codes after reauthenticating. Immediately request another regeneration without fresh authentication. Verify the first set remains valid and no new set is issued. Race two requests using one authorization and verify only one regeneration commits.

### Credential change cases

Use separate fresh authentication for each attempted change below so the reauthentication rule cannot mask a failure to protect the last usable method.

- With only one passkey, reject its removal even while a second passkey awaits verification. Verify the original still works. Finish verifying the second, remove the first and confirm only the second works in a fresh session.
- With only password plus TOTP and unused recovery codes, separately reject removal of the password and removal of TOTP. Verify the original pair still works and the rejected password removal preserved the codes.
- With a verified passkey and password plus TOTP, independently test removing the password and removing the passkey from the original state. Each succeeds and the remaining complete method works. Successful password removal invalidates outstanding recovery codes.
- With exactly two verified passkeys and no password, race removal of different passkeys. Verify each removal succeeds in isolation. Under contention require exactly one committed removal and verify sign-in with the surviving passkey from a fresh session.

## Passkey-only recovery

A human user can register multiple passkeys without enrolling a password. Each registered passkey can independently complete normal sign-in. A backup passkey lets the user sign in if another becomes unavailable.

If a user without a password loses access to all registered passkeys, require [TenantAdmin-assisted recovery](#tenantadmin-assisted-recovery). The console encourages a second passkey and explains that losing every passkey requires assisted recovery. A code alone cannot authorize replacement enrollment. This preserves the password requirement for saved-code recovery at the cost of administrator involvement after total passkey loss.

### Passkey cases

- Register two distinct passkeys for a user without a password. After registering the second, verify each still works in a fresh session without the other or a password.
- Verify passkey-only enrollment returns no recovery codes and persists no code hashes. Check the console explains backup passkeys and assisted recovery. With both passkeys unavailable, present a code retained from a previous password enrollment. Verify no normal session or replacement enrollment access is granted. Complete assisted recovery, verify a replacement passkey and sign in with it without adding a password.

## Recovery with a saved code

Issue single-use recovery codes only when enrolling password plus TOTP, including for users who also have passkeys. Store only the hashes. Passkey-only users cannot use the password-based recovery flow, so issuing them codes would imply a recovery option they do not have. Removing a password invalidates all outstanding codes for that user. Re-enrollment never reactivates them.

A user who loses their authenticator can present their password and one unused recovery code. Consume the code immediately upon successful verification of the pair, even if the user later abandons recovery. Allow only recovery actions until the user enrolls and verifies a replacement authenticator.

On completion, revoke all pre-existing sessions for that user, record redacted [audit evidence](0021-audit-evidence.md) and notify the owner. Keep secrets out of notifications and audit evidence. The user must keep recovery codes available independently of the lost authenticator.

### Recovery cases

- Verify password plus TOTP enrollment issues codes both with and without a registered passkey. For a user with a passkey, retain two unused codes, remove the password and verify both codes are invalidated. Re-enroll password plus TOTP. With the current password, reject both old codes and accept a newly issued one. This catches an implementation that merely hides codes while the password is absent.
- In fresh clients, reject a valid password alone and a valid code with the wrong password. With a valid pair, verify that a protected ledger request fails before replacement enrollment.
- Submit the same valid pair concurrently from two clients. Exactly one can proceed. Abandon that flow and verify the consumed code still fails. Inspect persisted recovery credentials for hashes only.
- Complete recovery with another valid pair. Verify the replacement works, two previously active sessions lose access, and another user’s session still works. Check the redacted recovery record and a restricted event identifying the intended owner.

## TenantAdmin-assisted recovery

When a human user exhausts self-service recovery, the user starts a request in their browser. A different TenantAdmin in the same Tenant can approve that request after reauthenticating under the normal human sign-in rule. A TenantAdmin cannot approve their own recovery, even from another session or under another role.

The recovery flow permits only replacement authenticator enrollment and verification. The affected user must verify the replacement before regaining normal access. Revoke that user’s pre-existing sessions on completion. Audit every assisted recovery action under [ADR-021](0021-audit-evidence.md) and notify the owner. Distinguish the acting administrator from the affected user and redact secrets.

### Identity verification

The Tenant verifies the requester’s identity through its established internal procedures. Before Krelis issues a recovery authorization, the reauthenticated TenantAdmin must attest that verification occurred. Record the verifying administrator, affected user, verification method, timestamp and reason in the audit history. Use opaque identifiers and redacted details. Store no identity documents or sensitive personal information.

The authorization is restricted to the verified user’s replacement enrollment in that Tenant. This gives the Tenant flexibility and records who took responsibility. A compromised administrator can still make a false attestation.

### Browser-bound recovery

The originating browser session displays a request reference. It identifies the request and grants no access. After identity verification and attestation, the administrator approves that specific request for the verified user in the same Tenant. Approval issues a single-use authorization bound to the originating browser session. Only that session can redeem it for restricted replacement enrollment. The administrator receives no redeemable credential.

This avoids sending a recovery secret by email or through the administrator. A user who loses the originating session needs a new request and fresh approval. Verifying the person alone does not establish that the administrator selected the right request.

### Mandatory request matching

During identity verification the user communicates the reference displayed in their browser. The reauthenticated TenantAdmin must enter that reference to locate the request. Krelis displays the associated user and Tenant for explicit confirmation. Require confirmation before approval and bind it to that exact request. A different request for the same user requires its own match. Record the approved reference in the [audit evidence](0021-audit-evidence.md#assisted-recovery-evidence).

The reference distinguishes concurrent requests. It cannot establish identity or authorize enrollment by itself. Preserve [Tenant isolation](0015-tenant-isolation.md) when looking up references.

### Authorization lifetime

An assisted recovery authorization can be redeemed once, strictly before 15 minutes have elapsed since approval. Time waiting for approval does not consume that window. Delays after approval do. Reject redemption at or after expiry. This assumes the administrator and user are coordinating during recovery.

Every replacement requires fresh TenantAdmin authentication and a new verification attestation. Issuing it invalidates all earlier outstanding authorizations for that user in the same Tenant. At most one authorization for that user and Tenant may remain redeemable, including after concurrent issuance.

### Assisted recovery cases

- Use an authorized TenantAdmin and a different locked-out user in the same Tenant. Verify that an existing admin session alone cannot approve the request and that fresh reauthentication with attestation and explicit request matching permits recovery authorization. Confirm the recovery flow cannot read ledger data before replacement verification.
- With fresh authentication, omit the attestation, method and reason one at a time. Verify no authorization is issued. Force the audit write to fail and verify no usable grant survives. For a successful grant inspect the committed audit fields and check that neither the grant secret nor identity documents appear.
- Open requests A and B for the same user in separate browser sessions. Verify neither grants access before approval. Enter A’s reference and check the displayed user and Tenant. Reject approval without confirmation. After confirming A, reject an attempt to substitute B at approval even though both point to the same user. Complete the matching flow for A and verify the committed approval evidence names A’s reference. Try A’s displayed reference in B, a fresh session and the approving administrator’s session. Confirm none can redeem A or enroll a replacement for the user. Verify A can still redeem once and B remains unapproved.
- Compare a foreign Tenant’s reference with a nonexistent one. Verify identical caller-visible failures and no disclosure of the foreign user or Tenant.
- Race two redemptions of one valid authorization from the originating session and verify exactly one permits enrollment. Reject subsequent reuse, an unused expired authorization and use for a different user or Tenant.
- With a controlled clock and independent requests opened at 09:55:00 and approved at 10:00:00, accept redemption at 10:14:59 and reject at 10:15:00 and 10:15:01. Delay delivery in the boundary case to catch timers that start on receipt.
- Attempt reissue without fresh authentication and separately without fresh attestation. Neither may issue a grant. With both, replace an unexpired grant and verify the old one fails immediately, the replacement works once and another user’s grant is unaffected. Race two valid reissues and verify only one resulting grant can be redeemed.
- Repeat with a non-admin, the administrator’s own identity in another session, and a foreign Tenant’s user. Verify denial, no recovery grant and no credential changes. Preserve [ADR-015](0015-tenant-isolation.md) for missing and foreign targets.
- Verify the replacement works after completion. Check that old sessions for the affected user fail while the approving admin’s session still works. Inspect redacted evidence for each action, including denials, and verify the restricted event identifies the affected owner.

## Initial Tenant onboarding

An authorized [platform operator](../../GLOSSARY.md) verifies the organization and its two designated administrators before Krelis creates a pending Tenant. This one-time provisioning authority resolves the absence of an existing TenantAdmin. It is separate from the Tenant’s Operator role and grants no access to financial data, credential selection or account recovery.

Each designated administrator independently completes browser-bound enrollment and verifies their own passkey or password plus TOTP. Keep the Tenant pending until both distinct administrators have verified their credentials. Commit activation, [redacted onboarding evidence](0021-audit-evidence.md#successful-actions-in-v1) and permanent expiry of the provisioning authority for this Tenant together. Onboarding cannot be reopened for a third administrator, emergency suspension or subsequent lockout.

The organization must trust the operator’s initial verification. The authentication and authorization specifications must describe how the operator is authorized and how verification is recorded without storing personal documents.

### Onboarding cases

- Verify a Tenant Operator cannot provision a Tenant. With an authorized platform operator, verify the organization and both designees and create a pending Tenant. Verify the provisioning authority cannot read financial data, set an administrator’s credentials or approve recovery.
- Complete one administrator’s enrollment. Repeating it, presenting the other request from the wrong browser or leaving the second credential unverified must leave the Tenant pending.
- Complete both independent enrollments and verify one activation, the two active administrators and redacted evidence. Race finalization attempts and verify no duplicate activation. Force audit failure separately and verify no committed activation.
- After activation, replay the provisioning authority and attempt new provisioning for that Tenant. Reject both. Repeat after emergency suspension leaves only one active TenantAdmin and verify the platform operator cannot restore access.

## Minimum TenantAdmin coverage

Before onboarding can finish, each Tenant must have at least two distinct active human TenantAdmins with independent credentials. An invitation alone does not count. Reject a demotion or removal that would leave fewer than two active TenantAdmins in that Tenant, including under concurrent requests.

This preserves another administrator who can initiate assisted recovery when one loses access. A single-person organization cannot complete onboarding. Simultaneous lockout remains possible and v1 excludes platform-assisted recovery.

### Coverage cases

- With one active TenantAdmin, verify onboarding remains incomplete even with a pending invitation and an active administrator in another Tenant. Complete onboarding after a second administrator enrolls independently and becomes active.
- With two active administrators, separately attempt demotion and removal. Verify both fail and preserve both roles. Add a third and verify an authorized change leaving two succeeds.
- Start with three active administrators. Have one administrator concurrently request demotion of one peer and removal of the other. Verify each request could succeed in isolation. Require exactly one committed change and two remaining active administrators in a fresh transaction.

## Emergency suspension

A TenantAdmin who reauthenticates and provides a reason may suspend another compromised TenantAdmin in the same Tenant even when only two are active. Audit the reason, revoke all of the suspended user’s sessions immediately and notify both affected administrators. Deny new sign-ins while suspended.

The Tenant can temporarily operate with one active administrator. That administrator can enroll a replacement to restore coverage. Routine removal and demotion still require two remaining active administrators. The exception permits one remaining administrator, never zero. This limits exposure to a compromised credential but temporarily leaves no second administrator for assisted recovery.

If the normal audit append fails, commit the suspension and [pending evidence](0021-audit-evidence.md#deferred-audit-evidence) together. Enforce suspension and notify both administrators without waiting for reconciliation. See the [outage cases](0021-audit-evidence.md#emergency-suspension-acceptance-example).

### Suspension cases

- Start with two active administrators and two authenticated sessions for the target. Verify that missing reauthentication or a missing reason independently prevents suspension. Confirm routine removal and demotion still fail.
- Suspend with both prerequisites. Immediately exercise both existing sessions against protected resources and attempt a fresh sign-in. Require all three to fail. Verify the acting administrator retains access, the audit entry identifies actor, target and redacted reason, and the restricted notification targets both administrators. Enroll a replacement and verify two active administrators.
- Race reciprocal suspensions. Verify that only one succeeds and a fresh read shows one active administrator. Check that a denied cross-Tenant attempt leaves the target’s sessions usable.

## Security notifications

Use [restricted outbox events](0019-event-delivery.md#restricted-security-notifications) for the owner on completion of saved-code or assisted recovery and for both affected administrators on emergency suspension. Commit notification events with the action, including when audit evidence is deferred. The Tenant’s notification service resolves opaque recipient references to contact details and delivers the message. Krelis cannot guarantee receipt by the person. This keeps contact information outside Krelis and requires a Tenant integration.

A [downstream delivery outage](0019-event-delivery.md#notification-outages) never delays enforcement or reverses a committed recovery or suspension. The outbox write remains part of the security action’s transaction.

## Related decisions

See [ADR-017](0017-browser-sessions.md) for browser sessions and [ADR-018](0018-authorization-model.md) for authorization. Provider selection and machine credentials remain [open dependencies](../specs/README.md#open-dependencies).
