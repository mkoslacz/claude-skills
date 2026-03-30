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
  references/        # optional — templates, schemas (only session-wrap-up uses this)
install.sh           # symlinks all skills to ~/.claude/skills/
uninstall.sh         # removes symlinks
README.md            # pipeline docs, all 8 skills listed
```

## Architecture
Each skill is self-contained in its own directory. `SKILL.md` is the only required file. Frontmatter has `name` and `description` fields. The description includes trigger phrases that Claude Code uses to match slash commands.

Skills form a pipeline: bootstrap → review → plan → implement → verify → iterate.

## Key Conventions

### Naming
- Directories: kebab-case matching the skill name
- Skill files: always `SKILL.md` (uppercase)
- Output reports: `docs/audits/` for reviews, `docs/impl-guides/` for implementation

### Skill Structure
- YAML frontmatter: `name` + `description` (with trigger phrases)
- Body: markdown instructions for Claude — procedures, formats, guidelines
- Language: English (all skills)
- CLAUDE.md template: canonical template shared across kickstart, learn-project, session-wrap-up (~200 line limit)

### Writing Skills
- Be specific: file paths, commands, formats — not vague instructions
- Include pragmatism notes — don't over-engineer for small projects
- Output format must be defined (markdown template in code block)
- Versioned output files: `v{N}` suffix, auto-increment

## When Writing New Code

### Before implementing
- [ ] Read existing skills to understand the pattern
- [ ] Check README.md pipeline diagram for where the skill fits

### During implementation
- [ ] YAML frontmatter with name + description including trigger phrases
- [ ] Clear procedure (numbered steps)
- [ ] Output format defined in code block
- [ ] Save procedure with versioned file naming
- [ ] Guidelines/tips section at the end

### After implementing
- [ ] Run `./install.sh` to verify symlink creation
- [ ] Update README.md skills table and pipeline diagram
- [ ] Verify no overlap with existing skills' responsibilities

## Current State
- Branch: main
- 8 skills: kickstart, learn-project, extended-code-review, redo-code-review, product-review, impl-guide, impl-verify, session-wrap-up
- All skills in English, unified CLAUDE.md template

## Known Issues & Tech Debt
- session-wrap-up references `references/memory-schema.md` — only skill with a references/ dir. Could be inlined.
- redo-code-review says "all 25 areas" in step 2 but extended-code-review now has 22. Needs sync.

## Project Intelligence
- **Symlinks are instant**: edits to SKILL.md take effect immediately, no reinstall needed (symlinks point to repo files)
- **install.sh is idempotent**: safe to run multiple times, re-links existing skills
- **uninstall.sh only removes symlinks pointing into this repo**: won't touch manually created skills
- **Skill trigger matching**: Claude Code matches the `description` field in frontmatter — include all natural phrases a user might say
- **CLAUDE.md template unity**: three skills generate/update CLAUDE.md (learn-project creates, session-wrap-up updates, kickstart creates for new projects) — all use the same canonical template with ~200 line limit
