# Artifact root resolution

This file is the single writer-side authority for choosing where a newly created
lifecycle artifact is saved. Reader identity, discovery, collision handling, and
explicit migration remain owned by `references/review-lifecycle.md` `## Artifact
roots` and `references/finding_guard.py`; a skill must not duplicate that reader
logic.

## Declared roots

| Layout | Artifact root | Audit directory | Implementation-guide directory |
|---|---|---|---|
| new | `docs/plumbrule/` | `docs/plumbrule/audits/` | `docs/plumbrule/impl-guides/` |
| legacy | `docs/` | `docs/audits/` | `docs/impl-guides/` |

## Resolve a save destination

Resolve the layout once, before allocating the first new lifecycle-artifact path
in an operation, and reuse that choice for every related report, guide, goal doc,
Scope directory, Handoff, and command:

| Existing lifecycle Markdown | Selected layout |
|---|---|
| none | `new` |
| new root only | `new` |
| legacy root only | `legacy` |
| both roots | `legacy` |

Join the new artifact's family and filename to the selected directory. Emit the
resulting literal repository-relative path; never persist a root placeholder.

Directory existence alone is not history: an empty legacy directory and
`docs/plumbrule/README.md` do not select `legacy`. Existing source and predecessor
paths remain byte-exact wherever they already occur; save resolution allocates new
paths and never rewrites, moves, copies, or implicitly migrates an artifact.

Leave artifacts in both roots in place. Readers discover both without preference
and refuse only a duplicate canonical identity, as the reader authority specifies.

Every skill that allocates a new lifecycle artifact resolves its destination here
before naming that artifact. Skills that only read, route, or edit an existing
artifact keep its exact path and use the reader authority instead; non-lifecycle
outputs such as `docs/learnings/`, `docs/context/`, and vault session notes are
outside this writer boundary.
