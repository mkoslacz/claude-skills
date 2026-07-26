---
name: merge-reviews
description: >
  Consolidates explicitly selected, finalized V4 review receipts — code, product,
  UX and conversion — into a presentation-only merged report ready for impl-guide.
  File discovery may suggest candidates but never selects lineage authority. Invoke when
  the user says: "merge reviews", "merge audits", "combine reviews", "unified
  review", "polacz review", "polacz audyty", "scal review", "scal audyty".
  Optional argument: explicit report paths plus their detached V4 source receipts.
  Saves to docs/audits/.
---

# Merge Reviews

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path → parent dir → `version.txt`). Include `**Toolkit version:** {version}` in the report metadata. If version.txt is missing, skip silently.

Combine explicitly named, finalized review receipts into one consolidated report
that `/impl-guide` can consume as a traceable multi-source input.

## WHY THIS SKILL EXISTS

The merged report groups corroborating findings for a human and planner. It is
not a new review: it never opens, relates, merges, closes, or otherwise changes
a canonical case. One merged row may deliberately retain several case IDs.

## INPUT

For a V4 continuation, require an explicit detached receipt for every source:

```json
{
  "artifact_id": "artifact_code_review_20260726",
  "artifact_digest": "sha256:...",
  "source_run_id": "run_code_review_20260726",
  "source_ref_set": [{"repo_id": "...", "component": "...", "head": "...", "tree": "...", "content_digest": "..."}]
}
```

The merge request also names one exact `project_id` / `project_key`, expected
single graph frontier, output merge run/artifact IDs, canonical `source_ref_set`,
and a row-to-source-observation mapping. At least two sources are required.

A directory listing may show candidate reports by these patterns:

| Report | Filename pattern | Tag |
|--------|------------------|-----|
| Code review | `code-review-report-v{N}.md` | `[CR]` |
| Product review | `product-review-report-v{N}.md` | `[PR]` |
| UX review | `ux-review-report-v{N}.md` | `[UX]` |
| Conversion review | `conversion-review-report-v{N}.md` | `[CONV]` |

This is **discovery only**. Never select a candidate because it has the highest
version, newest timestamp, filename, branch, search ranking, or `latest`
label. If the user has not supplied unambiguous receipt identities, display the
candidates and stop.

The local report paths are used only to read source text and verify final bytes;
they are never persisted as graph authority. A conversion/UX review with no
verified local snapshot or independent build identity is `SOURCE_UNAVAILABLE`:
keep it human-readable, but do not put it in a V4 merge or plan.

## PROCEDURE

### Step 1: Discover candidates, then bind exact sources

1. List files in `docs/audits/` only to show possible candidates.
2. Require an explicit detached V4 receipt for each chosen source, including
   artifact ID/digest, producing run ID, and the complete source ref set.
3. Require at least two sources. If any candidate lacks a receipt, source
   snapshot/build identity, or exact compatible ref set, stop with its reason.
4. Build the merge request with every chosen source and an exact expected graph
   head. Do not invent a root event or substitute a graphless bootstrap guide.
5. Run `python3 references/lineage-v4.py resolve --root . --request merge-preflight.json`
   where `flow` is `merge-reviews`, then run `... lint --root .`. Continue only
   if both are `complete`.
   A recognized pre-hardening V4 integration-proof failure is not a missing
   source receipt: neither merge nor this skill may repair it. Preserve the old
   graph and use the dedicated read-only legacy bootstrap preflight in
   `references/lineage-v4.md`; after an explicit archive → fresh-root cutover,
   rerun individual source reviews and merge only their new explicit receipts.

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

### Step 4: Group presentation rows; do not mutate cases

Presentation grouping applies across ALL items collected in Step 3, regardless
of source report. It is not a case-identity operation.

For each item, check whether an item from another report targets the same area, file, or concern:
- **Same area + same file/feature** = one presentation row may contain both
  source observations. Keep the higher severity and combine descriptions, but
  preserve every canonical case ID in that row.
- **Same area, different files** = keep separate rows (they are independent work).
- **No certain overlap** = keep separate rows. An uncertain overlap is an
  ambiguity to document, never permission to delete, relate, retitle, or close
  a case.

**Honour the markers the source reports already produced.** ux-review marks a finding `[also CR-{n}]` when it found a code-review root cause independently; conversion-review marks purchase-path accessibility rows as EAA re-prioritisations of a ux-review finding. They are evidence for a presentation group, not automatic `case_related` events.

**Expected overlap zones**, checked explicitly rather than hoped for: attention and space (ux 1 ↔ conv 10), forms and validation (ux 6 ↔ conv 19), non-ideal states (ux 8 ↔ conv 8), loading and perceived speed (ux 9 ↔ conv 9), microcopy and localisation (ux 14 ↔ conv 20), accessibility (ux 13 ↔ conv 23), onboarding and first run (ux 18 ↔ product 9).

Tag each item with its source: `[CR]`, `[PR]`, `[UX]`, `[CONV]`, joined with `+` for grouped rows (`[UX+CONV]`, `[CR+PR]`). Build `presentation_rows` so every selected source observation occurs exactly once. A source with zero observations is allowed; otherwise missing or duplicated observations block ingress.

