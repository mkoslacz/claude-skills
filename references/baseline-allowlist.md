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
"Bash(find *)",
"Bash(grep *)",
"Bash(sed -n*)",
"Bash(pwd)",
"Bash(uptime)",
"Bash(date *)",
"Bash(du -sh*)",
"Bash(df -h*)",
"Bash(git rev-list*)",
"Bash(git ls-files*)",
"Bash(git remote -v*)",
"Bash(git check-ignore*)",
"Bash(git cherry*)",
"Bash(git merge-base*)"
```

**Notes:** `sed -n*` allows only print mode — `sed -i` (in-place edit) is intentionally not covered. `cat *` technically matches `cat > file` but Claude uses the Write tool for file creation, not shell redirection.

`git remote -v*` is pinned to `-v` on purpose: it inspects, while a bare `git remote*` would also match `add`, `set-url` and `remove`. It earns its place — a session that asserted "this repository has no remote" in three chained artifacts, without ever running it, shipped that false reason into an immutable registered document.

`uptime` belongs here for the same reason as `date`: any timing number needs the machine load recorded next to it, or it is not a measurement.

`git cherry*` and `git merge-base*` are both read-only and both answer questions an agent asks constantly, but they answer **different** ones — and using the wrong one is a documented failure here. `git merge-base --is-ancestor` asks *is this commit on that branch*; `git cherry` asks *did this work land*. Under a cherry-pick protocol the first returns "no" for perfectly merged work, because cherry-pick mints a new hash. Allowlisting both together is deliberate: the fix for the misuse is having the right command to hand.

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
"Bash(python3 -m unittest*)",
"Bash(python -m mypy*)",
"Bash(ruff check*)",
"Bash(python --version*)",
"Bash(python3 --version*)"
```

`python3 -m unittest*` is listed beside pytest, not instead of it: a dependency-free
stdlib project has no pytest and its whole suite runs through `unittest`, so a baseline
carrying only pytest leaves exactly that kind of project prompting on every test run.
Detect which one the project actually uses and include that one.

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

## Tier 3 — Local state changes (reversible)

```
"Bash(git add*)",
"Bash(git commit*)",
"Bash(git stash*)",
"Bash(git branch*)",
"Bash(git worktree*)",
"Bash(git tag*)",
"Bash(cp *)",
"Bash(cd *)",
"Bash(mkdir *)"
```

## NOT included (require per-project user approval)

These are intentionally excluded — never add them by default:
- `git push*` — visible to others
- `git merge*` — modifies history
- `git checkout*` — `checkout .` destroys work
- `git reset*` — destructive
- `git clean*` — destructive
- `rm -rf*` — destructive
- `npm version*` — creates commits + tags

## How to apply

1. Read `.claude/settings.json` (create if missing).
2. Add all Tier 1 entries.
3. Detect project stack (package.json → Node, pyproject.toml → Python, go.mod → Go, Cargo.toml → Rust). Add matching Tier 2 entries.
4. Add all Tier 3 entries.
5. Scan `package.json` scripts (or equivalent) for additional project-specific commands (e.g., `npm run perf:budget`, `npm run release:check`). Add those too.
6. Merge with existing entries — never remove what's already there.
7. Show the user the full proposed list and ask for confirmation before writing.
