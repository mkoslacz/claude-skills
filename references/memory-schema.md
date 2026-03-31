# Memory Schema

Shared reference for skills that read or suggest updates to memory (`~/.claude/projects/{project}/memory/`).

## Memory Location

- Index: `~/.claude/projects/{project}/memory/MEMORY.md`
- Individual memories: `~/.claude/projects/{project}/memory/{filename}.md`
- `{project}` is the project path with `/` replaced by `-` (e.g., `-Users-mkoslacz-Workspaces-myapp`)

## Memory Types

| Type | Contains | Example |
|------|----------|---------|
| `user` | User role, expertise, communication preferences | "Senior dev, prefers terse responses, deep Go expertise" |
| `feedback` | Corrections and validated approaches from the user | "Don't mock the database in integration tests — prior prod incident" |
| `project` | Decisions, constraints, context not in code or git | "Auth rewrite driven by legal compliance, not tech debt" |
| `reference` | Pointers to external systems and their purpose | "Pipeline bugs tracked in Linear project INGEST" |

## Memory File Format

```markdown
---
name: {short-name}
description: {one-line — used for relevance matching in future sessions}
type: {user|feedback|project|reference}
---

{Content.}

For feedback/project types, include:
**Why:** {reason}
**How to apply:** {when/where this matters}
```

## MEMORY.md Index Format

One line per memory, under 150 chars:
```
- [Title](filename.md) — one-line hook
```

## Boundary: Memory vs CLAUDE.md

- **CLAUDE.md** (git, shared): project conventions, architecture, current state, patterns — derivable from code
- **Memory** (local, personal): user preferences, feedback, project decisions, external references — NOT in code

Don't duplicate between them.

## Who Writes Memory

- **session-wrap-up** is the only skill that writes to memory directly (Phase 3)
- **Review skills** (extended-code-review, redo-code-review, product-review, impl-verify) output a "Suggested Memory Updates" section — advisory, applied via session-wrap-up or manually
- **All other skills** read memory but don't write it
