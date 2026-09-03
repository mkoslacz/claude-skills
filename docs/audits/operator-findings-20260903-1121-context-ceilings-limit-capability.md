*plumbrule v12.0.1*

# Operator findings — the context-family ceilings limit capability, not cost

**Generated:** 2026-09-03 11:21:07 CEST
**Toolkit version:** 12.0.1
**Source:** operator decision during the open round of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

Filed as its own finding because no card plans it and none covers it. It is the second budget this
round to be found binding: the payload target was raised first
(`docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01`), and raising it
exposed the context ceilings underneath as the tighter constraint.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `tests/fixtures/skill-behaviour/context-budget.json` `ceiling_bytes` against the five families | **Every context family sat below its own recorded headroom fraction, so the budget had stopped measuring drift and started rationing capability.** Measured before the change: `delivery` 7,668 B free (4.5%), `memory` 4,653 B (5.0%), `experience` 10,294 B (7.1%), `review` 11,123 B (7.3%), `design` 5,584 B (9.8%) — all five under the 10% `headroom_rule_fraction`, and all five therefore carrying the `headroom_acknowledgement` `IMPL-52` added this round to make exactly this state visible. That guard worked: it named the condition on its first run. The cycle that produced it grew `delivery` by 30,797 B and `review` by 23,836 B on their mandatory paths, so a family's whole remaining headroom was under a third of one cycle's growth. The operator's decision is that adding capability outranks holding this budget. Outcome: each family that grew this cycle carries enough headroom for three more cycles of the same size, and the fraction guard is left intact so it fires again when that is spent. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01` | each family's remaining headroom as a fraction of its own ceiling | python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')[\"families\"];b=load_fixture('context-budget.json\"')[\"families\"];print({n:round((b[n][\"ceiling_bytes\"]-max(invocation_bytes(s) for s in p[\"skills\"]))/b[n][\"ceiling_bytes\"],3) for n,p in f.items()})" — run from the repository root | `{'review': 0.073, 'delivery': 0.045, 'experience': 0.071, 'design': 0.098, 'memory': 0.05}` |

## Handoff
- Source: `operator decision`, with every figure measured here rather than carried
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `2700978b51688969cf5839f48f9463af1b3795f7`. The new ceilings are **derived, not chosen**: `live maximum + 3 × this cycle's measured growth on that family's mandatory path`, rounded up to the next 1,000. Three cycles because one cycle of headroom is precisely what each family had before it began blocking work. `design` grew **0 B** this cycle, so no growth justifies raising it; it keeps its ceiling and its acknowledgement, which is the guard continuing to work rather than an oversight.
- Next: apply the raise, remove the `headroom_acknowledgement` from every family that lands at or above the fraction — `IMPL-52`'s guard fails a stale acknowledgement on a recovered family, so leaving one would be a defect — and record the cost: the 10% rule was sized to stop a structural rewrite (+3.0 to +15.4 kB) and force a deliberate re-measure, and at these ceilings that signal fires later.
