*plumbrule v12.0.1*

# Operator findings — the flow-speed round never wrote its own context receipt

**Generated:** 2026-09-03 12:25:57 CEST
**Toolkit version:** 12.0.1
**Source:** operator request to close the standing test baseline rather than keep carrying it
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The six `ContextCostTests` failures this session carried all round as a "pre-existing baseline" are
not six defects. They are **one missing receipt**, and it is this round's own.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `tests/fixtures/skill-behaviour/context-budget.json` against `green_control_context_remeasurement_defects` | **The fixture carries no `flow_speed_remeasurement` receipt, so five families each fail three separate checks and the failures present as an unrelated baseline nobody owns.** Measured: `green_control_context_remeasurement_defects` returns **15** defects — `missing successor receipt flow_speed_remeasurement`, `missing flow_speed_remeasurement` and `missing flow-speed rationale`, once per family for `review`, `delivery`, `experience`, `design` and `memory`. Those 15 surface as five failing tests (`test_a_receipt_does_not_pin_its_family_ceiling` ×4 across two families and two ceiling deltas, plus `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`). The receipt is named in the module's own key list at `tests/test_skill_behaviour.py:879` and read at `:3206` as `budget["families"]["delivery"]["flow_speed_remeasurement"]`, so the reader was written expecting the flow-speed round to record one. This round IS that round — it delivered the 75-card flow-speed guide — and it re-recorded `measured_max_bytes` eight times without ever writing the receipt those re-records were supposed to accompany. Because the failures were inherited at session start, every wave measured against them as a constant and no card ever owned them. Outcome: the receipt exists for all five families with its canonical rationale and its successor relationship, and `green_control_context_remeasurement_defects` returns `[]`. |
| OP-02 | medium | `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` | **The delivery family's structured component arithmetic no longer sums to its live maximum, and the gap is 5,134 B.** Measured: the test asserts `163109 != 157975`. The live maximum is correct and re-derived every re-record; the structured components that are supposed to explain it have not been extended as this round's eight re-records moved the figure. A recorded arithmetic that no longer reaches its own total is worse than an absent one, because it reads as an explanation. Outcome: the structured components sum to the recorded maximum, or the discrepancy is itself a recorded component with its reason. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-01` | how many green-control receipt defects the fixture yields | `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_skill_behaviour as t;print(len(t.green_control_context_remeasurement_defects(t.load_fixture('context-budget.json'))))"` — run from the repository root | `15` |
| `docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-02` | the delivery family's live maximum against its structured component sum | `python3 -m unittest tests.test_skill_behaviour.ContextCostTests.test_delivery_remeasurement_delta_matches_structured_component_arithmetic 2>&1 | tail -3` — run from the repository root | fails with `AssertionError: 163109 != 157975` |

## Handoff
- Source: `operator request`, measured here rather than carried
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `ba25a0cdb21e65e1cedba922936ade3c62511fd4`. Both readers re-run at that commit returning the recorded values. The two are independent: `OP-01` counts receipt-shape defects and `OP-02` compares two integers, so closing either leaves the other visible. Worth recording plainly — this session inherited these as a stated 10-failure baseline, discovered mid-round that the real figure was 6 because its own re-records had closed four, and carried the remaining six for nineteen waves as though they belonged to someone else. They belonged to this round.
- Next: plan both as cards of the open round. `OP-01`'s receipt must be derived from this round's actual re-records, not invented: the fixture already holds eight `latest_remeasurement_rationale` entries recording every byte movement, and the receipt has to agree with them.
