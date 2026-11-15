# CLAUDE.md Template

Canonical template shared by kickstart, learn-project, and session-wrap-up.
For existing files, update in place — don't paste this template over existing content.

**Target size depends on project complexity:**
- Small project (1-5 files, CLI, library): ~100-150 lines
- Medium project (10-30 modules, API): ~200-300 lines
- Large project (50+ modules, multiple services): ~300-500 lines
- **Hard cap: 500 lines.** If you need more, the project needs splitting, not a longer CLAUDE.md.

Ask not "is this true" but "will a session waste time not knowing this before it learns the task".

`CLAUDE.md` is loaded into every request forever, so each line is a standing tax; a level-2 file
costs nothing until a session opens it. If removing a line changes nothing, cut it.

Be concrete (paths, names, commands), not abstract.

```markdown
# {Project Name}

- Documentation provenance: {reconnaissance commit SHA}{; tree was dirty at discovery start, if true}

## Overview
[2-3 sentences: what it is, who it's for, what problem it solves]

## Tech Stack
- Language: {lang} {version}
- Framework: {framework} {version}
- DB: {if applicable}
- Key deps: {3-5 most important, with a word on WHY for non-obvious ones}

## Project Structure
[directory tree with layer descriptions — max 20 lines]

### Key Modules
[List the project's main modules/components with a one-line description of what each does.
This saves tool calls — an LLM reading CLAUDE.md should understand what exists without globbing.
For projects with >15 modules, keep the top 10-15 here and overflow the rest to docs/architecture.md.]

| Module | Purpose |
|--------|---------|
| {name} | {what it does — one line} |

## Architecture
[Pattern description: data flow, layers, key abstractions — max 15 lines]
[For complex architecture, keep details in docs/architecture.md and link here]

## Key Conventions

### Naming
- Files: {convention}
- Functions/variables: {convention}
- Classes/types: {convention}
- Tests: {convention}

### Error Handling
[How the project handles errors — describe existing pattern, not aspirational]

### Testing
- Framework: {framework}
- Run: `{command}`
- Unit: {where, conventions}
- Integration: {where, conventions}
- E2E: {where, conventions, if they exist}

### Code Style
- Linter: {tool} — config: {path}
- Formatter: {tool}
- Run: `{command}`

### Versioning
[Optional — include if the project has a versioning policy.]
- Format: semver ({path to version source, e.g., package.json, pyproject.toml, version.txt})
- Display: {where version+SHA is shown — UI footer, --version flag, API response header, /health endpoint, etc.}
- SHA: appended from `git describe --always --dirty` or build-time injection
- Bump policy: {when to bump — e.g., after each implementation round, before release tag}
- Changelog: CHANGELOG.md at project root, [Keep a Changelog](https://keepachangelog.com/) format

## When Writing New Code

### Before implementing
- [ ] Read existing code in the module you're modifying and how the rest of the repository solves the same thing
- [ ] Identify existing patterns — mimic them, don't invent new ones

### During implementation
- [ ] Guard clauses at function start — fail early
- [ ] Validate inputs at module boundaries
- [ ] Every error path: catch, log with context, propagate or handle
- [ ] Functions: single responsibility, keep short, max 3 params
- [ ] Nesting: extract or early return to stay shallow
- [ ] Loops/retry: explicit iteration limit and timeout
- [ ] Async operations: timeout, error handling, cleanup
- [ ] No magic values — the existing enum or constant first, else a named one
- [ ] Names reveal intent — not `data`, `item`, `temp`

### After implementing
- [ ] Tests: unit for logic, integration for interactions, edge cases
- [ ] Test names describe scenarios: `should_return_404_when_user_not_found`
- [ ] Run `{test command}` — must pass
- [ ] Run `{lint command}` — zero warnings
- [ ] No dead code, console.log, debug artifacts

## Module Template
[If project has a repeating module pattern — describe it with a concrete example.
E.g., "When creating a new module, follow src/modules/health/:
1. controller — routing, input validation, delegation
2. service — business logic, no direct I/O
3. types — interfaces, schemas
4. test — unit + integration"]

## Session Handoff
[Only present when previous session ended mid-task. Remove once completed.
Do NOT write volatile state (branch, test counts, stashes) — always stale by next session.
A provenance stamp is not volatile state: it records when a claim was true, and it is what makes staleness detectable.
A fresh session runs `git status` and test commands to get current state.]
What I was doing: [task]
Where I stopped: [exact point]
The problem: [what's blocking]
Next step: [specific action]
Files: [paths]

## Known Issues & Tech Debt
[max 10 items, with impact: high/med/low]

## Project Intelligence
[Non-obvious knowledge a new session needs. Use sub-headers, skip empty ones.
Max ~5 entries per sub-section. Overflow → move details to docs/ and keep summary + link here.]

### Critical Paths
[If you touch X, you'll break Y because Z. Include file paths.]

### Gotchas
[Things that surprised you — non-obvious behaviors, quirks.]

### Things That Look Wrong But Aren't
[Intentional code that future sessions might "fix" by mistake.]

### Tool & Workflow Notes
[Commands to run after specific changes, external tool references.]

[Also available when needed: Debugging Playbook (→ docs/debugging-playbook.md if >5 entries), Third-Party Quirks]

## Environment & Setup
[How to get from clone to running — commands, env vars, prerequisites]
```

## Principles

1. **Write for zero context.** Name things explicitly. Not "the bug" — "the race condition in processPayment."
2. **Explain why, not just what.** "Redis for caching" -> "Redis for caching because DB autocomplete was ~200ms."
3. **NOW, not history.** Snapshot of the present. Remove anything no longer true.
4. **Concrete over abstract.** File paths, function names, line numbers.
5. **Prune.** If done, resolved, or outdated — remove. Stale info actively misleads.
6. **Update, don't append.** Rewrite sections. CLAUDE.md should stay the same size or shrink.
