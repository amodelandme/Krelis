# Deliver events at least once in publication order per Tenant

An outbox ID can be assigned before commit. If transaction B commits event 101 while A still holds event 100, a consumer resuming after ID 101 would miss A when it commits. Keep identity separate from progress.

## Publication and paging

Write each event to the outbox in the same transaction as the change. Give it a stable Event ID that survives retries and restarts. Rolled-back changes produce no visible events.

The publisher discovers committed, unpublished events, including late commits with lower IDs. Assign a separate Delivery Position within each [Tenant](0015-tenant-isolation.md). Coordinate publishers so readers can only advance through a complete, durable range. No event may later become visible for the first time behind a returned Cursor. After a crash, resume unpublished work without losing events or changing their identities.

Return events in increasing Delivery Position order. Resume after the Tenant’s saved Cursor. A page must never advance past an event omitted by its size limit. An empty page cannot skip pending work. Publication order makes no promise about request order, database commit order, Posted Time or Effective Date.

## Restricted security notifications

Apply the same transactional outbox and at-least-once delivery rules to [security notifications](0016-human-sign-in.md#security-notifications). Require separate permission within the Tenant. Permission to consume financial events alone grants no access to security notifications and vice versa. Keep each consumer’s progress independent. A Cursor never grants access.

Publish a stable Event ID, action, occurrence timestamp and opaque recipient references. Exclude contact details, secrets and audit records. The Tenant’s service handles repeats by Event ID and owns final delivery. The API and outbox specifications must define paging under these permissions. See the [notification cases](../invariants.md#security-notification-cases).

### Notification outages

Krelis commits each notification event with its security action, retains it through the supported event retention window and supports resumption from the consumer’s saved Cursor within that window. A downstream outage cannot block enforcement or reverse a committed action. The transactional outbox write remains mandatory.

The Tenant monitors consumption and delivery failures, retries failed delivery and escalates persistent failures. V1 has no separate acknowledgment of final delivery to Krelis. A saved Cursor records consumption progress and cannot prove the intended recipient received a message.

## Consumer responsibilities

Delivery is at least once for consumers that keep polling and resume within the supported retention window, assuming eventual recovery. Consumers save progress only through successfully processed events. They must tolerate repeats, for example by recording processed Event IDs atomically with their own local changes. Krelis cannot guarantee exactly-once effects in another system.

## Consequences

Coordinating publication adds latency and work per Tenant. It lets postings commit independently while preserving safe resumption. The event retention duration and expired Cursor response remain open for the API and outbox specifications. See the [event delivery cases](../invariants.md#event-delivery-cases).
