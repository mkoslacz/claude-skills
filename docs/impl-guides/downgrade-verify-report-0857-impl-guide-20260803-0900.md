# Implementation Guide — downgrade coverage must come from finding rows, not section prose

**Source report:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md`
**Generated:** 2026-08-03 09:00
**Severity filter:** low (all findings become cards)
**Toolkit version:** 5.3.1

One finding, one card, one workstream.

### IMPL-1: Collect downgrade-coverage mentions only from finding rows

**Source:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — finding guard
**Reasoning tier:** standard

#### Context
The `4548bb1` fix collects `finding_refs` from every line of a `## Findings` section
(`_parse_findings` in `references/finding_guard.py`). A downgrading report can therefore mention the
downgraded card in section prose while containing zero finding rows: `check` passes, no `IV-nn`
identity exists, and `open` derives the regression as closed — the silent-loss class again. The
contract's intent is that a finding **row** carries the regression, because only rows create
addressable identity. The pre-fix guard rejected that document; the refinement must restore that
property without losing per-card coverage.

#### What to do
1. In `_parse_findings`, populate `finding_refs` only from table rows that create finding identity —
   rows whose first cell matches `FINDING_ID` (the same condition that appends to
   `artifact.findings`). Collect exact refs and bare IDs from the whole row (any column — committed
   reports put card mentions in Source/Location columns). Prose lines and non-finding table lines in
   the section must contribute nothing.
2. Align the two contract sentences with row semantics: `references/review-lifecycle.md` (the
   downgrade paragraph) and the CLAUDE.md gotcha should say the `IV-nn` **row** must name the
   downgraded card.
3. Update the docstring of `_parse_findings`/`_silent_downgrades` to state the row-only invariant
   and why (rows create identity; prose does not).

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`,
  `references/review-lifecycle.md`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A changed report downgrading a committed-`verified` card, mentioning it only in `## Findings`
      prose with zero finding rows, fails `check` naming the card (the 0857 report's IV-01
      reproduction)
- [ ] A downgrade named in any column of a real finding row (exact ref or bare ID, grouped refs
      included) still passes
- [ ] Reverting only the guard change turns the new test red
- [ ] Contract docs state the row-only rule; full Python gates pass (unittest, `check --base HEAD`,
      ruff format/check, mypy)

#### Edge cases
- A finding row whose first cell is not a valid ID (malformed row) must not contribute mentions.
- The header/separator lines of the findings table must not contribute (they contain no IDs, but the
  filter must not rely on that).
- Multiple findings sections (`## Findings (…)`) all count, rows-only in each.

#### Test scenarios
- **Unit:** extend the existing downgrade fixtures: prose-only mention → exit 1 naming the card;
  mention in a non-first column of a valid finding row → exit 0; keep all six existing downgrade
  tests green.
- **Integration:** `check --root . --base HEAD` stays ok on the live repository.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Round 1
- **Agent 1 — Workstream A: finding guard** — IMPL-1 — files: `references/finding_guard.py`,
  `tests/test_finding_guard.py`, `references/review-lifecycle.md`, `CLAUDE.md` — complexity: S —
  reasoning: standard

### Round 2 (sequential) — Integration
- Full Python gates, lossless check, commit.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | IMPL-1 | S | standard | none |
| 2     | 1 sequential | integration | S | standard | Round 1 |

## Handoff
- Source: `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md`
- Scope: `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md#IV-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md`
