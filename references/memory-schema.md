# Memory Schema

Shared reference for skills that read or suggest updates to memory (`~/.claude/projects/{project}/memory/`).

## Memory Location

- **Per-project**: `~/.claude/projects/{project}/memory/MEMORY.md` — memories specific to this project
- **Global**: `~/.claude/memory/MEMORY.md` — memories that apply across all projects (e.g., user role, global preferences)
- Individual memories: `{memory-dir}/{filename}.md`
- `{project}` is the project path with `/` replaced by `-` (e.g., `-Users-mkoslacz-Workspaces-myapp`)

Most skills read only per-project memory. Global memory is useful in bootstrap scenarios (`/kickstart`) where no per-project memory exists yet — it carries user preferences from other projects.

## Decision Heuristic: Memory vs CLAUDE.md

Before writing or suggesting a memory, apply this test:

1. **Would another contributor or a new machine need this?** → CLAUDE.md (Project Intelligence, Key Conventions, or Current State)
2. **Would I need this on a different machine?** → CLAUDE.md
3. **Is this about how I personally work with Claude?** → memory (`user` or `feedback`)
4. **Is this purely my personal context, not the project's?** → memory (`project` or `reference`)

If 1 or 2 → CLAUDE.md. If 3 or 4 → memory. When in doubt → CLAUDE.md (shared beats personal).

**Examples:**
- "Auth rewrite driven by legal compliance" → CLAUDE.md Project Intelligence (every contributor needs this)
- "Bugs tracked in Linear project INGEST" → CLAUDE.md Project Intelligence > Tool & Workflow Notes
- "User prefers concise responses" → memory `user`
- "Don't mock the database in tests" → memory `feedback`
- "I also maintain project Y which shares auth" → memory `project` (purely personal cross-project context)

## Memory Types

| Type | Contains | When to use | Example |
|------|----------|-------------|---------|
| `user` | Role, expertise, communication preferences | Always personal — how Claude should adapt to this user | "Senior dev, prefers terse responses, deep Go expertise" |
| `feedback` | Corrections and validated approaches from the user | Always personal — how this user wants Claude to work | "Don't mock the database in integration tests" |
| `project` | **Personal** project context not relevant to other contributors | Rarely — only for cross-project relationships, personal deadlines, personal notes | "I also maintain project Y which shares auth with this one" |
| `reference` | **Personal** bookmarks and tools only this user uses | Rarely — team-level references go in CLAUDE.md | "My personal Notion board for tracking ideas" |

**Important:** Most "project decisions" and "external references" belong in CLAUDE.md Project Intelligence, NOT in memory. Memory `project` and `reference` types are for information that is meaningful only to the current user on the current machine.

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

## How to Read Memory

When a skill reads memory, follow these steps:

1. Read `~/.claude/projects/{project}/memory/MEMORY.md` index. **If the file doesn't exist, skip memory reading** — this is normal for new installations or projects where no session-wrap-up has run yet.
2. Scan the index for entries relevant to the current task.
3. Read individual memory files that seem relevant.
4. Apply each memory type to the skill's work:
   - **user**: adapt communication style, complexity level, language
   - **feedback**: follow validated approaches, avoid corrected ones — these are rules, not suggestions
   - **project**: factor in personal context (cross-project relationships, personal constraints)
   - **reference**: check personal external resources when relevant

Skills should reference this section instead of repeating ad-hoc "Factor in..." instructions.

## Boundary: Memory vs CLAUDE.md

- **CLAUDE.md** (git, shared): project conventions, architecture, current state, patterns, project decisions, external references — everything a contributor needs
- **Memory** (local, personal): user preferences, feedback on working with Claude — things that are about the USER, not the project

Don't duplicate between them. If it's in CLAUDE.md, don't also save it to memory.

## Who Writes Memory

- **session-wrap-up** is the only skill that writes to memory directly (Phase 3)
- **Review skills** (extended-code-review, redo-code-review, product-review, impl-verify) output a "Suggested Memory Updates" section — limited to user/feedback observations
- **Review skills** route project decisions and external references to "Suggested CLAUDE.md Updates" instead
- **All other skills** read memory but don't write it
