---
name: product-review
description: >
  Product analysis of a project — inventory of current features, identification of
  missing features, gaps in existing ones, development proposals sorted by
  impact x effort. Report saved in docs/audits/.
  Trigger when user says: "product review", "what to add to the project",
  "what features are missing", "how to develop the project",
  "feature suggestions", "product analysis", "feature gap analysis".
---

# Product Review

Analyze this project from a PRODUCT perspective — not a technical one. Answer: "what should this project do but doesn't yet?" and "what does it do, but incompletely?"

## PREPARATION

1. **Understand the project** — read README, CLAUDE.md, package.json / pyproject.toml or equivalent. Understand the PURPOSE, not just the stack. From CLAUDE.md, extract: architecture patterns, module template, key conventions. Use these when evaluating areas 6 (Integrations), 8 (Configurability), and 10 (Product scalability) — assess whether proposed features can be built within the existing architecture or would require architectural changes.
2. **Read memory context** — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (user product preferences) and `reference` memories (external tools, boards relevant to analysis).
3. **Collect metadata** — run `git log -1 --format="%H %s" && git branch --show-current && date "+%Y-%m-%d %H:%M:%S"`.
4. **Determine report version** — check `docs/audits/product-review-report-v*.md`, save as `v(N+1)`.
5. **Scan all code** — build a complete picture: what features exist, what endpoints, what commands, what screens/views. Do not guess — read the code.
6. **Identify the user** — who is the target user, how they use the project, what their typical workflow looks like.

---

## AREAS OF ANALYSIS

### 1. Current functional scope

Full inventory of what the project does today:
- Feature map with completeness status: complete | partial | placeholder/stub
- Entry points — how the user accesses each feature
- Relationships — what depends on what

### 2. User personas and use cases

Based on code (not guesses):
- Primary user (role, context, technical knowledge)
- Problems it solves — list of use cases the code ACTUALLY supports
- Pain points — what is cumbersome, multi-step, non-obvious

### 3. Gaps in existing features

