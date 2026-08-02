---
name: open-threads
description: >
  Derive still-open review work across explicitly named repositories from Markdown audit,
  implementation-guide, implementation-report, and verification files. Use for "open threads",
  "what remains", "collect open review work", or "otwarte wątki". Produces a dated snapshot;
  it never changes source reports or workflow state.
---

# Open Threads

Read `references/review-lifecycle.md`. This skill is a read-mostly operational view over text
artifacts. It does not create cases, ingest rows, close findings, or infer resolution from silence.

## Input

Require explicit repository roots from the user or unmistakable current-workspace context. Do not
scan unrelated repositories. If several roots were named, process them independently and combine
only the presentation.

## Procedure

For each root:

1. Read `CLAUDE.md` or `AGENTS.md` and inventory Markdown files under `docs/audits/` and
   `docs/impl-guides/`. Exclude `docs/archive/`, generated/vendor directories, and artifacts
   whose `## Handoff` lacks any of Source, Scope, State, Evidence, or Next unless the user names
   them explicitly.
2. Parse stable finding and card IDs plus exact links in `Source`, metadata, and `## Handoff`.
   Prefer explicit paths. Git log and file time may help order candidates but never prove identity.
3. Build these buckets:
   - **Unplanned findings** — actionable finding IDs not referenced by any guide.
   - **Planned, not attempted** — guide cards absent from implementation reports.
   - **Implemented, not independently verified** — implementation evidence exists but no matching
     verification outcome exists.
   - **Partial / failed / blocked** — the latest explicit outcome says so.
   - **Unreadable / ambiguous** — conflicting IDs, missing files, or prose with no stable ID.
4. A `verified` outcome closes only the exact linked card/finding at its stated ref. A later review
   that says `not observed` does not close it. A missing row never closes it.
5. Deduplicate by exact `{source path}#{ID}`. Similar wording is not identity; show suspected
   duplicates as a note instead of merging them.
6. Write `docs/audits/open-threads-YYYYMMDD.md`. Rebuild the file from current evidence on every
   run; it is a disposable snapshot and must not be used as an `/impl-guide` source.

## Output

```markdown
# Open review threads — YYYY-MM-DD

## Scope
- Repositories: ...
- Evidence window: ...
- Boundary: derived Markdown snapshot; no workflow state changed

## Summary
| Repository | Unplanned | Not attempted | Not verified | Partial/failed/blocked | Ambiguous |
|---|---:|---:|---:|---:|---:|

## Action queue
| Priority | Repository | Class | Source ID | Evidence | Next action |
|---|---|---|---|---|---|

## Ambiguities
| Repository | Candidate | Problem | What would settle it |
|---|---|---|---|

## Handoff
- Source: explicit repository set
- Scope: IDs listed above
- State: reviewed
- Evidence: exact paths and commits where available
- Next: highest-priority concrete action, or none
```

Sort the action queue by severity/impact, then by dependency order. Keep it operational: one row per
real unit of work, exact evidence, no lifecycle essay.
