# Operator decisions — v156 admitted into the 16.12.56 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-30 23:10:35
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the szallas-cr-v5-cycle session at 16.12.54 (cr-v6 round 1, 40 writers) and reproduced by v156 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `3c2529da169a390df1552fe842c076e7d2a8cab5`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-417 | Route for `docs/audits/pragmatic-review-report-v156.md#CR-01`, `docs/audits/pragmatic-review-report-v156.md#CR-02` | admitted into the 16.12.56 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4745 tests in 575.1s across 98 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-417-Q1 | v156 route for CR-01 and CR-02? | P1 — coordinator default in continuous mode under G-162, recorded for Mateusz's review | the commit below | coordinator under continuous mode, for Mateusz's review | approved |
| G-417-Q2 | cite the admission by file and digest instead of embedding it, as the consumer asked? | no: the report must keep one complete Markdown record with its admitted receipts embedded (review-lifecycle durable evidence); returning the draft by path removes the inline cost without a sidecar | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-417-Q3 | how does a release linking this consumer-labelled report meet the add-a-shape rule? | the NO_CHAIN_SHAPE entry the CR-01 patch adds | tests/test_consumer_chain_e2e.py | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v156.md#CR-01` | landed | coordinator under G-162 (G-417) | landed (G-417): a Claude verifier or outcome owner reads originals on demand and returns its report draft by path, byte count and SHA-256, so a round of any size fits the owner's context | a protected Claude owner again must read every original in full or return its report text inline | `3c2529da169a390df1552fe842c076e7d2a8cab5` | `python3 -m unittest tests.test_protected_on_demand_e2e tests.test_protected_on_demand_e2e_2 tests.test_wave_driver_2.LaunchOutcomeTests.test_both_claude_protected_launches_read_on_demand_and_return_a_draft_path tests.test_wave_driver_2.LaunchOutcomeTests.test_a_codex_outcome_launch_keeps_the_full_read_request` from the repository root; the observable is unittest's own result line, an exact structural reading | At `3c2529da169a390df1552fe842c076e7d2a8cab5^`: `FAILED (errors=4)` (tests absent). At `3c2529da169a390df1552fe842c076e7d2a8cab5`: `OK` (the P1 commit's targeted gate, `Ran 4745 tests in 575.1s across 98 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v156.md#CR-02` | landed | coordinator under G-162 (G-417) | landed (G-417): read-source resolves a card's Source ref through the artifact root, so an on-demand card or section selector reads its bound original in both layouts | read-source again refuses a bound card selector in either layout | `3c2529da169a390df1552fe842c076e7d2a8cab5` | `python3 -m unittest tests.test_context_packet.OnDemandArtifactRootTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `3c2529da169a390df1552fe842c076e7d2a8cab5^`: `FAILED (errors=1)` (tests absent). At `3c2529da169a390df1552fe842c076e7d2a8cab5`: `OK` (the P1 commit's targeted gate, `Ran 4745 tests in 575.1s across 98 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v156.md`
- Scope: `docs/audits/pragmatic-review-report-v156.md#CR-01`, `docs/audits/pragmatic-review-report-v156.md#CR-02`
- State: `reviewed`
- Evidence: `3c2529da169a390df1552fe842c076e7d2a8cab5`
- Next: `none`
