---
name: session-wrap-up
description: >
  End-of-session wrap-up that preserves project context for future fresh sessions.
  Use this skill when ending a Claude Code session, wrapping up work, or when the user
  says things like "wrap up", "end session", "save context", "session done", "let's stop here",
  "commit everything and save notes", "preserve session", or any variant of finishing a work session.
  Also trigger when the user wants to update project memory, sync CLAUDE.md, or prepare
  handoff context for the next session. This skill should be used proactively at the end of
  any long coding session even if the user just says "done" or "that's it for today".
---

# Session Wrap-Up

This skill does one essential thing: makes CLAUDE.md so good that a fresh session can work like an expert on this codebase from the first message. Everything else is secondary.

Four phases. No ceremony.

## Phase 1: Commit & Push

Get the code safe first.

1. `git status` and `git diff` to see what's uncommitted.
2. If uncommitted changes exist:
   - Group related changes into logical commits with messages that explain the *why*.
   - WIP changes? Ask the user: commit as WIP, stash, or leave?
3. Push to remote. If no upstream, ask the user.
4. Mention any open PRs as a reminder.

## Phase 2: Update CLAUDE.md

**This phase UPDATES the existing CLAUDE.md — it does not recreate it from scratch.** Preserve the existing structure and weave new knowledge into existing content. If no CLAUDE.md exists, run the First Run discovery process (see below) to create one.

### How to Extract What Matters

You have two sources of knowledge:

1. **Your session memory.** You know what you did, what decisions you made, what surprised you, what broke, what was confusing. This is your primary source — use it.
2. **The diff.** Run `git diff HEAD~N..HEAD --stat` (where N = number of commits you made this session) to see the full scope of changes. Scan the actual diff for anything you might have forgotten.

For each significant thing that happened, ask:
- Would a new session need to know this to avoid wasting time?
- Would a new session get this wrong without being told?
- Did I discover something about the codebase that isn't obvious from reading the code?

If yes to any — it goes into CLAUDE.md.

### What to Update

Open the existing CLAUDE.md. Update these sections — create them if they don't exist, skip any that genuinely didn't change. The canonical section structure is:

**Overview** — Only touch if the project's scope or direction shifted this session.

**Tech Stack** — Add/update if dependencies changed. Include a word about *why* each non-obvious dependency exists.

**Project Structure** — Update if new directories or significant files were created.

**Architecture** — Reflect architectural changes. For complex architecture, keep details in `docs/architecture.md` and link from here.

**Key Conventions** — Add conventions established this session. Remove abandoned ones. This includes coding patterns, naming rules, git workflow, how the user prefers to work (commit style, testing frequency, etc.). Sub-sections: Naming, Error Handling, Testing, Code Style.

**When Writing New Code** — Update checklists if new patterns or requirements emerged. Sub-sections: Before implementing, During implementation, After implementing.

**Module Template** — Update if the module pattern changed or a new one was established.

**Current State** — Rewrite to reflect NOW:
```
Branch: feature/auth (ahead of main by 12 commits)
Tests: 47 passing, 2 failing (test_payment_webhook — Stripe mock outdated)
Stashes: 1 — "WIP: experimental caching approach"
```

Include **Active Task Handoff** here if the session ends with work in progress. This isn't "Next Steps" (planned future work). This is "I was literally in the middle of this":
```
What I was doing: Implementing rate limiting for API routes
Where I stopped: Middleware works for GET. POST routes bypass it due to router ordering.
The problem: Rate limit middleware needs to run before body parser for POST, but that breaks file uploads.
Next concrete step: Split into two middlewares — one pre-body-parser for GET, one post for POST with different limits.
Files: src/middleware/rateLimit.ts, src/api/index.ts (lines 45-80)
```
Remove the handoff once the task is picked up and completed in a future session.

**Known Issues & Tech Debt** — Remove resolved items. Add new ones with impact (high/medium/low).

**Project Intelligence** — This is the crown jewel. This section captures knowledge that makes the difference between a new session fumbling around and one that works like a veteran. Use whichever of these sub-categories are relevant, skip empty ones:

