# Operator decisions — v141 admitted into the 16.12.46 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 10:23:33
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the NOP consumer session `szallas-cr-v5-cycle` on 16.12.45.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `de6cc4243c1a03696944960499de01b00343950b`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-390 | Route for `docs/audits/pragmatic-review-report-v141.md#CR-01` | admitted into the 16.12.46 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 208 tests in 1.515s`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v141.md#CR-01` | landed | coordinator under G-162 (G-390) | landed (G-390): the supplement and the authorship reference name the integration-repair adoption as the route for a product path outside an agent line, and the ownership diagnosis on a committed guide says how to pass it | a reference again names a scope route nothing defines, or the diagnosis again tells a committed guide to be edited | `de6cc4243c1a03696944960499de01b00343950b` | `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_a_dirty_card_s_path_outside_its_agent_line_is_adopted_not_scoped tests.test_round_evidence.RoundEvidenceTests.test_the_supplement_names_the_route_for_other_missing_paths` from the repository root; the observable is unittest's own result line, an exact structural reading | At `de6cc4243c1a03696944960499de01b00343950b^`: `FAILED (errors=2)` (tests absent). At `de6cc4243c1a03696944960499de01b00343950b`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 1.515s`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v141.md`
- Scope: `docs/audits/pragmatic-review-report-v141.md#CR-01`
- State: `reviewed`
- Evidence: `de6cc4243c1a03696944960499de01b00343950b`
- Next: `none`
