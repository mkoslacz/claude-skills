# Pragmatic Review — v1

## Review moment

- **Date:** 2026-08-23 19:31:42 +0200
- **Branch:** main
- **Commit:** 22d41f094efe733521597019f0433eba6344ed7f — fix: make verification admission fail closed
- **Scope:** the direct-admission and pre-admission-blocked contract introduced by `22d41f0`
- **Reviewer:** Codex (pragmatic-review skill)
- **Toolkit version:** see `version.txt`

## Summary

The new admission boundary earns its keep: it prevents a report without observable verifier facts
from claiming semantic verification. Its staged-report reader is large because it rejects distinct
forms of fabricated admission, not because it repeats a dead path. One duplicate diagnostic remains
inside the pre-admission parser: the general allowed-heading check already rejects every heading
named by its specialized semantic-heading list. Removing that duplicate preserves refusal behaviour
and leaves the canonical blocked form intact.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | 💡 low | `tests/test_report_content_contract.py:5871-5875,6555-6559` | 10 LOC / 355 B; `sed -n '5871,5875p;6555,6559p' tests/test_report_content_contract.py \| wc -l -c` prints `10 355` | Nothing observable: `PRE_ADMISSION_BLOCKED_ALLOWED_H2` already rejects the same headings at lines 6470-6478 | `git log -S 'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS' -- tests/test_report_content_contract.py` finds only `22d41f0`; no earlier measured failure justifies a second error message | Delete `PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS` and the subsequent `errors.extend` loop; retain the general disallowed-heading guard |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v1.md#CR-01` | duplicate semantic-heading diagnostic symbols | `rg -n 'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS\|contains semantic section' tests/test_report_content_contract.py \| wc -l` | 3 |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| direct staged-report admission parser | 24 focused tests in 6.590 s; parser/corpus about 834 LOC / 33,303 B | It blocks the measured V1 failure: missing verifier model/effort and terminal-writer evidence must not become a semantic verdict | `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703-verify-report-20260823-1442.md` records all nine cards blocked before semantics |
| B5 context-budget fixture and tests | fixture/history 67 LOC / 2,724 B; checks 96 LOC / 4,612 B; test surface 148 LOC / 6,804 B | They independently pin a historical measurement and its arithmetic; deleting either allows a coordinated, self-consistent rewrite | `docs/audits/latest-changes-review-20260816-0922.md#LCR-11` records the prior stale-rationale defect |
| producer-facing pre-admission short form | 12 LOC / 499 B in `impl-verify/SKILL.md` | It is the only bounded instruction that tells a report producer how to record unavailable admission facts without fabricating a direct receipt | `tests.test_runtime_execution_contract.DirectProtectedAdmissionRecordTests.test_pre_admission_block_is_narrow_and_mutually_exclusive` |

## Additive recommendations found and dropped

none.

## Handoff

- Source: `operator request`
- Scope: CR-01
- State: reviewed
- Evidence: `22d41f094efe733521597019f0433eba6344ed7f`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v1.md`
