# Operator findings — process wiring for open work

*claude-skills v5.3.2*

Operator decision captured as actionable findings (source: review conversation of 2026-08-03,
questions "czy open-threads nie powinien być podłączony w proces" and "czy otwarte gałęzie nie
powinny być grafowane, aby nie znikały").

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | session-wrap-up/SKILL.md | Nothing in the process runs `finding_guard.py open` unprompted: the derivation exists, every skill's Next-step text may suggest it, but no checkpoint is mandated, so open findings surface only when someone remembers to ask. A session can end with open work and no trace of it in the wrap-up. | Add a mandatory wrap-up step: when the working repository carries lifecycle artifacts (`docs/audits/` or `docs/impl-guides/` exist), run `finding_guard.py open --root .`, include the derived open set (count and exact `path#ID` refs) in the wrap-up summary and session context, and point to `/open-threads` when the count is non-zero. Pin the wiring with a contract test. |
| OP-02 | ⚠️ | open-threads/SKILL.md | Lifecycle artifacts that exist only on unmerged branches are invisible to every derivation: `check` and `open` read the working tree, so a branch that was never merged simply disappears from the graph. Measured on this repository on 2026-08-03: 54 unmerged `codex/*` branches and ~100 `worktree-agent-*` branches, several carrying `docs/audits/`/`docs/impl-guides/` commits absent from `main` (e.g. `codex/audit-f-integration-20260730`: 1 lifecycle commit; three `worktree-agent-*` branches: 6 lifecycle commits each). The 2026-08-02/03 lightweight pipeline itself lived unmerged on one branch for a day. | Add a branch sweep step to `open-threads`: for each named repository root, enumerate local branches not merged into the checked-out branch that change `docs/audits/` or `docs/impl-guides/` relative to it (`git branch --format` + `git log <current>..<branch> -- docs/audits docs/impl-guides`, NUL/`-z`-safe), and render them in the snapshot as a dedicated `## Unmerged lifecycle branches` section (branch, ahead count, lifecycle commits). Visibility only — no persisted state, no guard change. Pin the wiring with a contract test. |

## Boundary

Both findings are process wiring, not new machinery: the checker stays as is, no state is written,
and the branch sweep is a read-only enumeration rendered into an existing presentation artifact.

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `branch sweep measured at e85b9ad (54 codex/* + ~100 worktree-agent-* unmerged; lifecycle-doc commits present on several)`
- Next: `/impl-guide docs/audits/operator-findings-20260803-0908.md`
