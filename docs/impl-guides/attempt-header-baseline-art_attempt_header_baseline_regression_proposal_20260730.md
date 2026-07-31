# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_attempt_header_baseline_regression_proposal_20260730`
- **Run:** `run_attempt_header_baseline_regression_proposal_20260730`
- **Date:** 2026-07-30
- **Toolkit version:** 1.30.0
- **Source:** two captured local full-suite baselines at commit
  `bd5f551652d49456cd60eb8dace6c876125f2a01`, both with the same four errors
  and four failures after the guide-bound attempt writer was introduced.

The first guide-bound-attempt change made the production authority boundary
stricter, but left a disposable profile fixture with a stale causal cursor:
after a fixture-only `attempt_started`, the next checked append advances the
graph but not that cursor. A subsequent fixture event branches from the old
event and turns an otherwise linear profile into an unreconciled multi-head
graph. The same change added a module and rewrote the attempt-opening route
without updating the documentation contracts that the local test suite checks.

This is a local regression repair. It must restore deterministic local tests
without weakening the dedicated attempt writer, changing any registered guide,
or treating a profile fixture as production authority.

## Keep fixture-only causal history linear

Outcome: Make each checked fixture append advance the fixture cursor, so the
next fixture-only event uses the actual current graph head and profile templates
remain deterministic and read-only.

Constraint: Keep the fixture-only unchecked path limited to disposable profile
construction. Do not route production `attempt_started` through the generic
lifecycle writer or relax reconciliation rules.

## Keep the declared local contract synchronized with the code

Outcome: Make the lineage module inventory and the two attempt-opening
instructions state the current dedicated-writer behavior while retaining the
per-attempt and per-workstream guarantees.

Constraint: Correct the authoritative prose rather than weakening its tests.
The documentation must still say that the adapter is the only way a new
guide-bound `attempt_started` reaches the graph.
