# Claude Skills

## Overview
A collection of Claude Code skills forming a review-driven development toolkit. Skills are installed via symlinks to `~/.claude/skills/` and invoked as slash commands.

## Tech Stack
- Format: Markdown (SKILL.md files with YAML frontmatter)
- Installation: Bash scripts (install.sh, uninstall.sh) creating symlinks
- No runtime dependencies — pure markdown consumed by Claude Code

## Project Structure
```
{skill-name}/
  SKILL.md           # required — skill definition with YAML frontmatter
references/          # shared files referenced by multiple skills
  claude-md-template.md  # canonical CLAUDE.md template (kickstart, learn-project, session-wrap-up)
  review-areas.md        # 22-area review checklist (extended-code-review, redo-code-review, latest-changes-review)
  memory-schema.md       # memory types, format, and read/write responsibilities (all skills that touch memory)
  suggested-updates-template.md  # shared format for Suggested CLAUDE.md/Memory Updates in reports
install.sh           # symlinks all skills to ~/.claude/skills/
uninstall.sh         # removes symlinks
README.md            # pipeline docs, all 10 skills listed
```

## Architecture
Each skill is self-contained in its own directory. `SKILL.md` is the only required file. Frontmatter has `name` and `description` fields. The description includes trigger phrases that Claude Code uses to match slash commands.

Skills form a pipeline: bootstrap → review → plan → implement → verify → iterate. `/latest-changes-review` runs anytime (reviews current diff only).

Shared content lives in top-level `references/` and is referenced by skills via relative path `references/filename.md`.

### Context Management Flow
Context flows bidirectionally across skills with a clear portability boundary:
- **CLAUDE.md** (in git, shared): project state, conventions, architecture, project decisions, external references — everything a contributor needs. Written by session-wrap-up, start-impl, learn-project, kickstart. Read by all skills.
- **docs/** (in git, shared): full review reports, implementation guides, verification reports — detailed artifacts that would bloat CLAUDE.md.
- **Memory** (local, personal): user preferences and feedback on working with Claude — things about the USER, not the project. Written only by session-wrap-up Phase 3. Read by all context-gathering skills. `project` and `reference` memory types are for purely personal context only.
- **"Suggested CLAUDE.md Updates"**: review skills output project decisions, PI additions, Known Issues updates, and pattern changes — routed to CLAUDE.md, not memory.
- **"Suggested Memory Updates"**: review skills and start-impl output only user/feedback observations (including anti-patterns) — personal preferences, not project knowledge.
- **"New Patterns This Guide Introduces"**: impl-guide previews architectural patterns before execution so implementing agents know what foundations to build first.
- **Known Issues lifecycle**: review skills feed findings in, start-impl/impl-verify/redo-code-review/session-wrap-up close resolved ones. Bidirectional flow prevents stale tech debt lists.
- **Portability rule**: would another contributor or new machine need this? → CLAUDE.md. Is it about the user personally? → memory.

## Key Conventions

### Naming
- Directories: kebab-case matching the skill name
- Skill files: always `SKILL.md` (uppercase)
- Output reports: `docs/audits/` for reviews, `docs/impl-guides/` for implementation

### Skill Structure
- YAML frontmatter: `name` + `description` (with trigger phrases)
- Body: markdown instructions for Claude — procedures, formats, guidelines
- Language: English (all skills)
- Shared content in `references/` — skills reference it, don't inline it

### Writing Skills
- Be specific: file paths, commands, formats — not vague instructions
- Include pragmatism notes — don't over-engineer for small projects
- Output format must be defined (markdown template in code block)
- Versioned output files: `v{N}` suffix, auto-increment
- Reference shared files instead of duplicating content
- End with a NEXT STEP section: which skill next + whether new session or current

## When Writing New Code

### Before implementing
- [ ] Read existing skills to understand the pattern
- [ ] Check README.md pipeline diagram for where the skill fits
- [ ] Check `references/` for content that could be shared

### During implementation
- [ ] YAML frontmatter with name + description including trigger phrases
- [ ] Clear procedure (numbered steps)
- [ ] Output format defined in code block
- [ ] Save procedure with versioned file naming
- [ ] Guidelines/tips section at the end

### After implementing
- [ ] Run `./install.sh` to verify symlink creation
- [ ] Update README.md skills table and pipeline diagram
- [ ] Update CLAUDE.md (skill count, Known Issues if relevant)
- [ ] Verify no overlap with existing skills' responsibilities

## Current State
- 10 skills with bidirectional context management
- All skills in English
- Shared references: claude-md-template.md, review-areas.md, memory-schema.md, suggested-updates-template.md

## Known Issues & Tech Debt
- session-wrap-up/SKILL.md loaded via skill system may show stale text until symlink cache refreshes — the file itself is correct — cosmetic

## Project Intelligence

### Critical Paths
- **Shared references pattern**: skills say "read `references/review-areas.md` from the skill directory" — this works because symlinks point to the repo, so `../references/` resolves to repo's top-level `references/`
- **CLAUDE.md template unity**: three skills generate/update CLAUDE.md (learn-project creates, session-wrap-up updates, kickstart creates for new projects) — all reference `references/claude-md-template.md`
- **Memory instructions are centralized**: all skills reference `references/memory-schema.md` — no inline instructions. Each skill adds only a one-line focus hint. This prevents drift when the schema changes

### Gotchas
- **Symlinks are instant**: edits to SKILL.md take effect immediately, no reinstall needed
- **install.sh is idempotent**: safe to run multiple times, re-links existing skills
- **uninstall.sh only removes symlinks pointing into this repo**: won't touch manually created skills
- **"Always Allow" in Claude Code is session-scoped**: doesn't persist to settings.json. Phase 4 of session-wrap-up proposes project-level allowlist entries for durability

### Things That Look Wrong But Aren't
- **Skills are globally installed** (`~/.claude/skills/`): available in every project, not per-repo — this is intentional
- **Pipeline is user-driven**: skills suggest next steps but never auto-invoke each other. User reviews output between steps

### Tool & Workflow Notes
- **Skill trigger matching**: Claude Code matches the `description` field in frontmatter — include all natural phrases a user might say
- **latest-changes-review smart scope**: default reviews uncommitted + last code-changing commit, skipping context-only commits. Accepts numeric arg for N last code commits. Old name "quick-fix" still works
- **start-impl root cause philosophy**: cards are symptoms pointing at problem classes. Agent greps for all occurrences, fixes at the right abstraction level (≤2 inline, 3+ extract shared mechanism)
- **"Suggested CLAUDE.md Updates" are advisory**: review skills output suggestions in reports but never modify CLAUDE.md directly — user or session-wrap-up applies them
- **Memory vs CLAUDE.md boundary**: CLAUDE.md = project knowledge in git. Memory = personal knowledge local to user's machine. `project`/`reference` memory types rarely used. When in doubt → CLAUDE.md
- **session-wrap-up is the memory writer**: only skill that writes memory. Review skills + start-impl suggest updates in reports. session-wrap-up harvests from `docs/audits/` and `docs/impl-guides/`
- **kickstart has an existing-project guard**: Phase 0 checks for source code. If not empty, offers `/learn-project` instead
- **PI has sub-categories and overflow rules**: max ~5 entries per sub-section, overflow moves to `docs/`. session-wrap-up consolidates before adding
- **Memory has lifecycle management**: session-wrap-up audits when >15 entries, consolidates to keep under 20. `references/memory-schema.md` defines the full lifecycle
- **Known Issues is bidirectional**: review skills feed findings in, implementation/verification/wrap-up skills close resolved ones
