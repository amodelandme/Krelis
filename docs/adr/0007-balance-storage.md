# Store Posted Balances and calculate reservations on demand

In v1, keep each Posting Account’s Posted Balance and verify it by replaying committed Lines. Calculate Available Balance on demand by subtracting the applicable [Active Hold remainders](0010-holds-with-multiple-partial-posts.md) from the Posted Balance on its Normal Side. Count each Hold only on Accounts it would decrease.

Use the same [expiry decision](0010-holds-with-multiple-partial-posts.md#expiry-decision) for all Holds in a calculation. An expired Hold contributes zero even if its recorded status is still Pending or PartiallyPosted. The sweeper records expiry and its event. It must never release funds a second time. For writes, follow the [lock order](0008-account-lock-order.md) before deciding availability.

A stored reservation total would require independent refresh logic when deadlines pass. On-demand sums cost extra reads on busy Accounts. Revisit that trade-off if measured workloads show a bottleneck. See the [delayed sweeper cases](../invariants.md#delayed-sweeper-cases).
