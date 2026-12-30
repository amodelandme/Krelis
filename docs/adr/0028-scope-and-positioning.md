# Prioritize a demonstrable ledger in v1

Krelis is a portfolio project first. Demonstrate financial correctness and operational controls with a core ledger and console that a reviewer can run locally. Choose Apache 2.0 for distribution. Keep the design open to embedding without promising external API stability in v1.

## Release scope

Use the [blueprint tiers](../Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#scope-tiers) to protect the solo development budget. Reserve advanced capabilities and hardening for v1.5 and expanded deployment and integration options, including [library mode](0001-deployment-shape.md), for v2. Moving a feature between tiers requires a scope decision. A planned tier does not settle its detailed design.

## Public claims

Describe SOC 2-style controls such as least privilege, change approval and [audit evidence](0021-audit-evidence.md). Distinguish design goals from implemented controls and verified results. Exclude cardholder data under the [ledger data policy](0022-opaque-references.md). Make no SOC 2 certification, PCI DSS compliance or formal scope claims.

Check release materials against the evidence available for that revision. A measured concurrency result may describe its workload and observed balance drift. A passing test alone cannot establish compliance or guarantee every deployment's behavior.
