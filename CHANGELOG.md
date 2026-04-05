# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
