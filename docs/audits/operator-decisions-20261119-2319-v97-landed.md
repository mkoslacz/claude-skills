# Operator decisions — v97 CR-01, CR-02 and CR-03 admitted into 16.12.23 and closed landed

**Generated:** 2026-11-19 23:19:54
**Source:** the standing operator instructions G-162 and G-175, applied by the coordinator on the Spa.cz session's MR3 report (16.12.22) and the coordinator's own sweep crash; and Mateusz's answer in this session's chat on 2026-11-19 to a /guide-me walkthrough, quoted verbatim: "D1-A" (v97 CR-01 and CR-03 through the P1 targeted-gate route)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7fa97e1d930e6c52f6ff2503ced853c82b7581ef`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-267 | Route for `docs/audits/pragmatic-review-report-v97.md#CR-02` | admitted into 16.12.23, repaired inline (inside the bound: +2/−1 in one file plus one adds-only test) and closed `landed`; the consumer was told not to apply a sweep until it is released | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |
| G-268 | Route for `docs/audits/pragmatic-review-report-v97.md#CR-01` and `#CR-03`, outside the inline bound | operator-confirmed `landed` fixes through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), in 16.12.23 with CR-02 (D1-A) | the two commits below and their `landed` rows | Mateusz ("D1-A", 2026-11-19) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v97.md#CR-02` | landed | coordinator under G-162 (G-267) | landed (G-267): `_repository_citations` greps every worktree HEAD of the repository as well as its own, so a closed run cited on another linked worktree's branch is kept; `tests.test_evidence_retention.EvidenceRetentionTests.test_a_run_cited_on_a_linked_worktree_s_branch_is_not_removed` runs the real sweep | a sweep again removes a run cited on another worktree's branch | `f30037c3357fd309eaef194f1c9ba8b1d00e473b` | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_run_cited_on_a_linked_worktree_s_branch_is_not_removed` from the repository root; the observable is unittest's own result line, an exact structural reading | At `f30037c3357fd309eaef194f1c9ba8b1d00e473b^`: `FAILED (errors=1)` (the test is absent). At `f30037c3357fd309eaef194f1c9ba8b1d00e473b`: `OK` (the inline commit's targeted gate, `Ran 773 tests in 1212.2s across 15 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v97.md#CR-01` | landed | Mateusz (G-268, "D1-A") | landed (G-268): `checkouts` and `_declared_repositories` skip `FileNotFoundError` from `os.walk` and still raise every other error; `tests.test_evidence_retention.EvidenceRetentionTests.test_a_directory_that_vanishes_mid_walk_does_not_end_the_sweep` removes a directory mid-walk and runs the real sweep | a path vanishing during classification again stops the sweep | `09bc20ca3080d9637e55cabd1f568d311e89679b` | `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_directory_that_vanishes_mid_walk_does_not_end_the_sweep` from the repository root; the observable is unittest's own result line, an exact structural reading | At `09bc20ca3080d9637e55cabd1f568d311e89679b^`: `FAILED (errors=1)` (the test is absent). At `09bc20ca3080d9637e55cabd1f568d311e89679b`: `OK` (the commit's targeted gate, `Ran 774 tests in 638.4s across 15 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v97.md#CR-03` | landed | Mateusz (G-268, "D1-A") | landed (G-268): report-kit narrows the signer brief's card list to the cards every run directory's `launch-input.json` holds, only when each has one; `tests.test_report_kit.ReportKitTests.test_a_repair_launch_s_cards_select_the_brief_s_cards` builds the brief for a `--cards` repair | a repair's signer brief again lists every guide card | `7fa97e1d930e6c52f6ff2503ced853c82b7581ef` | `python3 -m unittest tests.test_report_kit.ReportKitTests.test_a_repair_launch_s_cards_select_the_brief_s_cards` from the repository root; the observable is unittest's own result line, an exact structural reading | At `7fa97e1d930e6c52f6ff2503ced853c82b7581ef^`: `FAILED (errors=1)` (the test is absent). At `7fa97e1d930e6c52f6ff2503ced853c82b7581ef`: `OK` (the commit's targeted gate, `Ran 145 tests in 37.5s across 2 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v97.md`
- Scope: `docs/audits/pragmatic-review-report-v97.md#CR-01`, `docs/audits/pragmatic-review-report-v97.md#CR-02`, `docs/audits/pragmatic-review-report-v97.md#CR-03`
- State: `reviewed`
- Evidence: `f30037c3357fd309eaef194f1c9ba8b1d00e473b`, `09bc20ca3080d9637e55cabd1f568d311e89679b`, `7fa97e1d930e6c52f6ff2503ced853c82b7581ef`
- Next: `none`
