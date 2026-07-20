---
name: merge-reviews
description: >
  Merges the latest review reports in docs/audits/ — code review, product review,
  ux review and conversion review — into a single consolidated report ready for
  impl-guide. One merged report = one impl-guide = one start-impl run. Invoke when
  the user says: "merge reviews", "merge audits", "combine reviews", "unified
  review", "polacz review", "polacz audyty", "scal review", "scal audyty".
  Optional argument: explicit paths to the reports to merge (overrides auto-detection).
  Saves to docs/audits/.
---

# Merge Reviews

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path → parent dir → `version.txt`). Include `**Toolkit version:** {version}` in the report metadata. If version.txt is missing, skip silently.

Combine the latest review reports from `docs/audits/` into a single consolidated report that `/impl-guide` can consume as one input.

## WHY THIS SKILL EXISTS

Without it, two review reports require two separate `/impl-guide` runs and two `/start-impl` executions. This skill produces one merged report so the entire pipeline runs once: merge-reviews -> impl-guide -> start-impl -> impl-verify.

## INPUT

No arguments required. The skill auto-detects the highest-versioned report of **each** type present:

| Report | Filename pattern | Tag |
|--------|------------------|-----|
| Code review | `code-review-report-v{N}.md` | `[CR]` |
| Product review | `product-review-report-v{N}.md` | `[PR]` |
| UX review | `ux-review-report-v{N}.md` | `[UX]` |
| Conversion review | `conversion-review-report-v{N}.md` | `[CONV]` |

Merge every type found. If only one exists, say which others could be run and stop — a merge of one report is just that report.

Optional argument: explicit paths to the reports to merge (overrides auto-detection). Use this when the reports live outside `docs/audits/` — conversion-review and ux-review can be told to save elsewhere when the audited product is not the current working directory.

## PROCEDURE

### Step 1: Find the latest reports

1. List files in `docs/audits/`.
2. For each of the four patterns in INPUT, find the highest-versioned file.
3. If fewer than two types are present — stop and tell the user which reviews to run first.
4. Record which types were found; the merged report names them and every later step operates on that set.

### Step 2: Read all reports and context

1. Read each detected report in full.
2. Note the audit metadata from each (date, branch, commit, reviewer, and for ux/conversion reports the evidence mode and the NOT CHECKED list — a finding absent because it was never checked is not a finding that passed).
3. Read memory context — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories that could influence severity mapping or de-duplication decisions (e.g., user priorities, what they consider critical).

### Step 2b: Normalize severities

`/impl-guide` filters on the word **critical / medium / low**. Bring every source onto that scale before collecting items.

| Source | Rule |
|--------|------|
| Code review | already critical / medium / low — use verbatim |
| **UX review** | already critical / medium / low — **use verbatim** |
| **Conversion review** | already carries a derived `Severity` column — **use it verbatim**. Do NOT map its `Tier` (`P0`/`P1:<kpi>`/`LEGAL:*`): those are tiers, not priorities, and treating a `P0` as a product P0 would silently demote a blocker to medium. Carry `Tier`, `Class` and `Decision` into the Problem cell so the contract survives |
| Product review | priorities need mapping: P0 → medium, P1 → low, P2 → low |

Critical is reserved for code-review bugs and security issues, ux-review blockers (task blocked, data lost, user stuck), and conversion-review's `LEGAL:blocking` / `P0`+`Blocker` rows.

### Step 3: Build the unified findings table

Collect all actionable items from both sources:

**From code review:**
- All findings from the findings table (skip purely informational / OK items)
- Quick Wins
- Strategic Recommendations
- Technical Debt items

**From product review:**
- All development proposals
- All gaps in existing features
- Product quick wins

**From ux review:**
- Every row of the Findings table (they are all open work — `Fixed` rows never appear there)
- Keep the `UX-nn` ID and the `Location`; the `Root cause` column is what lets one shared-component fix close several rows, so preserve it in the Problem cell
- Skip Quick Wins and Strategic Recommendations: both are ID-only pointers to findings already collected

**From conversion review:**
- Every row of the Findings table, plus every row of the Legal must-fix block
- Skip Quick Wins and Strategic Recommendations: both are ID-only pointers
- Each finding's detail block carries a contract `/impl-guide` cannot see — card type (implement / behind-flag / data-collection), the Definition-of-Done guardrail line, and `Blocked by`. Copy those into the Problem cell or they are lost

### Step 4: De-duplicate and merge

De-duplication applies across ALL items collected in Step 3, regardless of their original section or source report.

