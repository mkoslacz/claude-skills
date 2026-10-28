# Pragmatic Review — v25

## Review moment
- **Date:** 2026-10-27 15:30:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 8857ae756b301c5512f2a035d25d999d52658815 — docs: reserve planned dispatch attempt1-wave2 for wave 2 of docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md
- **Scope:** two delivery-pipeline defects the Litoralul API consumer measured on 16.8.3 and sent on 2026-10-27, judged under G-48.
  - Its blocked verifier launch is recorded as that repository's operator decision D4 (api commit `c75e1a7`).
  - The evidence was read only, under that consumer's `outputs/cycle-runs/wave1-20261027-112519/` and `outputs/cycle-runs/wave1-20261027-101000/`.
- **Evidence:** readings, outputs and scripts are under `R25` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v25/`, and `R25/SHA256SUMS` pins every file. `R25/RESULT.md` holds one full block per item.
- **Reviewer:** Claude (pragmatic-review skill). One read-only pricing agent measured both items, and each verdict was re-read against its block.
- **Toolkit version:** 16.8.3

## Summary

- `CR-01` blocks a consumer now. `_writer_provenance` requires the writer union to equal the net tree diff in both directions. So a repair writer that restores paths a planned writer changed leaves a union larger than the net diff, and the verifier cannot launch. The recorded rule needs only one direction: no landed change may be unaccounted for. The fix keeps that direction exact. It admits a union path outside the net diff only when an admitted writer whose head was re-read produced its final value.
- `CR-02`: the generated signer brief never says to keep the drafter's `authorship` record, which the signing check requires.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/worker_terminal_record.py` `_writer_provenance`: `_tree_paths(before, after) != set(produced)` | **Litoralul's round 1 has no verdict.** Its OP-01..03 stay open, and a draft PR went out unverified (consumer decision D4). Planned dispatch `attempt1-wave1` moved 4 tests and internal repair `attempt1-wave1-repair1` moved them back. The writer union holds 413 paths and the net diff `624883c..1e7b089` holds 408. The 5 extra paths have the same value at the base and at the repair writer's head `b16731b` (`R25/out/01-union-vs-net.txt`, `R25/out/02-path-values.txt`). The refusal appears only at step 05, after capture, collect, merge and readiness all exited 0. Any repair that reverts part of a planned change meets it. | **Nothing.** Every changed path must still be in the union. A union path outside the net diff is admitted only when a writer whose head was re-read produced the admitted value: it listed the path and ended at the base value. Writers never re-read contribute no values. An unattributed commit, a dropped path nobody restores, and an all-unread `recorded_from` reading still refuse (`R25/out/05-item1-fixture.txt`). On a patched clone, `tests.test_worker_terminal_record` passes 61/61 and all 11 tests asserting this refusal pass (`R25/out/08-*`, `R25/out/09-*`). Every caller (collect, `collection_reaches`, the committed-report reader) reaches this one comparison. | `3bb6811b` (2026-09-04): "no commit may land … unaccounted for", which needs only the changed-path ⊆ union direction. Nothing records the reverse direction (`R25/out/03-gitlog-S.txt`). | **Replace the two-way equality with the one-way inclusion plus attribution of the restored value** (+4/−1, `R25/out/07-item1-proposed.diff`). The pinned sentence "must equal the union of terminal writer paths" in `references/runtime-execution.md` becomes "must be contained in the union, and every other union path restored by an admitted writer". It is a mandatory-path file, so the two-pass context re-record applies. Rejected: a declared net-zero flag, an operator input that would let unattributed paths through. |
| CR-02 | 3 | 💡 low | `tools/report_kit.py` `_brief`, the signer branch; the check is `tools/implementation_authorship.py` `errors` via `round_close.report_author` | **One `REPORT_DRAFTER_REQUIRED` refusal and about 2 minutes of hand-merged JSON** in Litoralul (14:18–14:20). The generated signer brief mentions `authorship` 0 times and names no drafted-facts input. The consumer's own signer brief said to drop the key, and its orchestrator then merged the drafter record back by hand (`R25/out/10-item2-consumer-facts-keys.txt`). `content_digest` excludes the drafter record, so carrying it forward is safe (`R25/out/11-item2-fixture.txt`). | **Nothing.** The `report_kit` brief test uses only containment, and the refusal test stays. | `7030f0ed`, the two-author contract; the drafter requirement stays. | **Name the drafted facts as a signer input and add one sentence: keep `authorship` unchanged.** Rejected: having the reader carry the record forward, which needs a new `--drafter` input and so adds a flag rather than removing a step. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v25.md#CR-01` | The net-zero union regression's verdict | From the repository root: `python3 -m unittest tests.test_worker_terminal_record.NetZeroWriterUnionTests`. The observable is the exit status; the class admits a restored union and refuses an unattributed commit, an unrestored dropped path and all-unread writers by their whole messages. | Exit 1, `has no attribute 'NetZeroWriterUnionTests'` at `8857ae75` (`R25/out/14-absent-tests.test_worker_terminal_record.NetZeroWriterUnionTests.txt`); on the consumer's merged collection the reading prints `REFUSED` (`R25/out/06-item1-consumer.txt`) |
| `docs/audits/pragmatic-review-report-v25.md#CR-02` | Whether the signer brief keeps the drafter record | From the repository root: `python3 -m unittest tests.test_report_kit.ReportKitTests.test_the_signer_brief_keeps_the_drafter_record`. The observable is the exit status of an exact-line assertion. | Exit 1, the test is absent at `8857ae75` (`R25/out/14-absent-tests.test_report_kit.ReportKitTests.test_the_signer_brief_keeps_the_drafter_record.txt`) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The two-author report contract (`REPORT_DRAFTER_REQUIRED`) | One refusal when the record is dropped | The signer must sign the drafter's report; `CR-02` only says so in the brief. | `7030f0ed` |

## Additive recommendations found and dropped

none

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `8857ae756b301c5512f2a035d25d999d52658815`
- Next: `/add-to-cycle` for the running 16.9.0 Review Cycle, beside v23 (Q-01) and v24
