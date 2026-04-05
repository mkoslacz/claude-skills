---
name: merge-reviews
description: >
  Merges the latest code review and product review reports into a single
  consolidated report ready for impl-guide. One merged report = one impl-guide
  = one start-impl run. Invoke when the user says: "merge reviews", "merge
  audits", "combine reviews", "unified review", "polacz review", "polacz
  audyty", "scal review", "scal audyty".
  Saves to docs/audits/.
---

# Merge Reviews

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path → parent dir → `version.txt`). Include `**Toolkit version:** {version}` in the report metadata. If version.txt is missing, skip silently.

Combine the latest code review report and product review report from `docs/audits/` into a single consolidated report that `/impl-guide` can consume as one input.

## WHY THIS SKILL EXISTS

Without it, two review reports require two separate `/impl-guide` runs and two `/start-impl` executions. This skill produces one merged report so the entire pipeline runs once: merge-reviews -> impl-guide -> start-impl -> impl-verify.

## INPUT

No arguments required. The skill auto-detects the latest versioned reports:
- `docs/audits/code-review-report-v{N}.md` (highest N)
- `docs/audits/product-review-report-v{N}.md` (highest N)

If only one report type exists, tell the user and suggest running the missing review first.

Optional argument: explicit paths to two reports (overrides auto-detection).

## PROCEDURE

### Step 1: Find the latest reports

1. List files in `docs/audits/`.
2. Find the highest-versioned `code-review-report-v{N}.md`.
3. Find the highest-versioned `product-review-report-v{N}.md`.
4. If either is missing — stop and tell the user which review to run first.

### Step 2: Read both reports and context

1. Read the code review report in full.
2. Read the product review report in full.
3. Note the audit metadata from each (date, branch, commit, reviewer).
4. Read memory context — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories that could influence severity mapping or de-duplication decisions (e.g., user priorities, what they consider critical).

### Step 2b: Map product review severities

Before collecting items, map product review priorities to the merged severity scale:

| Product review priority | Mapped severity |
|------------------------|-----------------|
| P0 | ⚠️ med. |
| P1 | 💡 low |
| P2 | 💡 low |

Critical (❌) is reserved for code review findings with actual bugs or security issues.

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

### Step 4: De-duplicate and merge

De-duplication applies across ALL items collected in Step 3, regardless of their original section.

For each finding/proposal, check if another item from the other report targets the same area, file, or concern:
- **Same area + same file/feature** = merge into one item. Keep the higher severity. Combine descriptions — code review provides the technical detail, product review provides the user-facing rationale.
- **Same area, different files** = keep as separate items (they're independent work).
- **No overlap** = keep as-is.

Tag each item with its source: `[CR]` for code review, `[PR]` for product review, `[CR+PR]` for merged items.

**Note:** Merged items (from de-duplication) always go into the Unified Findings table — not into Quick Wins or Strategic Recommendations. Those sections contain only non-duplicated items from their respective source reports.

### Step 5: Sort and prioritize

Sort the unified findings:
1. By severity: critical -> medium -> low
2. Within same severity: merged items (`[CR+PR]`) first (they have both technical and product justification), then by area number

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
- **Sources:**
  - Code review: `{code-review-filename}` ({date})
  - Product review: `{product-review-filename}` ({date})
- **Toolkit version:** {version from version.txt}

## Summary

{2-4 sentences: what the code review found (technical health) + what the product review found (feature health). End with the merge outcome: N total items, M merged from overlapping concerns.}

## Unified Findings

| # | Source | Area | Severity | Location | Problem | Recommendation |
|---|--------|------|----------|----------|---------|----------------|
| 1 | [CR+PR] | ... | ... | ... | ... | ... |
| 2 | [CR] | ... | ... | ... | ... | ... |
| 3 | [PR] | ... | ... | ... | ... | ... |

## Quick Wins

{Merged list from both reports, de-duplicated. Each item tagged [CR] or [PR].}

## Strategic Recommendations

{From code review Strategic Recommendations + product review Phase 2-3 roadmap items. De-duplicated.}

## Technical Debt

{From code review Technical Debt section, if any.}

## Product Risks

{From product review Product Risks section, if any.}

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
- **Be conservative with merging.** Only merge items that clearly address the same concern. When in doubt, keep them separate — impl-guide can group them into the same workstream later.
- **Proportionality.** If one report has 4 findings and the other has 30 proposals, the merged report will be dominated by one source. That's fine — reflect reality, don't balance artificially.

## NEXT STEP

Suggest to the user: `/impl-guide docs/audits/merged-review-v{N}.md` in a **new session** to generate the implementation plan from the merged report.
