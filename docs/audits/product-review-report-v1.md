# Product Review — v1

## Audit metadata
- **Date:** 2026-04-03 09:11:57
- **Branch:** main
- **Commit:** 04e5382 — chore: session wrap-up — add docs/ to project structure
- **Reviewer:** Claude (product-review skill)

## Project profile
- **Type:** Developer toolkit (collection of Claude Code skills — markdown consumed by LLM)
- **Target user:** Developer using Claude Code who wants persistent project context, structured reviews, and guided implementation workflows across sessions
- **Core problem:** Every Claude Code session starts from zero — no memory of conventions, no structured review process, no implementation continuity
- **Maturity:** Beta — 10 skills fully implemented, pipeline complete, used by creator in production. Not yet widely adopted externally.

## Current feature map

| # | Feature | Status | Completeness | Entry point | Notes |
|---|---------|--------|--------------|-------------|-------|
| 1 | New project bootstrap (kickstart) | complete | 95% | `/kickstart` | 8-phase scaffold with interview, stack templates, CLAUDE.md generation |
| 2 | Existing project discovery (learn-project) | complete | 95% | `/learn-project` | Non-invasive deep scan, pattern extraction, CLAUDE.md creation |
| 3 | Full code audit (extended-code-review) | complete | 95% | `/extended-code-review` | 24-area review, parallel agents for large projects, quality script execution |
| 4 | Delta code audit (redo-code-review) | complete | 95% | `/redo-code-review` | Full re-audit with previous version comparison, delta dashboard |
| 5 | Fast change review (latest-changes-review) | complete | 90% | `/latest-changes-review` | Smart scope detection, area selection by change type, chat-only output |
| 6 | Product analysis (product-review) | complete | 90% | `/product-review` | 14-area analysis, feature map, prioritized proposals |
| 7 | Implementation planning (impl-guide) | complete | 95% | `/impl-guide <report>` | Cards with DoD, workstream grouping, execution plan |
| 8 | Implementation execution (start-impl) | complete | 95% | `/start-impl` | Parallel agents per workstream, root cause philosophy, quality feedback loop |
| 9 | Implementation verification (impl-verify) | complete | 95% | `/impl-verify` | Per-card DoD verification, holistic consistency audit, completion scoring |
| 10 | Session context preservation (session-wrap-up) | complete | 95% | `/session-wrap-up` | CLAUDE.md update, memory harvest, allowlist proposals, version check |
| 11 | Shared review checklist (review-areas.md) | complete | 95% | Referenced by review skills | 24 areas (17 core + 7 LLM/agentic) |
| 12 | CLAUDE.md template (claude-md-template.md) | complete | 95% | Referenced by 3 skills | Size-proportional, 12-section template with pruning rules |
| 13 | Memory schema (memory-schema.md) | complete | 95% | Referenced by all skills | 4 types, lifecycle, audit mechanism |
| 14 | Quality feedback loop (quality-feedback-loop.md) | complete | 90% | Referenced by impl/review skills | 3-tier system, fallback hierarchy |
| 15 | Installation system (install.sh/uninstall.sh) | complete | 85% | `./install.sh` | Idempotent symlink management, safety checks |
| 16 | Documentation (README.md) | complete | 90% | README.md | Pipeline diagram, workflow examples, report paths |

## Development proposals (sorted by impact x effort)

| # | Proposal | Impact | Effort | Priority | Description | Rationale |
|---|----------|--------|--------|----------|-------------|-----------|
| 1 | Skill self-test / smoke test | high | medium | P0 — strategic | A way to validate that skills produce expected output structure on a sample project | No way to catch regressions when editing skills. A markdown toolkit has no tests today — one broken frontmatter or missing reference silently degrades output |
| 2 | Skill composition / chaining | high | high | P1 — strategic | Allow defining multi-skill sequences (e.g., "review-and-plan" = extended-code-review + impl-guide) | User must manually run skills one by one, remembering next steps. Workflow templates would reduce friction for the most common sequences |
| 3 | Changelog / release notes skill | medium | low | P1 — easy win | A skill that generates a changelog from git history + CLAUDE.md changes between two points | Natural complement to session-wrap-up and versioning policy. Currently the user has to manually piece together what changed |
| 4 | Skill catalog / discovery command | medium | low | P1 — easy win | A lightweight `/skills` or `/help-skills` that lists all installed skills with one-line descriptions and shows the pipeline | User must remember skill names or check README. No built-in discovery beyond Claude Code's fuzzy matching |
| 5 | Partial / selective review | medium | medium | P1 — strategic | Allow scoping extended-code-review to specific areas or directories (e.g., `/extended-code-review areas:1,5,7 path:src/api/`) | Full 24-area audit is heavy. Sometimes user only cares about security + error handling in one module |
| 6 | Report comparison view | medium | medium | P2 — quality of life | A skill or mode that side-by-side compares two audit versions beyond what redo-code-review provides (e.g., area-by-area rating changes) | redo-code-review shows delta but in a single report. A focused comparison view would make trend tracking easier |
| 7 | Custom review areas | medium | high | P2 — strategic | Allow users to define project-specific review areas beyond the 24 built-in ones | Domain-specific concerns (e.g., HIPAA compliance, accessibility AA, i18n) don't fit standard areas. Plugin-like extension point |
| 8 | Dry-run mode for start-impl | low | low | P2 — easy win | Show what start-impl would do without actually implementing — list cards, agents, rounds, file scopes | User can currently only review the impl-guide. A dry-run would show the actual execution plan with resolved dependencies |

