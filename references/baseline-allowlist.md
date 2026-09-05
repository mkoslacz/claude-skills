# Baseline Allowlist — Tier 1+2+3

Non-destructive commands that every project benefits from having pre-allowed. Grouped by safety tier. All are safe for daily-driver environments.

## Tier 1 — Read-only (zero side effects)

```
"Bash(git status*)",
"Bash(git diff*)",
"Bash(git log*)",
"Bash(wc -l*)",
"Bash(ls *)",
"Bash(which *)",
"Bash(cat *)",
"Bash(head *)",
"Bash(tail *)",
"Bash(find . -name*)",
"Bash(find . -type*)",
"Bash(grep *)",
"Bash(sed -n*)",
"Bash(pwd)",
"Bash(ps *)",
"Bash(cmp *)",
"Bash(gh run list*)",
"Bash(gh run view*)"
```

**Notes:** `sed -n*` allows only print mode — `sed -i` (in-place edit) is intentionally not covered. `cat *` technically matches `cat > file` but Claude uses the Write tool for file creation, not shell redirection. `find` is narrowed to `-name`/`-type` queries rather than a bare `find *`, which admits `-exec`/`-delete` — arbitrary execution or deletion under a prefix approved as a read-only helper. `gh` is narrowed to `run list`/`run view`: a bare `gh api*` or `gh *` would admit `-X DELETE` and every other mutation the GitHub API offers under a prefix approved for reading CI status.

## Tier 2 — Build/test (CPU cost, no file mutations)

Stack-detect and include only what exists in the project:

**Node/npm:**
```
"Bash(npm run test*)",
"Bash(npm run lint*)",
"Bash(npm run build*)",
"Bash(npm run dev*)",
"Bash(npm run ci*)",
"Bash(npm audit*)",
"Bash(node --version*)",
"Bash(npm --version*)"
```

**Python:**
```
"Bash(python -m pytest*)",
"Bash(python -m mypy*)",
"Bash(mypy*)",
"Bash(ruff check*)",
"Bash(python --version*)",
"Bash(python3 -m coverage*)"
```

**Go:**
```
"Bash(go test*)",
"Bash(go vet*)",
"Bash(go build*)",
"Bash(golangci-lint*)",
"Bash(go version*)"
```

**Rust:**
```
"Bash(cargo test*)",
"Bash(cargo clippy*)",
"Bash(cargo build*)",
"Bash(cargo --version*)"
```

**Shell:**
```
"Bash(shellcheck*)"
```

## Tier 3 — Local state changes (reversible)

```
"Bash(git add*)",
"Bash(git commit*)",
"Bash(git stash push*)",
"Bash(git stash list*)",
"Bash(git stash show*)",
"Bash(git stash pop*)",
"Bash(git branch*)",
"Bash(git worktree*)",
"Bash(git tag*)",
"Bash(mkdir *)",
"Bash(ruff format*)"
```

**Notes:** `git stash*` is narrowed to `push`/`list`/`show`/`pop` — `cp *` and `cd *` are dropped
entirely: the tools this allowlist serves use absolute paths, and Bash already persists cwd across
commands, so neither earns the breadth of an arbitrary-overwrite (`cp`) or arbitrary-directory-change
(`cd`) standing grant.

## NOT included (require per-project user approval)

These are intentionally excluded — never add them by default:
- `git push*` — visible to others
- `git merge*` — modifies history
- `git checkout*` — `checkout .` destroys work
- `git reset*` — destructive
- `git clean*` — destructive
- `git stash drop*` — discard stashed work with no reflog entry a normal recovery reaches, the
  same criterion `git checkout*`/`git clean*` are excluded on above
- `git stash clear*` — discard stashed work with no reflog entry a normal recovery reaches, the
  same criterion `git checkout*`/`git clean*` are excluded on above
- `rm -rf*` — destructive
- `cp *` — arbitrary overwrite of any user-writable file, including this settings file itself
- `cd *` — the tools here use absolute paths; Bash already persists cwd
- `find *` (bare) — `-exec`/`-delete` make it arbitrary execution or deletion; only the narrower
  `find . -name*` / `find . -type*` shapes above are pre-allowed
- `npm version*` — creates commits + tags
- `chmod *` — arbitrary permission change, including making a file executable
- `chown *` — arbitrary ownership change
- `mv *` — arbitrary move or overwrite, the same breadth `cp *` is excluded on above
- `codex exec --dangerously-bypass-approvals-and-sandbox*` — skips every approval and runs
  model-generated commands unsandboxed; refused wherever the flag appears in an argv, not only
  directly after `exec`, enforced by
  `AllowlistContractTests.test_active_and_documented_allowlists_reject_the_delegated_bypass_flag`
- `codex exec --sandbox danger-full-access*` — the delegated executor's widest sandbox, and
  the posture the operator's own `~/.codex/config.toml` already sets, so refusing only
  `--dangerously-bypass-approvals-and-sandbox` above leaves it reachable. A delegated grant
  pins one exact sandbox value per task class — `--sandbox read-only` for a question or a probe,
  `--sandbox workspace-write` for artifact-producing execution, one grant per value in this
  repository's own `.claude/settings.json`; a launch omitting the value its class pins falls
  outside every granted prefix and prompts
- A delegated grant also pins the resolved model literally before `--sandbox`; no model wildcard
  is granted. Its sandbox value stays the last token before the trailing `*`. The invocation adds
  explicit `-c model_reasoning_effort=<resolved effort>` after that prefix. These repository-owned
  grants stay out of this portable template; `references/runtime-execution.md` owns resolution
  and the mandatory version/model preflight.
- `python3 tools/probe_runner.py*` — mutates tracked files by design; excluded from every tier
  (a wrapper or absolute-path spelling too), enforced by
  `AllowlistContractTests.test_active_agent_permission_files_reject_direct_probe_runner_approvals`

## How to apply

1. Read `.claude/settings.json` (create if missing).
2. Add all Tier 1 entries.
3. Detect project stack (package.json → Node, pyproject.toml → Python, go.mod → Go, Cargo.toml → Rust). Add matching Tier 2 entries.
4. Add all Tier 3 entries.
5. Scan `package.json` scripts (or equivalent) for additional project-specific commands (e.g., `npm run perf:budget`, `npm run release:check`). Add those too.
6. Merge with existing entries — never remove what's already there.
7. Show the user the full proposed list and ask for confirmation before writing.
