# Memory Schema

Shared reference for skills that read or suggest updates to memory. It governs
three deliberately separate channels: personal Claude memory, qualifying V3
session receipts, and one compact terminal continuation per completed
top-level invocation. They have different readers, retention, and writers;
never use one as a fallback or duplicate for another.

## Three Memory Channels

| Channel | Location | Purpose | Writer boundary |
|---|---|---|---|
| Personal Claude memory | `~/.claude/projects/{project}/memory/` and `~/.claude/memory/` | User-specific preferences and personal context | `session-wrap-up` only, after conscious review |
| Shared V3 session receipt | configured `<vault_root>/AI/Sessions/` | One durable, routed receipt for a real session | `session-wrap-up` or `/brain-memory`, only when the session qualifies |
| Terminal continuation | configured `<vault_root>/AI/Continuations/` | One compact, append-only pointer for each completed top-level invocation | the common terminal contract after that invocation's own gates |

The continuation is advisory output, not personal memory, a V3 session note, a
report copy, a graph event, or a Bot dispatch. It records the finalized
handoff and its bounded references exactly once; a retry with the same terminal
facts is idempotent.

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

## Who Writes Personal Claude Memory

- **session-wrap-up** is the only skill that writes personal Claude memory directly (Phase 3)
- **Review skills** (extended-code-review, redo-code-review, product-review, impl-verify) output a "Suggested Memory Updates" section — limited to user/feedback observations
- **Review skills** route project decisions and external references to "Suggested CLAUDE.md Updates" instead
- **All other skills** read personal Claude memory but do not write it

## Session-Note Contract Versions

The shared brain memory's V3 session channel (`<vault_root>/AI/Sessions/`, written by session-wrap-up Phase 3c and by `/brain-memory`) is separate from personal Claude memory and from terminal continuations. It lives in an Obsidian vault, not under `~/.claude/`, and Codex and OpenClaw read it too. Its session notes carry their own version, `session_contract`, and that is what `V3` means in the memory layer — it is unrelated to the review lineage graph's format version.

- **V3** is the current contract. A qualifying note carries the frontmatter fields listed once in the brain-memory skill ("How to write it") plus a non-empty `## Routing pamięci` table — one row per durable item, its kind, its canonical home or its `session-only` reason, and the action taken. It keeps inputs, outputs and role-labelled proof apart, so a plan, a change, a verification and a deployment stay distinguishable to a reader and to semantic retrieval.
- **V2 stays machine-legal.** The session log is append-only and is never rewritten, so the read-only linter accepts a vault declaring either contract, and under V3 it treats notes older than the vault's declared cutover as historical rather than failing them. V2 has no record/delivery-state pair, no compact summary field and no role-labelled provenance — in it a plan and a delivered change look the same.
- **The declaration is not in this repo.** The contract a vault actually runs is `session_contract:` in that vault's own `AI/Sessions/__manifest.md`, resolved at write time. The vault is machine-local and may be absent entirely; when it is, there is no session-note contract to satisfy and the write is skipped — never guessed, never approximated from this file.

Two nearby counters mean something else:

- `schema_version: 1` in `~/.config/brain-memory/config.json` versions that config file, not the notes.
- Lineage **V4** (`references/lineage-v4.md`) is the on-disk format version of an unrelated subsystem — the repo-local review lineage graph. The two numbers are independent; a V3 note may point at a frontier in that graph, but neither versions the other.

## Terminal Continuation Contract

After a top-level skill has completed its own report, graph, and quality gates,
its literal terminal marker routes finalized facts through the shared terminal
contract. The result contains one exact handoff, one primary action, one
proactive recommendation, an immutable `handoff_digest`, and independent
`memory_write` / `handoff_delivery` facts. The local writer accepts the
complete prepared payload (never its `record` field alone), rederives and
validates its canonical record, then persists it only under the configured
`AI/Continuations/`. It does not read the network, MCP, SSH, a Bot queue, or
the project graph.

Each new continuation uses `continuation_contract: 2`, a stable
`continuation_id`, terminal boundary, bounded portable references, routing
facts, and the exact digest-bound handoff. It is append-only and idempotent
for identical terminal facts. Before writing, repository code reports
`memory_write: pending` and `handoff_delivery: unobserved`; after a local
writer attempt it may report the final `memory_write` result with
`handoff_delivery: host_required`. A handoff in stdout, a hook, or a local
vault write is not proof that the user saw it, so repository code never reports
`shown`; only a host-owned renderer outside this contract may attest that
state. A failure to write remains visible with the same handoff intact; it
never causes a silent skip, another host's path, a V3 session receipt, or a
fallback write to `Bot/Inbox`, `Drafts/`, `Quicknotes/`, or `Dashboards/`.

Historical v1 continuation manifests and records remain readable by the
writer's read-only validator and are never rewritten; the v2 boundary applies
only to newly created pointers.

The continuation writer is invoked once, not as a new skill invocation. It
must not create another continuation, a V3 session record, a graph event, a
case, an attempt, an integration, a verification, a release, or an artifact.
Use `brain-memory/setup/doctor.sh --continuation-quality` for read-only
inspection; `--continuation-quality-only` remains valid before the first
continuation and does not require `AI/Sessions/`.
