# Operator findings — the effort half is still not resolved per card

*claude-skills v5.6.0*

Operator challenge, 2026-08-03, immediately after
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md` was committed: *will this
actually make us pick and assign effort per agent, in Claude and in Codex?* Re-checked against the
addendum's own cards, and the answer is no. This finding names what those cards leave open.

It does not supersede `docs/audits/operator-findings-20260803-1440.md#OP-01` — that row is correct
and its card (`IMPL-28`) does what it says. This is the next rung: 1440#OP-01 makes the inherited
effort a **stated decision**, and stops there. Nothing yet says the effort half is **resolved per
card**, the way the model half already is.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | `references/runtime-execution.md:26-48` (Step 2), `:62-66` (calibration table); `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-28`, `#IMPL-29` | Step 2 resolves **one tier per card** and the calibration table specifies **combinations**, not models — `high` = Opus 5 at `xhigh`, `standard` = Sonnet 5 at `xhigh` **or Opus 5 at `medium`**, `economy` = Haiku 4.5 (no effort) **or Sonnet 5 at `low`**; in the GPT-5.6 column, `high` = Sol at `xhigh`/`max` against `standard` = Sol at `high`. Yet nothing states that the effort coordinate is resolved per card the way the model coordinate is. `IMPL-28` makes the orchestrating session's effort a deliberate, recorded choice and `IMPL-29` makes the orchestrator notice that another launch call might accept a per-agent effort — but neither says "use it, per card". The consequence is arithmetic, not opinion: a single session-wide effort can express **at most one** effort value per round, so every alternate combination in the table becomes unreachable the moment a round mixes tiers. `Opus 5 at medium`, `Sonnet 5 at low`, and the whole GPT-5.6 column (where `Sol at max` and `Sol at high` are two different tiers) cannot coexist in one round. Today's Claude default hides this by luck: at session effort `xhigh` all three first-listed rows happen to land correctly, because `economy`'s first-listed model takes no effort parameter at all. Change one named-reason escalation and the luck ends silently. The asymmetry is also already in the file: Step 2's table routes Codex through "the collaboration or agent API's reasoning-effort selector" — per-agent effort, prescribed — while the Claude row says "model / reasoning parameter" and the round in fact resolved model only. | State the missing symmetry in `references/runtime-execution.md` Step 2: **a tier resolves to a model *and* an effort, and both coordinates are resolved per card.** Where the chosen launch call accepts a per-agent effort parameter, the effort comes from the card's tier, exactly like the model. Where it does not, the session-wide effort applies to every agent and that is a **constraint to check, not a default to accept**: before launching, confirm the single available effort value can express every tier present in the round, and when it cannot, say which cards resolve off-table and to what. Record per agent the resolved model **and** effort, and whether the effort was per-agent or inherited. This is one rule and two record fields; it needs no new machinery, and it makes the Claude and Codex rows of the same table mean the same thing. |

## What this is not

Not an argument for finer tiers, a per-card runtime, or naming any tool or API in the adapter —
`IMPL-29` already fixes the detection granularity and this row depends on that fix landing. Not a
downgrade of `IMPL-28` or `IMPL-29`, both of which remain correct and necessary; this is the rule
they stop one step short of.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `measured at e5d8848: references/runtime-execution.md:62-66 specifies model×effort combinations whose alternates need different effort values per tier; :33-34 already prescribes a per-agent effort selector for Codex and not for Claude Code; IMPL-28 and IMPL-29 in the 1441 addendum require the session effort to be chosen and recorded but never resolve it per card`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1448.md`
