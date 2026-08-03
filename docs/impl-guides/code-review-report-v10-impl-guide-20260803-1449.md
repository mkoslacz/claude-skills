# Implementation Guide — addendum 2: resolve the effort coordinate per card

**Source report:** `docs/audits/operator-findings-20260803-1448.md` (OP-01)
**Extends:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`,
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`
**Generated:** 2026-08-03 14:49
**Severity filter:** `low`
**Toolkit version:** 5.6.0
**Base commit:** `e5d8848`

## Why a second addendum

The operator asked whether the 1441 addendum actually delivers per-agent effort selection in both
Claude Code and Codex. It does not — it makes the session-wide effort a stated decision and makes
the orchestrator notice that another launch call might offer per-agent effort, and stops there. The
1441 guide is committed and immutable, so `IMPL-28`'s scope cannot be widened in place.

One card. It folds into the same agent, the same round and the same tier as `IMPL-28` and
`IMPL-29`, so it adds no round, no agent and no boundary cost.

---

## Workstream N (extended) — Tier resolution

### IMPL-32: A tier resolves to a model *and* an effort, both per card

**Source:** `docs/audits/operator-findings-20260803-1448.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** N — Tier resolution
**Reasoning tier:** high

#### Context
The calibration table specifies **combinations**, not models: `standard` is "Sonnet 5 at `xhigh`
**or Opus 5 at `medium`**", `economy` is "Haiku 4.5 (no effort) **or Sonnet 5 at `low`**", and in the
GPT-5.6 column `high` is "Sol at `xhigh`/`max`" against `standard`'s "Sol at `high`" — the same model
at two different efforts. Step 2 resolves one tier per card for the model coordinate and never says
the effort coordinate works the same way.

The consequence is arithmetic. A single session-wide effort expresses at most one value per round,
so every alternate combination becomes unreachable as soon as a round mixes tiers. Today's Claude
default hides it by luck: at session effort `xhigh` all three first-listed rows land correctly,
because `economy`'s first-listed model takes no effort parameter at all. One named-reason escalation
to an alternate and the luck ends, silently.

The asymmetry is already visible in the file. Step 2's table routes Codex through "the collaboration
or agent API's reasoning-effort selector" — per-agent effort, prescribed — while the Claude Code row
says "model / reasoning parameter", and the last round resolved model only.

#### What to do
1. State the symmetry in `references/runtime-execution.md` Step 2: a tier resolves to a model **and**
   an effort, and both coordinates resolve **per card**. Where the chosen launch call accepts a
   per-agent effort parameter, the effort comes from the card's tier exactly as the model does.
2. Turn the inherited case into a pre-launch check rather than an accepted default: when only a
   session-wide effort exists, confirm before launching that its single value can express every tier
   present in the round, and when it cannot, name which cards resolve off-table and to what.
3. Extend the per-agent record (the field `IMPL-28` is already reshaping) with the resolved effort
   and whether it was per-agent or inherited.

This card is the last rung of a three-card sequence in the same agent: `IMPL-28` makes the effort a
decision, `IMPL-29` makes the orchestrator find the call that can carry it per agent, and this card
makes the resolution itself per card. Land them in that order.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`

#### Definition of Done
- [ ] Step 2 states that both coordinates of a tier resolve per card, and the Claude Code and Codex
      rows of its table now mean the same thing
- [ ] The inherited-effort case is a stated pre-launch check with a defined outcome when the single
      value cannot express the round's tiers — not a silent acceptance
- [ ] The per-agent record carries model, effort, and whether the effort was per-agent or inherited
- [ ] A worked check against the shipped calibration table is written into the impl report: for a
      round mixing `economy` and `high`, name the resolved combination for each and say whether the
      runtime could express both
- [ ] No tool, API or vendor name is introduced into `references/runtime-execution.md`, and the
      "enumerate at run time" rule is not weakened into a carried list
- [ ] Payload budget green; the delivery family stays under its context ceiling

#### Edge cases
- A model that rejects `effort` must not acquire one from this rule — the table already names one,
  and `IMPL-28` states the exclusion; this card must not contradict it.
- A round with a single tier needs no check and must not be made to write one.
- Do not turn "cannot express every tier" into a hard failure. It is a statement the orchestrator
  owes the reader, and sometimes the honest answer is that the round runs off-table.

#### Test scenarios
- **Integration:** the worked check above, run against the shipped table during the round that
  implements this card.

#### Dependencies
- Blocked by: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-28`,
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-29` (same agent, same
  round, in that order)
- Blocks: nothing

---

## New Patterns This Guide Introduces

None.

---

## Execution plan

No new round, no new agent, no new file ownership.

### Folded into Round 3 (`high`)

- **Agent 14 — Workstream N: Tier resolution** — IMPL-25, IMPL-28, IMPL-29, IMPL-30, **IMPL-32**,
  in that order — files unchanged from the 1441 addendum (`impl-guide/SKILL.md`,
  `references/runtime-execution.md`, `start-impl/SKILL.md`,
  `tests/test_lightweight_contract.py`) — complexity: M — reasoning: high

`IMPL-32` is `high`, the same tier as every other card in that agent, so the bundle stays
single-tier and nothing resolves to `max()`. Its files are already owned by Agent 14, so no
ownership line moves and no other agent is affected.

### Round 5 — Integration (one check added)

- Confirm the effort rule is stated once and cited where used, and that the Claude Code and Codex
  rows of Step 2's table describe the same resolution.

| Round | Agents | Cards from this addendum | Complexity | Reasoning | Dependencies |
|-------|--------|--------------------------|------------|-----------|--------------|
| 3 | Agent 14 extended | IMPL-32 | S | high | IMPL-28, IMPL-29 within the agent |

## Handoff
- Source: `docs/audits/operator-findings-20260803-1448.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
- Scope: `docs/audits/operator-findings-20260803-1448.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` with both addenda folded in per their Execution plans
