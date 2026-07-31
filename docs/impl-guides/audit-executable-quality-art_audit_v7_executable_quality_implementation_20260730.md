# Implementation Report — Audit V7 executable quality

## Semantic retrieval

- **Status:** local repository evidence used; no external retrieval or registry audit was performed.
- **Sources:** the registered audit guide, the C attempt, its integration receipt, current code snapshot, and local quality outputs.

## Summary

Workstream C completed the deterministic local implementation for IMPL-4 and
the policy/testing portion of IMPL-8. The merged code is `dc6c59e` and its
result snapshot is `sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`.

The work adds injectable, hermetic paths for shipped converter executables,
versioned executable-quality baselines, coverage ratchets, and a strict local
dependency-advisory policy. It does not invent a real registry-audit result or
an exception record.

## Results

| IMPL | Title | Status | Files changed | Evidence |
|---|---|---|---|---|
| IMPL-4 | Put shipped executable behavior behind repeatable quality gates | ✅ | converter entrypoints, quality ratchets, fixture tests, terminal quality test, CI coverage steps | Public paths have injectable seams and hostile/cleanup tests; Node 52-test and terminal 3-test ratchets are versioned and green. |
| IMPL-8 | Make dependency advisories an owned CI decision | ⚠️ Local policy complete; real audit pending | audit-policy checker, exception record, normalized fixtures and tests | Required exception identity and deterministic failures are enforced locally. No real `npm audit` has been run or retained, so its external-evidence DoD remains unverified. |

## Architectural changes

- `generate-fig` and `inspect` expose importable execution seams while retaining
  their CLI entrypoints.
- Node and terminal Python coverage are checked against explicit versioned
  scope/baseline/rule configuration rather than a global percentage.
- The audit policy binds an exception to advisory, package, path, owner, review
  date, expiry, and reason; unused, expired, malformed, and scope-mismatched
  records are refusals.

## Quality evidence

- `python3 -m unittest discover -s tests -t .` — 916 tests passed.
- `python3 -m ruff format --check .`, `python3 -m ruff check .`, and `python3 -m mypy` — passed.
- `npm run test`, `npm run test:coverage`, `npm run format:check`, and `npm run lint` in `design-prototype/tools` — passed; Node suite: 52 tests.
- `python3 -m unittest tests.test_terminal_continuation_quality` — 3 tests passed; terminal coverage: 389/597 lines and 103/256 branches, above recorded 60%/38% floors.

## Deviations from plan

The trusted registry audit step was not executed. Its request would transmit the
locked dependency tree to the registry, an external action not authorized in
this implementation. The code therefore supplies the deterministic evaluator,
fixtures, and policy record only; it makes no clean-audit, remediation, or
exception claim.

## Failed / skipped cards

- No local implementation card was skipped.
- IMPL-8's orchestrator-only first real audit and retained machine-readable
  result remain a separate external-evidence requirement.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|

## Continuation facts

- **Commit:** `dc6c59e9e4f26a2be2bc1b1c37d11c57c98cf9af`
- **Protection tag:** `impl-save/C-6c2823eada6d88314448be42bf3bdf4b958ebb42` (isolated source commit; preserved)
- **Attempt:** `attempt_audit_v7_executable_quality_20260730`
- **State:** implemented / unverified; later `impl-verify` must assess both cards independently and retain the real-audit boundary.

# Lineage

- **Guide:** `art_audit_v7_remediation_plan_20260730` — `sha256:a490d2dcae713634ab72548686e2c4e8b150b38404799850e5bf81654ea2d992`
- **Integration receipt:** `art_audit_v7_executable_quality_integration_20260730` — `sha256:e809852a75afa963ed46efff3cb4e9b7973495f3d7310b3f335d18c05e16fee2`
- **Run:** `run_audit_v7_executable_quality_implementation_20260730`
- **Artifact:** `art_audit_v7_executable_quality_implementation_20260730`
- **Ref set:** `repo_claude_skills/toolkit@sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`
