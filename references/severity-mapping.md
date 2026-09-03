# Severity Vocabulary Mapping

Shared reference for `impl-guide`'s severity filter (`critical` / `medium` / `low`). Every shipped
review skill emits its own finding-level vocabulary; this is the one place that maps each onto the
filter's three tiers, cited once from `impl-guide/SKILL.md` instead of restated there — the pattern
`references/version-display.md` and `references/review-areas.md` established: one authority, cited.

**Scope.** This maps `## Findings` rows only — the actionable, stable-ID rows a card can cite.
Area verdicts (`OK` / `needs improvement` / `problem` / `N/A` / `NOT CHECKED`, however each skill
spells them) are not findings and never become an `IMPL-nn` card, so they need no severity
equivalent. `merge-reviews` and `open-threads` mint no new vocabulary at all — their `## Finding
projection` carries an original finding's exact ref (and its severity) forward unchanged
(`references/review-lifecycle.md`), so a card still resolves severity from the row's true origin.

## Table

| Source skill(s) | What is actually emitted | `critical` | `medium` | `low` |
|---|---|---|---|---|
| extended-code-review, redo-code-review, latest-changes-review | The filter's own native vocabulary, three ways: extended-code-review shows `❌ crit.` / `⚠️ med.` / `💡 low`; latest-changes-review shows the bare `❌` / `⚠️` / `💡`; redo-code-review writes `Critical` / etc. | ❌ / critical | ⚠️ / medium | 💡 / low |
| vault-review | `Severity` column, literal words: `critical` / `medium` / `low` (`SKILL.md` "Severity levels") | critical | medium | low |
| tests-review | `Severity` column, literal words: `critical` / `medium` / `low` — the native vocabulary, so this skill mints no new scale. Its `## Subject verdicts` table is an area verdict, not a finding, and `NOT MEASURED` there is a declared non-measurement rather than a fourth severity | critical | medium | low |
| ux-review | `Severity` column; the skill states no separate scale of its own — reuses the native vocabulary above | ❌ | ⚠️ | 💡 |
| product-review | `Impact/severity` column: `high` / `medium` / `low`. `Priority` (`P0`/`P1`) sequences the roadmap — it is a different axis, not severity | high | medium | low |
| legal-review | `Exposure` column: `exposure` / `high exposure` — two tiers, not three. Stated rule below | high exposure (incl. any "Urgent escalation" case) | exposure | *(none — see rule)* |
| conversion-review | No severity field: findings rank by expected value (Reach × Impact/KPI-mechanism × Confidence × Effort), stated explicitly as "expected value, not generic severity". Stated rule below | see rule | see rule | see rule |

## Stated rules for the two vocabularies without a clean three-way split

**legal-review has two exposure tiers, not three.**

- `critical` — a finding rated `high exposure`, or any finding meeting the "Urgent escalation"
  list in `legal-review/SKILL.md` (active unlawful-looking charging, materially misleading total
  price, blocked statutory withdrawal/refund, sensitive-data leakage, invalid consent with active
  tracking, discriminatory inaccessibility of a core transaction, an imminent regulator/platform
  deadline). Urgent escalation is the top of `high exposure`, never a fourth value alongside it.
- `medium` — a finding rated `exposure`.
- `low` — deliberately empty. A confirmed legal exposure is never a cosmetic finding, so
  `/impl-guide <legal-review report> low` matches nothing from this source. That is the correct
  read of the vocabulary, not a gap this table failed to fill.

**conversion-review carries no label at all.** Findings are ranked by expected value, not a
severity word. Derive the equivalent from the two axes the skill already uses to cap findings —
KPI-mechanism tier and evidence confidence — rather than from Reach or Effort, which sequence
remediation and never decide how bad a finding is (the same separation `product-review` draws
between `Impact/severity` and `Priority`):

| KPI mechanism (`conversion-review/SKILL.md` "Impact: ... including P0 risk") | Confidence (`[DATA]` / `[OBSERVED]` / `[CODE]` vs `[RESEARCH]` / `[HYPOTHESIS]`) | → |
|---|---|---|
| `P0` — the primary conversion event, or an instrumentation gap blocking its measurement | `[DATA]` / `[OBSERVED]` / `[CODE]` | `critical` |
| `P0` | `[RESEARCH]` / `[HYPOTHESIS]` | `medium` — the skill's own cap ("a finding without observed/code/data evidence is capped at medium") |
| `P1` — a secondary KPI | `[DATA]` / `[OBSERVED]` / `[CODE]` | `medium` |
| `P1` | `[RESEARCH]` / `[HYPOTHESIS]` | `low` |

Reach and Effort never move a finding between these tiers.
