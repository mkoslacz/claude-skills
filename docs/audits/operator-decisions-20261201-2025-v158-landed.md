# Operator decisions — v158 CR-01 and verification 1815 IV-01 land in 16.12.60 through the P1 route

**Generated:** 2026-12-01 20:25:56
**Source:** Mateusz's "D2-A" (2026-12-01): fix v158 CR-01 as the next P1 right after the layout-differential cycle, before G-423 (`G-422-Q5`); the coordinator's continuous-mode default `G-422-Q6` adds the verification's IV-01; `G-424-Q4` (the staged reader for a correct-source restatement) rides in the same commit.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9d67acc3c7a7286b93831e392904d899909a3ad7`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-427 | Route for `docs/audits/pragmatic-review-report-v158.md#CR-01` and `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837-verify-report-20261201-1815.md#IV-01` | admitted into the 16.12.60 release; outside `inline_repair_bound`, so both land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6323 tests in 616.4s across 156 modules (0 failed)`) and close `landed`; the same commit retires the 26 `KNOWN_DIFFERENTIAL` entries and carries G-424-Q4 | the commit below and its `landed` rows | Mateusz ("D2-A", 2026-12-01) and the coordinator under G-162 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v158.md#CR-01` | landed | Mateusz, "D2-A" (G-422-Q5), through G-427 | landed (G-427): seven readers compare folded lifecycle identities, so a docs/plumbrule consumer's replay, continuation, correct-supplement, scoped outcome, context packet, unadmitted-writer deviation and amend are admitted; the 26 held lane tests are SAME and KNOWN_DIFFERENTIAL is empty | the layout-differential lane prints a DIFFERENTIAL or a HELD record again | `9d67acc3c7a7286b93831e392904d899909a3ad7` | `python3 -m unittest tests.test_round_close.RoundCloseProgressTests.test_a_deviation_names_its_decision_in_either_root_spelling tests.test_round_close_2.InitialContinuationTests.test_amend_reads_the_ledger_current_guide_in_either_root_spelling` from the repository root; the observable is unittest's own result line, an exact structural reading; the layout-new proof is `python3 tools/concurrent_test_run.py --layout-differential`'s final LANE line | At `9d67acc3c7a7286b93831e392904d899909a3ad7^`: `FAILED (errors=2)` (tests absent). At `9d67acc3c7a7286b93831e392904d899909a3ad7`: `OK` (the P1 commit's targeted gate, `Ran 6323 tests in 616.4s across 156 modules (0 failed)`); lane `LANE modules=11 differential=0 held=0 stale=0 flaky=0` |
| `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837-verify-report-20261201-1815.md#IV-01` | landed | coordinator under continuous mode (G-422-Q6), through G-427 | landed (G-427): CLAUDE.md names report_preflight.finding_classes in the staged gates as the clause's enforcer and tools/first_found_by.py as its counter | CLAUDE.md again names the counter as the enforcer | `9d67acc3c7a7286b93831e392904d899909a3ad7` | `grep -c "enforced by .tools/first_found_by.py" CLAUDE.md` from the repository root; proxy: a regex for the wrong enforcer phrase; negative control: the CLAUDE.md of the parent commit → 1 | At `9d67acc3c7a7286b93831e392904d899909a3ad7^`: `1`. At `9d67acc3c7a7286b93831e392904d899909a3ad7`: `0` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v158.md`
- Scope: `docs/audits/pragmatic-review-report-v158.md#CR-01`, `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837-verify-report-20261201-1815.md#IV-01`
- State: `reviewed`
- Evidence: `9d67acc3c7a7286b93831e392904d899909a3ad7`
- Next: `none`
