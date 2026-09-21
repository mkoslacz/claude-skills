# Draft reader repair supplement — Asystent after round 14

This toolkit-local draft is not an active Asystent artifact, a round admission, a product
change or an operator budget decision. Use only after an explicit budget decision, in a new
minute-stamped supplement under Asystent's implementation-guide directory. Do not edit the
historical guide, source findings or reports. The source remains Asystent commit
`94f2f57c4672c1bac116b455716d5395ccd449af`; revalidate the exact head before adoption.

Guide: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md`.
Independent feedback: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md`.
Every adopted reading is the complete Recommendation cell returned by `measurement-repair`.
Unchanged requirements, `at_target` and all remaining conjuncts remain mandatory. A permission
for a reader already correct does not require manufacturing a diff or repeating its whole card.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-27` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-110` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-07` | `acceptance/probes/op_27_edit_surface.py::measure` and its one shared `BUDGET_S` deadline | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-31` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-110` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-08` | `acceptance/probes/op_31_reserved_actions.py::measure`, the commitment the `record` conjunct reads | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-33` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-111` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-09` | `acceptance/probes/op_33_view_membership.py::measure`, the commitments the 1:1 person context reads | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-35` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-111` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-10` | `acceptance/probes/op_35_pending_questions.py::measure`, the pending question it reads | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-76` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-111` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-11` | `acceptance/probes/op_76_edit_propagation.py::measure`, the commitment note it edits | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-50` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-112` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-12` | `acceptance/probes/op_50_work_durability.py::measure` (the `module_run meeting_prep` step) and `::_work_tables` (`by_content=True`) | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-05` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-109` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-15` | `acceptance/probes/op_05_record_revision.py::measure`, the second `_wait_extracted` after the deadline-moving write | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-28` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-110` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-16` | `acceptance/probes/op_28_conflict_preserved.py::measure`, each read that follows a `_nudge` | source requirement; at_target; all other acceptance conjuncts |

## Repair measurement dependencies

| Adjudication | Required by | Source | Evidence |
|---|---|---|---|
| `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md#IV-15` | `docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-108` | `docs/audits/operator-findings-20260916-2205-i1-alpha.md#OP-17` | OP-17's product repair trades OP-05 and OP-28 again unless the reader corrections IV-15/IV-16 are admitted first. |