## Gaps in existing features

| # | Feature | What is missing | Severity | Recommendation |
|---|---------|-----------------|----------|----------------|
| 1 | Installation (install.sh) | No verification that symlinks work after creation — no "installed N skills successfully" with list | low | Add post-install verification: resolve each symlink back to SKILL.md, print summary |
| 2 | Installation (install.sh) | No support for installing a subset of skills | low | Accept optional skill names as arguments; default to all |
| 3 | latest-changes-review | No way to persist a fast review to file when user decides it was significant enough | low | Add optional `--save` flag that writes to docs/audits/ |
| 4 | extended-code-review | No progress feedback during parallel agent execution — user waits in silence | medium | Add per-agent completion messages as agents finish (e.g., "Areas 1-4 complete, merging...") |
| 5 | impl-guide | No way to select/exclude specific proposals from a product review — all-or-nothing | medium | Accept filter argument: `/impl-guide report.md include:1,3,5` or `exclude:2,4` |
| 6 | session-wrap-up | Phase 4 allowlist proposals have no "diff" view — user sees full proposed settings, not what changed | low | Show only delta: "adding N new entries" with the specific additions listed |
| 7 | Shared references | No validation that all skill dirs have the references symlink intact | low | Add a check in install.sh or a standalone verify script |
| 8 | CLAUDE.md template | No guidance for monorepo / multi-service projects (single CLAUDE.md vs per-service) | medium | Add a monorepo section to the template with recommended structure |

## Product quick wins
1. **install.sh summary output** — print "Installed N skills: kickstart, learn-project, ..." after symlinking. 10 minutes of work, immediate usability improvement.
2. **impl-guide proposal filter** — accept `include:` / `exclude:` argument to select which proposals to turn into cards. Saves the user from manually editing the report before running impl-guide.
3. **Dry-run mode for start-impl** — print execution plan (rounds, agents, cards, file scopes) without implementing. Trivial to add since the plan is already parsed.
4. **latest-changes-review save option** — when the review surfaces something significant, let the user save it to docs/audits/ with `--save`. Prevents loss of valuable feedback.
5. **Skill discovery listing** — add a simple `/skills` command that lists all installed skills with their trigger phrases and the pipeline diagram.

## Roadmap proposal

### Phase 1: Now (quick wins, <1 day each)
- [ ] install.sh: post-install verification and summary output
- [ ] impl-guide: proposal filter (`include:` / `exclude:` argument)
- [ ] start-impl: dry-run mode (print plan without executing)
- [ ] latest-changes-review: optional `--save` flag for persisting to file
- [ ] Skill discovery: `/skills` listing command

### Phase 2: Next (medium effort, 1-3 days each)
- [ ] extended-code-review: progress feedback during parallel agent execution
- [ ] Partial / selective review: scope by areas and/or paths
- [ ] CLAUDE.md template: monorepo guidance section
- [ ] Shared references: symlink integrity check in install.sh

### Phase 3: Planned (large changes, >1 week)
- [ ] Skill self-test framework: sample project + expected output structure validation
- [ ] Skill composition: workflow templates for common multi-skill sequences
- [ ] Custom review areas: user-defined areas beyond the 24 built-in

## Product risks

1. **No regression detection** — editing a skill can silently break its output format, reference resolution, or interaction with other skills. Without any form of testing, quality depends entirely on the author's manual verification. As the toolkit grows, this risk compounds.
2. **Onboarding cliff** — 10 skills with a specific pipeline order is a lot to absorb. README explains it well, but there's no interactive guidance. A new user who runs `/extended-code-review` before `/learn-project` will get a suboptimal result without understanding why.
3. **Context window pressure** — skills are designed for fresh sessions, but some (extended-code-review on large projects, start-impl with many cards) can exhaust the context window. There's no graceful degradation — the skill either works or hits a wall.
4. **Single-user design** — the toolkit assumes one person working with Claude Code. Team workflows (shared CLAUDE.md with multiple contributors, concurrent reviews) aren't addressed. This is fine for current scope but limits adoption.

