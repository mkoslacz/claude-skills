---
name: kickstart
description: >
  Bootstraps a new project from scratch with conventions, structure, and Claude
  configuration ready for review-driven development. Lays foundations for code
  that will pass /extended-code-review.
  Trigger when the user says: "kickstart", "bootstrap project", "new project",
  "start project", "initialize project", "scaffold", "set up project".
  Run on EMPTY or FRESH repositories.
---

# Kickstart — New Project Bootstrap

Set up a new project with foundations for code that passes code review. Establish structure, conventions, CLAUDE.md, and tooling from day zero.

## GOVERNING PRINCIPLE

**Ask before you build.** Don't guess the stack, don't impose a framework. The user decides — you lay the foundations under their decisions.

---

## PROCEDURE

### Phase 0: Interview

Before creating anything, establish with the user:

1. **What is this project?** — goal, type (API, CLI, web app, library, monorepo), target user
2. **Stack** — language, framework, database, key dependencies
3. **Preferences** — favorite linter? Formatter? Test framework? Folder structure?
4. **Is there a repo?** — if yes, check if it's empty. If not — suggest `/learn-project`.

If the user has no preferences — propose sensible defaults for the stack. But ALWAYS ask for confirmation.

### Phase 1: Project Structure

Create a base directory structure tailored to the stack.

