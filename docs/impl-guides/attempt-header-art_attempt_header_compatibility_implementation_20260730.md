# Implementation Report — Attempt header compatibility

## Semantic retrieval

- **Semantic summary:** Restored legal dispatch of registered historical guides through a strict byte-bound presentation parser and made worker-brief publication atomic with the dedicated attempt append; 35 dispatch tests, 108 affected-surface tests, and the full Python suite passed, while the two capability cases remain unverified.
- **Delivery state:** implemented and integrated in the current repository branch; not claimed pushed, deployed, or live-verified.
- **Provenance:** guide `docs/impl-guides/attempt-header-art_attempt_header_compatibility_plan_20260730.md@sha256:deecd8ca34d34f15c96e0663390e876cf9d094c0a3e852f9579c7d38c8b236d8`; changes `afea4f5`, `299d575`; verification evidence recorded below.
- **Live/deployment boundary:** repository integration only; no push, deployment, external worker execution, or live proof is asserted.
- **Retrieval terms:** attempt header compatibility; legacy code span; raw-byte guide binding; canonical digest; sealed worker brief; dedicated dispatcher; unverified capability.

## Summary

- **Source guide:** `docs/impl-guides/attempt-header-art_attempt_header_compatibility_plan_20260730.md`
- **Source proposal:** `docs/impl-guides/attempt-header-art_attempt_header_compatibility_proposal_20260730.md`
- **Toolkit version:** 1.30.0
- **Baseline tests:** the strict bare-token parser refused semantically valid registered historical presentation forms; the dispatcher could create an external output before a refused append.
- **Final tests:** 35 focused dispatch tests and 108 affected-surface tests passed; full `python3 -m unittest discover -s tests -t . -q` exited successfully.
- **Branch coverage (changed files):** N/A — no scoped coverage measurement was configured for this bounded repair.
- **Mutation score (changed files):** N/A — no mutation gate exists for this repair.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-1 and IMPL-2 restore the same guide-bound dispatch boundary: an immutable header is authoritative only after raw-byte validation and a worker sees a brief only after the matching attempt exists.
- **Versioning:** no version or changelog write was part of this bounded repair.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| IMPL-1 | Parse only the established legacy header presentation grammar | ✅ | The parser treated historical Markdown code-span/adjacent-line presentation as a different semantic value even when raw guide bytes and canonical values were valid. | shared mechanism | `lineage/attempt_header.py`, `tests/test_start_impl_execution_contract.py` | Strict form, near-miss, real-guide, and generic-writer-boundary coverage | Accepts only the explicitly enumerated historic forms after raw-byte binding; malformed and noncanonical headers remain refused. |
| IMPL-2 | Seal the attempt before exposing any worker brief | ✅ | The CLI wrote `--output` before the authoritative append, so a refused attempt could leave worker-visible instructions. | shared mechanism | `start-impl/tools/attempt_dispatch.py`, `tests/test_start_impl_execution_contract.py` | Refused, existing-output, successful-output, and path-validation coverage | File publication follows successful dedicated append and preserves deterministic stdout/output equality. |

**Files changed by the round, claimed by no card:** none.

## Architectural changes

- `lineage/attempt_header.py` now owns a small explicit presentation grammar, separate from immutable semantic and raw-byte validation layers.
- `attempt_dispatch.py` separates safe output-path preparation from output creation, so graph authority is established before any worker-visible artifact exists.

## Warnings

- The 37 known historical headers with noncanonical or missing semantics are deliberately still refused. This is a compatibility boundary, not a migration.
- This report records implementation and integration evidence only. Both capability cases remain open until an independent `impl-verify` run records verification evidence.

## CLAUDE.md Changes Made

- No direct `CLAUDE.md` change was needed in this workstream; the immediately preceding baseline-repair integration had already updated the live lineage-module inventory.

## Deviations from plan

None. The direct sequential fallback was recorded as `manual_hotfix` integration because no worktree merge occurred; it did not change the attempt's hypothesis, approach, case scope, raw-byte binding, or refusal boundary.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|

## Continuation facts

- Guide: `art_attempt_header_compatibility_plan_20260730` at `sha256:deecd8ca34d34f15c96e0663390e876cf9d094c0a3e852f9579c7d38c8b236d8`.
- Attempt: `attempt_attempt_header_compatibility_20260730`; cases `case_0d83003319a63256300084a5`, `case_720b8d25a7e620e4b13b7f0a`.
- Result ref: `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`; implementation is integrated but unverified.
- Quality evidence: 35 dispatch tests, 108 affected-surface tests, and a successful full Python suite; no deployment or host-display proof.

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide:** `art_attempt_header_compatibility_plan_20260730`; guide cases `case_0d83003319a63256300084a5`, `case_720b8d25a7e620e4b13b7f0a`; outstanding `none`.
- **Graph frontier before implementation-report finalization:** `evt_attempt_header_compatibility_integration_20260730`.
- **Attempts:**
  - **Attempt:** `attempt_attempt_header_compatibility_20260730`; attempt cases `case_0d83003319a63256300084a5`, `case_720b8d25a7e620e4b13b7f0a`; hypothesis `hyp_677019ccc9c8a6a3` (`sha256:677019ccc9c8a6a332f429b8b342c70dca8081db89b88424176f3dc9a9c24541`); approach `sha256:abaab52ea44babfb3a17a3dde824c1c802461b1a0b3dce5986d91435203f3c27`.
    **Base / expected / result refs:** `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7` / `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7` / `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`.
    **Work state:** implemented; **integration state:** manual-hotfix.
    **Route change:** `ROUTE CHANGE from the recorded hypothesis: none.`
- **Integrations:**
  - **Integration:** `evt_attempt_header_compatibility_integration_20260730`; operation `manual_hotfix`.
    **Heads:** `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7` → `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`.
    **Attempts bound:** `attempt_attempt_header_compatibility_20260730`; **cases:** `case_0d83003319a63256300084a5`, `case_720b8d25a7e620e4b13b7f0a`.
    **Integration proof:** `run_attempt_header_compatibility_integration_20260730` / `art_attempt_header_compatibility_integration_20260730` at `sha256:4ba0993f61990cd3ac812a8843ac5dab27952a39191074da9310b30367c33874`.
- **Movement records:** none.
- **Evidence/release boundary:** unverified; integrated locally; not pushed, deployed, or live-verified.
