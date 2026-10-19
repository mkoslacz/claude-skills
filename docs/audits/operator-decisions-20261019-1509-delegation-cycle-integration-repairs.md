# Operator decisions — delegation cycle integration repairs

**Generated:** 2026-10-19 15:09:34
**Source:** operator answer in session, 2026-10-19 — Mateusz replied `D1-A` to the one-decision walkthrough this session displayed after the wave-2 integration diagnosis of the cycle `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `babe20e2121588dfa8a65b115ccec6cebb6e5f70`

## Context

The integration owner's diagnosis (diff `integ-w2.diff`, SHA-256 `2386618fb6b2d31aa1e2678271b653b592fe7436b0082bd7cf70ff21ad03cb12`, against `bd251902`) found two production regressions inside wave-2 card files and one wave-1 test-prose defect. The internal redispatch limit of this attempt was already spent on the format and capacity re-deliveries, so a delegated re-delivery was not available inside the attempt; the alternative was a second delivery round after verification.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-05 | How are the wave-2 regressions in `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-23` (`tools/report_preflight.py` `implementation_readiness_errors` refuses every standalone guide with `resume: incomplete Goal package tuple`) and `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-21` (`tools/round_close.py` `_attempt_report` refuses a plain same-attempt `## Superseded report` successor), and the prose assertions of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-4` in `tests/test_round_evidence.py` (`ProseAssertionSubjectTests`), repaired? | D1-A | The integration owner applies the diagnosed repairs itself, committed through `--commit-index`: the readiness check compares Goal packages only when the guide declares a package identity field, a partial package still refusing; a same-attempt successor that keeps a right Source and adds no supplement is left to the supersession readers; each with its regression test in `tests/test_report_preflight.py` and `tests/test_round_close_2.py`; the two `assertIn` calls become exact `assertEqual` comparisons of the agent files cell. The independent verifier checks them with their cards. A second one-time exception to the rule that a card's file is changed only by a delegated writer (the first is G-01 of `docs/audits/operator-decisions-20261019-0815-delegation-cycle-gates.md`). | Mateusz | approved |

## Handoff
- Source: `operator answer in session, 2026-10-19`
- Scope: none — this register decides no finding; it records an integration-repair route for the guide's execution
- State: `reviewed`
- Evidence: `604fa9d3d5c44796079d3e8b3bfee77950852c88`; `integ-w2.diff` (SHA-256 above)
- Next: `commit the G-05 integration repair through lifecycle_gate_dispatch.py --commit-index`
