# Operator findings — tier-aware agent bundling in the execution plan

*claude-skills v5.6.0*

Operator finding captured from the verification conversation of 2026-08-03, after
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`
was committed. The observation is about how a guide composes agents, not about any card's
implementation, so it carries its own `OP-nn` identity rather than reopening a committed
verification report.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md:1012,1023,1027 (pattern); references/runtime-execution.md:26 | The execution plan groups cards into agents by **file ownership only**, so one agent routinely carries cards of different reasoning tiers and the plan writes the mixture as a range — `reasoning: economy → high` (Agent 1), `economy → high → standard` (Agent 5), `standard (IMPL-6, IMPL-8), economy (IMPL-7)` (Agent 4). A range is not a resolvable tier: `runtime-execution.md` Step 2 maps *one* tier to *one* runtime setting and says nothing about a multi-tier agent, so the executor silently takes `max()` and every cheaper card in the bundle inherits the expensive model. Measured in the v10 medium round: of four cards planned `economy`, only IMPL-19 actually ran at `economy` (Haiku 4.5) because it was alone in Workstream F; IMPL-2 and IMPL-16 ran on Fable 5 (10× the economy rate, $10/$50 vs $1/$5) and IMPL-7 on Sonnet 5 (3×), purely because each shared an agent with a `high` card. All four verified clean, so the uplift bought no measurable quality — it is recurring, silent, unrecorded cost. The `economy` tier the toolkit added in OP-02 is therefore largely unreachable in practice for any repository whose file ownership does not happen to isolate its cheap cards. | Three parts, no new machinery. (1) `impl-guide`: make the reasoning tier a **grouping key alongside file ownership** when composing agents — prefer splitting a mixed bundle into two agents over writing a range, and only merge tiers when disjoint file ownership genuinely forbids the split. (2) When a mixed bundle is unavoidable, the agent line must state the **resolved** tier explicitly (`reasoning: high (resolved from economy+high; IMPL-2 pays the uplift)`) instead of a range, so the cost is visible at plan time rather than emergent at run time. (3) `references/runtime-execution.md`: add the missing resolution rule — a multi-tier agent runs at the strongest tier among its cards, and the implementation report records which cards were uplifted and why the split was rejected. Optionally pin with a contract test asserting no agent line in a guide's execution plan carries a bare tier range. |

## Evidence

- Guide execution plan, agent lines: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md:1012` (`economy → high`), `:1023` (`standard … economy`), `:1027` (`economy → high → standard`).
- Implementation report, tier resolution: the runtime exposed a model selector but **no per-agent
  effort selector**, so each agent collapsed to one model — A → Fable 5, D → Sonnet 5, E → Fable 5,
  F → Haiku 4.5 (`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-impl-report-20260803-1330.md`,
  Summary § "Reasoning tier applied").
- Card-to-agent mapping: IMPL-2 (`economy`) and IMPL-14 (`high`) in Agent 1; IMPL-7 (`economy`)
  with IMPL-6/IMPL-8 (`standard`) in Agent 4; IMPL-16 (`economy`) with IMPL-17 (`high`) and
  IMPL-18 (`standard`) in Agent 5; IMPL-19 (`economy`) alone in Agent 6.
- Verification outcome: all four `economy`-planned cards are `verified` with independent
  revert-checks in `…-verify-report-20260803-1357.md`, so no quality argument justifies the uplift.
- Price ladder for the uplift arithmetic: `references/runtime-execution.md:62-66` — Fable 5
  $10/$50, Opus 5 $5/$25, Sonnet 5 $3/$15, Haiku 4.5 $1/$5 per MTok.

## Boundary

This is a planning-and-adapter gap, not a defect in any implemented card, and not a reason to
downgrade a verification outcome. It also does not argue for finer tiers or a per-card runtime:
the tier vocabulary (`high | standard | economy`) and the runtime-neutrality decision stay as they
are. What is missing is one grouping rule in `impl-guide` and one resolution rule in the adapter,
so that a mixed bundle is a stated, costed decision rather than an undocumented `max()`.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `guide execution plan at 620285f; impl report at e40c487; verification at 25954e0 (all four economy-planned cards verified)`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1410.md`
