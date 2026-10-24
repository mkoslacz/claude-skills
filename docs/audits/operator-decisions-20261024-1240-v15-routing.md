# Operator decisions — 16.7.0 cycle: routing pragmatic review v15 into this release

**Generated:** 2026-10-24 12:40:00
**Source:** Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; "Bez efektu produkcyjnego nie ma zmiany"; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v15.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `28261493`

## Context

The first guide's implementation report signer found that IMPL-7 (`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-03`) derives `launch-outcome`'s captures only when no `--ledger` is given, while a Review Cycle's closing outcome passes `--ledger`; this cycle's own BC-2 needs that route. Pragmatic review v15 confirmed it (CR-01) and a second defect on the same path: derivation also reads close-round's `capture-*-precommit.json` snapshots and refuses on duplicate captures (CR-02). Both are in `tools/wave_driver.py` and `tests/test_launch_outcome_routes.py`, wave 2 Agent 2's files, whose wave already spent its redispatch. The protected verification has not launched. A repair round would spend one of the four remaining delivery rounds on a ten-line change.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-89 | How do pragmatic review v15's findings enter 16.7.0? | by one integration-owner commit before the implementation report, closed `landed` at that commit | v15's patch (`tools/wave_driver.py` +9/−5, `tests/test_launch_outcome_routes.py`) is committed by the integration owner through `lifecycle_gate_dispatch.py --commit-index` before the first guide's implementation report, which records it under deviations against IMPL-7; `launch-verify` names both paths with `--integration-path` and `--integration-repair`, and the independent verifier judges IMPL-7 with it. `docs/audits/pragmatic-review-report-v15.md#CR-01` and `#CR-02` each close by a `landed` row whose reading is v15's own `Read how` at that commit. No card's outcome is decided here. | Mateusz (cycle rule quoted above; standing instruction; G-83 and G-86 precedent) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-89 routes v15's two findings into this cycle's delivery
- State: `reviewed`
- Evidence: `28261493`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v15/`
- Next: `lifecycle_gate_dispatch.py --commit-index` for v15's patch, then the implementation report