What is implemented but incomplete:
- Happy path exists but error states / edge cases are missing
- No undo/rollback for destructive operations
- No success confirmation (user doesn't know if it worked)
- No feedback during long operations (progress, status)
- No configurability where the user might want to influence behavior

### 4. Naturally missing features

Features the user would EXPECT in a project of this type:
- Standard in this category ("table stakes")
- Logical extensions (CSV export exists -> no import)
- Missing CRUD operations (create+read exists -> no update/delete)
- Missing modes (single mode exists -> no batch mode)

### 5. DX / UX improvements

Adapt to project type:

**Developer tools (CLI, library, SDK):** Error message quality, auto-complete/help, scaffolding commands, debug/verbose mode, dry-run for destructive ops, sensible defaults for 80% of cases.

**UI applications:** Onboarding flow, empty states, loading states, responsiveness, keyboard shortcuts, accessibility basics.

**API / backend:** API documentation, convention consistency, pagination/filtering/sorting, webhooks for integrations.

### 6. Integrations and ecosystem
- Natural integration points
- Plugin/extension system — needed?
- Import/export capabilities
- Scriptability / CI integration

### 7. Observability from the user perspective

Not technical observability — user-facing:
- Does the user know what IS happening (statuses, progress)
- Does the user know what HAPPENED (history, audit log)
- Does the user know what WENT WRONG (errors, troubleshooting)

### 8. Configurability
- Can the user customize without changing code
- Too much config (overwhelming) vs too little (rigid)
- Sensible defaults for 80% of cases
- Missing config produces clear message (not crash)

### 9. Documentation and onboarding
- Can a new user start in <5 minutes
- Quickstart in README (not just description)
- Working examples covering main use cases
- Troubleshooting for common problems

### 10. Product scalability
- Can features be added without rewriting
- Clear pattern for "how to add a new feature"
- Risk of spaghetti-monolith

### 11. Competitive landscape (if applicable)
> For products competing in a market. Internal tools, libraries, scripts — mark N/A.

Infer from code: what's standard in this category, what's missing for "production ready", what's the USP.

### 12. Retention and stickiness (if applicable)
> For user-facing applications. Libraries, CLI tools, scripts — mark N/A.

Does the project build value over time (data, config, history)? Can the user export data? Does it adapt to the user?

### 13. Failure modes from the user perspective
- What happens on failure — does the user know what went wrong
- Self-service recovery — can the user fix it themselves
- Data loss risk on failure
- Error messages say WHAT TO DO, not just WHAT HAPPENED

### 14. Automation and workflow
- Can repetitive tasks be automated
- Batch operations for multiple items
- Templates / presets for reusable configuration
- Scheduling, scriptability

---

## SAVE PROCEDURE

1. Create `docs/audits/` if it does not exist.
2. Save to `docs/audits/product-review-report-v{N}.md`.
3. Display the full report to the user.
4. Provide the path to the saved file.

---

## REPORT FORMAT

```
# Product Review — v{N}

## Audit metadata
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch}
- **Commit:** {SHA} — {message}
- **Reviewer:** Claude (product-review skill)

## Project profile
- **Type:** [CLI tool / web app / API / library / ...]
- **Target user:** [who]
- **Core problem:** [what problem it solves]
- **Maturity:** [MVP / beta / production-ready / mature]

## Current feature map

| # | Feature | Status | Completeness | Entry point | Notes |
|---|---------|--------|--------------|-------------|-------|
| 1 | ...     | complete/partial/stub | 90%/50%/0% | file/command | ... |

## Development proposals (sorted by impact x effort)

| # | Feature | Impact | Effort | Priority | Description | Rationale |
|---|---------|--------|--------|----------|-------------|-----------|
| 1 | ...     | high   | low    | P0 — quick win | ... | ... |
| 2 | ...     | high   | high   | P1 — strategic | ... | ... |
| 3 | ...     | medium | low    | P1 — easy win  | ... | ... |

Impact: high (core value) | medium (quality of life) | low (polish)
Effort: high (>1 week) | medium (1-3 days) | low (<1 day)

## Gaps in existing features

| # | Feature | What is missing | Severity | Recommendation |
|---|---------|-----------------|----------|----------------|
| 1 | ...     | ...             | ...      | ...            |

## Product quick wins
3-5 improvements delivering immediate user value with minimal effort.

## Roadmap proposal

### Phase 1: Now (quick wins, <1 day each)
- [ ] ...

### Phase 2: Next (medium effort, 1-3 days each)
- [ ] ...

### Phase 3: Planned (large changes, >1 week)
- [ ] ...

## Product risks
What will hurt if the project grows without these changes.

## Details per area

### 1. Current scope — OK / needs improvement / problem
[details...]

[...etc. for each area with findings...]

## Statistics
- Features identified: N
- Features complete: N
- Features partial: N
- New feature proposals: N
- Quick wins: N
- Gaps in existing: N

## Suggested CLAUDE.md Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for shared sub-sections (Known Issues Updates, PI Additions, Tool & Workflow References). Add these product-specific sub-sections:]

### Architecture Extensibility
[If proposals require architectural changes — what to update in Architecture section of CLAUDE.md to support them.]

### Integration Points
[Integration surface area to document for future implementers.]

[Omit this section entirely if no updates are needed.]

## Suggested Memory Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for format and scope. Focus on product preferences and anti-patterns.]

[Omit this section entirely if nothing personal/feedback-worthy was discovered.]
```

---

## POST-REPORT: APPLY CLAUDE.md UPDATES

After saving the report, **apply the "Suggested CLAUDE.md Updates" directly to CLAUDE.md** — do not leave them as suggestions only. Specifically:

1. Read the current CLAUDE.md.
2. Apply Known Issues Updates.
3. Apply Project Intelligence Additions and Tool & Workflow References.
4. Apply Architecture Extensibility and Integration Points notes.
5. Commit CLAUDE.md changes together with the report.

The "Suggested CLAUDE.md Updates" section stays in the report as a **record of what was changed** — but the changes are applied immediately, not deferred to session-wrap-up.

**Do NOT touch memory** — memory suggestions stay as suggestions for session-wrap-up to harvest.

---

## GUIDELINES

- **Think like a product manager, not a developer.** Don't propose refactoring — propose user value.
- **Base everything on code, not imagination.** Every proposal must stem from what you see.
- **Impact > novelty.** Don't propose features because they're cool — propose them because they solve a real problem.
- **Effort must be realistic.** "Add AI" is not a quick win.
- **Don't propose rewrites.** Propose extensions, not revolutions.
- **Appreciate what exists.** Start with what works well, then move to gaps.
- **Be specific about what "partial" means.** Don't just say "partially implemented" — say what's missing and what exists.

## NEXT STEP

Suggest to the user: `/impl-guide docs/audits/product-review-report-v{N}.md` in a **new session** to turn proposals into implementation cards. The user should review the report first and pick which proposals to pursue.