#### Rules:
- **Flat start** — don't create 15 empty directories "for the future". Start with the minimum, expand when needed.
- **Separation of concerns from day zero** — even in an MVP, separate logic from I/O, routing from handlers.
- **Tests alongside code** — not in a separate tree (unless the stack's convention says otherwise).
- **Config in one place** — `src/config/` or root-level config files.

#### Example for TypeScript API (adapt to the stack):
```
src/
  config/        # configuration, env validation
  errors/        # error class hierarchy
  middleware/     # shared middleware
  modules/       # feature modules (user/, order/, etc.)
    {module}/
      {module}.controller.ts
      {module}.service.ts
      {module}.types.ts
      {module}.test.ts
  shared/        # utils, helpers, shared types
  index.ts       # entry point
tests/
  integration/   # integration tests
  e2e/           # e2e tests (when needed)
docs/
  audits/        # review reports
  impl-guides/   # implementation guides
```

### Phase 2: Code Foundations

Create MINIMAL foundational code — not boilerplate, foundations:

#### 2a. Error handling foundation
Error class/type hierarchy tailored to the stack:

```
AppError (base)
├── ValidationError (400 — bad input)
├── NotFoundError (404 — resource not found)
├── AuthError (401/403 — unauthorized/forbidden)
├── ConflictError (409 — duplicate, race condition)
└── InternalError (500 — unexpected)
```

Each error:
- Has `code` (machine-readable), `message` (human-readable), `context` (debug info)
- Is loggable with full context
- Has clear mapping to HTTP status (if API) or exit code (if CLI)

#### 2b. Config with validation
- Load env variables / config file
- Validate at startup — fail fast if required values are missing
- Typed (no `process.env.PORT` scattered around)
- Sensible defaults

#### 2c. Logger
- Structured (JSON in prod, human-readable in dev)
- With context (request ID, module name)
- Proper levels (error, warn, info, debug)

#### 2d. Entry point
- Graceful startup (validate config -> connections -> start server)
- Graceful shutdown (SIGTERM -> close connections -> exit)
- Global error handler (uncaughtException, unhandledRejection)

#### 2e. Example module
One minimal module (e.g., `health`) to demonstrate the pattern:
- Controller/handler
- Service (even if trivial)
- Test
- Types

This is the TEMPLATE — Claude and the dev will copy it for new modules.

### Phase 3: Tooling

#### 3a. Linter + Formatter
Adapt to the stack. Install and configure:
- TypeScript: eslint + prettier
- Python: ruff (or flake8 + black)
- Go: golangci-lint + gofmt
- Rust: clippy + rustfmt

#### 3b. Test framework
Install and configure with one example test:
- TypeScript: vitest or jest
- Python: pytest
- Go: stdlib testing
- Rust: stdlib testing

#### 3c. Git hooks (optional — ask the user)
- Pre-commit: lint + format
- Pre-push: tests

#### 3d. Scripts in package.json / Makefile / Taskfile
```
dev      — run in development mode
build    — build for production
test     — run tests
lint     — run linter
format   — run formatter
```

### Phase 4: Documentation

#### 4a. README.md
```markdown
# {Name}

{Description — 1-2 sentences}

## Quickstart

{3-5 steps from zero to running project}

## Development

{How to run dev, tests, lint}

## Project Structure

{Brief description of directories}
```

#### 4b. .env.example
All required env variables with comments and placeholder values.

#### 4c. .gitignore
Tailored to the stack — complete from the start.

### Phase 5: CLAUDE.md

Generate CLAUDE.md using this template, filled with the project you just scaffolded.

**CLAUDE.md must be under ~200 lines.** Write concisely. Use specifics (paths, names, commands), not abstractions.

The "When Writing New Code" section is CRITICAL — it's the checklist Claude will apply on every change.

```markdown
# {Project Name}

## Overview
[2-3 sentences: what it is, who it's for, what problem it solves]

## Tech Stack
- Language: {lang} {version}
- Framework: {framework} {version}
- DB: {if applicable}
- Key deps: {3-5 most important}

## Project Structure
[directory tree with layer descriptions — max 20 lines]

## Architecture
[Pattern description: data flow, layers, key abstractions — max 15 lines]

## Key Conventions

### Naming
- Files: {convention}
- Functions/variables: {convention}
- Classes/types: {convention}
- Tests: {convention}

### Error Handling
[How the project handles errors — describe existing pattern]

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

## When Writing New Code

### Before implementing
- [ ] Read existing code in the module you're modifying
- [ ] Identify existing patterns — mimic them, don't invent new ones

### During implementation
- [ ] Guard clauses at function start — fail early
- [ ] Validate inputs at module boundaries
- [ ] Every error path: catch, log with context, propagate or handle
- [ ] Functions: one thing, ~30 lines max, max 3 params
- [ ] Nesting max 2-3 levels — extract or early return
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
When creating a new module, follow `src/modules/health/`:
1. `{module}.controller.ts` — routing, input validation, delegation to service
2. `{module}.service.ts` — business logic, no direct I/O
3. `{module}.types.ts` — interfaces, types, validation schemas
4. `{module}.test.ts` — unit tests for service, integration tests for controller

Error handling pattern: guard clause -> validate -> execute -> handle error
Response pattern: { success: true, data: T } | { success: false, error: AppError }

## Current State
- Branch: {current branch}
- Last session: {date}
- Active work: {what's in progress}

## Known Issues & Tech Debt
[max 10 items]

## Project Intelligence
[Gotchas, non-obvious behaviors, quirks, intentional patterns that look wrong but aren't]

## Environment & Setup
[How to get from clone to running — commands, env vars, prerequisites]
```

### Phase 6: .claude/settings.json

```json
{
  "allowedTools": [
    // adapt to stack, e.g.:
    // "Bash(npm test)", "Bash(npm run lint)", "Bash(npm run build)",
    // "Bash(npm run dev)", "Bash(npm run format)"
  ]
}
```

### Phase 7: First Commit

Create an initial commit with a sensible message:
```
feat: project bootstrap with review-ready conventions

- Project structure with separation of concerns
- Error handling hierarchy
- Config with validation
- Linter + formatter + test framework
- CLAUDE.md with coding conventions
- Example module (health) as template
```

### Phase 8: Summary

Show the user:

```
══════════════════════════════════════════
 PROJECT KICKSTART COMPLETE
══════════════════════════════════════════
 Project: {name}
 Stack: {stack}
 Structure: {files created count}
──────────────────────────────────────────
 Project structure
 Error handling foundation
 Config with validation
 Logger
 Entry point with graceful shutdown
 Example module (health)
 Linter: {tool}
 Formatter: {tool}
 Test framework: {tool}
 README.md
 CLAUDE.md
 .claude/settings.json
 Initial commit
──────────────────────────────────────────
 Next steps:
 1. Start writing your first feature module
 2. /extended-code-review after the first milestone
 3. /session-wrap-up at the end of each session
══════════════════════════════════════════
```

---

## WHAT NOT TO DO

- **Don't create empty directories.** `models/`, `services/`, `repositories/` will appear when needed.
- **Don't over-engineer.** An MVP doesn't need a message queue, event bus, CQRS. Start simple.
- **Don't add dependencies "just in case".** Every dependency is a maintenance cost.
- **Don't create generic boilerplate.** Code should be tailored to THIS project, not copy-pasted from a template.
- **Don't assume scale.** Optimize for readability and correctness, not for 10M requests/s.