## Details per area

### 1. Current scope — OK
The toolkit covers the complete review-driven development lifecycle: bootstrap, discovery, 3 types of review (full audit, delta, fast), product analysis, implementation planning, execution with parallel agents, verification, and session context preservation. No critical lifecycle stage is missing.

Notably complete: the context management design (CLAUDE.md for shared project knowledge, memory for personal preferences, docs/ for detailed artifacts) is well-thought-out with clear ownership rules and a portability heuristic.

### 2. User personas and use cases — OK
**Primary user:** Senior developer using Claude Code for solo or small-team development. Technical, values structured process over ad-hoc prompting. Wants Claude to maintain context across sessions and catch things before they ship.

**Supported use cases:**
- Starting a new project with Claude-ready foundations
- Onboarding Claude to an existing codebase
- Periodic thorough code review with actionable findings
- Quick sanity check before committing
- Product gap analysis and feature planning
- Structured implementation with quality gates
- Session-to-session context continuity

**Pain point:** The pipeline requires manual orchestration. The user must know the right sequence, run each skill in a fresh session, and remember to wrap up. This is documented but not enforced.

### 3. Gaps in existing features — needs improvement
- **impl-guide all-or-nothing:** When fed a product review with 8 proposals, the user can't select which ones to plan for. They'd need to manually edit the report first.
- **No progress feedback during long operations:** extended-code-review with parallel agents and start-impl with multiple workstreams run silently until completion.
- **CLAUDE.md monorepo gap:** The template assumes a single project root. Multi-service repositories would need guidance on whether to maintain one CLAUDE.md or multiple.
- **latest-changes-review is ephemeral-only:** Sometimes a fast review surfaces something important enough to persist, but there's no mechanism for it.

### 4. Naturally missing features — needs improvement
- **Changelog generation:** The toolkit tracks changes across sessions (CLAUDE.md updates, versioning policy, git history) but doesn't synthesize this into a user-facing changelog. Given the versioning policy cross-cutting concern, this is a natural extension.
- **Skill discovery:** No way to list installed skills with descriptions from within Claude Code. User must check README or remember names.
- **Skill self-testing:** A markdown-only toolkit with no tests is understandable, but as the toolkit grows in complexity (6 shared references, cross-skill contracts), some form of validation becomes expected.
- **Workflow templates:** The README documents common sequences (new project, improve existing, quick check, big refactor) but these aren't actionable as a single command.

### 5. DX improvements — needs improvement
As a developer tool (CLI skills consumed by Claude Code):
- **Error recovery:** Skills don't have explicit "what if this fails" guidance. If extended-code-review's parallel agent crashes mid-run, the user has no recovery path documented.
- **install.sh output:** Silent success — no confirmation of what was installed or verification that symlinks work.
- **Skill argument parsing:** Some skills accept arguments (latest-changes-review: number/staged/path; impl-guide: report path) but the argument format isn't standardized or documented in a help-like format within the skill itself.
- **Dry-run capability:** start-impl has no way to preview what it will do before doing it.

