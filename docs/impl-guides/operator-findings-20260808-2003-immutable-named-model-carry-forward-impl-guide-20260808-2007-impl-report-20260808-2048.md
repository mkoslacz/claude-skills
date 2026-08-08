# Implementation Report — immutable named-model carry-forward

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md`
- **Source report:** `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md`
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md#IMPL-01`
- **Result commit:** `cb4560fd0e8ff1120299a8481c9c1f3d433887f6` — fix: carry forward immutable named-model defect [IMPL-01]
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex collaboration runtime; the guide declares one tightly coupled workstream, so no sub-agent launch was needed and the single guide-execution wave ran single-agent sequentially.
- **Reasoning tier applied:** Workstream A / `IMPL-01`: tier `high` → model `gpt-5.6-sol` at effort `high`, per-agent and not inherited. No tier degraded, no mixed bundle was retained, and no card resolved off-table. This describes the current execution of `cb4560f`; it does not reinterpret or amend the immutable 2026-08-07 report's unnamed-model field.
- **Agent bases:** single-agent sequential execution; no launched-agent HEAD comparison applies. The guide baseline is `a0ab04305d735b33d80c570a50c768cd2fbd9110`; the result commit's direct parent is the guide/source-artifact commit `b9e847a16af3b46e6814acd989ef223ff028f97f`.
- **Baseline tests:** 8 named-model contract tests: 2 expected failures — the immutable whole-field report was unexceptioned, so both the corpus assertion and exception-bijection assertion failed.
- **Final tests:** 713/713 Python discovery tests passing with this report staged; 8/8 focused named-model contract tests passing; lifecycle guard, payload budget, Ruff format/check, mypy, and tracked ShellCheck pass.
- **Branch coverage (changed files):** N/A — the changed runtime material is one contract-test module and lifecycle Markdown; no module-level production coverage target applies.
- **Mutation score (changed files):** N/A — no mutation framework is configured. Two in-process controls were run: deleting the field exception and shortening its exact field payload each reddened both named-model contract assertions.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md#IMPL-01` | implemented | `cb4560fd0e8ff1120299a8481c9c1f3d433887f6`; `python3 -m unittest tests.test_report_content_contract.NamedModelInReportsTests` — 8 passing after the exact exception and carry-forward OP linkage |

Fix level: inline (one immutable complete-field defect), with a separate field-scoped exception map because row-level waivers cannot legally describe a whole-field absence of a model.

## Architectural changes

`TIER_FIELD_EXCEPTIONS` is a distinct, exact-payload route for the one immutable complete-field
defect. It cannot overlap a row exception; its source must be one canonical OP finding with matching
Expected effect and Handoff Scope. The corpus check remains fail-closed for every unlisted post-rule
field or row that lacks a named model.

## Warnings

None. The immutable report remains visible as baseline evidence; the exception does not make its
runtime-resolution claim true.

## CLAUDE.md Changes Made

None. The guide scopes the repair to the report-content contract and its lifecycle artifacts; the
test-local exception shape and its source finding do not require a project-wide convention change.

## Deviations from plan

None. The historical verification report was not modified.

## Failed / skipped cards

None.

## Follow-up

The invocation-interface bootstrap gate is still closed. In a fresh session, print and open
`Implementation report under test: docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007-impl-report-20260808-2048.md`, then run `/impl-verify docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md#IMPL-01`
- State: implemented
- Evidence: `cb4560fd0e8ff1120299a8481c9c1f3d433887f6`; `python3 -m unittest tests.test_report_content_contract.NamedModelInReportsTests`
- Next: print/open this exact implementation report, then `/impl-verify docs/impl-guides/operator-findings-20260808-2003-immutable-named-model-carry-forward-impl-guide-20260808-2007.md`
