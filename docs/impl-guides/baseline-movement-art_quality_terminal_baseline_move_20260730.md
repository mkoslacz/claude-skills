# Integration receipt — implementation baseline movement

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:** `run_quality_terminal_baseline_move_20260730` / `art_quality_terminal_baseline_move_20260730`
- **Operation:** `manual_hotfix`, attemptless — `attempt_ids` and `case_ids` are both empty
- **Heads:** `sha256:98a7c36c9ecf9eea5d52843e8fad5bdf2525fad91000e0fb6b096188b7c1f8e4` → `sha256:207e1cd280dc340acf887d0ea4942becb0891e1e749dfb90f67b9873851c2795`
- **Authority:** records only that code reached the implementation baseline. It is not an attempt, implementation, verification, release, or case closure.

## What moved

Commit `34616543cd8de54edf2c69c4ed6e24b1bbe0d0b2` formalized capability
`approach_digest` inputs across `impl-guide`, `start-impl`, the lineage
reference, and their contract tests. It changed seven tracked files and landed
outside an implementation round while resolving the current implementation
guide inputs.

The following documentation and ledger-input commits were also fast-forwarded
to local `main` before this run started. They are excluded from the snapshot by
the repository's recorded `docs/audits` and `docs/impl-guides` convention, so
they do not change this code head.

## Evidence

The canonical manifest
`.review-lineage/pending/run_quality_terminal_baseline_move_20260730.snapshot.json`
was taken for `repo_claude_skills` / `toolkit` and verified with
`verify-snapshot` at `sha256:207e1cd280dc340acf887d0ea4942becb0891e1e749dfb90f67b9873851c2795`.
It differs from the graph's single current ref set
`sha256:98a7c36c9ecf9eea5d52843e8fad5bdf2525fad91000e0fb6b096188b7c1f8e4`,
so this is an out-of-pipeline code movement rather than a stale request or an
identity movement.

The effective exclusion set is the immutable defaults plus the repository's
recorded exclusions for `.claude/settings.local.json`, `docs/audits`, and
`docs/impl-guides`. The receipt itself is therefore outside the audited tree.

## Boundary

No case, attempt, work state, evidence state, integration claim, release state,
or deployment claim is made. The movement permits fresh implementation
preflights only; each guide's actual work remains subject to its own attempts
and independent `/impl-verify`.