- **Critical Paths** — "If you touch X, you'll break Y because Z." Include file paths.
- **Gotchas** — Things that surprised you. "The ORM doesn't support nested writes — use raw SQL for order+items creation."
- **Debugging Playbook** — Symptom -> cause -> fix. Grows with every debugging session.
- **Third-Party Quirks** — "Stripe returns 200 even on failed charges — check the `status` field."
- **Things That Look Wrong But Aren't** — Prevents future sessions from "fixing" intentional code. "The duplicate query in user-loader warms the connection pool — removing it causes cold-start timeouts."
- **Tool & Workflow Notes** — "Always run `npm run generate` after changing .graphql files."

**Environment & Setup** — Update if env vars, setup steps, or tooling changed.

### Discipline

- **CLAUDE.md target size depends on project complexity:** ~100-150 lines for small projects (1-5 files), ~200-300 for medium (10-30 modules), up to ~500 for large (50+ modules). Hard cap: 500 lines. If a section exceeds ~30 lines, move details to `docs/` and keep a summary + link.
- **Update, don't append.** Rewrite sections to incorporate new knowledge into existing text. If CLAUDE.md is growing, you're doing it wrong.
- **Prune.** Completed next-steps? Remove. Resolved issues? Remove. Fixed gotchas? Remove. Stale information is worse than no information.
- **Be concrete.** "Use error boundaries" is useless. "Wrap route pages in `ErrorBoundary` from `src/components/ErrorBoundary.tsx`" is actionable.

### Quick Validation

After writing, re-read CLAUDE.md once. If a new session reading this would still be confused about something important you know, add it. If something reads as filler that adds no value, cut it.

## Phase 3: Update Memory

CLAUDE.md is shared (git). Memory is personal — it lives in `~/.claude/projects/{project}/memory/` and persists across sessions on YOUR machine. Use it ONLY for things about the USER, not the project.

Read `references/memory-schema.md` from the skill directory for the full schema, types, and decision heuristic.

### Harvest suggestions from reports

Before extracting from conversation, check reports generated this session in `docs/audits/` and `docs/impl-guides/`. Look for "Suggested Memory Updates" and "Suggested CLAUDE.md Updates" sections. If multiple reports suggest the same thing, apply once (deduplicate).

- **Suggested CLAUDE.md Updates** → apply in Phase 2 (go back and update CLAUDE.md if not done yet)
- **Suggested Memory Updates** → include in the memory harvest below

### Portability test

Before writing ANY memory, ask:
1. **Would another contributor or a new machine need this?** → CLAUDE.md (Phase 2), not memory
2. **Is this about the USER, not the project?** → memory

Project decisions, external tool references, architectural rationale → CLAUDE.md Project Intelligence. Only personal preferences and feedback go to memory.

### What to harvest from this session

Review the conversation and extract memories that are about the **USER**, not the project. For full type definitions, format, and heuristic, see `references/memory-schema.md`.

- **`user`** — role, expertise, communication preferences, technical preferences
- **`feedback`** — corrections ("don't do X"), validations ("yes, exactly like that"), work style preferences
- **`project`** — personal cross-project context only (e.g., "I also maintain project Y"). **NOT for** project decisions — those go in CLAUDE.md
- **`reference`** — personal bookmarks only. **NOT for** team-level tools — those go in CLAUDE.md > Tool & Workflow Notes

### How to write memories

For each memory worth saving:

1. Check if a related memory already exists — update rather than duplicate.
2. Write a memory file with frontmatter:

```markdown
---
name: {short name}
description: {one-line — used for relevance matching in future sessions}
type: {user|feedback|project|reference}
---

{Content. For feedback/project types, structure as:}
{Rule or fact.}
**Why:** {reason the user gave or you inferred}
**How to apply:** {when/where this matters}
```

3. Add a one-line pointer to `MEMORY.md` (the index file). Keep entries under 150 chars. If MEMORY.md doesn't exist, create it.

### What NOT to save

