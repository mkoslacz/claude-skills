# Operator decisions — 16.11.1: pragmatic review v42 delivered without a card

**Generated:** 2026-11-02 20:56:54
**Source:** `docs/audits/pragmatic-review-report-v42.md` (commit `385b2c686d6bb29e7e496492ec2734eba6c7fc59`). Mateusz in this session's chat, 2026-11-02, answering the proposal to prepare v42 as 16.11.1: "tak, zrób 16.11.1".
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `0cec220de56a5bd2194fc6a83576428089b3ea7d`

## Context

16.11.0 was released at `9f2e1cb1` with its cycle complete, so there is no running cycle to admit v42 into. Both findings change what an orchestrator is told, not what a check decides, and the proposed changes are small. Like 16.8.1 to 16.8.3 (G-107 to G-112), they are delivered as one direct commit closed `landed` by the rows below and released as a patch behind the full published gate.

The fix landed at `0cec220de56a5bd2194fc6a83576428089b3ea7d` (`tools/wave_driver.py`, `tools/round_close.py` and their two test modules) through `lifecycle_gate_dispatch.py --commit-index --targeted-gate`. Its targeted gate ran 4,486 tests across 74 modules, with 0 failed. The new test fails on the parent's `tools/wave_driver.py` (revert probe: `FAILED (failures=1)`) and passes with the fix. Both rows below were read with the finding's own `Read how` on 2026-11-02 in a disposable `git clone --shared` detached at that commit, whose status was empty afterwards. Evidence: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/readings/cr01.txt` and `…/readings/cr02.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-153 | Where does v42 go, now that 16.11.0 is released? | patch release 16.11.1 | v42 `CR-01` and `CR-02` only, as the direct commit named above, closed `landed` by the rows below and released as 16.11.1 behind the full published gate | Mateusz ("tak, zrób 16.11.1", 2026-11-02) | approved |
| G-154 | Close pragmatic review v42's two findings, delivered without a card? | yes, `landed` | The two rows below | Mateusz (G-153) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v42.md#CR-01` | landed | Mateusz (G-153) | landed (G-153): the final handover of a later wave's first attempt closed without `--collection` names the earlier waves whose collections it lacks and hands no `--cards`; a repair attempt keeps both | the reading exits 1, or a handed final `launch-verify` refuses `missing card receipts` for an earlier wave's card again | `0cec220de56a5bd2194fc6a83576428089b3ea7d` | `python3 -m unittest tests.test_wave_driver.CloseRoundTests.test_a_final_handover_names_the_earlier_waves_it_does_not_carry` | exit 0, `Ran 1 test`, `OK` at `0cec220de56a5bd2194fc6a83576428089b3ea7d` on 2026-11-02 |
| `docs/audits/pragmatic-review-report-v42.md#CR-02` | landed | Mateusz (G-153) | landed (G-153): the `launch-outcome` refusal and `resume`'s next action ask for the close-round collections of `--guide`'s own waves | either file prints a nonzero count again | `0cec220de56a5bd2194fc6a83576428089b3ea7d` | `grep -c "each wave's close-round collect.json" tools/wave_driver.py tools/round_close.py`; proxy: the literal wording of the `launch-outcome` refusal and `resume`'s next action; negative control: `grep -c "each wave's close-round collect.json" tools/round_evidence.py` → `0` | `tools/wave_driver.py:0` and `tools/round_close.py:0` at `0cec220de56a5bd2194fc6a83576428089b3ea7d`; both `:1` at its parent on 2026-11-02 |

## Handoff
- Source: `operator chat 2026-11-02`
- Scope: `docs/audits/pragmatic-review-report-v42.md#CR-01`, `docs/audits/pragmatic-review-report-v42.md#CR-02`
- State: `reviewed`
- Evidence: `0cec220de56a5bd2194fc6a83576428089b3ea7d`
- Next: release 16.11.1 behind the full published gate
