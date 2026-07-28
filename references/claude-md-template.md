# CLAUDE.md Template

Canonical template shared by kickstart, learn-project, and session-wrap-up.
For existing files, update in place — don't paste this template over existing content.

**Target size depends on project complexity — measured in bytes, checked with `wc -c CLAUDE.md`:**
- Small project (1-5 files, CLI, library): ~10,000-15,000 bytes
- Medium project (10-30 modules, API): ~20,000-30,000 bytes
- Large project (50+ modules, multiple services): ~30,000-36,000 bytes
- **Curation target: 36,000 bytes.** Crossing it is the signal to curate — not a failure.
- **Hard cap: 40,000 bytes** (~10,000 tokens). If you need more, the project needs splitting, not a longer CLAUDE.md.

The 4,000 bytes between the target and the cap are a **growth allowance**, and
the section below derives it from measurement. Curating back to the target
rather than to the cap is what stops the next round starting with no room.

The companion budget for a `SKILL.md` — a different number, because a skill body
is paid at invocation rather than every session — is in
`references/skill-byte-budget.md`.

### Why bytes, and why this number

**A line is not a unit of cost.** This cap used to read "500 lines", and the file
that prompted the change passed it at 314 lines while carrying 62,972 bytes —
200 bytes per line, and the single largest per-session context cost in its
repository. A cap the file meets while being the problem is not a cap. Any
budget meant to control context cost must be stated in a unit that measures
cost.

**The figure comes from two independent derivations that agree:**

1. **Token cost, paid unconditionally.** CLAUDE.md is loaded before the first
   tool call of every session and re-paid on every context compaction, whether
   or not it turns out to be relevant. English markdown runs roughly 4 bytes per
   token, so 40,000 bytes is about 10,000 tokens — 5% of a 200,000-token working
   context spent before the session has opened a single file it chose. Past
   that, the index starts competing with the material it is supposed to point
   at. (Identifier-dense text tokenizes worse than 4 bytes/token, so treat the
   figure as a floor, not a ceiling.)
2. **Headroom small enough to trigger in time.** A cap only works if it fires
   before drift compounds. The file above grew 56,362 → 62,972 bytes (+11.7%)
   in *one day* of active work — while passing its cap the whole time. A cap set
   far above the curated size fires after the damage; one set ~10% above it
   forces the curation pass within about a working day.

A naive line-to-byte conversion of the old cap (500 lines at ~100 bytes for a
well-formed line) would give 50,000. That number is rejected deliberately: it
just re-inherits an unexamined figure, and derivation 1 is the one tied to what
the budget actually buys.

**Why the cap is not the target: the 4,000-byte growth allowance.** The cap above
is sound and stays where it is — but a cap alone tells you nothing about where to
curate *back* to, and curating back to the cap leaves the next round no room. In
this repository that is not hypothetical: `CLAUDE.md` was curated to 36,340
bytes, and four rounds later sat at 39,994 — **6 bytes** under its own cap, so
the following review's mandatory update had to fit in 6 bytes. A cap the process
maintaining the file breaches every cycle forces a curation pass per round
instead of per quarter.

The allowance is measured from git history — `git log --format='%h %ad' --date=short -- CLAUDE.md`,
then `git show {rev}:CLAUDE.md | wc -c` across the rounds since the cap was set:

| Round | Net change |
|---|---|
| Implementation round 1 | +406 |
| Refactor round | +446 |
| Implementation round 2 + release | +2,760 |
| **Full cycle, curation to cap** | **+3,612** |

**4,000 bytes covers one full observed cycle** — every round between one curation
pass and the next, with margin. That is the number, and it is why the target is
36,000 rather than a round figure chosen for tidiness: 36,000 is also within 1%
of the size the actual curation pass produced (36,340), so it is a size this file
has demonstrably been written at, not an aspiration.

### The mandatory post-report update spills by default

The fourth round above is the one that broke the cap, and it is a different shape
from the other three. A review skill's mandatory post-report update
(`references/post-report-apply.md`) wanted to add **7,119 bytes** in a single
round — 4.6× the largest ordinary round — and could only keep a net −598 by
paying a 7,723-byte curation pass in the same commit. Sizing an allowance for
that outlier would mean sizing it for the worst case every round.

So the update does not compete for the allowance: **the mandatory post-report
update writes its detail to `docs/pipeline-notes.md` by default, and leaves a
one-line pointer in `CLAUDE.md`.** Keeping detail inline is the exception, taken
only when a new session would act wrongly without it — a critical open issue, a
convention change, a gotcha that costs a debugging session. This is the primary
mechanism; the allowance is the backstop that keeps the file curatable when the
inline exception is genuinely taken. `docs/pipeline-notes.md` is the existing
overflow target and already carries the previous round's overflow — do not invent
a second one.

**What a byte here buys.** A byte in CLAUDE.md is profitable when it saves a
tool call — a pointer that stops a session opening the wrong 80,000-byte
reference repays itself many times over. It is pure loss when it is narrative
that could have been a pointer. The byte cap is a proxy that forces that
judgement when the qualitative test below gets ignored — which is what happened
to the file above.

**The test:** every line must answer "would a new session waste time without this?" If removing a line changes nothing — cut it.

Be concrete (paths, names, commands), not abstract.

```markdown
# {Project Name}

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
- [ ] Read existing code in the module you're modifying
- [ ] Identify existing patterns — mimic them, don't invent new ones

### During implementation
- [ ] Guard clauses at function start — fail early
- [ ] Validate inputs at module boundaries
- [ ] Every error path: catch, log with context, propagate or handle
- [ ] Functions: single responsibility, keep short, max 3 params
- [ ] Nesting: extract or early return to stay shallow
- [ ] Loops/retry: explicit iteration limit and timeout
- [ ] Async operations: timeout, error handling, cleanup
- [ ] No magic values — named constants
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