- Code patterns, conventions, architecture — that's CLAUDE.md
- Git history, recent changes — `git log` is authoritative
- Debugging solutions — the fix is in the code
- Anything already in CLAUDE.md
- Ephemeral task details only useful in this session

### Discipline

- **Don't force it.** Some sessions produce zero memories. That's fine — don't manufacture filler.
- **Update > create.** If a memory exists about the user's role, update it with new context.
- **Prune stale memories.** If you notice a memory that's no longer true, remove it.
- **Short session (<15 min)?** Skip this phase unless the user explicitly gave feedback or preferences.

## Phase 4: Allowlist & Finalize

### Allowlist

Analyze what bash commands and tools you used repeatedly this session. Check the current allowlist:
```bash
cat .claude/settings.json 2>/dev/null
```

If you used commands 3+ times that aren't already allowlisted, propose additions. Safety rules:
- Specific over broad: `Bash(npm run test*)` not `Bash(npm:*)`
- Never allowlist destructive commands (rm -rf, force push, reset hard, DROP)
- Project-level `.claude/settings.json`, not user-level
- Merge with existing settings, don't replace

Show proposals to user, apply only what they approve.

### Commit & Verify

```bash
git add CLAUDE.md docs/ .claude/settings.json
git commit -m "chore: session wrap-up [session-wrap-up]"
git push
git status  # should be clean
```

Print a brief summary:
```
Session wrap-up complete:
  N commits pushed
  CLAUDE.md updated: [which sections]
  Memory: [N new / N updated / no changes]
  Allowlist: [N new patterns / no changes]
  Task handoff: [yes — brief description / none]
  Working tree clean
```

## First Run: No Existing CLAUDE.md

When there's no CLAUDE.md yet (or it's a bare placeholder), create one now. You're wrapping up a session — you already have context from the work you just did. Combine that with a quick scan:

1. Read README, package manifest (package.json / pyproject.toml / etc.), main entry point.
2. Run `ls` on key directories to understand structure.
3. Use what you already know from the session — decisions made, patterns observed, what surprised you.

Write CLAUDE.md using the template from `references/claude-md-template.md` in the skill directory, filled with REAL content from what you know and just discovered. No placeholder brackets — every section must have actual values from this project.

This is not a deep discovery (that's `/learn-project`). This is capturing what you know NOW so the next session isn't starting blind.

## What NOT to Put in CLAUDE.md

LLMs tend to write filler that feels productive but wastes space and misleads. Actively avoid:

- **Vague summaries**: "Updated several files to improve functionality" — says nothing, cut it.
- **Restating the obvious**: "The src/ directory contains source code" — anyone can see that.
- **Changelog entries**: "Session 2025-03-15: fixed auth bug, added rate limiting" — CLAUDE.md is a snapshot of NOW, not a history log. If it happened and is still relevant, it's reflected in the current state. If it's resolved, it's gone.
- **Aspirational content**: "We should consider implementing caching" — either it's a concrete Next Step with priority, or it doesn't belong.
- **Generic best practices**: "Always write tests for new code" — unless this project has a specific testing convention that differs from standard practice.
- **Emotional language**: "This was a challenging session" — irrelevant to the next session's ability to work.
- **Meta-commentary about the wrap-up process itself**: "Updated CLAUDE.md as part of session wrap-up" — the reader doesn't care how it got here.

The test: if you remove a line and a new session would work exactly the same, that line is filler. Remove it.

## Edge Cases

- **Nothing to commit**: Still update CLAUDE.md — exploration sessions produce learnings.
- **No existing CLAUDE.md**: Run the First Run discovery process above.
- **Very short session (<15 min)**: Just update Current State, Known Issues, and Project Intelligence.
- **Merge conflicts on push**: Help resolve. Never force-push.

## NEXT STEP

This is the end of a session — no next skill. Remind the user what to start with in the **next session** based on project state:
- Active task handoff exists → pick up where you left off
- Implementation in progress → `/start-impl` or `/impl-verify`
- Iteration complete → `/redo-code-review` to measure progress
- No active work → `/extended-code-review` or `/product-review` for the next improvement cycle
