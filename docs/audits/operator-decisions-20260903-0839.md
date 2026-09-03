*plumbrule v12.0.1*

# Operator decisions — payload target raise

**Generated:** 2026-09-03 08:42:16 CEST
**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

One decision, confirmed by the operator in the conversation that requested it. It is `landed` rather
than `rejected` because the work was done rather than declined: `landed` is the only closure word
for a finding fixed by a direct commit that no card planned, and unlike `rejected` it can never drop
planned work — this one restores four cards the target had dropped.

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01` | landed | Mateusz Koślacz | The 33,000 B payload target was saturated and was dropping planned work: four delivery skills within 13 B of it, `impl-verify` exactly on it, and four implemented cards of the open round reverted for size alone. Raised to 37,000 B by this repository's own recorded rule — largest × 1.10 rounded up to the next 1,000 — from two independent inputs that return the same number: `impl-verify` 33,000 × 1.10 = 36,300, and `start-impl` after the restores 33,596 × 1.10 = 36,955.6. `HARD_CAP_BYTES` and the single `TARGET_EXEMPTIONS` entry are untouched, and the entry was checked for staleness rather than assumed. | A fourth delivery skill approaches 37,000 B, or any card is again reverted naming the payload budget. At that point the answer is the delivery-family refactor the comment beside `TARGET_BYTES` has reserved since the first raise — not a third application of this formula, which would turn an escape hatch into the routine. | `18ede8501051bc4cf1333aa3988a125d5ec6338d` | `python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools.skill_payload_budget import TARGET_BYTES,TARGET_EXEMPTIONS;sz={p.parent.name:p.stat().st_size for p in pathlib.Path('.').glob('*/SKILL.md') if p.parent.name not in TARGET_EXEMPTIONS};print({'TARGET_BYTES':TARGET_BYTES,'skills_over_target':sorted(n for n,s in sz.items() if s>TARGET_BYTES),'exemptions':sorted(TARGET_EXEMPTIONS)})"` — run from the repository root | `{'TARGET_BYTES': 37000, 'skills_over_target': [], 'exemptions': ['design-prototype']}` |

## Handoff
- Source: `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01`
- Scope: `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01`
- State: `decided`
- Evidence: `18ede8501051bc4cf1333aa3988a125d5ec6338d` resolves and is the commit that raised the constant. The `Read how` is deliberately independent of the finding's own reader: the finding counts skills *near* the target and budget-named reverts in the log, while this one reads the constant itself and the set of skills *over* it. Neither is a proxy for the other, so a change that moved only one would be visible. `skill_payload_budget.py` exits 0 at that commit and `tests.test_skill_payload_budget` is 20 tests green.
- Next: re-implement `IMPL-45`, `IMPL-56`, `IMPL-59` and `IMPL-74` as ordinary cards of the open round, then re-record `tests/fixtures/skill-behaviour/context-budget.json` — `IMPL-52` made lost family headroom a gate rather than a warning, so the restores' bytes must land there before the round closes.
