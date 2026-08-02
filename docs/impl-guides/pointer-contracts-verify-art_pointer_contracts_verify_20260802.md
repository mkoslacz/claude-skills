# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `art_pointer_hygiene_contract_plan_20260801` / `attempt_pointer_contract_parity_20260801`, `attempt_source_identity_boundary_20260801` / `case_8dceb37a99a0ca0cbbf053c4`, `case_8717d74767f7bff7eba04967`, `case_c339b5c65f7696d6f1105a7b`; outstanding from the guide: none
- **Verification run / artifact:** `run_pointer_contracts_verify_20260802` / `art_pointer_contracts_verify_20260802`
- **Verified ref set:** `repo_claude_skills` / `toolkit` at branch `codex/lineage-self-movement-20260801` head `git:1df5b99be2625afdef8f12782946b6b57d71761e` (row derived at batch time)
- **Graph frontier:** taken at the batch append; closing frontier in the batch receipt
- **Authority:** only this report's passed `verification_recorded` event may set the listed cases to `verified_resolved`; it is not merge, push, release, or live proof.

## Semantic retrieval
- **Semantic summary:** Independent verification of the pointer-contracts round (3 cards, 2 attempts) at `1df5b99`: the marker circuit is real and graph-bound — the compiler's record row and negative omission control reproduce the registered report's evidence byte-for-byte against the live sidecar — the serial diagnostic prose is now truthful with the historical artifact untouched, and source identity is validated unconditionally with a 2×3 matrix and structural mutation guard; all three case defects are absent, outcome passed, with five residual findings (the guide-omission seam one level up, refusal-order masking of `excluded_file`, untested drift refusals, an erratum without an artifact link, and a curated excerpt presented as compiler output).
- **Delivery state:** verified — checks passed; locally integrated on the codex branch, not merged to `main`, not pushed, not released.
- **Provenance:** guide and implementation report resolved through the sidecar graph (`art_pointer_hygiene_contract_plan_20260801`, `art_pointer_hygiene_contract_impl_20260802`); verification: focused suites 69 + 133 re-run OK, full suite 1009 OK, ruff clean, mypy one error owned by the sibling round, live in-process reproduction of the compiler binding and both refusal controls.
- **Live/deployment boundary:** no deployment made; no live claim checked.
- **Retrieval terms:** record-required marker circuit; graph-bound guide bytes; serial diagnostic relabel; identity outside verify_source_head; omission seam manifest; refusal-order masking

## Verification moment
- **Date:** 2026-08-02
- **Branch:** codex/lineage-self-movement-20260801
- **Commit:** 1df5b99be2625afdef8f12782946b6b57d71761e — docs: record pointer contracts implementation
- **Impl guide:** docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_plan_20260801.md
- **Source reports:** docs/impl-guides/residual-verify-art_pointer_hygiene_residual_verify_20260801.md (source of the 3 cases); docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_impl_20260802.md (implementation evidence)
- **Reviewer:** Claude (impl-verify skill; one dedicated verification agent plus in-process reproductions)
- **Toolkit version:** 4.1.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 1 (IMPL-3) |
| ⚠️ Partial | 2 (IMPL-1, IMPL-2) |
| ❌ Not implemented | 0 |
| Tests passing | 1009 / 1009 (focused: 69 + 133 re-run OK) |
| New findings (holistic audit) | 5 |

## Completion score: 67%

(1 × 1.0 + 2 × 0.5) / 3 = 66.7%

---

## Per-card verification

- **IMPL-1 ⚠️** (`case_8dceb37a…`) Both live prose sites reworded truthfully ("named earlier diagnosis… does not widen the rejected file set"); the historical report verifiably byte-identical; the 5-shape truth table passes. Gaps: the erratum names no artifact ID and uses no `supersedes` link, so the correction is undiscoverable from the superseded artifact (finding 4); the truth table's "old loop" baseline is hand-written rather than derived; and the diagnostic's ordering genuinely masks the more specific `excluded_file`/`out_of_scope` refusals on multi-commit ranges — reproduced (finding 2).
- **IMPL-2 ⚠️** (`case_8717d747…`) The circuit is real and graph-bound: in-process resolution of the registered guide through `read_bound_document_bytes` reproduced the report's `record_required` row and its negative omission control byte-for-byte; key stability under partial-card filtering confirmed; refusal tests exist for missing/duplicate/orphan/wrong-card/wrong-ordinal/text-drift; the worker-brief manual bypass is closed and the local-ready runner re-resolves the binding. Gaps: omitting the whole `guide` block still compiles a zero-obligation legacy manifest with no refusal and no doc requires the binding (finding 1); `key-drift` and `text-fingerprint-drift` refusals are reachable but untested (finding 3); the pasted "compiler output" is a curated excerpt with an invented key set (finding 5).
- **IMPL-3 ✅** (`case_c339b5c6…`) `require_ref_set_identity` (no Git I/O) composed with the live checkout comparison; identity called unconditionally at `lineage/ingress.py:253-258` on every route that carries a ref set; the 2×3 matrix proves the flag gates only the checkout comparison (`checkout_check.call_count == int(verify_source_head)`); the re-nesting mutation is structurally guarded with a non-vacuity control, and the behavioural matrix would independently fail under it.

