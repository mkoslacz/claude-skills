# Operator decisions — Package B-8: the executor act for this session's invocation

**Generated:** 2026-12-09 22:20:00
**Source:** Mateusz's directives in the coordinating session on 2026-12-09, quoted verbatim: "tak, rob operator guide, jak bedzie release b-7 puszczamy z delegacja do luny to sprawdzimy od razu"; "tak, wlacz p3 i czekamy na 82"; and "tak", confirming the launch of `plumbrule-b8` with Codex Luna `economy+standard` delegation. This session's launch prompt carries all three and instructs recording this act before planning.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-b8`, branch `claude/b8-luna-sandbox-and-cycle-fixes-20261209`, head `587f97deb8ad2baafd51672c4635c5210c56c5fd`

## Context

Package B-8 (`docs/audits/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes.md`, OP-01..OP-07) is delivered by this session's Review Cycle invocation, `claude-code:795bbf36-1405-43f3-bbff-e11825158c9d` (observed `CLAUDE_CODE_SESSION_ID`). The last recorded executor act, `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`, binds another session's invocation, and a launch record under an earlier session's act is refused (`EXECUTOR_INVOCATION_MISMATCH: a new cycle invocation needs a new operator act`). X-11 is that new act, for this invocation only. Delegated waves run through the `v16.12.82` two-stage direct runner (`wave_driver.py prepare` → `workflow_codex.py run-wave --run-dir <run_dir>` as a background shell command → the rendered `integrator`/`fix` Workflow script). `high`-tier cards, integration, report signing, independent verification and outcome measurement stay with Claude, under `references/runtime-execution.md`'s `### Delegated capability floor`.

## Executor act

| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |
|---|---|---|---|---|---|---|
| X-11 | claude-code:795bbf36-1405-43f3-bbff-e11825158c9d | codex | economy+standard | Mateusz, 2026-12-09: "tak, rob operator guide, jak bedzie release b-7 puszczamy z delegacja do luny to sprawdzimy od razu", "tak, wlacz p3 i czekamy na 82" and "tak", confirming the Package B-8 launch with Codex Luna delegation. Economy and standard implementation cards in this session run on Codex Luna (`gpt-6-luna`, the newest Luna release the live catalogue offers) at the effort their tier calibrates to, through the `v16.12.82` direct `workflow_codex.py run-wave` runner. `high` cards stay with Claude, and protected roles stay under the delegated capability floor | Mateusz | approved |

## Handoff
- Source: `Mateusz's 2026-12-09 directives quoted above`
- Scope: none — this register decides no finding; X-11 governs the guide execution of every card this session delegates
- State: `reviewed`
- Evidence: `587f97deb8ad2baafd51672c4635c5210c56c5fd`
- Next: `wave_driver.py prepare <guide> <wave> <head> --executor-choice docs/audits/operator-decisions-20261209-2220-b8-codex-delegation.md#X-11 --cycle-invocation claude-code:795bbf36-1405-43f3-bbff-e11825158c9d --orchestrator-runtime claude-code`
