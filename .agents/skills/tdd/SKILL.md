---
name: tdd
description: Choose a meaningful test boundary and run one red-green-refactor cycle for a feature or regression.
---

Follow the [project verification rules](../../../docs/agents/verification.md). Reuse approved examples and test boundaries. Ask about unresolved behavior only.

1. Pick an observable claim. **What defective implementation could still pass this test?** Choose a distinguishing case, known expected values and an appropriate positive control.
2. Run one check through the real interface. Confirm failure for the expected reason before changing behavior where feasible. Test the database directly when its grants, constraints or committed state are part of the promise.
3. Implement the smallest coherent fix. Rerun the check and affected suite. Refactor within scope while keeping observations stable. Repeat for the next behavior.
4. Preserve the regression check in CI. Report observed failures, passes, skipped cases and any unverified risk.

See [examples](tests.md) and [mocking](mocking.md) when choosing collaborators.
