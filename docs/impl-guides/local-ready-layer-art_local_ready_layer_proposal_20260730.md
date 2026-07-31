# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_local_ready_layer_proposal_20260730`
- **Run:** `run_local_ready_layer_proposal_20260730`
- **Date:** 2026-07-30
- **Toolkit version:** 1.30.0
- **Source:** the operator explicitly requires the skills to execute through
  local repository tooling. This is a new capability proposal, not a rewrite of
  the immutable Flow guide.

The historical Flow workstream G is intentionally not an implementation input
for this proposal: it scopes a UI-specific delivery proof that a repository
tool cannot honestly produce. Its case will be recorded separately as deferred
because the selected product scope is a local process runner. This proposal
creates only the replacement local capability; it never treats stdout, a local
receipt, or a planned manifest as proof of UI presentation, delivery, graph
integration, or verification.

## PROP-LOCAL-RUNNER — Execute a ready layer through bounded local processes

Outcome: provide one repository-owned command that executes a compiled ready
layer through explicit local argv/worktree descriptors, launches every declared
ready workstream before waiting for any process, and writes an out-of-repository
receipt containing only local process facts.

Constraint: reconstruct and compare the manifest with the repository compiler;
require exactly one descriptor for each and only each ready workstream; reject
shell strings, shared or repository-root worktrees, manifest mismatches,
serialized ready layers, unsafe output paths, and graph writes. A process
receipt may state only launches, exits, failures, cancellation, and argv
digests. It must not create a lineage event or make any UI, handoff-delivery,
agent-work, or verification claim.

## PROP-LOCAL-PROCEDURE — Make the local runner a lawful documented entrypoint

Outcome: document the local ready-layer runner beside the existing manifest and
attempt dispatch procedures, so a local operator can compile attempts
separately, invoke the runner with exact local descriptors, and interpret its
receipt without conflating process execution with graph authority or user-facing
delivery.

Constraint: preserve the compact `start-impl` kernel and its strict attempt
writer boundary. Document the new command, input/output contract, local
worktree rule, and non-authority boundary precisely; do not create an optional
sidecar, a client adapter, or a claim that any output was rendered to a user.
