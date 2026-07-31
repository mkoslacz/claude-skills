# Implementation Report — Local ready layer

## Semantic retrieval

- **Semantic summary:** Added a bounded repository-local ready-layer runner and its single documented contract, including exact argv/worktree validation and process-only evidence; merged gates passed, while both capability cases remain independently unverified.
- **Delivery state:** implemented and integrated in the repository; not claimed pushed, deployed, or live-verified.
- **Provenance:** guide `docs/impl-guides/local-ready-layer-art_local_ready_layer_plan_20260730.md@sha256:b836fce6c2b05c3ed9653ad8247609ccabe416f492cfc0172f4aa9e365bdb195`; attempts `attempt_local_ready_layer_a_20260730`, `attempt_local_ready_layer_b_20260730`; integration `evt_local_ready_terminal_integration_20260730`.
- **Live/deployment boundary:** a local child-process receipt is not a deployment or user-facing delivery proof.
- **Retrieval terms:** local ready layer; argv validation; isolated worktree; all-start-before-wait; process receipt; no graph write; capability unverified.

## Summary

- **Source guide:** `docs/impl-guides/local-ready-layer-art_local_ready_layer_plan_20260730.md`
- **Source proposal:** `docs/impl-guides/local-ready-layer-art_local_ready_layer_proposal_20260730.md`
- **Toolkit version:** 1.30.0
- **Baseline:** a compiled manifest could derive a ready layer but had no explicit bounded local execution path or documented authority boundary.
- **Final tests:** 46 merged execution-contract/runner/documentation tests; full Python suite 913 tests; full Ruff format/check and mypy passed.
- **Coverage / mutation:** N/A — no scoped metric gate is configured for this capability.
- **Cards:** 2 total | ✅ 2 | ❌ 0 | ⏸️ 0
- **Versioning:** no version or changelog write was part of this capability.

## Results

| IMPL | Title | Status | Files changed | Evidence |
|---|---|---|---|---|
| IMPL-1 | Execute a compiled ready layer with a local process receipt | ✅ | `execution_contract.py`, `local_ready_runner.py`, focused runner tests | Digest-bound manifest/request, exact ready-layer bijection, isolated worktrees, all-start-before-wait, deterministic cleanup, and external process-only receipt. |
| IMPL-2 | Document the local ready-layer runner and its limits | ✅ | local-runner reference, dispatch/manifest/kernel links, registry reference, documentation test | One authoritative procedure pins CLI/schema/boundary and rejects stale spelling or promoted delivery evidence. |

**Files changed by the round, claimed by no card:** formatting/lint alignment in the same execution-contract and documentation-test surfaces.

## Architectural changes

- `execution_contract.py` owns bounded launch-request and process-receipt
  validation, keeping the runner standard-library only.
- `local_ready_runner.py` owns process lifecycle only; it does not dispatch
  attempts, write `.review-lineage`, or infer implementation completion.
- The reference is the single full procedure; surrounding documents only point
  to it.

## Deviations from plan

None. The merged documentation test was corrected to compare the actual
execution-contract constants rather than require duplicated literals in the
runner source, and the CLAUDE command registry was compacted to preserve its
enforced byte budget.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|

## Continuation facts

- **Guide:** `art_local_ready_layer_plan_20260730`.
- **Attempts / cases:** `attempt_local_ready_layer_a_20260730` / `case_ba9d276e4e3f6992c05a3ed8`; `attempt_local_ready_layer_b_20260730` / `case_23fda91e92d3b1cd6c1f01ed`.
- **Result ref:** `sha256:dfb4d9026a508b5f34b2a569bd701e2a1541016bbd0742cd7cbdad33449d271b`; implemented and integrated with unverified evidence.
- **Boundary:** local process facts only; no graph, verification, deployment, or user-facing delivery authority.

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide:** `art_local_ready_layer_plan_20260730`; guide cases `case_ba9d276e4e3f6992c05a3ed8`, `case_23fda91e92d3b1cd6c1f01ed`; outstanding both pending independent verification.
- **Graph frontier before implementation-report finalization:** `evt_local_ready_terminal_integration_20260730`.
- **Attempts:**
  - `attempt_local_ready_layer_a_20260730`; hypothesis `hyp_d45ac0cdd0266dc4` (`sha256:d45ac0cdd0266dc4cea5ed3bf31bc8b745571c7e244a2195fdd57e05b86d0786`); approach `sha256:2b3f4e67008513cfe52d29043a825499202f468b4dc39de7fafdfee86c10a5cf`.
  - `attempt_local_ready_layer_b_20260730`; hypothesis `hyp_290246c68250b44d` (`sha256:290246c68250b44dd555126957c7759f446a41640706bb78032aeafd91c953b6`); approach `sha256:832328aa91b5cfacf62357bee41a6744c99ff627e7df8e6fa371295f5750d845`.
  **Base / expected / result refs:** `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc` / `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc` / `sha256:dfb4d9026a508b5f34b2a569bd701e2a1541016bbd0742cd7cbdad33449d271b`.
  **Work state:** implemented; **integration state:** cherry-pick; **route change:** none.
- **Integration:** `evt_local_ready_terminal_integration_20260730`; proof `run_local_ready_terminal_integration_20260730` / `art_local_ready_terminal_integration_20260730` at `sha256:72fff6d232f51602ca641009e28079a3a902c900ca425684ef9ee93392163ee5`.
- **Evidence/release boundary:** unverified; integrated locally; not pushed, deployed, or live-verified.
