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
"Bash(git check-ignore*)"
```

**Notes:** `sed -n*` allows only print mode — `sed -i` (in-place edit) is intentionally not covered. `cat *` technically matches `cat > file` but Claude uses the Write tool for file creation, not shell redirection.

`git remote -v*` is pinned to `-v` on purpose: it inspects, while a bare `git remote*` would also match `add`, `set-url` and `remove`. It earns its place — a session that asserted "this repository has no remote" in three chained artifacts, without ever running it, shipped that false reason into an immutable registered document.

`uptime` belongs here for the same reason as `date`: any timing number needs the machine load recorded next to it, or it is not a measurement.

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
"Bash(ruff check*)",
"Bash(python --version*)"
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
