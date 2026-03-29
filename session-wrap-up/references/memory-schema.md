# CLAUDE.md Template

Use this template when creating CLAUDE.md for the first time. For existing files, update in place — don't paste this template over existing content.

```markdown
# [Project Name]

## Project Overview
[1-2 paragraphs: what this is, who it's for, what problem it solves, current stage]

## Tech Stack
- Language: [e.g., TypeScript 5.x]
- Framework: [e.g., Next.js 14 App Router]
- Database: [e.g., PostgreSQL via Prisma]
- Testing: [e.g., Vitest + Playwright]
- Key libraries: [non-obvious ones with a word on why]

## Project Structure
src/
  components/   # React components
  lib/          # Business logic
  api/          # API routes
docs/           # Project documentation

## Architecture
[Key decisions and patterns. Link to docs/architecture.md for details.]
- [Pattern]: [Why]

## Key Conventions
- Naming: [e.g., camelCase functions, PascalCase components, kebab-case files]
- Testing: [e.g., co-located .test.ts files, integration tests for API routes]
- Git: [e.g., conventional commits with scope, squash merge]
- [User work preferences observed over sessions]

## Current State
Branch: [branch name, ahead/behind main]
Tests: [passing/failing counts, failing test names]
Stashes: [count and descriptions, or none]

Working: [what's stable]
In Progress: [what's being worked on]
Broken: [what's known broken]

## Active Task Handoff
[Only present when previous session ended mid-task. Remove once completed.]
What I was doing: [task]
Where I stopped: [exact point]
The problem: [what's blocking]
Next step: [specific action, not vague goal]
Files: [paths]

## Known Issues & Tech Debt
- [ ] [Issue] — [impact: high/med/low]

## Next Steps
1. [Highest priority — what and why]
2. [Second]
3. [Third]

## Project Intelligence

### Critical Paths
- [Flow description with file paths — "if you touch X, Y breaks because Z"]

### Gotchas
- [Surprising behavior]: [what actually happens and why]

### Debugging Playbook
- [Symptom]: [cause and fix]

### Third-Party Quirks
- [Library/API]: [non-obvious behavior]

### Things That Look Wrong But Aren't
- [Seemingly wrong code]: [why it's intentional]

### Tool & Workflow Notes
- [Command/step]: [when and why]

## Environment & Setup
[Exact steps to get running locally. Commands, env vars needed (not values).]
```

# Principles

These guide every update:

1. **Write for zero context.** Name things explicitly. Not "the bug" — "the race condition in `processPayment` when two webhooks arrive simultaneously."
2. **Explain why, not just what.** "Redis for caching" → "Redis for caching because DB autocomplete was ~200ms, now ~5ms."
3. **NOW, not history.** CLAUDE.md is a snapshot of the present. Remove anything that's no longer true.
4. **Concrete over abstract.** File paths, function names, line numbers. Not vague categories.
5. **Prune.** If it's done, resolved, or outdated — remove it. Stale info actively misleads.
6. **Update, don't append.** Rewrite sections to weave in new knowledge. CLAUDE.md should stay the same size or shrink, not grow.
