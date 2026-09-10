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
- "Don't split refactors into many PRs — user confirmed bundled approach works better" → memory `feedback` (anti-pattern)
- "Avoid proposing feature flags — user considers them unnecessary complexity for this project size" → memory `feedback` (anti-pattern)
- "Approach X failed because Y — don't retry without Z" → memory `feedback` (anti-pattern)
- "I also maintain project Y which shares auth" → memory `project` (purely personal cross-project context)

## Memory Types

| Type | Contains | When to use | Example |
|------|----------|-------------|---------|
| `user` | Role, expertise, communication preferences | Always personal — how Claude should adapt to this user | "Senior dev, prefers terse responses, deep Go expertise" |
| `feedback` | Corrections, validated approaches, AND anti-patterns from the user | Always personal — how this user wants Claude to work | "Don't mock the database in integration tests" |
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

### The shared vault — one bounded read

A second store exists: the Obsidian vault `brain-memory` owns. Resolve it the way that skill does — `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json` → `brain_memory.vault_root` — never from a username, an old session, an endpoint response, or another host. **No shared namespace, no `vault_root`, or no such directory → skip silently.** Independent of step 1: a machine can have either store, both, or neither.

**The bound is one file — `<vault_root>/AI/Working-Agreement.md`, up to 40,000 B** (33,144 B measured 2026-08-19). It holds the operating rules that shape the work; apply it as `feedback` above. At or under the bound, read it whole and do not enter the branch below.

Over the bound, read the sections `brain-memory`'s startup routing table selects for the current task class plus the universal section, and say in the output which sections were read and which were skipped — a selective read that names no skipped section is indistinguishable from a complete one, and that silence is the defect. Sections are the file's own `##` headings; select one when its heading contains the routing table's keyword for the task class, matched case-insensitively. The universal section is the preamble before the first `##` heading together with every `##` section whose heading contains `universal`, and it is always selected, so a task class the table does not carry — or a file whose headings match no keyword — still yields the universal section rather than nothing.

**Minimum headroom: 8,192 B.** A compact universal agreement is expected to stay that far below the bound. When it does not, report it by name — the file, its measured size and the headroom left — rather than letting the selective read stand in for a compact agreement. Shrinking the file is operator work in the vault, not a reader change.

Everything else — `AI/Owner-Profile.md` (which the routing table reads only for people, company and communication work), `AI/Current-State.md`, `AI/Sessions/` (2,079,313 B in 339 notes, 2026-08-19) — stays off this path and belongs to `brain-memory` on request.

### Bounded session retrieval and evidence

For an explicit session-memory lookup, resolve the installed toolkit's real path and run
`bash "<resolved-toolkit>/brain-memory/setup/doctor.sh" --retrieve "<query>" --max-results 5 --max-bytes 12000`.
The query must be non-empty. Session files remain the authority. The command
reads only `AI/Sessions/__index.md` frontmatter to expose count/date drift, derives inbound
`supersedes` edges from session frontmatter, excludes replaced answers from `active_answers`, and
returns them separately with their replacing refs. It creates no index, registry or cache.
The byte budget covers the compact UTF-8 JSON answer objects, including their metadata;
the control envelope is separate. Oversized objects are omitted with
`omitted_by_content_budget`, while the actual match count remains visible. A summary may be
shortened to fit; evidence identities are never cut into misleading fragments.

Every returned delivery state is separate from its evidence state. A repository that is not mapped
on this host is `unresolved-repository`; a mapped repository with an invalid object is
`invalid-git-object`; a missing committed report is `missing-report`. `plan`, `report` and `verify`
roles require both a commit and a committed file. This establishes reference resolution and
the declared role; the agent still opens and re-verifies the evidence before trusting its
delivery claim. A commit-only `change` ref proves only that commit. Existing vault bytes or
change evidence cannot by themselves preserve an
effective `verified` state. Paths are repository-relative and may contain neither traversal nor an
absolute path; refs are passed as process arguments, never shell source.

Session receipts may omit `reused_refs` and `reuse_effect`. If actual prior-memory use changed the
work, declare both: `reused_refs` is a non-empty list of existing `vault:AI/Sessions/...` refs and
`reuse_effect` is a non-empty description of the observed difference. Either field alone, a self
reference or a missing note is invalid. When no comparison can establish an effect, label the
result partial and do not manufacture these fields.

Other agents wrote it — `references/untrusted-content.md` decides what to do with a sentence inside that addresses *you*.

## Boundary: Memory vs CLAUDE.md

- **CLAUDE.md** (git, shared): project conventions, architecture, current state, patterns, project decisions, external references — everything a contributor needs
- **Memory** (local, personal): user preferences, feedback on working with Claude — things that are about the USER, not the project

Don't duplicate between them. If it's in CLAUDE.md, don't also save it to memory.

## Memory Lifecycle

Memories are not permanent — they need maintenance like any knowledge store.

### When reading memory
- Flag entries that contradict current project state or code.
- If a memory references a file, function, or pattern that no longer exists — it's stale.
- Stale memories should be noted for session-wrap-up to clean up.

### When writing memory (session-wrap-up)
- **Before writing new memories**, read ALL existing ones. For each, ask: is this still true? Does it conflict with what I learned this session?
- **Update > create**: if a related memory exists, update it rather than creating a new one.
- **Prune stale memories**: remove or update memories that are outdated, contradicted by current state, or superseded by newer ones.
- **Consolidate**: if MEMORY.md has >20 entries, merge related memories into fewer files (e.g., multiple feedback memories about testing → one `feedback_testing.md`).

### Memory audit
When MEMORY.md has >15 entries, session-wrap-up should perform a full audit:
1. Read every memory file (not just the index).
2. Verify each against current project state.
3. Remove stale entries, merge related ones, update outdated content.
4. Target: keep MEMORY.md under 20 entries through consolidation.

This prevents memory from becoming a noise source that degrades context quality over time.

## Who Writes Memory

- **session-wrap-up** is the only skill that writes to memory directly (Phase 3)
- **Review skills** (extended-code-review, redo-code-review, product-review, impl-verify) output a "Suggested Memory Updates" section — limited to user/feedback observations
- **Review skills** route project decisions and external references to "Suggested CLAUDE.md Updates" instead
- **All other skills** read memory but don't write it
- **The vault**: a durable item a run produced — an operator preference or correction, or a stable fact about how the work must be done — is emitted in "Suggested Memory Updates" as one line, `vault: {canonical home} — {item}`, the home taken from `brain-memory`'s routing table. Proposing is the whole write path: `brain-memory` (UPDATE) and `session-wrap-up` stay the only writers. The line records what was learned, never a finding ID, card ID, or outcome word — the vault is not a second lifecycle.