## Holistic audit

- **Regressions:** ✅ none introduced by this round; the one mypy error belongs to the sibling sidecar round's file.
- **Consistency:** ✅ the two attempts touched disjoint modules; the cherry-picks match the anchors (`impl-save/A-c92f6b9d…`, `impl-save/B-29fd0574…`, both intact).
- **Report accuracy:** the quality table reproduces except the lint-warning line, which was true at finalization and changed by the verifier's own later findings admission; the ruff count delta is the report file itself.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | defect | ⚠️ med. | start-impl/tools/execution_contract.py:2305, references/start-impl-dispatch.md:52 | The guide-omission seam survives one level up: a round-manifest request that simply omits the `guide` block compiles a legacy-v1 manifest with zero record obligations and no refusal, and no document requires source-binding for guides that carry markers — the original silent-erasure failure mode, relocated. | Refuse a guide-less manifest when the invocation names a registered guide (or require an explicit `legacy_v1: true` opt-out), and state the binding requirement in the dispatch reference. |
| 2 | defect | ⚠️ med. | start-impl/tools/execution_contract.py:1660 | The serial-contamination diagnostic runs before the ordinary ownership loop and `continue`s past excluded paths, so on multi-commit ranges it masks the more specific `excluded_file` and `out_of_scope` refusals — a worker that wrote into an excluded path is told to rebuild on an isolated ref instead of being told the real violation; reproduced with n=1 vs n=2 commits. | Report the most specific refusal first (run the ordinary classification per file, then the serial diagnostic on the remainder), and add the plan's own listed edge case as a test. |
| 3 | defect | 💡 low | start-impl/tools/execution_contract.py:802 | The advertised `text-fingerprint-drift` and `key-drift` refusals are reachable and correct but untested, and the deletion-guard mutation test asserts only that two call-substrings appear in the source slice. | Add the two drift refusal tests and make the mutation guard behavioural. |
| 4 | defect | 💡 low | docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_impl_20260802.md:41 | The IMPL-1 erratum names no artifact ID or document path and the new report artifact was registered with `supersedes: None`, so a reader resolving the superseded historical claim finds nothing pointing at the correction. | Register future errata with the `supersedes` link the graph already supports, and name the corrected artifact exactly. |
| 5 | process | 💡 low | docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_impl_20260802.md:52 | The block labelled "Current graph-bound compiler output at R2" is a curated excerpt whose key set does not exist in the real compiler output (including an unreproducible top-level `sha256`), and the truth table's clean row short-circuits without touching the validator. | Paste real command output verbatim (the record gate's content contracts from the sibling round's finding 4 would enforce this), and give the clean row a real assertion. |

## Continuation facts

- ✅ **Implementation complete for closure** — all three case defects verifiably absent; 5 findings (2 ⚠️, 3 💡) recorded for the next iteration.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| case_8dceb37a99a0ca0cbbf053c4 | 1 | not_observed | verified | verified_resolved | both prose sites truthful; historical artifact byte-identical; truth table passes (residuals are findings 2, 4) |
| case_8717d74767f7bff7eba04967 | 1 | not_observed | verified | verified_resolved | the compiler parses the registered guide's markers and refuses a missing declaration — reproduced byte-for-byte against the live graph (the guide-less seam is finding 1, a distinct location) |
| case_c339b5c65f7696d6f1105a7b | 1 | not_observed | verified | verified_resolved | identity unconditional; 2×3 matrix at library and CLI level; mutation-guarded |

Aggregate outcome: **passed**.

## Continuation facts

- **Exact verification receipt:** `run_pointer_contracts_verify_20260802` / `art_pointer_contracts_verify_20260802` at `git:1df5b99be2625afdef8f12782946b6b57d71761e`; transaction and closing frontier in the batch receipt.
- **Finding state:** fixes suggested — 5 findings (2 ⚠️, 3 💡), zero critical; all guide cases closed.
- **Boundary:** verified on the codex branch; not merged to `main`, not pushed, not released.
