# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.7.0] - 2026-07-19

### Added

- brain-memory now requires conscious `distil → route → record` handling for new qualifying session notes: direct preferences, stable facts, live decisions, environment facts and reusable lessons each have an explicit canonical destination or a documented session-only reason
- `doctor.sh --session-quality` is an opt-in, read-only linter for the v2 session contract; it leaves historical append-only notes untouched and can enforce the contract only after an explicit cutoff

### Changed

- Codex, Claude Code and global managed memory prompts now name preferences, durable facts and useful failures, require routing before a session note, and explicitly retain the no-auto-transcript safety boundary
- managed SessionStart hook scripts advance to v2; reinstall safely upgrades existing v1 scripts while uninstall continues to recognise both owned versions

## [1.6.1] - 2026-07-18

### Fixed

- brain-memory SessionStart hooks and managed global pointers now treat `openclaw_memory` as optional, so a `--skip-mcp` installation directs agents to the local vault instead of implying a live semantic-search connection
- session-writing guidance now distinguishes event time from record time and supports portable artifact identifiers plus explicit supersession links
- Claude's start hook now recognizes only the vault itself or its descendants and always emits absolute `AI/` paths from within nested vault directories

## [1.6.0] - 2026-07-18

### Added

- brain-memory skill (14th skill): shared Obsidian `AI/` operational memory for Codex, Claude Code and OpenClaw, including owner/context recall, semantic MCP search guidance, append-only session notes and durable working-agreement updates
- portable `brain-memory/setup/` bootstrap for a second machine: explicit local vault path, dry-run-first installation, XDG-local config, idempotent marked hook/pointer merging, `doctor.sh`, safe rollback and a paste-ready Polish Codex prompt
- support for global skill symlinks in both `~/.claude/skills/` and `~/.codex/skills/`

### Security

- MCP bootstrap requires exact SSH arguments with strict host-key checking, preserves conflicting existing configuration and reports host-key/network state independently from local vault access
- session persistence remains conscious and append-only; no untrusted Claude transcript is automatically given broad write access
- installer leaves symlinks owned by another location untouched

## [1.5.0] - 2026-07-10

### Added

- vault-review skill — 20-area quality audit of an AI-agent-populated Obsidian vault (13th skill): notes, facts, intelligence, and artifacts, with root-cause tracing to the bot's config files ([BOT]/[CONTENT]/[HUMAN]/[MIXED] finding classes), a Bot Repair Guide + Cleanup Plan + Development Proposals in the report, vault read-only safety protocol (fs-watcher awareness, no sensitive data in reports, backup-first cleanups), and cross-repo output (report saved in the bot workspace's docs/audits/, e.g. OpenClaw's `~/.openclaw/workspace`)

## [1.4.0] - 2026-06-02

### Added

- impl-guide `--goal` mode: emits a handoff package for Claude Code's built-in `/goal` command — a stable goal-doc with goal-level business acceptance criteria plus a paste-ready completion condition — so the implement → verify → re-plan loop (start-impl → impl-verify → business-verify → impl-guide) runs autonomously until a verifiable end state or a guardrail stop
- `references/goal-loop.md`: single source of truth for the `/goal` handoff package — goal-doc template, condition-string template, the verifiable-condition requirement, guardrail rationale (max 5 iterations, stall window 2, regression/integrity guards), and the inline business-verify step

## [1.3.0] - 2026-04-08

### Added

- Per-card model routing: impl-guide assigns `Model: opus` or `Model: sonnet` to each card based on complexity/scope criteria. start-impl reads the field and passes it to Agent tool's `model` parameter, enabling mixed-model workstreams

## [1.2.0] - 2026-04-08

### Added

- ux-review skill — 17-area visual UX audit with screenshots (12th skill)
- start-impl worktree isolation with tag anchoring (`impl-save/{letter}`) to prevent branch loss on worktree cleanup
- Worktree merge protocol: orchestrator validation, cherry-pick conflict handling, mandatory round-level commits, timeout/crash recovery
- impl-guide auto-detects latest report in `docs/audits/` when no path argument given

### Fixed

- session-wrap-up version check no longer skips silently — always asks user about bump when code-changing commits exist
- review-areas area 11 changelog check now verifies latest entry matches current manifest version (bump without changelog = medium finding)

## [1.1.0] - 2026-04-05

### Added

- Toolkit versioning: `version.txt` as single source of truth (semver)
- `CHANGELOG.md` with Keep a Changelog format
- Version display in all 11 skills (report metadata or chat header)
- Changelog generation in session-wrap-up, kickstart, and start-impl on version bump
- Changelog awareness in review area 11 and CLAUDE.md template
- Versioning section in README.md

## [1.0.0] - 2026-04-05

### Added

- 11 skills forming review-driven development pipeline: kickstart, learn-project, extended-code-review, redo-code-review, latest-changes-review, product-review, merge-reviews, impl-guide, start-impl, impl-verify, session-wrap-up
- Shared references system (7 files: claude-md-template, review-areas, memory-schema, suggested-updates-template, post-report-apply, quality-feedback-loop, baseline-allowlist)
- Bidirectional context management across CLAUDE.md, docs/, and memory layers
- 24 review areas (17 core + 7 LLM/agentic)
- Parallel agent execution for code reviews and implementation on large projects
- Install/uninstall scripts with idempotent symlink management