### 6. Integrations and ecosystem — OK
- **Natural integration points exist:** Skills already integrate with git (log, diff, status), quality tools (test runners, coverage, mutation), and CI/CD (discovery, not execution). The design is integration-friendly without being integration-dependent.
- **Plugin/extension system:** Not needed yet. Custom review areas (proposal #7) would be the first step toward extensibility if demand materializes.
- **Import/export:** Reports are plain markdown files in docs/ — inherently portable. No proprietary format.
- **Scriptability:** Skills are invoked as slash commands in Claude Code. No programmatic API, but the markdown format means they could be adapted to other LLM-based tools.

### 7. Observability (user-facing) — needs improvement
- **During execution:** No progress indicators for long-running skills (parallel agent reviews, multi-card implementations). User waits with no signal of progress.
- **After execution:** Good — reports are saved to disk, versioned, and include metadata (date, commit, branch). The redo-code-review delta dashboard is particularly good for tracking trends.
- **On failure:** Limited — skills don't document failure modes or recovery steps. If a skill crashes mid-execution, artifacts may be partially written.

### 8. Configurability — OK
- **Sensible defaults:** Skills adapt behavior to project size (sequential vs parallel review, CLAUDE.md size proportional to complexity, quality tooling tiers). The 80% case is well-served.
- **User customization:** Memory system captures personal preferences. CLAUDE.md captures project conventions. Skills read both and adapt.
- **Missing config:** No way to configure global toolkit preferences (e.g., "always use parallel agents", "skip LLM areas", "my default quality tier is 2"). Each skill re-discovers preferences from memory and CLAUDE.md each time.
- **No crash on missing config:** Skills gracefully skip optional features (no CLAUDE.md? skip pattern check; no quality scripts? skip metrics).

### 9. Documentation and onboarding — OK
- **<5 minute start:** Clone, run install.sh, invoke first skill. Achievable.
- **README quality:** Strong — pipeline diagram, 4 workflow examples, report paths, installation instructions.
- **Working examples:** Workflow sequences in README serve as examples. No standalone "tutorial" project, but the self-referential nature (the toolkit's own CLAUDE.md was generated by its skills) is a practical demonstration.
- **Troubleshooting:** Not present. No FAQ, no "common issues" section.

### 10. Product scalability — OK
- **Adding a new skill:** Clear pattern (create dir, write SKILL.md, run install.sh, update README/CLAUDE.md). Documented in CLAUDE.md "When Writing New Code" section.
- **Adding a new review area:** Append to review-areas.md, update area count references across skills. Manageable but manual.
- **Risk of spaghetti:** Low. Skills are self-contained. Shared content is isolated in references/. The symlink pattern keeps things decoupled. Cross-skill contracts are through files on disk (reports, CLAUDE.md, memory), not code dependencies.

### 11. Competitive landscape — needs improvement
Developer toolkits for Claude Code / LLM-assisted development are an emerging category. Key differentiators:
- **USP:** The review-driven loop with persistent context across sessions. Most alternatives are single-purpose (one-shot review, one-shot scaffold). This toolkit is the full lifecycle.
- **Standard in category:** Individual code review tools exist (CodeRabbit, Sourcery, etc.) but they're SaaS, not local-first markdown consumed by the LLM itself.
- **Missing for wider adoption:** Discoverability (no package registry, no `npx` install), team features (shared CLAUDE.md collaboration), and validation (no tests, no CI on the skills themselves).

### 12. Retention and stickiness — N/A
This is a developer tool / skill collection, not a user-facing application with data accumulation.

### 13. Failure modes (user perspective) — needs improvement
- **Skill execution failure:** If a skill crashes mid-run (e.g., context window exceeded during extended-code-review), the user gets a partial or no report. No recovery guidance.
- **Broken symlinks:** If a user moves the repo after install, symlinks break silently. No health check command.
- **Stale CLAUDE.md:** If the user forgets `/session-wrap-up`, CLAUDE.md drifts from reality. The toolkit trusts CLAUDE.md heavily — stale data cascades into incorrect reviews and implementation plans.
- **Reference file integrity:** If a references/ symlink breaks, skills silently skip shared content (review areas, templates). No validation.

### 14. Automation and workflow — needs improvement
- **Repetitive tasks:** The review → plan → implement → verify cycle is documented but must be run manually skill by skill, each in a fresh session.
- **Batch operations:** No batch mode (e.g., "run product-review on all repos in ~/projects/").
- **Templates/presets:** README workflow sequences are templates in documentation but not executable.
- **Scheduling:** Not applicable (skills are interactive, not scheduled).

## Statistics
- Features identified: 16
- Features complete: 16
- Features partial: 0
- New feature proposals: 8
- Quick wins: 5
- Gaps in existing: 8

## Suggested CLAUDE.md Updates

### Known Issues Updates
- ADD (medium): impl-guide accepts all proposals from a report with no filtering — user must manually edit report to exclude proposals before running impl-guide
- ADD (medium): No progress feedback during parallel agent execution in extended-code-review and start-impl — user waits in silence
- ADD (medium): CLAUDE.md template has no monorepo / multi-service guidance

### PI Additions

#### Tool & Workflow Notes
- **impl-guide accepts report path as argument**: the report is consumed in full — all findings/proposals become cards. To select a subset, user must edit the report before invoking impl-guide (no built-in filter)

#### Gotchas
- **Broken symlinks are silent**: if the user moves the repo after install, skill symlinks and references/ symlinks break without warning. No health check mechanism exists

### Architecture Extensibility
No architectural changes required for Phase 1 proposals — they're all extensions within existing skill patterns. Phase 3 proposals (self-test framework, skill composition, custom review areas) would need:
- Self-test: a `tests/` directory with sample project fixtures and expected output schemas
- Skill composition: a workflow definition format (likely YAML) and a runner skill that sequences other skills
- Custom review areas: an extension point in review-areas.md or a `custom-areas/` directory convention

### Integration Points
None requiring immediate documentation. Current integration surface (git, test runners, linters) is well-documented in individual skills and quality-feedback-loop.md.

## Suggested Memory Updates
No new user/feedback observations discovered during this review.
