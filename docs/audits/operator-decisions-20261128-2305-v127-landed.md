# Operator decisions — v127 admitted into the 16.12.38 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 23:05:39
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the NOP consumer session `szallas-cr-v5-cycle`: its stalled design-token cycle's terminal refused 'admitted tree changed paths differ from terminal writer union' with no named path and no documented collection set.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9c54caab8d78d2b1408da077c984afd3a22b9240`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-376 | Route for `docs/audits/pragmatic-review-report-v127.md#CR-01`, `docs/audits/pragmatic-review-report-v127.md#CR-02` | admitted into the 16.12.38 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3748 tests in 224.6s across 61 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v127.md#CR-01` | landed | coordinator under G-162 (G-376) | landed (G-376): the terminal probes the given collections first, derives the lifecycle gaps between rounds through launch-outcome's deriver only on refusal, refuses a product gap by its paths, and leaves no gap-collection residue a rerun trips on | a multi-round terminal again needs hand-made lifecycle gaps, or a rerun refuses on residue | `9c54caab8d78d2b1408da077c984afd3a22b9240` | `python3 -m unittest tests.test_terminal_owner_2.MultiRoundTerminalCollectionTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9c54caab8d78d2b1408da077c984afd3a22b9240^`: `FAILED (errors=1)` (tests absent). At `9c54caab8d78d2b1408da077c984afd3a22b9240`: `OK` (the P1 commit's targeted gate, `Ran 3748 tests in 224.6s across 61 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v127.md#CR-02` | landed | coordinator under G-162 (G-376) | landed (G-376): the writer-union refusal names the paths only in the admitted tree and only in the union, with counts, capped at 10 | the union refusal again names no path | `9c54caab8d78d2b1408da077c984afd3a22b9240` | `python3 -m unittest tests.test_worker_terminal_record.UnionRefusalNamesBothSidesTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9c54caab8d78d2b1408da077c984afd3a22b9240^`: `FAILED (errors=1)` (tests absent). At `9c54caab8d78d2b1408da077c984afd3a22b9240`: `OK` (the P1 commit's targeted gate, `Ran 3748 tests in 224.6s across 61 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v127.md`
- Scope: `docs/audits/pragmatic-review-report-v127.md#CR-01`, `docs/audits/pragmatic-review-report-v127.md#CR-02`
- State: `reviewed`
- Evidence: `9c54caab8d78d2b1408da077c984afd3a22b9240`
- Next: `none`
