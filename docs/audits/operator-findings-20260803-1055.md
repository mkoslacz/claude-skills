# Operator findings — always-on open visibility and cross-runtime model calibration

*claude-skills v5.4.1*

Operator decisions captured as actionable findings (source: review conversation of 2026-08-03).

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | references/finding_guard.py:606 | Open-work visibility still depends on someone invoking a checkpoint: `session-wrap-up` now derives the open set, but the review → guide → impl → verify → redo chain can run end-to-end without a wrap-up ever firing, so open findings surface only when a human remembers. The one command every lifecycle step already runs unconditionally is `check` — and its success line reports totals (`ok (N findings, M cards)`) without saying how many are open. | Make `check`'s success output include the derived open count (e.g. `finding guard: ok (65 findings, 23 cards, 43 open)`), reusing the already-built analysis. Every artifact save and every CI run then surfaces open work with zero new process. Pin with a test; keep `open` as the detailed listing. |
| OP-02 | ⚠️ | references/runtime-execution.md:26 | The runtime adapter maps only two reasoning tiers (`high`, `standard`) and carries no calibration for which model×effort combinations fit which lifecycle role, so guides cannot express "this card is well-specified mechanical work a cheap-capable model handles" and executors on either runtime guess. Researched 2026-08-03: Claude ladder Fable 5 ($10/$50) → Opus 5 ($5/$25) → Sonnet 5 ($3/$15) → Haiku 4.5 ($1/$5, **no effort parameter — it errors**), effort `low..max` with `xhigh` best for most coding/agentic; GPT-5.6 ladder Sol ($5/$30) → Terra ($2.50/$15) → Luna ($1/$6), effort `none..max`; Luna xhigh outperforms Opus 4.8 on the Artificial Analysis Coding Agent Index at ~¼ the cost, and Luna/Sol sit on the Pareto frontier ahead of Terra (every Terra config has an equal-or-better Luna/Sol setting), so the economical implement-tier pick is Luna, not Terra. Coding Agent Index (max): Sol 80, Terra 77, Luna 75. | Add a third card tier `economy` (well-specified, tightly scoped work whose guide and independent verification carry the quality burden) and a **dated advisory calibration table** in `references/runtime-execution.md` mapping tier → model×effort per runtime family (Claude: Fable 5/Opus 5 xhigh–high for plan/verify, Sonnet 5 xhigh/Opus 5 medium for standard, Haiku 4.5 (no effort) or Sonnet 5 low for economy; GPT-5.6: Sol xhigh/max for plan/verify, Sol high/Luna xhigh for standard, Luna xhigh/medium for economy — skip Terra with the Pareto rationale). The table is advisory calibration with a stated measurement date and staleness rule: the runtime's own enumerated values always win; unknown combos degrade to the strongest available option and are recorded. Update `impl-guide` (when to assign `economy`; verification cards never below `standard`), `impl-verify` (verify at ≥ the implementing tier), and `start-impl` (tier resolution consults the table after enumerating runtime options). Pin vocabulary and table presence with contract tests. |

## Research evidence (OP-02)

- GPT-5.6 tiers and pricing: Sol $5/$30, Terra $2.50/$15, Luna $1/$6 per MTok; six reasoning
  levels `none/low/medium/high/xhigh/max`; cache writes 1.25×, reads −90%.
- Benchmarks (Artificial Analysis, max effort): Intelligence Sol 59 / Terra 55 / Luna 51; Coding
  Agent Index Sol 80 / Terra 77 / Luna 75; Luna xhigh Intelligence 49; Luna xhigh beats Claude
  Opus 4.8 on coding at ~⅓ time, ~½ output tokens, ~¼ estimated cost; Sol ~⅓ of Claude Fable 5
  cost at comparable AA intelligence; "Luna and Sol always on the Pareto frontier ahead of Terra".
- Claude side (skill-resident API reference, cached 2026-06-24): Fable 5 $10/$50 (thinking always
  on, effort `low..max`), Opus 5 $5/$25 (full ladder; `low`/`medium` unusually strong), Sonnet 5
  $3/$15 (intro $2/$10 to 2026-08-31; first Sonnet with `xhigh`), Haiku 4.5 $1/$5 (200K context,
  **`effort` unsupported — errors**); `xhigh` recommended for most coding/agentic work on
  Fable 5 / Opus 5 / Sonnet 5.
- Sources: [openai.com/index/gpt-5-6](https://openai.com/index/gpt-5-6/),
  [artificialanalysis.ai — GPT-5.6 has landed](https://artificialanalysis.ai/articles/gpt-5-6-has-landed),
  [artificialanalysis.ai — Luna (xhigh)](https://artificialanalysis.ai/models/gpt-5-6-luna-xhigh),
  [apidog — GPT-5.6 pricing](https://apidog.com/blog/gpt-5-6-pricing/),
  [majesticlabs — Luna at max in Codex](https://majesticlabs.dev/blog/202608/using-gpt-5-6-luna-at-max).

## Boundary

OP-02 deliberately keeps the 2026-08-03 runtime-neutrality decision intact: cards stay
vendor-neutral (`high | standard | economy`), the runtime enumerates its own accepted values first,
and the table is dated advisory calibration — not a hardcoded authority that silently downgrades
work when it ages.

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `web research 2026-08-03 (sources above); Claude reference cached 2026-06-24; finding_guard output format at 3af3d86`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1055.md`
