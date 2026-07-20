# Codex Skills

## Overview

This repository is a review-driven toolkit for Claude Code and Codex. It contains 15 skills: project onboarding, audits, planning, implementation, verification, session preservation, conversion and vault reviews, and shared operational memory.

Read [`CLAUDE.md`](CLAUDE.md) for the full project intelligence shared with Claude Code. This file is the Codex-specific entry point and must stay consistent with it.

## Installation

`./install.sh` creates safe symlinks for every skill in both:

- `~/.claude/skills/`
- `~/.codex/skills/`

It updates only symlinks already owned by this repository and leaves a same-named foreign symlink untouched. `./uninstall.sh` removes only this repository's symlinks.

The skills themselves are Markdown. The optional `brain-memory/setup/` bootstrap requires Bash, `jq`, the local Codex/Claude CLIs and, for semantic search, a separately verified SSH/Tailscale path.

## Project structure

```text
{skill-name}/
  SKILL.md
  references -> ../references
references/                         # shared review, memory and quality material
docs/audits/                        # versioned review reports
docs/impl-guides/                   # implementation and verification reports
brain-memory/setup/                 # portable shared-memory bootstrap
version.txt                         # single semver source of truth
CHANGELOG.md
install.sh / uninstall.sh
```

Every skill has `SKILL.md` and a `references -> ../references` symlink. Keep shared content in `references/` rather than duplicating it between skills.

## Skills

| Skill | Role |
|---|---|
| kickstart | Bootstrap a new project |
| learn-project | Discover an existing project and prepare its context |
| extended-code-review / redo-code-review / latest-changes-review | Full, delta and fast code review |
| product-review / ux-review / conversion-review / vault-review | Product, visual, e-commerce-conversion and Obsidian-vault reviews |
| merge-reviews | Consolidate audit reports |
| impl-guide / start-impl / impl-verify | Plan, implement and verify work |
| session-wrap-up | Preserve project context at session end |
| brain-memory | Shared Obsidian operational memory for Codex, Claude Code and OpenClaw |

## Shared Brain Memory

`brain-memory` is the portable procedure for Mateusz's shared Obsidian `AI/` memory: owner profile, working agreement, current state, session history and optional semantic search through `openclaw_memory`.

- Resolve the vault path only from `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json` (`vault_root`). Never copy a path from another machine.
- At relevant session start, read `<vault_root>/AI/__manifest.md`, then the working agreement and owner profile. Search `AI/Sessions/` before starting from zero.
- Write a new append-only `AI/Sessions/YYYY-MM-DD-HHMM-codex-<slug>.md` only for durable results: decisions, artifacts, non-obvious facts, useful failures, or user preferences. First distil and route every durable item to its canonical source, then record that routing in the note.
- Do not write to `Drafts/`, `Quicknotes/` or `Dashboards/`. `Bot/Inbox/` is the deliberate path to dispatch OpenClaw.
- Local vault access and MCP connectivity are separate. When MCP is unavailable, report `host-key-unverified` or `network-unverified` and continue with the local vault.

### Portable second-machine setup

The canonical files are:

- [`brain-memory/setup/README.md`](brain-memory/setup/README.md) — procedure and safety model;
- [`brain-memory/setup/PROMPT-OTHER-MACHINE.md`](brain-memory/setup/PROMPT-OTHER-MACHINE.md) — paste-ready Polish prompt for Codex;
- `setup.sh`, `doctor.sh`, `uninstall.sh` — dry-run-first installation, diagnostics and rollback.

The bootstrap stores the local path in XDG config, merges only marked global pointer blocks and SessionStart hooks, and preserves unrelated `hooks.json`, `settings.json`, `AGENTS.md`, and `CLAUDE.md` content.

Codex hook trust is a human step: after setup, inspect and trust the exact hook through `/hooks`; never use `--dangerously-bypass-hook-trust`. Session persistence is consciously manual — no untrusted Claude transcript receives broad write permission. `openclaw_memory` uses strict SSH host-key checking; validate the host fingerprint through an independent channel before enabling it.

ChatGPT Work desktop can use the vault only after the user grants local-folder access. Cloud ChatGPT and cloud Work need a separately approved remote MCP or tunnel and must not be reported as automatically connected.

## Working conventions

- Keep skill instructions in English; the user-facing second-machine prompt is Polish.
- Read existing skills and shared references before adding a skill.
- New skills require YAML frontmatter, a precise procedure, an output format, a `references` symlink, README/CLAUDE updates, a version bump and changelog entry when appropriate.
- Review reports live in `docs/audits/`; implementation artifacts live in `docs/impl-guides/`; names use versioned `v{N}` suffixes.
- `CLAUDE.md` and `AGENTS.md` hold portable project knowledge. Personal user preferences belong in operational memory, not repository documentation.
- Run `./install.sh` after changing a skill. Do not replace external symlinks or unrelated configuration.

## Current state

- Version: `1.9.0`.
- 15 skills; 24 code-review areas (17 core + 7 LLM/agentic); conversion-review carries its own 28 conversion areas; ux-review its own 18 UI/UX/data-architecture areas.
- Eight shared references: `claude-md-template`, `review-areas`, `memory-schema`, `suggested-updates-template`, `post-report-apply`, `quality-feedback-loop`, `baseline-allowlist`, `goal-loop`.
- `brain-memory` was added in `fc99660`: it includes a tested portable bootstrap, safe prompt, diagnostics, Codex/Claude skill installation, strict MCP safety boundaries, and a conscious distil→route→record session contract with an opt-in read-only quality check.
- Known limitation: a new Codex hook waits for manual trust. MCP health depends on DNS/Tailscale/SSH and is deliberately not inferred from a local vault being present.

## Critical project intelligence

- The shared-reference symlink pattern is essential: moving the repository breaks skills silently unless links are reinstalled.
- `install.sh` is idempotent for this repository's own links; run it instead of manually recreating symlinks.
- The review/implementation pipeline is user-driven. `/impl-guide --goal` prepares the handoff for Claude Code's built-in `/goal`; it is not a separate loop orchestrator.
- For large reviews and implementation work, follow the existing worktree/tag recovery protocol documented in [`CLAUDE.md`](CLAUDE.md).
