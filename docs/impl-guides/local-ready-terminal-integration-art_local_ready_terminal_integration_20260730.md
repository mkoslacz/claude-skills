# Integration receipt — local ready runner and terminal contract

- **Guides:** `art_local_ready_layer_plan_20260730` at `sha256:b836fce6c2b05c3ed9653ad8247609ccabe416f492cfc0172f4aa9e365bdb195`; `art_audit_v7_remediation_plan_20260730` at `sha256:a490d2dcae713634ab72548686e2c4e8b150b38404799850e5bf81654ea2d992`.
- **Attempts:** `attempt_local_ready_layer_a_20260730`, `attempt_local_ready_layer_b_20260730`, and `attempt_audit_v7_terminal_contract_20260730`.
- **Cases:** `case_ba9d276e4e3f6992c05a3ed8`, `case_23fda91e92d3b1cd6c1f01ed`, `case_1781f212c61890ad646b9566`, and `case_da2118d7af4e1f97a89383af`.
- **Base ref set:** `repo_claude_skills` / `toolkit` → `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`.
- **Result ref set:** `repo_claude_skills` / `toolkit` → `sha256:dfb4d9026a508b5f34b2a569bd701e2a1541016bbd0742cd7cbdad33449d271b`.
- **Integration run / artifact:** `run_local_ready_terminal_integration_20260730` / `art_local_ready_terminal_integration_20260730`.

## Integrated boundary

The local ready runner consumes a digest-bound compiled manifest and exact local
argv/worktree descriptors. It validates the ready-layer bijection, starts every
descriptor before waiting, cancels and reaps children on failure, and writes a
new receipt outside the repository. That receipt contains process facts only;
it does not mutate the lineage graph or prove implementation quality,
verification, or user-facing delivery.

The terminal continuation contract now validates each factual section through a
focused function and selects its route through explicit pure handlers. Rendered
operator prose is covered by generic, guide, and goal snapshots in Polish while
literal protocol values remain unchanged. The `unobserved` and `host_required`
states retain their established meanings; no UI rendering claim is introduced.

## Evidence

- `728336d` adds the local runner, its bounded contracts, and deterministic
  tests for spawn ordering, failure cleanup, receipt shape, and ledger
  non-mutation.
- `93b8ec9`, `da77b21`, and `10f0eaa` add and reconcile the single local
  execution procedure, its links, runtime-aware contract test, and the compact
  command-registry reference within the enforced byte budget.
- `304873c` splits terminal validation/routing and adds section, route, and
  rendered-language coverage; `3f5faad` completes the full Python quality
  gate for the related header and dispatch files.
- The merged targeted gate passed 46 tests. The full Python suite passed 913
  tests. Full Ruff format/check and mypy passed. The result snapshot was
  verified before recording this receipt.
- Each `start-impl` postflight resolver completed before integration on the
  exact started attempt and base reference set.

## Integration boundary

The three workstreams began from the same recorded source snapshot and were
integrated by cherry-picking their isolated commits into one clean result tree.
This receipt binds that tree, the three prior progress receipts, and their
four cases. It records neither independent verification nor a release,
deployment, or user-facing delivery outcome.

## Boundary still unverified

All four cases remain implemented with unverified evidence. Only a later
independent `impl-verify` run may close the defect cases or mark the capability
cases as delivered.
