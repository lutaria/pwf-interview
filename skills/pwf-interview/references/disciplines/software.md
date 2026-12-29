# Interview for a software design

## Walk a real request through the system

Choose a user action with a visible outcome. Trace it through the actual entry point, owner of state, persistence boundary and caller response. Cite relevant code or measured behavior. Distinguish what exists, what is proposed and what you could not verify. If the example exposes an unanswered product question, return to it before choosing infrastructure.

Focus on contracts that affect someone else. Show a compact request and response, a state transition, or a failure timeline when that makes the choice easier. Explore scale, access, migration, rollback and observability only where they change the design. Leave reversible local details to implementation.

## Compare alternatives on equal terms

Run the same success case and the most important failure case through each credible option. Explain who sees the difference, what guarantee changes and what each option costs. Recommend one using the user's priorities. Keep the recommendation provisional until accepted. In interview mode use the most consequential difference as the next question. In batch mode collect independent decisions after the walkthrough.

For instance, when a catalog price changes, trace an immediate read while the origin is slow. A bounded stale response preserves availability. Waiting for confirmation protects freshness but may delay checkout. Ask which behavior the customer should see and whether checkout has a stricter rule than browsing. In one-question mode resolve the first choice before asking about an exception. Use evidence for current cache behavior.

## Turn agreement into a buildable sequence

Update the design when a choice is confirmed. Revise dependent interfaces, diagrams and test expectations together. Once responsibilities and dependencies are stable, offer a breakdown if its depth is still open. For batch planning include a proposed sequence in the review.

Start with a small observable result or a test of the riskiest assumption. Name prerequisites, the responsible component, the behavior to demonstrate, and a check with an expected result for each step. For a risky migration include a rollout boundary, a failure signal and the recovery action. For a proposed experiment specify what to do on failure. Leave implementation and experiments that change the project pending until authorized.
