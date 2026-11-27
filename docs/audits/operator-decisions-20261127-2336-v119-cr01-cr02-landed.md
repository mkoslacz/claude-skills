# Operator decisions — v119 CR-01 and CR-02 admitted into 16.12.32, repaired inline and closed landed

**Generated:** 2026-11-27 23:36:20
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review. CR-03 of the same report waits for his answer and has no row here.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `34ab284acb4183e6e7aefc2dd6776a3232f41970`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-357 | Route for `docs/audits/pragmatic-review-report-v119.md#CR-01` | admitted into 16.12.32, repaired inline (inside the bound: `tools/round_close.py` +3/−0 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |
| G-358 | Route for `docs/audits/pragmatic-review-report-v119.md#CR-02` | admitted into 16.12.32, repaired inline (inside the bound: `tools/lifecycle_gate_dispatch.py` +1/−1 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v119.md#CR-01` | landed | coordinator under G-162 (G-357) | landed (G-357): `resume --outcome`'s reconcile refusal names `round_close.py observe` as the next step when the open set moved since the last observation, never after a stall stop; exit codes unchanged | a refusal again leaves the operator without the next command | `cb29313cc4627ca651b293ff79a403b07d9da6ee` | `python3 -m unittest tests.test_resume_closures.EffectDecisionResumeTests.test_resume_before_the_omitting_observation_names_observe` from the repository root; the observable is unittest's own result line, an exact structural reading | At `cb29313cc4627ca651b293ff79a403b07d9da6ee^`: `FAILED (errors=1)` (the test is absent). At `cb29313cc4627ca651b293ff79a403b07d9da6ee`: `OK` (the inline commit's targeted gate, `Ran 3621 tests in 217.9s across 64 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v119.md#CR-02` | landed | coordinator under G-162 (G-358) | landed (G-358): `lifecycle_gate_dispatch.py --help` names the four flags `--then-commit` requires; behaviour unchanged | the help and the refusal disagree again | `34ab284acb4183e6e7aefc2dd6776a3232f41970` | `python3 -m unittest tests.test_lifecycle_gate_dispatch.GateCommitTests.test_then_commit_help_names_exactly_the_flags_its_refusal_requires` from the repository root; the observable is unittest's own result line, an exact structural reading | At `34ab284acb4183e6e7aefc2dd6776a3232f41970^`: `FAILED (errors=1)` (the test is absent). At `34ab284acb4183e6e7aefc2dd6776a3232f41970`: `OK` (the inline commit's targeted gate, `Ran 3463 tests in 187.6s across 57 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v119.md`
- Scope: `docs/audits/pragmatic-review-report-v119.md#CR-01`, `docs/audits/pragmatic-review-report-v119.md#CR-02`
- State: `reviewed`
- Evidence: `cb29313cc4627ca651b293ff79a403b07d9da6ee`, `34ab284acb4183e6e7aefc2dd6776a3232f41970`
- Next: `none`
