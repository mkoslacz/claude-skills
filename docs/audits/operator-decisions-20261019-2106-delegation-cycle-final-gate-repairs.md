# Operator decisions — delegation cycle final-gate repairs and release scope

**Generated:** 2026-10-19 21:06:52
**Source:** operator answers in session, 2026-10-19 — Mateusz replied `D1-A` and `D2-A` to the two-decision walkthrough this session displayed after diagnosing the cycle's final-gate failures, then: "To wydaj i te fixy do kolejnej rundy", for the cycle `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `06c0d5e137a66c0c83f4deabcdb98a11ba57abc9`

## Context

The final close's integration lane measured 63 failing tests. The diagnosis (`final-gate-diagnosis.md` beside the cycle's evidence, every failure attributed by a single-test run per commit) found production regressions in `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-26`, `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-20` and `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-2`, fixture and test defects tied to `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-8`, `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-27` and `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-28`, and five mypy findings.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-07 | How are the final-gate failures repaired? | D1-A | The integration owner applies the diagnosed, reproduced repairs itself (`06c0d5e1`): IMPL-26's bound payload after the envelope is complete and a refused packet as a blocked launch; IMPL-20's relaxed paragraph rule; IMPL-2's eviction of a cached provenance success over pruned commits; the IMPL-8/IMPL-27 fixtures; the IMPL-27/IMPL-28 exact-value assertions; the five mypy findings. The independent verifier checks them with their cards. A fourth one-time exception to the delegated-writer rule. | Mateusz | approved |
| G-08 | Does strict supersession reading stay global or apply only to reports not active at HEAD (assumption A-07)? | D2-A | Global, with the relaxed rule of G-07: a committed report whose section does not open with the one supersession sentence (SPA's P2) stays refused; HEAD-scoping is declined because it would bring back OP-12's double counting. | Mateusz | approved |
| G-09 | Is 16.4.0 released after this round's verification even when cards are downgraded? | release | Release 16.4.0 after the independent verification without a repair round; every downgraded card and open IV carries into the next round's source report. | Mateusz | approved |

## Handoff
- Source: `operator answers in session, 2026-10-19`
- Scope: none — this register decides no finding; it records integration-repair and release routes
- State: `reviewed`
- Evidence: `06c0d5e1`
- Next: `wave_driver.py close-round 3 dlg-w3 --final`
