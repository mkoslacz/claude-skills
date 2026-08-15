# Operator decision — historical EFF-01 rejected after prospective guard verification

## Decision moment

- **Date:** 2026-08-15 10:28:00 +0200
- **Branch:** `codex/probe-worktree-handoff-20260814`
- **Commit measured:** `9e2796fa78f96a295dbd201537e4c5fad1a41198` — `docs: record prospective IV guard outcome`
- **Source:** operator confirmation in conversation
- **Historical finding:** `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md#EFF-01`
- **Prospective prerequisite:** `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-verify-report-20260815-1019.md#IMPL-01`
- **Prospective outcome:** `docs/audits/outcome-review-operator-findings-20260815-0912-prospective-iv-read-how-guard-20260815-1025.md` — `OP-01` achieved

The prospective `impl-verify` `Read how` guard was independently verified and
then measured as achieved before this decision. The historical outcome report
is immutable and is not edited.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md#EFF-01` | rejected | Mateusz Koślacz (operator), 2026-08-15 | The finding concerns inadmissible `Read how` cells in a committed historical report, which cannot be made admissible by a new implementation. The mutable prospective template guard is independently verified and its outcome is achieved; `finding_guard.py open` shows no active guide plans this EFF. | A future independently reviewed IV finding repeats the same missing self-contained exact-command or named-manual-observation `Read how` defect despite the verified guard, or the guard is removed or weakened. |

## Boundary

Only the historical `EFF-01` above is rejected. The prospective `OP-01` was
measured separately as achieved; every other open finding remains unchanged.

## Handoff

- Source: operator confirmation in conversation; `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md`; `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-verify-report-20260815-1019.md`; `docs/audits/outcome-review-operator-findings-20260815-0912-prospective-iv-read-how-guard-20260815-1025.md`
- Scope: `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md#EFF-01`
- State: reviewed
- Evidence: `3f90041cdf8104d8389034058d66fae2d2cfdc2c`; focused prospective guard contract 1/1; `9e2796fa78f96a295dbd201537e4c5fad1a41198`; `finding_guard.py open --root .` at the decision moment reported this EFF as unplanned with no guide
- Next: none
