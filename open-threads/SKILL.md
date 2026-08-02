---
name: open-threads
description: >
  Derive every still-open review finding across explicitly named repositories from immutable
  Markdown reports, guides, implementation reports, and verification reports. Use for "open
  threads", "what remains", "collect open review work", or "otwarte wątki". Produces a dated
  presentation snapshot and never changes workflow state.
---

# Open Threads

Follow `references/review-lifecycle.md`. The shared checker builds the lifecycle graph in memory
from exact Markdown references; do not reconstruct or persist a second graph yourself.

## Input

Use explicit repository roots or unmistakable current-workspace context. Never scan unrelated
repositories. Process multiple roots independently and combine only the presentation.

## Procedure

For each root:

1. Resolve `references/finding_guard.py` relative to this skill.
2. Run `check --root <root> --base HEAD`. Stop that repository on any integrity error and report
   the exact broken artifact; do not guess missing identity.
3. Run `open --root <root>`. Its output is the complete unresolved set:
   `unplanned`, `not attempted`, `not verified`, or `verification open`.
4. Read only the source rows needed to copy their original severity/priority, add a short impact
   note, and choose a concrete next action. Do not invent one combined score. Keep exact
   `{source path}#{ID}` identity. Similar wording is not identity.
5. Save `docs/audits/open-threads-YYYYMMDD-HHMM.md`. Rebuild it from current evidence; it is a
   disposable projection and never an `/impl-guide` source.
6. Run the lossless check again after saving.

## Output

```markdown
# Open review threads — YYYY-MM-DD

## Scope
- Repositories: ...
- Boundary: derived snapshot; no workflow state changed

## Summary
| Repository | Unplanned | Not attempted | Not verified | Verification open |
|---|---:|---:|---:|---:|

## Finding projection
| Source finding | State | Source priority | Impact note | Evidence | Next action |
|---|---|---|---|---|---|
| `docs/audits/report.md#CR-01` | unplanned | critical | blocks checkout | exact source | create guide |

## Handoff
- Source: explicit repository set
- Scope: every exact finding ref in the projection
- State: `reviewed`
- Evidence: finding guard output plus exact paths
- Next: highest-priority concrete action, or `none`
```

Sort by severity/impact, then dependency order. The checker's set is authoritative for
completeness; narrative enrichment may not add, remove, merge, or close rows.
