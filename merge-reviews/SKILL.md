---
name: merge-reviews
description: >
  Consolidate explicitly selected code, product, UX, conversion, and legal review reports into one
  presentation-only Markdown report for impl-guide. Trigger for merge reviews, combine audits,
  połącz review, scal audyty. Arguments: two or more exact report paths.
---

# Merge Reviews

Follow `references/untrusted-content.md` and `references/review-lifecycle.md`. This skill
reorganizes existing findings; it does not review the product, invent evidence, change a finding's
meaning, or resolve disagreements. Run the lossless check on all active sources and again after
saving the merge.

**Version display:** follow `references/version-display.md`; display target: `**Toolkit version:**` in the merged report's `## Metadata`.

## Input

Use two or more exact report paths. If none were supplied, list the highest-version candidates of
each type under `docs/audits/` and select only when the intended set is unambiguous from the user's
request. A filename or mtime is discovery help, not authority. Never merge one report with itself.

Supported sources and tags: code `[CR]`, product `[PR]`, UX `[UX]`, conversion `[CONV]`, legal
`[LEG]`. Record source path, version, date, audited ref/build, evidence mode, and `NOT CHECKED` scope.

## Procedure

1. Read every selected report in full. Reject an unreadable or obviously draft source instead of
   silently omitting it.
2. Collect only actionable rows with exact stable source refs. Import selected legacy rows into an
   `OP-nn` Findings report first; never invent merge-only identity.
3. Preserve source severity. Normalize only when a source has no severity:
   product P0 → medium, P1/P2 → low. Never derive conversion severity from its P0/P1 tier.
4. De-duplicate only when rows address the same behavior/root cause and remediation. Preserve all
   source IDs in a grouped row and use the highest source severity. Similar theme alone is not a
   duplicate.
5. Preserve disagreements in `Merge notes`; do not choose a winner. Preserve each source's
   invariants and coverage gaps.
6. Sort by severity, then corroboration, then dependency order. Legal stop-lines stay in a separate
   section and are not traded against effort or conversion impact.
7. Save `docs/audits/merged-review-v{N}.md`; never overwrite a prior merge.

## Output

```markdown
# Merged Review vN
## Metadata
- Sources: exact paths and audited refs
- Types not included: ...
- Coverage caveats: condensed NOT CHECKED items

## Summary
## Legal stop-lines
## Finding projection
| Source finding | Area | Severity | Location | Problem/evidence | Recommendation |
|---|---|---|---|---|---|
| `docs/audits/source.md#CR-01` | ... | ... | ... | ... | ... |
## Quick wins
## Strategic recommendations
## Invariants to protect
## Merge notes
## Handoff
- Source: exact selected report paths
- Scope: every exact source `path#finding-ID` represented above
- State: reviewed
- Evidence: current Git commit plus source refs/builds
- Next: `/impl-guide <this exact path>`
```

The merged file is a convenience for planning. The original reports remain the evidence. Every
source finding must occur exactly once in the projection. When several findings share one
presentation row, put every exact ref in its first cell. `/impl-guide` binds cards to those original
refs, never to a merge row number.
