# Operator decisions — 16.7.0: pragmatic review v15 delivered without a card

**Generated:** 2026-10-24 12:56:00
**Source:** G-89 (`docs/audits/operator-decisions-20261024-1240-v15-routing.md`); Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `006ecb198549454cb8a64517e044ab04da0d1c2e`

## Context

v15's patch landed as an integration-owner commit at `006ecb198549454cb8a64517e044ab04da0d1c2e` (`tools/wave_driver.py`, `tests/test_launch_outcome_routes.py`); at that commit `tests.test_launch_outcome_routes` and `tests.test_wave_driver` (259) passed, ruff and mypy were clean. Each row below was read by its finding's own `Read how` at `006ecb198549454cb8a64517e044ab04da0d1c2e` in a disposable `git clone --shared` (status empty afterwards); evidence `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/landed-out/v15-cr01.txt` and `v15-cr02.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-90 | Close pragmatic review v15's two findings, delivered without a card? | yes, `landed` | The rows below. | Mateusz (G-89) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v15.md#CR-01` | landed | Mateusz (G-89) | landed (G-89): launch-outcome derives each wave's captures from its close-round records on the ledger route too and skips a wave's collect when it holds no capture | the reading prints `failed=collect` with `captures=0,integration_only=True,exit=2` again | `006ecb198549454cb8a64517e044ab04da0d1c2e` | `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v15/e2e_ledger_outcome.py . ledger` | `ledger test_full_flow: status=ok collect=[w1:captures=1,integration_only=False,exit=0 w2:captures=2,integration_only=False,exit=0]`; `ledger test_discharged_partial: status=ok collect=[w2:captures=2,integration_only=False,exit=0]` at `006ecb198549454cb8a64517e044ab04da0d1c2e` |
| `docs/audits/pragmatic-review-report-v15.md#CR-02` | landed | Mateusz (G-89) | landed (G-89): the derivation ignores close-round's capture-*-precommit.json snapshots | the reading prints `wave 1 has duplicate captures for Agent 1` again | `006ecb198549454cb8a64517e044ab04da0d1c2e` | `python3 tools/claude_models.py refresh`, then `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v15/prod_ledger_route.py . no-ledger` | `no-ledger: exit=1 status=failed failed_step=collect ok_steps=3 collect=[w1:captures=1,integration_only=False,exit=0 w2:captures=2,integration_only=False,exit=0 w3:…exit=1]` — waves 1 and 2 collect with `exit=0` (the observable); wave 3's refusal is the post-close integration-owner commits, outside CR-02 as v15 records at `006ecb198549454cb8a64517e044ab04da0d1c2e` |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: `docs/audits/pragmatic-review-report-v15.md#CR-01`, `docs/audits/pragmatic-review-report-v15.md#CR-02`
- State: `reviewed`
- Evidence: `006ecb198549454cb8a64517e044ab04da0d1c2e`
- Next: the first guide's implementation report