**Note:** Grouped items always go into the Unified Findings table — not into Quick Wins or Strategic Recommendations. Those sections contain only non-grouped items from their respective source reports.

### Step 5: Sort and prioritize

Sort the unified findings:
1. By severity: critical -> medium -> low
2. Within same severity: grouped rows first (corroboration is stronger evidence), then by area number

Legal findings from a conversion review keep their own section above the table, as in the source report. They are never traded off against anything and never re-sorted by severity.

### Step 6: Compose the merged report

Use the output format below. The report must be compatible with what `/impl-guide` expects — a findings table with Area, Severity, Location, Problem, Recommendation columns.

### Step 7: Finalize, ingress, and retain the detached receipt

1. Determine an unused output filename (a versioned name is only a locator, never authority) and finalize the Markdown bytes before hashing.
2. Run:

   ```text
   python3 references/lineage-v4.py ingest-merged-review \
     --root . --request merge-request.json \
     --artifact-file docs/audits/merged-review-vN.md
   ```

3. The command appends exactly one atomic `review_merged` event or appends nothing. Retain its detached receipt: merge run/artifact IDs, output digest, full raw source set, presentation projection, event ID/digest, and graph heads.
4. Run `python3 references/lineage-v4.py lint --root .` and `verify-artifact` on the final merged bytes. A mismatch, stale frontier, unavailable source, or parallel graph head is blocked; do not retry by selecting another file.
5. Display the report and receipt. It proves a local merge presentation only; it proves no implementation, verification, integration, deployment, or live outcome.

---

## OUTPUT FORMAT

```markdown
# Merged Review — v{N}

## Audit metadata
- **Date:** {now}
- **Branch:** {current branch}
- **Commit:** {current HEAD}
- **Source receipts:** {one line per source: artifact ID/digest, producing run ID, exact ref set; name the review types not present}
- **Merge receipt:** pending detached ingress receipt — do not add a digest/frontier to these bytes after finalization
- **Coverage caveats:** {the NOT CHECKED lists from any ux/conversion report, condensed — what no review examined}
- **Toolkit version:** {version from version.txt}

## Summary

{2-4 sentences: what each source found in its own terms — technical health, feature health, experience health, revenue leakage. End with the merge outcome: N total items, M merged from overlapping concerns.}

## Legal must-fix

{Only when a conversion review was merged and it had legal findings. Reproduce its block verbatim — instrument, reach, markets, location. Never re-severitized, never traded off.}

## Unified Findings

| # | Source | ID | Canonical case IDs | Area | Severity | Location | Problem | Recommendation |
|---|--------|----|--------------------|------|----------|----------|---------|----------------|
| 1 | [UX+CONV] | UX-03 / CONV-11 | case_... / case_... | ... | critical | ... | ... | ... |
| 2 | [CR] | — | case_... | ... | medium | ... | ... | ... |
| 3 | [PR] | — | case_... | ... | low | ... | ... | ... |

{The `ID` column carries the source report's stable identifier where it has one (`UX-nn`, `CONV-nn`). `Canonical case IDs` is mandatory and may contain several IDs: grouping is presentation-only, so `/impl-guide` expands it into one explicit card scope per case (or a shared workstream with all of them), never a synthetic case.}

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

{Document every presentation-group decision: exact source observations/case IDs, why they are shown together, and every uncertain overlap kept separate. Do not claim a case relation or closure.}

## Suggested CLAUDE.md Updates

{Union of both reports' suggestions, de-duplicated.}

## Suggested Memory Updates

{Union of both reports' suggestions, de-duplicated.}
```

---

## GUIDELINES

- **Don't invent findings.** Only include items that exist in the source reports. The merge is a consolidation, not a new analysis.
- **Preserve traceability.** The `Source` and `Canonical case IDs` columns plus `[CR]`/`[PR]`/`[CR+PR]` tags let impl-guide trace every card back to its exact observation.
- **Severity is the max.** When merging two items, take the higher severity. A product P0 proposal that overlaps with a low-severity code finding becomes medium (or whatever the P0 maps to).
- **Never re-derive a severity a source report already computed.** ux-review and conversion-review both publish a `Severity` column that their own ordering rules produced. Re-deriving it from a tier, a tag or your own judgement silently overrides their reasoning — only product-review priorities need mapping, because they are the one source with no severity of its own.
- **A merge is not a review.** It must not emit `case_opened`, `case_related`, observations, attempts, integrations, or verification. Where reports disagree, record both positions in Merge Notes and let the user decide.
- **Be conservative with grouping.** Only group items that clearly address the same concern. When in doubt, keep them separate — impl-guide can group workstreams later without changing case state.
- **Proportionality.** If one report has 4 findings and the other has 30 proposals, the merged report will be dominated by one source. That's fine — reflect reality, don't balance artificially.

## NEXT STEP

Pass `/impl-guide` the merged artifact receipt **and its complete raw source receipt set**. It must preflight the exact graph frontier before creating a guide; never call `/start-impl` with a graphless bootstrap guide or infer a source from a filename.
