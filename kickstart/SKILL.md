---
name: kickstart
description: >
  Bootstraps a new project from scratch with conventions, structure, and Claude
  configuration ready for review-driven development. Lays foundations for code
  that will pass /extended-code-review.
  Trigger when the user says: "kickstart", "bootstrap project", "new project",
  "start project", "initialize project", "scaffold", "set up project".
  Run on EMPTY or FRESH repositories.
  Optional argument: short project brief — what to build, stack, project type
  (e.g., "/kickstart REST API in TypeScript for invoice management").
---

# Kickstart — New Project Bootstrap

**Version display:** follow `references/version-display.md` (relative to this skill).
**Repository language:** Follow `references/repo-language-policy.md` (relative to this skill). Write repository-facing content in English unless it is a user-facing string covered by that reference's exemption.
**Display target:** `*claude-skills v{version}*` at the start of output.

**Routing preflight: not run.** `/kickstart` begins with an empty greenfield repository — `### The one state that cannot be routed` — so no reviewable graph base exists to onboard.

Set up a new project with foundations for code that passes code review. Establish structure, conventions, CLAUDE.md, and tooling from day zero.

## GOVERNING PRINCIPLE

**Ask before you build.** Don't guess the stack, don't impose a framework. The user decides — you lay the foundations under their decisions.

---

## PROCEDURE

### Phase 0: Existing Project Guard

**Before anything else**, check if the current directory already has source code (not just a README or .gitignore — actual implementation files).

If the project is NOT empty:
- **Stop.** Tell the user: "This project already has code. Kickstart is for empty/fresh repos. Do you want to: (A) run `/learn-project` instead — it'll discover your project and create CLAUDE.md without touching code, or (B) proceed with kickstart anyway — this will overwrite/add structure on top of existing code."
- Wait for explicit choice. Only proceed with kickstart if the user chooses (B).

### Phase 0b: Context

Read memory context — follow the "How to Read Memory" steps in `references/memory-schema.md` (relative to this skill). Also check user's global memory at `~/.claude/memory/`. Look for `user` memories (role, expertise) and `feedback` memories (stack preferences, tooling choices, coding style preferences). Use these to pre-fill sensible defaults in the interview — don't ask about things memory already tells you.

### Phase 0c: Interview

Before creating anything, establish with the user:

1. **What is this project?** — goal, type (API, CLI, web app, library, monorepo), target user
2. **Stack** — language, framework, database, key dependencies
3. **Preferences** — favorite linter? Formatter? Test framework? Folder structure?
4. **Versioning** — does the user want semver? Where should version be displayed? (propose a default based on project type: API → /health + response header, CLI → --version, web app → UI footer, library → exported constant). Agree on bump policy (e.g., after each implementation round, before release tag)

**If the user provided a brief as argument** — extract answers to questions 1-4 from it. Only ask questions the brief doesn't cover. If the brief answers everything — confirm your understanding and proceed without interview (e.g., "Based on your brief, I'll set up a TypeScript REST API for invoice management with Express. Confirm?").

If the user has no preferences and no brief — propose sensible defaults for the stack. But ALWAYS ask for confirmation.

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

Create MINIMAL foundational code — not boilerplate, foundations. What to include depends on the project type established in Phase 0c.

