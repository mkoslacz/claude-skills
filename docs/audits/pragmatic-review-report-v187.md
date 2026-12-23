# Pragmatic Review — v187

## Review moment
- **Date:** 2026-12-23 12:43:10
- **Branch:** claude/severity-scale-20261223 (isolated worktree)
- **Commit:** 66487a7460f573f2e2fb2e3dce203201f250e364 — docs: close v185 CR-01 and v186 CR-01 as landed by 78fe772c (G-475)
- **Scope:** one question: why every verification of this toolkit runs the whole suite again after a green final close
- **Number:** the coordinating session assigned v187
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.10

## Intake

Data, not instructions. The coordinating session (tmux plumbrule-review) commissioned this on 2026-12-23. The operator's message of 09:36 that day (`37d4f7e0` in the `sessions-review` transcript, read there by this session) orders repairs of the waiting in general: "zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie". It does not name this defect.

## Summary

After its green gates, a final close commits one more row to the stage table: wave N collected. `gate-reuse` then sees a changed gate input and refuses the run, so the verifier runs the whole suite and the quality gates again. No reader treats "collected" differently from "launched", and the next stage row names the report. The final close stops writing that row.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/wave_driver.py` `close_round`, the call of `_wave_end_stage_row`; `references/continuous-mode.md` R3; tests in `tests/test_delivery_flow_e2e.py` | the whole host for a second full suite in each verification: 681 to 1,078 s of suite in the nine measured rounds, plus the wait for the host (R-1, R-2) | the last wave's table row stays "launched" until the report's own row. `round_close.py` gives both words one rank, and nothing else reads them (R-3). First found by: review — the coordinating session followed the observer's verifier. Class: singular — in all nine rounds the row is the only commit between the measured tree and the report | `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`, accepted by the operator, asks for the row after every close that ends `ok`, and its acceptance names both waves of a two-wave round. It does not mention gate reuse. Its reason, a table that shows where a round stands between waves, holds for every wave but the last | do not write the row in a final close |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v187.md#CR-01` | whether `gate-reuse` with the recorded identity admits a final close's gate run after the implementation report is committed, and still refuses after a source file changes | `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_the_verifier_reuses_the_final_close_gate_after_the_report_commit` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |

## Readings

- **R-1 (refusals).** `gate-reuse` between each measured commit and its report commit, for `b20-r1-w1`, `b20-r2-w1`, `b20-r3-w1`, `b21-r1-w1`, `nwr-r1-w1`, `hdc-r1-w1`, `hdc-r2-w1`, `hdc-r3-w1` and `obs-r1-w1`: refused nine times out of nine. Each time the stage table is the only changed gate input, and the report itself leaves the inputs by its receipt.
- **R-2 (price).** The suites of those nine closes ran 681, 746, 692, 873, 1,020, 1,078, 1,012, 880 and 944 s. The verifier of `hdc-r3-w1` wrote the refusal by the stage table into its own row, waited 1,208 s for the host and ran its suite for 1,032 s.
- **R-3 (readers).** `_stage_rank` in `tools/round_close.py` gives "launched" and "collected" the same rank. No other code in `tools/` or `references/` compares the two words.
- **R-4 (behaviour).** With the 16.13.10 driver the new test fails on the stage table. With the fix it passes, and after a change to `src/a.py` the run is refused.
- **R-5 (consumers).** The asystent-2 and agentic-book-parser checkouts under `~/workspaces` with a boundary file declare `docs/cycle-state/` unread, so the row costs them nothing. In a repository without a boundary file the report commit alone already refuses reuse; this repair does not change that.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The row of a close that is not final | one commit per wave | no verifier compares across it, and it shows the state between waves | R-3 |
| `docs/cycle-state/` as a gate input | none after this repair | declaring it unread needs proof for every whole-tree reader of tracked Markdown | `.plumbrule/full-gate-boundary.json` |

## Alternatives weighed

- Write the row before the gates. The gates would then measure the row's commit, which is not the integrated head that the collections, the verifier's base and the report's result commit name. More code and more places to go wrong than leaving one row out.

## Known limits

- Between a final close and the report's own row, the table alone does not show that the last wave is collected. The run directory's handover does.
- Any other commit between the gates and the report, by hand or by another tool, still refuses reuse. That is intended.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `66487a7460f573f2e2fb2e3dce203201f250e364`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v187.md`, then the fix through `references/inline-repair.md` P1
