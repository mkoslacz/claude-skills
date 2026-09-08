# plumbrule artifact root

The toolkit's own root. In a repository plumbrule newly enters, its review, planning, delivery and
verification artifacts are born here — `audits/`, `impl-guides/` — instead of beside the project's
own documentation in the bare `docs/`.

This repository predates the root and keeps its artifacts under `docs/audits/` and
`docs/impl-guides/`, because every committed lifecycle artifact is immutable. Both roots resolve to
the same identity, so nothing is rewritten.

`references/review-lifecycle.md` `## Artifact roots` is the contract; this file states no rule of
its own.
