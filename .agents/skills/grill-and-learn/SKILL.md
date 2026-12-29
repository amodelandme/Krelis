---
name: grill-and-learn
description: Teach while grilling a requirement or design decision. Use for an interactive design session, sharpening product rules, exploring trade-offs or preparing an architectural decision.
---

# Decide one behavior

Use the [session guidance](../../../docs/agents/workflow.md). Start with the named question, user and harm. Read the smallest relevant section of the ticket, terminology, decisions or code. Follow further references when a claim depends on them. Label proposals, accepted rules, observed behavior and verified results separately.

1. Ask one concrete question at a time and wait for the owner’s reasoning. Prefer a prediction about an example over a definition. If the owner asks for a direct answer, give it. Explain unfamiliar prerequisites briefly and return to the same decision.
2. Give specific feedback. Challenge the strongest assumption with a counterexample and compare a simpler alternative under the same constraints. Ask what would break without the proposed abstraction when relevant. Accept defensible disagreement.
3. Establish the simplest acceptable behavior, one exclusion and a positive and negative example. Identify the observation that would expose a plausible false pass using [acceptance evidence](../../../docs/agents/verification.md). Ask what evidence could change the choice.
4. Confirm the decision before treating it as settled. Record the rationale, cost, exclusions, unresolved dependencies, affected specs and source links in the authorized location. Surface conflicting decisions. Never turn a teaching example into an approved requirement.

Keep private learning records in the designated companion workspace if authorized. Separate demonstrated understanding from corrections and prior experience. Skip interview practice unless requested. If drafting is in scope, carry the approved decisions into the spec in this session.
