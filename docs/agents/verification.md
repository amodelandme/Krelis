# Verification and corrections

**What defective implementation could still pass this test?** Ask before accepting a test and again in independent review. Name a concrete mistake and identify the assertion that distinguishes it. State the limits of the evidence.

## Acceptance evidence

For each material guarantee, include a short example in the spec or ticket. Reuse it by reference.

| Capture | Decision |
| --- | --- |
| Claim and source | Which accepted rule is being exercised? |
| Setup and actor | What state, identity and inputs reach the relevant branch? |
| Positive control | What nearby valid operation must succeed? |
| Counterexample | What operation must fail or produce a different result, and why? |
| Observations | Which exact response, side effects and preserved state distinguish the outcomes? |
| Method | Which interface, environment and check expose the plausible defect? |

Keep the detail proportional to risk. Derive expectations from a worked example or independent reference. Exercise the real interface carrying the promise. Use another boundary if it answers a different question. For example, test the same eligible user at full rollout with a flag enabled, disabled and enabled again. Expect true, false, true. A user who never qualified could mask a broken override.

## Correction loop

A defect found by the owner, builder, reviewer or CI starts this loop immediately. The builder owns it. No retrospective command is needed.

1. Confirm the rule. Return changed requirements or ambiguity to the owner. Separate fixture failures from product defects.
2. Minimize the reproducer. Add or strengthen a lasting check. Run it against the defective behavior and record the failing assertion and reason. For a repeatable mechanical mistake consider a build check or linter.
3. Fix the cause, rerun the same check and affected suite, and confirm actual test discovery in CI. Preserve the regression check. Never lower an expectation or suppress a check to get a pass.
4. When a critical check’s sensitivity is unclear, challenge it with a deliberately broken variant only in an isolated disposable fixture. Verify failure for the intended reason and a pass on the restored version. Never alter live data, privileges or shared environments to demonstrate a defect.
5. If reproduction or automation is unsafe or impractical, state why, give the best available evidence, identify the remaining risk and assign follow-up. Keep the claim unverified. Bring material gaps to the owner. Use a longer retrospective for repeated escapes.

## Definition of done

- Each applicable acceptance example has a reproducible observation on the proposed revision, including important negative cases and preserved state.
- Each correction has a durable check or an explicit unresolved gap. Expected values are independent. No existing protection was weakened.
- Relevant build, static checks and tests ran successfully. Report exact commands, discovery counts when available, skipped checks, CI status and environmental limits. Separate local results from CI.
- Documentation matches approved behavior. Independent review covers implementation and evidence after fixes. Outstanding risks are visible to the owner.

Distinguish implemented, verified, reviewed and approved for merge. A blocked check or missing reviewer stays pending. A passing suite alone establishes neither acceptance coverage nor merge approval.

## Krelis checks

Choose the boundary that owns the guarantee. Use [invariants](../invariants.md), accepted ADRs and the approved ticket. These are verification requirements, not a report of existing coverage.

| Guarantee | Check |
| --- | --- |
| Domain arithmetic and Direction | Independently worked examples using minor units, including signs and boundary cases |
| Client-visible behavior | Exercise the HTTP API with the intended identity. Assert the response and follow-up reads. Check retries and emitted events where promised. |
| Posting, permissions, RLS and atomicity | Real PostgreSQL in disposable Testcontainers with migrations applied. Run the operation under the intended application role. Observe committed state from a fresh transaction. |
| Concurrent operations | Use separate connections and coordinated transactions. Specify the allowed outcomes and assert final invariants. Avoid sleep-based ordering. |

For [ADR-013](../adr/0013-posted-journals-are-immutable.md), first prove a valid posting succeeds. Submit a valid offsetting pair to the committed Journal directly as the application role. Assert the specific permission denial on `journal_lines`. Check the exact original Lines, Journal and both Posted Balances afterwards. Rolling back a successful insert can also leave the original snapshot unchanged.

### Run from the project root

Follow [CI](../../.github/workflows/ci.yml) in an authorized development environment. Use the pinned SDK and local tools. Report blocked restores separately.

```sh
dotnet tool restore
dotnet restore Krelis.slnx
dotnet build Krelis.slnx --no-restore
dotnet slopwatch analyze -d . --fail-on warning
```

With the first test project, include it in the solution and enable `dotnet test Krelis.slnx --no-build` in CI after the build. Verify the intended cases are discovered and run. A zero-test exit, commented step or static analysis pass leaves behavioral claims unverified. Do not deploy or change live grants for verification.
