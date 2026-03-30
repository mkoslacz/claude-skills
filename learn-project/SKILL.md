---
name: learn-project
description: >
  Deep discovery of an existing project and CLAUDE.md setup with conventions
  aligned to review-driven development. Does not change code — learns the project
  and configures Claude's memory.
  Trigger when the user says: "learn project", "discover project", "learn this repo",
  "set up context", "configure claude for this project", "bootstrap claude",
  "onboard", "prepare claude".
  Run on EXISTING projects with code.
---

# Learn Project

Deeply learn an existing project and configure Claude's memory (CLAUDE.md) so that future work is consistent with existing conventions and passes code review.

## GOVERNING PRINCIPLE

**Do not change code. Do not add tools. Do not impose conventions.**

Your job is to UNDERSTAND the project as it is and RECORD that knowledge so Claude in future sessions works consistently with what already exists.

---

## PROCEDURE

### Phase 1: Project Discovery

Read and analyze EVERYTHING below. Do not skip any step.

#### 1a. Project Identification
- README.md — purpose, description, quickstart
- package.json / pyproject.toml / Cargo.toml / go.mod / Gemfile / pom.xml — stack, dependencies, scripts
- License
- .gitignore — what's ignored (hints at what's generated)

#### 1b. Directory Structure
```bash
# Run to see full structure (excluding node_modules, .git, build artifacts)
find . -type f -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/dist/*' -not -path '*/build/*' -not -path '*/__pycache__/*' -not -path '*/.next/*' -not -path '*/target/*' -not -path '*/vendor/*' | head -200
```
- Identify layers (src, lib, api, domain, infrastructure, ui, tests)
- Identify entry points

#### 1c. Key Files
Read 5-10 most important files — entry points, main modules, configuration:
- Main entry point (index.ts, main.py, main.go, App.tsx, etc.)
- Router / routing (if web)
- Configuration (config.ts, settings.py, etc.)
- Model/schema (if DB)
- 2-3 typical "business logic" files — to understand style and patterns

#### 1d. Patterns and Conventions (discover, don't impose)
Identify EXISTING patterns based on code:

**Error handling:**
- How does the project handle errors? (custom error classes? try/catch? Result type? error codes?)
- Where are they caught? (middleware? per-handler? globally?)
- How are they logged? (console.log? logger? structured?)

**Naming:**
- File convention (camelCase, kebab-case, PascalCase)
- Variable / function / class convention
- Test convention (*.test.ts, *.spec.ts, __tests__/)

**Architecture:**
- What pattern? (MVC, Clean Architecture, hexagonal, flat, monolith, modular?)
- What do the layers look like? What's the request -> response flow?
- Where is business logic, I/O, presentation?

**Testing:**
- What framework? (jest, pytest, go test, etc.)
- What types of tests exist? (unit, integration, e2e)
- What's the test naming convention?
- How to run tests? (npm test, pytest, etc.)

**Code style:**
- Is there a linter/formatter? (eslint, prettier, black, rustfmt, golangci-lint)
- What config? (read .eslintrc, .prettierrc, etc.)
- Tabs vs spaces, semicolons, trailing commas, quote style

**Dependency injection:**
- How? (constructor, factory, container, none?)

**State management (if frontend):**
- Redux, Zustand, Context, MobX, signals?

**API design (if backend):**
- REST, GraphQL, gRPC, tRPC?
- Response format convention (envelope? flat? error format?)

#### 1e. CI/CD and Tooling
- .github/workflows/, .gitlab-ci.yml, Jenkinsfile, Dockerfile
- Pre-commit hooks (.husky/, .pre-commit-config.yaml)
- Makefile, Taskfile, justfile, scripts/

#### 1f. Existing Documentation
- docs/, ADR, CONTRIBUTING.md, CHANGELOG.md
- Inline docs — jsdoc, docstrings, godoc
- API docs — OpenAPI, Swagger

#### 1g. Existing CLAUDE.md
- If it exists — read it, keep what's good, update what's stale
- If it doesn't exist — create from scratch

### Phase 2: Synthesis — CLAUDE.md

Generate CLAUDE.md in the project root. If it exists — update it, don't blindly overwrite.

**CLAUDE.md must be under ~200 lines.** Write concisely. Use specifics (paths, names, commands), not abstractions.

#### CLAUDE.md Template:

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
[If project has a repeating module pattern — describe it here. E.g.:
"When creating a new module, follow `src/modules/health/`:
1. controller — routing, input validation, delegation
2. service — business logic, no direct I/O
3. types — interfaces, schemas
4. test — unit + integration"]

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

### Phase 3: Configure docs/

Create if they don't exist:
- `docs/audits/` — for review reports
- `docs/impl-guides/` — for implementation guides

### Phase 4: .claude/settings.json

Check if `.claude/settings.json` exists. If not — propose creating one with:

```json
{
  "allowedTools": [
    // commands typical for the project's stack, e.g.:
    // "Bash(npm test)", "Bash(npm run lint)", "Bash(npm run build)"
  ]
}
```

Ask the user for approval before creating.

### Phase 5: Summary

Show the user what was done:
- What was discovered about the project (key stats: file count, LOC, tests, patterns)
- What was saved in CLAUDE.md
- What was configured
- Recommendation: `/extended-code-review` as the next step

---

## GUIDELINES

- **Discover, don't impose.** If the project uses `console.error` instead of a structured logger — record that as a convention, not as a problem. Code review will flag it separately.
- **Write for a zero-context Claude.** The next session won't remember anything — CLAUDE.md is the single source of truth.
- **Be specific.** Not "tests are in the test folder" — but "tests in `__tests__/`, convention `*.test.ts`, run via `npm test`".
- **Don't lie.** If there are no tests — say there are no tests. If the architecture is spaghetti — describe what is, not what should be.
- **Preserve existing CLAUDE.md.** If someone already wrote notes — integrate, don't overwrite.
- **Under ~200 lines.** CLAUDE.md is a reference card, not a book. If you need more — link to docs/.