#### All project types
- **Config with validation** — load env variables / config file, validate at startup (fail fast on missing values), typed access, sensible defaults
- **Entry point** — clean startup sequence, global error handler
- **Error types** — typed errors with `code` (machine-readable), `message` (human-readable), `context` (debug info)
- **Version constant** — semver from manifest (package.json, pyproject.toml, Cargo.toml) + git SHA (`git describe --always --dirty` at build time, or runtime via subprocess if no build step). Implement the display method agreed in Phase 0c
- **CHANGELOG.md** (only if versioning was agreed in Phase 0c) — create with [Keep a Changelog](https://keepachangelog.com/) structure: `# Changelog` header, "All notable changes…" preamble, and an initial entry `## [{version}] - {YYYY-MM-DD}` with an `### Added` section listing key features from the scaffold ("Initial release"). If the user declined versioning — skip

#### API / backend — also include:
- **Error class hierarchy** mapped to HTTP status codes (400 validation, 404 not found, 401/403 auth, 409 conflict, 500 internal)
- **Error middleware** — catches errors, maps to response format, logs with context
- **Structured logger** — JSON in prod, human-readable in dev, with context (request ID, module)
- **Graceful shutdown** — SIGTERM → close connections → exit
- **Example endpoint module** (e.g., `health`) demonstrating the pattern: handler, service, types, test — this becomes the TEMPLATE for new modules

#### CLI — also include:
- **Exit codes** — 0 success, 1 user error, 2 internal error (or adapt to conventions)
- **Output convention** — stdout for data, stderr for errors/progress
- **Help/usage** — built-in help text, argument parsing
- **Example command** demonstrating the pattern: args, validation, execution, output

#### Library — also include:
- **Public API types** — exported interfaces/types for consumers
- **Error types for consumers** — errors consumers can catch and handle (no internal errors leaking)
- **Example usage** — one working example showing the primary use case

#### Frontend — also include:
- **Error boundary** — catch rendering errors, show fallback UI
- **Loading/error states pattern** — consistent way to handle async data
- **Example component** demonstrating the pattern: data fetching, loading, error, success states

Only build what applies. A CLI doesn't need graceful shutdown with connection draining. A library doesn't need a logger.

### Phase 3: Tooling

#### 3a. Linter + Formatter
Adapt to the stack. Install and configure:
- TypeScript: eslint + prettier
- Python: ruff (or flake8 + black)
- Go: golangci-lint + gofmt
- Rust: clippy + rustfmt

#### 3b. Test framework + quality feedback tools
Install and configure with one example test:
- TypeScript: vitest or jest
- Python: pytest
- Go: stdlib testing
- Rust: stdlib testing

**Type checking** (tier 1 — always):
- TypeScript: tsc --noEmit (already part of the build, add as separate script)
- Python: mypy or pyright
- Go: go vet (built-in)
- Rust: compiler handles it

**Coverage** (tier 2 — for projects with meaningful business logic, skip for small utils/CLIs):
- Configure branch coverage in the test runner with thresholds
- Install coverage tooling appropriate for the stack

**Mutation testing** (tier 3 — mature/production projects only):
- Install mutation testing tool as devDependency only if the project warrants it

#### 3c. Git hooks (optional — ask the user)
- Pre-commit: lint + format
- Pre-push: tests + typecheck

#### 3d. Scripts in package.json / Makefile / Taskfile
```
dev      — run in development mode
build    — build for production
test     — run tests
lint     — run linter
format   — run formatter
typecheck — run type checker
```

For projects with meaningful business logic (tier 2), also add:
```
test:coverage  — run tests with branch coverage report
```

For mature/production projects (tier 3), also add:
```
test:mutation  — run mutation testing on changed files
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

Generate CLAUDE.md using the template from `references/claude-md-template.md` (relative to this skill), filled with the project you just scaffolded.

**CLAUDE.md target size depends on project complexity** — see `references/claude-md-template.md` (relative to this skill) for guidance (typically ~100-150 lines for a fresh small project). The "When Writing New Code" section is CRITICAL — it's the checklist Claude will apply on every change.

Adapt the Module Template section to the actual stack (the template shows a generic pattern — replace with what fits this project's conventions).

### Phase 6: .claude/settings.json

Create `.claude/settings.json` with a baseline allowlist of non-destructive commands.

Follow `references/baseline-allowlist.md` (relative to this skill) for the full tier list and application process. Detect the stack you just scaffolded and apply matching tiers. Also add project-specific commands from the scripts you just created in package.json (or equivalent).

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
 Versioning: semver + SHA ({display location})
 CHANGELOG.md (if versioning enabled)
 README.md
 CLAUDE.md
 .claude/settings.json
 Initial commit
──────────────────────────────────────────
 Terminal handoff facts:
 1. The initialized project boundary and selected stack
 2. The first feature module's stated scope
 3. Any assumptions or unresolved constraints
══════════════════════════════════════════
```

## NEXT STEP FACTS AND CONSTRAINTS

**Terminal facts only:** Do not select, invoke, or execute a follow-up in this
section. State the initialized project boundary, first-feature scope, explicit
assumptions, and unresolved constraints; the shared terminal contract below
makes the single advisory recommendation after its gates.

---

## WHAT NOT TO DO

- **Don't create empty directories.** `models/`, `services/`, `repositories/` will appear when needed.
- **Don't over-engineer.** An MVP doesn't need a message queue, event bus, CQRS. Start simple.
- **Don't add dependencies "just in case".** Every dependency is a maintenance cost.
- **Don't create generic boilerplate.** Code should be tailored to THIS project, not copy-pasted from a template.
- **Don't assume scale.** Optimize for readability and correctness, not for 10M requests/s.

<!-- terminal-continuation:v2 -->
**Terminal continuation:** After this top-level invocation has completed its own gates, pass only its finalized facts to `prepare_terminal_continuation` in `brain-memory/tools/terminal_continuation.py`, serialize the complete returned prepared payload (not its `record` field) to a private absolute JSON file, and invoke `brain-memory/tools/record-terminal-continuation.py` once with `--request /absolute/path/to/prepared-terminal-continuation.json`. Expose the exact `handoff`, `continuation_id`, and `handoff_digest` with independent `memory_write` and `handoff_delivery` results. Printing a handoff or successfully writing it locally is not delivery evidence: repository code may report only `unobserved` or `host_required`, never `shown`; only a host-owned renderer may attest `shown`. This is advisory and changes no graph state.
