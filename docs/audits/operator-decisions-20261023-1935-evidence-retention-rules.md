# Operator decisions — 16.7.0 cycle: evidence retention rules taken at authoring

**Generated:** 2026-10-23 19:35:00
**Source:** operator instruction in session, 2026-10-23 (Mateusz): "Dodaj jeszcze do tego cyklu dodanie obsługi czyszczenia dowodow katalog: ~/.local/share/plumbrule/delivery-evidence miało już 36gb"; standing instruction "nie pytaj tylko działaj"; the conflicts C-01..C-03 of `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`, resolved at authoring by its judgment owner on the recommended option
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `28fb005f`

## Context

Root 2 of this cycle (`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`) was authored with three choices its requested outcome could not settle by itself. Each took the recommended option under the standing instruction; this register records them before the guide plans the cards, so the writers receive them as approved criteria.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-69 | May the cleanup remove a checkout inside a run that a committed artifact cites? | yes, a clean, reachable, unlocked checkout in a closed, idle run, unless a citation names that checkout | A citation keeps the cited run's evidence files. A Git checkout below a closed run with no open handle is pruned when it has no tracked change, no untracked non-ignored file, is not a locked or unregistered worktree, and every commit it holds is reachable from a ref of its source repository, unless a citation names the checkout's own path. The removal record keeps its head commit and source repository so it can be re-created. Reason: 39 of the 78 deleted runs, 96.2% of the bytes, are cited by this repository's committed artifacts alone; whole-run pruning would free at most 3.8%. | Mateusz (standing instruction "nie pytaj tylko działaj"; recommended option taken at authoring) | approved |
| G-70 | When is a run finished? | when every top-level `STATE.md` or `RESUME*.md` of the run carries the exact line `Evidence status: closed`; a run with no state file is kept | No age threshold: elapsed time never makes a run prunable. | Mateusz (standing instruction; recommended option taken at authoring) | approved |
| G-71 | Where does a citation come from? | each `--repo` repository's HEAD tree and working tree (untracked included, ignored excluded), plus the top-level files of every run that is not closed | A citation of the evidence root itself names no run; this rule is what keeps a frozen repro clone an active cycle names from another run. | Mateusz (standing instruction; recommended option taken at authoring) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-69 to G-71 are approved criteria for the cards planning root 2
- State: `reviewed`
- Evidence: `28fb005f`; the root 2 report's `## Conflicts`
- Next: `/impl-guide docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md low --goal`, with `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md` as the second root
