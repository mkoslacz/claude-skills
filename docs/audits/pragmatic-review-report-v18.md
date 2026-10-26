# Pragmatic Review — v18

## Review moment
- **Date:** 2026-10-26 01:11:23
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** a9f3b0e8895e890f5208cf8d484532f8563c5dc1 — test: declare the refused-workstream absence checks as exact values [IMPL-3]
- **Scope:** one defect the 16.8.0 coordinator observed. The first guide's wave 1 `close-round --final` (`docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242.md`) stopped at `full-gate`: `Ran 5762 tests in 2153.4s across 116 modules (1 failed)`, the one failure being `tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_bounded_retrieval_excludes_superseded_and_labels_unresolved` (`AssertionError: 'stale' != 'current-supported'`). The subject is that test's dependency on the wall clock. It is judged under G-48: simplify or remove by default, and add a narrow guard only where that is the cheapest reliable fix. Readings, outputs and the diff are under `R18` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v18/`, and `R18/SHA256SUMS` pins every file. Trees are shared clones at `a9f3b0e8` under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/scratch/`: `v18-head` (unchanged) and `v18-fix` (the CR diff). No reading ran in the primary checkout.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.7.0

## Summary

The failure is a date the test never sets. `brain-memory/setup/session_quality.py` `_result_item` marks an answer `stale` when its note is older than `--stale-days` (default 45), counted against `dt.date.today()`. The test's fixture notes are dated `2026-09-10`, and the test leaves `--stale-days` at its default, so it passed through 2026-10-25 (age 45) and fails on every run from 2026-10-26 (age 46) on any tree, the released `v16.7.0` included. None of the three cards touched the module. Freshness is not what this test asserts: it asserts supersession exclusion, the index's drift and the unresolved label, and both of its `retrieve` calls only need the fixture answer to be fresh. `CR-01` removes the clock from the test's input by passing the CLI's own bound, `--stale-days 3650`, to both calls (+5 lines, no production change).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ⚠️ med. | `tests/test_brain_memory_contract.py` `SessionQualityBehaviourTests.test_bounded_retrieval_excludes_superseded_and_labels_unresolved`: both `retrieve` calls run with the default `--stale-days 45` against fixture notes dated `2026-09-10` | **Measured, real tools.** (1) It blocks the 16.8.0 wave 1 close and the release gate: `close-round --final` full gate, `R`=`records.noindex/attempt1-wave1/close-round/full-gate.log`, `Ran 5762 tests … (1 failed)`, the only failure being this test. (2) At `a9f3b0e8` on 2026-10-26 the single test exits 1 with `AssertionError: 'stale' != 'current-supported'` (`R18/out/test-v18-head.txt`). (3) The cause: `_result_item` computes `age = (today - note_date).days` and `stale if age > stale_days`; `2026-10-26 − 2026-09-10 = 46 > 45`. The test passed in this cycle's baseline at `10e453e6` (`Ran 5750 tests … (0 failed)`) one day earlier. (4) Every run on any later date fails the same way, on every branch and the released tag. | **Nothing the test asserts.** Freshness has no assertion in this test: its subjects are `answer_status` `current-supported` / `current-unresolved` (which `_result_item` reaches only for a fresh note), `match_route` `supersession`, the `excluded_superseded` ref, the index `stale` state and its `note_drift` 2 (index staleness is computed from `generated` and note counts, not from `stale_days`), `body_read` false and the byte bound. On `v18-fix` all of them still hold (`R18/out/test-v18-fix.txt`, OK), and the stale branch itself stays covered by the CLI's own bound check and the production default, which are unchanged. | **None for the clock.** `git log -S'2026-09-10-1200-codex-current-answer.md' -- tests/test_brain_memory_contract.py` returns `0305e1a2` (2026-09-10, "fix: validate memory YAML provenance and bounded session retrieval"), written the day its notes are dated; no record chose a wall-clock-relative expectation, and the `--stale-days` flag (1..3650) already existed for exactly this choice. | **Remove the wall clock from the test's input:** pass `--stale-days 3650`, the CLI's own upper bound, to both `retrieve` calls (`R18/cr01-stale-days.diff`, +5 lines, one comment). Weighed and rejected: (i) dating the fixture notes relative to today. It renames every fixture file and its `supersedes` refs for no asserted value. (ii) Adding a `--today` flag to `session_quality.py retrieve`. A production addition with no production consumer. (iii) Deleting the test. It is the only guard on supersession exclusion and the unresolved label. The 3650-day bound reaches 2036-09-07, which is the CLI's own ceiling. **On `v18-fix`:** the test passes, the whole module passes (66 tests, `R18/out/module-fix.txt`), the corpus-sweep reader `tests.test_lightweight_contract` passes (130 tests, `R18/out/lightweight-fix.txt`), and ruff format and lint are clean on the file. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v18.md#CR-01` | The exit status of the one test on this tree, run on any date after 2026-10-25 | From the repository root: `python3 -m unittest tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_bounded_retrieval_excludes_superseded_and_labels_unresolved`. The observable is unittest's own result line and exit status. It is an exact structural reading. The control is the same command on `a9f3b0e8`, which must still exit 1 on the same date. | At `a9f3b0e8` on 2026-10-26 (`R18/out/test-v18-head.txt`): exit 1, `FAILED (failures=1)`, `AssertionError: 'stale' != 'current-supported'`. After this finding (`R18/out/test-v18-fix.txt`): exit 0, `OK` |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `session_quality.py retrieve`'s `--stale-days` default of 45 and its 1..3650 bound | 0 B | Production behaviour is not the defect; only the test inherited the default without meaning to | `brain-memory/setup/session_quality.py` lines 1485 and 1517 |
| The test itself | 70 lines | It is the only check of supersession exclusion and the unresolved label | `R18/out/test-v18-fix.txt` |

## Additive recommendations found and dropped

- A suite-wide sweep for other wall-clock expectations. The published gate at `a9f3b0e8` on 2026-10-26 shows this test as its only failure; no second instance is measured.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `a9f3b0e8895e890f5208cf8d484532f8563c5dc1`
- Next: `tests/test_brain_memory_contract.py` is no card's file in this guide, so the route is an integration-owner commit of `R18/cr01-stale-days.diff` after the coordinator's `add-to-cycle` decision row, closed by a `landed` row whose reading is this report's `Read how` at the delivery commit, followed by a rerun of the wave 1 `close-round --final`.
