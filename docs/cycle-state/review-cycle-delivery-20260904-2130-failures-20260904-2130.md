*plumbrule v12.0.1*

# Failure register — review-cycle delivery 20260904-2130

**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**What belongs here:** a guard failure observed reaching the loop — a check that passed while the
property it names did not hold. Each entry names the guard, the property it was meant to hold, the
reading that showed it silent, and the artifact or commit it was observed against.
**Record rules:** append-only; written at the moment of observation; complete or not written; empty
is a normal outcome, never a missing artifact. **Read back by the loop: no** — this is data only,
read by `session-learnings`' classification lens and by nothing that decides anything here.

| # | Guard | Property it was meant to hold | The reading that showed it silent | Observed against |
|---|---|---|---|---|
| F-01 | the orchestrator's own parked-delivery read at `O(0)` (`git branch --no-merged HEAD` refined by `R14/P7`) | that a branch whose unique commit introduces a path absent at `HEAD` is genuinely parked work | The first reading used `for f in $files` in zsh, which does not word-split an unquoted variable, so the whole newline-joined list was passed to `git cat-file -e "HEAD:$f"` as one path. Every file therefore read `ABSENT_AT_HEAD`, and the loop reported 14 branches as carrying unlanded work. The control that exposed it: `git cat-file -e HEAD:CLAUDE.md` returned exit 0 on its own. Re-read with `while IFS= read -r f`, **zero** files are absent at `HEAD`. | commit `fab9d73`, this cycle's `O(0)` observation |
| F-02 | the delegated-execution route in `references/runtime-execution.md` `## Delegated execution`, and the blocking precondition list in `docs/cycle-state/HANDOVER-20260904-2125.md` | that the only thing stopping a delegated Codex implementation round is the `read-only` sandbox pin in `.claude/settings.json` | Both artifacts name the grant as the blocker and neither names the runtime. Measured 2026-09-04 22:06 in the worktree `claude-skills-codex-r1` at `0f8dfd5`: `codex exec --cd . --sandbox workspace-write --json -` exited **1** with `{"type":"error","status":400,...,"message":"The 'gpt-6-astra' model requires a newer version of Codex. Please upgrade to the latest app or CLI and try again."}`. `~/.codex/config.toml` pins `model = "gpt-6-astra"`, `codex --version` is `codex-cli 0.151.0`, `npm view @openai/codex version` is `0.153.3`. Six alternative model names were probed under the **granted** `--sandbox read-only` prefix — `gpt-5.1-codex`, `gpt-5-codex`, `gpt-5.1`, `gpt-5`, `gpt-5.1-codex-max`, `gpt-6`, `gpt-6-astra-mini`, `codex-mini-latest` — and every one returned `is not supported when using Codex with a ChatGPT account`. So the account offers exactly one model and the installed CLI cannot reach it. **A round that had fixed the sandbox grant would still not have run.** | commit `0f8dfd5`, worktree `/Users/botmateusz/workspaces/claude/claude-skills-codex-r1` |
