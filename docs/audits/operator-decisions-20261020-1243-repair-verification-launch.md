# Operator decisions — the repair round's verification launch

**Generated:** 2026-10-20 12:43:55
**Source:** operator answer in session, 2026-10-20 — Mateusz chose "G-12: fix D13 now (Recommended)" when this session reported that the repair round's protected verification could not be launched, for the cycle `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `807b9f8bcdfcc5396f3cf80ee3b941b6a97c8e93`

## Context

The repair round's implementation report `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-impl-report-20261020-1158.md` attempts six cards over two guide waves (IMPL-13, IMPL-14, IMPL-20, IMPL-21 in wave 2; IMPL-28, IMPL-29 in wave 3). `tools/wave_driver.py launch-verify` refused both routes at `807b9f8b`. With the two waves' collections and no capture, its integration-only `collect` received no `--cards`, so the repair dispatch context refused (`repair dispatch requires explicit nonempty --cards`): the dropped flag at `collect_flags_cards = () if integration_only else inputs.cards`, which the next round's draft names D13. With the writer captures instead, `collect --wave 3` refused the wave-2 cards (`card subset names cards outside wave 3`). No toolkit command could launch the protected verifier.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-12 | How is the repair round's verification launch unblocked? | fix D13 now | The integration owner changes `launch_verify` in `tools/wave_driver.py` so an integration-only `collect` receives the repair's `--cards` (the collect flags are built from `inputs.cards` on both routes), updates `tests/test_wave_driver.py`'s handover test that pinned the dropped flag, and adds `test_an_integration_only_launch_hands_collect_its_repair_cards`, which fails at `807b9f8b` and passes after the change. A sixth one-time exception (G-10 recorded the fifth) to the delegated-writer rule, committed before the verifier launches; the independent verifier checks it with IMPL-13, whose file it changes. D13 leaves the next round's scope. | Mateusz | approved |

## Handoff
- Source: `operator answer in session, 2026-10-20`
- Scope: none — this register decides no finding; it records an integration repair to the verification launch
- State: `reviewed`
- Evidence: `807b9f8b`; the two refused `launch-verify` runs under the repair round's evidence `repair-round-2/verify/`
- Next: `wave_driver.py launch-verify` for the repair round's report, with the two waves' collections and `--cards IMPL-13,IMPL-14,IMPL-20,IMPL-21,IMPL-28,IMPL-29`
