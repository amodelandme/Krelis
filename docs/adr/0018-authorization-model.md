# Authorize requests with five roles and ASP.NET Core policies

In v1 the API denies access by default. ASP.NET Core policy handlers evaluate the requested operation, the authenticated principal's permissions and the resource context. Derive the caller's Tenant only from the authenticated principal. A route or body cannot grant access to another Tenant. Keep [database isolation](0015-tenant-isolation.md) and transactional financial checks in force.

## Tenant roles

| Role | Responsibility |
| --- | --- |
| TenantAdmin | Manage Accounts, users, Periods and API keys within the Tenant. |
| Accountant | Post manual Journals and perform [Reversals and Corrections](0014-corrections-by-full-reversal.md), subject to reason and replacement permissions. |
| Operator | Manage Holds. Every [partial or final post](0010-holds-with-multiple-partial-posts.md#period-eligibility) requires an Open Period, even for a caller who is also an Accountant. |
| Auditor | Read redacted information. |
| Service | Use the posting API within the authenticated API key's scopes. |

The authorization specification maps permissions to operations. Preserve the separate [platform provisioning authority](0016-human-sign-in.md#initial-tenant-onboarding) and human reauthentication requirements. Service scopes cannot substitute for human verification.

## Trade-offs and reconsideration

Five roles limit customization. Claims alone cannot establish changing resource state. With one API host, local handlers avoid operating a separate policy engine and coordinating policy updates.

Revisit OPA if multiple services need shared policies, Cedar or OPA if customers need to author rules, and OpenFGA or SpiceDB if permissions must follow complex resource relationships. Evaluate Amazon Verified Permissions if AWS-managed authorization becomes a requirement.

## Acceptance evidence

Use an eligible Journal and a valid reason. An Operator without Accountant permission must receive a denial with [audit evidence](0021-audit-evidence.md) and no Reversal. A same-Tenant Accountant must be able to reverse it. Separately, try a different eligible Journal owned by another Tenant with the same Accountant. Supplying that Tenant's identifier must never grant access. Verify no Reversal or balance change in the other Tenant.
