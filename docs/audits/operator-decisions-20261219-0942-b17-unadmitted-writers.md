# Operator decisions — B-17 round 1 writers recovered as unadmitted committed intervals

**Generated:** 2026-12-19 09:42:00
**Source:** Mateusz's answer in this Claude Code Review Cycle session on 2026-12-19 to the operator gate raised after the round 1 verifier stopped before admission (no writer captures existed because both writers ran as Claude Agent-tool subagents outside `wave_driver.py`): "Zatwierdź --unadmitted (Recommended)" — recover both writers with `round_evidence.py capture --unadmitted`, record tier, model, effort and cost as `unknown` in a superseding implementation report, then launch a fresh independent verifier; the round stays 1 of 5.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-b17`, branch `claude/b17-guardian-wait-chain-shape-and-progress-20261219`, head `92f64cbdd0b18f7a25f8395e64fc058217a4e5b7`

## Decisions

| Decision | Guide | Cards | Commits | Reason | Operator | Status |
|---|---|---|---|---|---|---|
| B17-UW-1 | `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md` | IMPL-1, IMPL-2 | 194f6911f0df3212228b623dd9ca83d08f73bfcf, f0637f3f9e760a0d1aa15c465d04c36c4b797251 | Agent 1 of guide execution wave 1 ran in a runtime-provided isolated worktree and committed these two first-parent commits through `--commit-index`; no `round_evidence.py capture` was taken, so its interval is recovered from the commits | Mateusz, in the Review Cycle session | approved |
| B17-UW-2 | `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md` | IMPL-3 | 8204346409a614dfd11488bccfe6768faf454aee | Agent 2 of guide execution wave 1 committed `0fe2f3d350a49aa8faa94567c622c50ba5e59573` in its isolated worktree; the orchestrator re-committed those exact bytes on the branch as this first-parent commit; no capture was taken | Mateusz, in the Review Cycle session | approved |

## Handoff
- Source: operator answer to the B-17 round 1 capture gate
- Scope: `docs/audits/operator-decisions-20261219-0942-b17-unadmitted-writers.md#B17-UW-1`, `docs/audits/operator-decisions-20261219-0942-b17-unadmitted-writers.md#B17-UW-2`
- State: `reviewed`
- Evidence: `92f64cbdd0b18f7a25f8395e64fc058217a4e5b7`
- Next: `python3 tools/round_evidence.py capture --root . --expected-base de322ee031ba2faad7a93442b18c244c7571ab66 --agent "Agent 1" --runtime claude-code --unadmitted docs/audits/operator-decisions-20261219-0942-b17-unadmitted-writers.md#B17-UW-1`
