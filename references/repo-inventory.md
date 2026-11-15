# One-time repository inventory

## Trigger

Before allocating any artifact, the cycle entry runs `/learn-project --inventory` exactly when `references/artifact-roots.md` resolves `none`—no `*.md` exists under `docs/audits/`, `docs/impl-guides/`, `docs/plumbrule/audits/`, or `docs/plumbrule/impl-guides/`—and `docs/plumbrule/repo-conventions.md` does not exist. If the inventory already exists, cite it and never rewrite it. A repository with toolkit history gets no inventory from a cycle; the operator may run this mode there on request.

## Records

Use Phases 1b and 1e only. Follow `references/discovery-record.md`'s evidence rules: record four rows, each with one exact opened `path:line` location:

- Declared dependencies from every dependency manifest, with the capability each provides.
- Framework components and libraries in use, with the capability each provides.
- A role-suffix census by kind, counting each suffix across the repository and recording a diverging module as a divergence, never as the rule.
- The locations of shared helpers, enums, and value sets, with example symbols.

Read dependency manifests, lock files, and repository-wide grep counts, not a representative sample of source files. Take the sequential path at any repository size; do not launch a slice agent.

## Output

Write one toolkit-owned file: `docs/plumbrule/repo-conventions.md`, headed with the reconnaissance commit. Never write the team's `CLAUDE.md`, `docs/context/`, or `.claude/settings.json`; this is not a lifecycle artifact and has no `## Findings` or `## Handoff` section. Commit it alone before the cycle's first lifecycle artifact because the staged-role gate classifies it as documentation. When the inventory exists, every guide cites it in the triage notes under Step 2 of `impl-guide/SKILL.md`.
