# Implementation Guide — downgrade guard must name the regressed card

**Source report:** `docs/audits/latest-changes-review-20260803-0822.md`
**Generated:** 2026-08-03 08:33
**Severity filter:** low (all findings become cards)
**Toolkit version:** 5.3.0

One finding, one card, one workstream.

### IMPL-1: Require the downgrading report's findings to cover every downgraded card

**Source:** `docs/audits/latest-changes-review-20260803-0822.md#LCR-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — finding guard
**Reasoning tier:** standard

#### Context
`_silent_downgrades` in `references/finding_guard.py:472` skips a changed report entirely when
`artifact.findings` is non-empty — any finding row of any kind lifts the guard. The lifecycle
contract (`references/review-lifecycle.md:57-60`) says a downgrade of a committed-`verified` card
"MUST emit an `IV-nn` finding **carrying the regression**". A report that downgrades two cards but
writes an IV row for only one passes `check`, and the second regression closes silently under the
optimistic union. This is the third instance of the narrow-guard-vs-invariant class recorded in
CLAUDE.md; the guard must be derived from the invariant (per-card coverage), not from the
presence of any finding.

#### What to do
1. During parsing, collect the refs a report's `## Findings` section actually mentions: extend
   `parse_artifact` (or a helper) to gather, from `_finding_sections` lines only, both exact refs
   (`_extract_refs`) and bare `IMPL-nn`/finding IDs (`ANY_ID` on the masked remainder, mirroring
   `_bare_ids`). Store them on `Artifact` (e.g. `finding_refs: set[str]` of full refs plus bare
   tokens). Text outside the findings section must not count.
2. In `_silent_downgrades`, stop skipping on `artifact.findings`. Compute `downgraded` as today,
   then for each downgraded card require that the report's findings mention it — either the full
   `path#IMPL-nn` ref or the bare `IMPL-nn` token (the committed
   `…verify-report-20260803-0010.md` mentions its card as bare `IMPL-2` in the Source column, so
   bare must count). Emit one error per uncovered card, naming the card ref, keeping the current
   fixable-in-the-changed-file property. `not checked` stays exempt as today.
3. Keep the module dependency-free stdlib; follow the existing docstring style that states the
   invariant and why.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A changed report downgrading two committed-`verified` cards with an IV row covering only one
      fails `check` with an error naming the uncovered card ref
- [ ] The same report with both cards covered (one full ref, one bare ID) passes
- [ ] A bare card ID appearing only outside `## Findings` does not count as coverage
- [ ] `not checked` on a verified card still passes with no finding required
- [ ] Reverting only the guard change turns the new tests red (guard derived from invariant)
- [ ] Full Python gates pass: unittest, `check --base HEAD` on the live repo, ruff format/check, mypy

#### Edge cases
- Grouped refs `` `path#{IMPL-1,IMPL-2}` `` inside a findings row must count for both cards.
- A downgrading report whose findings mention a *different* card only → error still names the
  uncovered one.
- Reports with downgrades but zero findings keep today's error path (message may stay or merge, but
  the failure must remain).

#### Test scenarios
- **Unit:** Git fixture repo (pattern: existing `RepeatableArtifactTests` / IMPL-5 fixtures in
  `tests/test_finding_guard.py`): committed guide + verified verification; new report downgrading
  `IMPL-1` and `IMPL-2` with IV row citing only `IMPL-1` → exit 1 naming `…#IMPL-2`; citing both
  (mixed full/bare forms) → exit 0; bare mention outside `## Findings` → still exit 1.
- **Integration:** `check --root . --base HEAD` on the live repository stays green (guard inspects
  changed files only; committed artifacts are unaffected).

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Round 1
- **Agent 1 — Workstream A: finding guard** — IMPL-1 — files: `references/finding_guard.py`,
  `tests/test_finding_guard.py` — complexity: S — reasoning: standard

### Round 2 (sequential) — Integration
- Full Python gates, lossless check, commit.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | IMPL-1 | S | standard | none |
| 2     | 1 sequential | integration | S | standard | Round 1 |

## Handoff
- Source: `docs/audits/latest-changes-review-20260803-0822.md`
- Scope: `docs/audits/latest-changes-review-20260803-0822.md#LCR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md`