For each item, check whether an item from another report targets the same area, file, or concern:
- **Same area + same file/feature** = merge into one item. Keep the higher severity. Combine descriptions — code review provides the technical detail, product review the user-facing rationale, ux review what the user actually experiences, conversion review what it costs.
- **Same area, different files** = keep as separate items (they're independent work).
- **No overlap** = keep as-is.

**Honour the markers the source reports already produced.** ux-review marks a finding `[also CR-{n}]` when it found a code-review root cause independently; conversion-review marks purchase-path accessibility rows as EAA re-prioritisations of a ux-review finding. Both are pre-declared duplicates — merge them without re-deriving the overlap.

**Expected overlap zones**, checked explicitly rather than hoped for: attention and space (ux 1 ↔ conv 10), forms and validation (ux 6 ↔ conv 19), non-ideal states (ux 8 ↔ conv 8), loading and perceived speed (ux 9 ↔ conv 9), microcopy and localisation (ux 14 ↔ conv 20), accessibility (ux 13 ↔ conv 23), onboarding and first run (ux 18 ↔ product 9).

Tag each item with its source: `[CR]`, `[PR]`, `[UX]`, `[CONV]`, joined with `+` for merged items (`[UX+CONV]`, `[CR+PR]`).

**Note:** Merged items (from de-duplication) always go into the Unified Findings table — not into Quick Wins or Strategic Recommendations. Those sections contain only non-duplicated items from their respective source reports.

### Step 5: Sort and prioritize

Sort the unified findings:
1. By severity: critical -> medium -> low
2. Within same severity: merged items first (an item corroborated by two reviews carries more justification than either alone — a defect seen as both a UX failure and a revenue leak is the strongest signal in the merged report), then by area number

Legal findings from a conversion review keep their own section above the table, as in the source report. They are never traded off against anything and never re-sorted by severity.

### Step 6: Compose the merged report

Use the output format below. The report must be compatible with what `/impl-guide` expects — a findings table with Area, Severity, Location, Problem, Recommendation columns.

### Step 7: Save

1. Determine version: find highest existing `merged-review-v{N}.md` in `docs/audits/`, increment. If none exist, use v1.
2. Save to `docs/audits/merged-review-v{N}.md`.
3. Display the report to the user.

---

## OUTPUT FORMAT

```markdown
# Merged Review — v{N}

## Audit metadata
- **Date:** {now}
- **Branch:** {current branch}
- **Commit:** {current HEAD}
- **Sources:** {one line per report merged — type, filename, date. Name the types NOT found, so the reader knows what this merge does not cover}
- **Coverage caveats:** {the NOT CHECKED lists from any ux/conversion report, condensed — what no review examined}
- **Toolkit version:** {version from version.txt}

## Summary

{2-4 sentences: what each source found in its own terms — technical health, feature health, experience health, revenue leakage. End with the merge outcome: N total items, M merged from overlapping concerns.}

## Legal must-fix

{Only when a conversion review was merged and it had legal findings. Reproduce its block verbatim — instrument, reach, markets, location. Never re-severitized, never traded off.}

## Unified Findings

| # | Source | ID | Area | Severity | Location | Problem | Recommendation |
|---|--------|----|------|----------|----------|---------|----------------|
| 1 | [UX+CONV] | UX-03 / CONV-11 | ... | critical | ... | ... | ... |
| 2 | [CR] | — | ... | medium | ... | ... | ... |
| 3 | [PR] | — | ... | low | ... | ... | ... |

{The `ID` column carries the source report's stable identifier where it has one (`UX-nn`, `CONV-nn`) so a later delta run of that review can trace what happened to the finding. Code and product reviews have no stable IDs — write `—`.}

## Quick Wins

{Merged list from both reports, de-duplicated. Each item tagged [CR] or [PR].}

## Strategic Recommendations

{From code review Strategic Recommendations + product review Phase 2-3 roadmap items. De-duplicated.}

## Technical Debt

{From code review Technical Debt section, if any.}

## Product Risks

{From product review Product Risks section, if any.}

## Invariants to Protect

{Union of ux-review's "UX Invariants to Protect" and conversion-review's "Funnel Invariants to Protect", de-duplicated. These are the regression checks — they matter more than any single finding, because they are what stops the fixes from being undone silently.}

## Merge Notes

{Document any de-duplication decisions: which items were merged, why, what was kept/dropped. This helps the user understand the consolidation and override if needed.}

## Suggested CLAUDE.md Updates

{Union of both reports' suggestions, de-duplicated.}

## Suggested Memory Updates

{Union of both reports' suggestions, de-duplicated.}
```

---

## GUIDELINES

- **Don't invent findings.** Only include items that exist in the source reports. The merge is a consolidation, not a new analysis.
- **Preserve traceability.** The `Source` column and `[CR]`/`[PR]`/`[CR+PR]` tags let impl-guide trace every card back to its origin.
- **Severity is the max.** When merging two items, take the higher severity. A product P0 proposal that overlaps with a low-severity code finding becomes medium (or whatever the P0 maps to).
- **Never re-derive a severity a source report already computed.** ux-review and conversion-review both publish a `Severity` column that their own ordering rules produced. Re-deriving it from a tier, a tag or your own judgement silently overrides their reasoning — only product-review priorities need mapping, because they are the one source with no severity of its own.
- **A merge is not a review.** Where two reports disagree about the same surface — ux-review calls a control confusing, conversion-review calls it a converting pattern — record both positions in the Merge Notes and let the user decide. Do not resolve it yourself and do not drop one side.
- **Be conservative with merging.** Only merge items that clearly address the same concern. When in doubt, keep them separate — impl-guide can group them into the same workstream later.
- **Proportionality.** If one report has 4 findings and the other has 30 proposals, the merged report will be dominated by one source. That's fine — reflect reality, don't balance artificially.

## NEXT STEP

Suggest to the user: `/impl-guide docs/audits/merged-review-v{N}.md` in a **new session** to generate the implementation plan from the merged report.
