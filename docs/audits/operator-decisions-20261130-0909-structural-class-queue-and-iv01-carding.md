# Operator decisions — structural class-closure queue after D8-A, and carding the D8-A IV-01 replan

**Generated:** 2026-11-30 09:09:02
**Source:** Mateusz's answer "D1-B" in this coordinator session on 2026-11-30, to the walkthrough raised by his question "Jak jeszcze poprawić to co nie działa"; plus the coordinator's continuous-mode default on the D8-A IV-01 replan planner's non-blocking proposal
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `3eaa9bf9afdaed645dfe0e2155f9b51ab4940eaa`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-408 | Which structural repairs join the queue after the D8-A consumer-chain cycle, and in what order? Options were A (all four now), B (1 and 2 before the continuous-mode cycle, 3 and 4 after D8-B), C (only the found-first counter), D (leave the queue) | "D1-B": after D8-A, (1) close the lifecycle-ref versus physical-path class at the type level, with two `NewType`s, `artifact_file`/`_blob_at` as the only conversion and mypy refusing a ref handed to Git history, `open` or an unfolded comparison; then (2) a layout-differential run of the lifecycle tests (legacy against new; a test green in one layout and red in the other is a defect) with a per-defect "first found by" record (consumer, matrix or review); then the continuous-mode skills cycle (G-405); then D8-B; then (3) a hostile-host lane once per release (checkout root over 200 B, TMPDIR inside a Git work tree, no network) and (4) chain cells starting from a prefix state built once per layout. The three queued delivery-process defects (Codex relay `CODEX-EXIT` duplication, multi-wave final-close coverage, partial-card replan admission) stay P1 reviews between cycles | the queue order only; each item still enters through its own source report and package | Mateusz ("D1-B", 2026-11-30) | approved |
| G-408-Q1 | The D8-A IV-01 replan planner proposes, under the impl-guide triage rule for a `Reach: pipeline` IV, routing `docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325-verify-report-20261130-0630.md#IV-01` to the next release's source report by a decision row instead of carding it. Route it out, or keep it carded? | keep it carded in `docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261130-0807.md#IMPL-1` — coordinator default in continuous mode, recorded for Mateusz's review; the defect stops every chain cell from running in this toolkit's own deep evidence clones and in consumer checkouts under deep roots, so deferring it leaves the new matrix unusable exactly where it is meant to catch consumer shapes; the card is one file and one round of the 20 | no decision row on IV-01; the replan's IMPL-1 runs as round 3 | coordinator under continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-decisions-20261130-0019-d8a-budget-and-continuous-mode.md`
- Scope: none
- State: `reviewed`
- Evidence: `3eaa9bf9afdaed645dfe0e2155f9b51ab4940eaa`
- Next: `none`
