# Pragmatic Review — v29

## Review moment
- **Date:** 2026-10-28 04:55:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 2f9e065df46cfc447e05c94727d32d3ba8053b98 — docs: reserve planned dispatch attempt3-wave1 for wave 1 of docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245-impl-guide-20261028-0345.md
- **Scope:** two defects of the delegated pipeline's measure-only route, both measured in this 16.9.0 cycle's own closes, judged under G-48.
- **Evidence:** readings are under `R29` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v29/out/`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.8.3

## Summary

A delegated card that changes no file is declared `OK — measure-only`. Two places in the pipeline read that declaration differently from the generated Workflow.
- `CR-01`: the generated pipeline runs its integrator after an empty delivery when every card is measure-only, but `close-round`'s retain step reads every empty delivery as the end of the pipeline. It then refuses the integrator transcript the pipeline was required to write. No close of such a wave can pass, so round 3 of this cycle stopped at its first step.
- `CR-02`: the delegated admission asks for the corpus-sweep test row at the last card's commit. A measure-only last card has no commit, so the card is refused although nothing about it is wrong.
In both cases the reader should follow the rule the pipeline already applies. Neither needs a new flag.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ❌ crit. | `tools/wave_driver.py` `retain_workflow_records`: `ended = _launcher_end(...)` from `tools/delegated_routing.py`, which mirrors only the empty-delivery half of `workflow_codex.render_workflow`'s rule | **Every wave with an all-measure-only workstream cannot close.** Round 3 of this cycle (`attempt3-wave1`, Agent 1, IMPL-1 `OK — measure-only`) stopped at step 1: `WAVE_DRIVER_RETAIN: Agent 1/integrator has a transcript after its launcher returned DELEGATED_NO_DELIVERY` (`R29/03-a3w1-retain-refusal.md`). The generated script continues past `CODEX-DELIVERY=[]` when `allMeasureOnly` holds, so the integrator transcript it refuses is the one the pipeline ran. | **Nothing.** An empty delivery that is not all measure-only still ends the pipeline, and an orphan stage transcript still refuses (`test_retain_keeps_the_launcher_and_records_later_stages_not_run_after_no_delivery`, unchanged). | 16.6.0 made a measure-only card a legal delegated outcome and taught the Workflow script to continue. Its Python mirror in retain was never given the measure-only half: nothing records a reason. | **Read the measure-only half the script already applies.** When the launcher ended `DELEGATED_NO_DELIVERY` and its relayed final block marks every spec card `OK — measure-only` in a complete report, retain treats the pipeline as continuing, through the existing `workflow_codex._all_measure_only`. Rejected: a `--skip retain` route, which would drop every other writer's provenance. |
| CR-02 | 2 | ⚠️ med. | `tools/workflow_codex.py` delegated admission: the corpus-sweep row must sit at a commit whose record names the last card (`cards[-1]`) | **One card refused and a repair close rerun.** In `attempt2-wave2` the last card IMPL-13 was declared measure-only. The sweep row sat at IMPL-11's commit, and admission refused IMPL-13 with `DELEGATED_REMEASUREMENT_REQUIRED: IMPL-13 python3 -m unittest tests.test_lightweight_contract row was not measured at that card's commit` (`R29/04-a2w2-imp13-refusal.txt`). The close was rerun with `--cards` for the three committed cards, and IMPL-13 went to the verifier without a receipt. | **Nothing.** The sweep still runs once, on the newest card commit, and a missing or failing row still refuses. | The last-card rule exists so that the sweep measures the final bytes. A measure-only last card adds no bytes, so the last committing card's commit is already final. | **Bind the sweep row to the last committing card** when every later card of the workstream is measure-only. Rejected: forbidding a measure-only last card in the guide, which would make the planner reorder cards by a pipeline detail. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v29.md#CR-01` | Whether retain reads an all-measure-only empty delivery as continuing | From the repository root: `python3 -m unittest tests.test_delegated_routing.LauncherMeasureOnlyTests`. The observable is the exit status. | Exit 1, `FAILED (errors=1)`: the test is absent at `2f9e065d` (`R29/01-absent-cr01.txt`) |
| `docs/audits/pragmatic-review-report-v29.md#CR-02` | Whether a measure-only last card takes the sweep row at the last committing card | From the repository root: `python3 -m unittest tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card`. The observable is the exit status. | Exit 1, `FAILED (errors=1)`: the test is absent at `2f9e065d` (`R29/02-absent-cr02.txt`) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| Retain's refusal of a stage transcript after a real `DELEGATED_NO_DELIVERY` | One refusal per orphan transcript | It is what stops an orphan or spliced stage from entering the provenance record. | `test_retain_keeps_the_launcher_and_records_later_stages_not_run_after_no_delivery` |

## Additive recommendations found and dropped

none

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `2f9e065df46cfc447e05c94727d32d3ba8053b98`
- Next: `CR-01` lands by a direct commit with its decision row; `CR-02` through `/add-to-cycle` for the running 16.9.0 Review Cycle, beside v23–v28
