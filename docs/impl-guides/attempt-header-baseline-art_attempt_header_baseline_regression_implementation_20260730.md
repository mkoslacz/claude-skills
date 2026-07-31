# Implementation Report — Attempt header baseline regression

## Semantic retrieval

- **Semantic summary:** Restored deterministic fixture history and synchronized the attempt-opening contract with the dedicated dispatcher; the full Python suite and targeted 269-test gate passed on committed snapshot `sha256:b187…118a`, while both capability cases remain unverified.
- **Delivery state:** implemented and integrated in the current repository branch; not claimed pushed, deployed, or live-verified.
- **Provenance:** guide `docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_plan_20260730.md@sha256:77baf2b6ec86b698e5f0344a4ec3930d6d954110dc67f0931624b5d37b221913`; change `5f9e716`; evidence recorded below.
- **Live/deployment boundary:** repository integration only; no push, deployment, or live proof is asserted.
- **Retrieval terms:** attempt header baseline; fixture causal cursor; dedicated dispatcher; deterministic profile; instruction contract; unverified capability.

## Summary

- **Source guide:** `docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_plan_20260730.md`
- **Source proposal:** `docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_proposal_20260730.md`
- **Toolkit version:** 1.30.0
- **Baseline tests:** pre-repair full baseline recorded 4 errors and 4 failures.
- **Final tests:** full `python3 -m unittest discover -s tests -t . -q` exited successfully; targeted gate passed 269 tests.
- **Branch coverage (changed files):** N/A — no scoped coverage measurement was configured for this bounded regression repair.
- **Mutation score (changed files):** N/A — no mutation gate exists for this repair.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-1 and IMPL-2 share the stale local contract left behind by the guide-bound writer transition.
- **Versioning:** no version or changelog write was part of this bounded repair.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| IMPL-1 | Keep profile fixture events on one causal chain | ✅ | A checked append did not advance the fixture's private causal cursor, so its next synthetic attempt forked from an obsolete event. | shared mechanism | `lineage/profile_harness.py` | Existing broad profile templates and focused profile gates | Every successful checked append now supplies the next synthetic event's actual parent; production `attempt_started` remains excluded from the generic writer. |
| IMPL-2 | Synchronize the written contract with the dedicated writer | ✅ | Module inventory and scoped routing/dispatch instructions still described the pre-dispatch state. | shared mechanism | `CLAUDE.md`, `references/start-impl-routing.md`, `references/start-impl-dispatch.md` | Existing routing and dispatch contract gates | Inventory count and literal dedicated-route guarantees now match the live module and dispatch boundary. |

**Files changed by the round, claimed by no card:** none.

## Architectural changes

- Profile fixtures now preserve their own causal cursor after checked graph appends, keeping synthetic history linear without altering production lifecycle authority.
- The guide-bound dispatcher remains the sole route that opens production attempts; the surrounding instructions use the same literal contract as its tests.

## Warnings

- This report records test and integration evidence only. The two capability cases remain open until an independent `impl-verify` run records the relevant verification evidence.

## CLAUDE.md Changes Made

- Added the lineage attempt-header module to the canonical inventory and corrected its derived total.

## Deviations from plan

None. The direct sequential fallback was recorded as `manual_hotfix` integration because no worktree merge occurred; it did not change the attempt's hypothesis, approach, scope, or source boundary.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|

## Continuation facts

- Guide: `art_attempt_header_baseline_regression_plan_20260730` at `sha256:77baf2b6ec86b698e5f0344a4ec3930d6d954110dc67f0931624b5d37b221913`.
- Attempt: `attempt_attempt_header_baseline_regression_20260730`; cases `case_70d98def184fc4748b431f57`, `case_d546047a2e3fd42115d39347`.
- Result ref: `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7`; implementation is integrated but unverified.
- Quality evidence: targeted 269-test gate and a fresh successful full Python suite; no deployment proof.

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide:** `art_attempt_header_baseline_regression_plan_20260730`; guide cases `case_70d98def184fc4748b431f57`, `case_d546047a2e3fd42115d39347`; outstanding `none`.
- **Graph frontier before implementation-report finalization:** `evt_attempt_header_baseline_regression_integration_20260730`.
- **Attempts:**
  - **Attempt:** `attempt_attempt_header_baseline_regression_20260730`; attempt cases `case_70d98def184fc4748b431f57`, `case_d546047a2e3fd42115d39347`; hypothesis `hyp_7737f605db2aa565` (`sha256:7737f605db2aa56539a38092894645c9647c3a491281485e44aa48e0f9f6083f`); approach `sha256:63e139f91be70cac6b28dc585dec8bf612eaacca20afa7b0fd33ca43f3190071`.
    **Base / expected / result refs:** `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965` / `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965` / `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7`.
    **Work state:** implemented; **integration state:** manual-hotfix.
    **Route change:** `ROUTE CHANGE from the recorded hypothesis: none.`
- **Integrations:**
  - **Integration:** `evt_attempt_header_baseline_regression_integration_20260730`; operation `manual_hotfix`.
    **Heads:** `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965` → `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7`.
    **Attempts bound:** `attempt_attempt_header_baseline_regression_20260730`; **cases:** `case_70d98def184fc4748b431f57`, `case_d546047a2e3fd42115d39347`.
    **Integration proof:** `run_attempt_header_baseline_regression_integration_20260730` / `art_attempt_header_baseline_regression_integration_20260730` at `sha256:93111fc8ee9fd5f982252412c8d5dcd50373e54b329da72f42889af26f63a548`.
- **Movement records:** none.
- **Evidence/release boundary:** unverified; integrated locally; not pushed, deployed, or live-verified.
