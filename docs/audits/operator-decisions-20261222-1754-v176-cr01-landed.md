# Operator decisions — v176 CR-01 admitted into the 16.13.6 hotfix, repaired inline and closed landed

**Generated:** 2026-12-22 17:54:01
**Source:** standing authorizations only, no fresh operator answer: G-287 and G-288 (`docs/audits/operator-decisions-20261125-2326-guardian-mode.md`), G-162, and the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`. Reported by the `asystent-2` direct-change cycle over the guardian bridge (`c85271c4fe8245d9`), blocked at 16.13.5.
**Target:** branch `guardian/not-read-recovery-mode-20261222`, head `33a2824e93f2bc8f4540772afa91156b69e44cd0`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-461 | Route for `docs/audits/pragmatic-review-report-v176.md#CR-01` | admitted into the 16.13.6 hotfix, repaired inline (inside the bound: `references/finding_guard.py` +2/−1 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | guardian under G-287, G-162 and the inline-repair standing authorization | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v176.md#CR-01` | landed | the inline-repair standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` (G-461) | landed (G-461): a committed recovery report is read as history with or without the list marker and backticks on its Mode line; a new one is still refused in every spelling | a committed recovery report with another Mode spelling refuses a guard run | `33a2824e93f2bc8f4540772afa91156b69e44cd0` | `git grep -lE '"- \*\*[A-Z][^"]*" in lines' -- 'references/*.py' 'tools/*.py'` from the toolkit root | At `33a2824e93f2bc8f4540772afa91156b69e44cd0^`: `references/finding_guard.py` (1 instance, exit 0). At `33a2824e93f2bc8f4540772afa91156b69e44cd0`: nothing (0 instances, exit 1). The commit's targeted gate read `Ran 5474 tests in 988.7s across 125 modules (0 failed)` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v176.md`
- Scope: `docs/audits/pragmatic-review-report-v176.md#CR-01`
- State: `reviewed`
- Evidence: `33a2824e93f2bc8f4540772afa91156b69e44cd0`
- Next: `none`
