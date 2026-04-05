# Versioning Feature Scope

**Source:** conversation findings (2026-04-05)
**Type:** feature proposal
**Status:** approved scope, ready for impl-guide

## Context

claude-skills toolkit has no versioning policy (`No versioning policy — appropriate for a markdown-only toolkit`). User decided to add one: single semver for the whole toolkit (not per-skill). This touches multiple skills cross-cuttingly.

## Decisions Made

| Decision | Chosen | Rejected | Why |
|----------|--------|----------|-----|
| Versioning granularity | One semver for whole toolkit | Per-skill versions | Skills change together, less maintenance |
| Changelog scope | Per release version | Per session / per skill | Standard practice, useful for users |
| Changelog display | CLI parameter or UI click on version | Separate command | Integrated experience |

## Findings / Proposals

| # | Severity | Area | Problem | Proposed Fix |
|---|----------|------|---------|-------------|
| 1 | medium | All skills | Skills don't display their version when invoked | Add toolkit version to skill output header (read from single source of truth) |
| 2 | medium | session-wrap-up | No changelog generation on version bump | session-wrap-up should generate/update CHANGELOG.md when bumping version |
| 3 | medium | kickstart | No changelog setup for new projects | kickstart should create CHANGELOG.md alongside other project files |
| 4 | medium | start-impl | No changelog entry after implementation | start-impl should append entries to CHANGELOG.md after completing cards |
| 5 | medium | review areas | Area 11 (DevOps) checks versioning but not changelog presence | Area 11 should flag missing CHANGELOG.md for projects with versioning policy |
| 6 | low | toolkit itself | No version.txt or equivalent exists | Create version source of truth (version.txt or package.json — TBD by impl-guide) |
| 7 | low | UI/output | No way to view changelog from CLI | Skills should support a version/changelog display mechanism |

## Scope Boundaries

**In scope:**
- Single semver for toolkit (version.txt or similar)
- CHANGELOG.md generation and maintenance across pipeline
- Version display in skill output
- Changelog display mechanism

**Out of scope:**
- Per-skill versioning
- Automated release (GitHub releases, tags CI) — manual for now
- Changelog format enforcement tool (keep it markdown, human-readable)

## Cross-cutting Impact

Skills affected: kickstart, learn-project, session-wrap-up, start-impl, extended-code-review (area 11), redo-code-review, impl-verify, all skills (version in output header).

Shared references potentially affected: review-areas.md (area 11), claude-md-template.md (Versioning section guidance).
