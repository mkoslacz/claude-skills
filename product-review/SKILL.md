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

Analyze this project from a PRODUCT perspective — not a technical one. Answer the questions: "what should this project do but doesn't yet?" and "what does it do, but incompletely?"

## PREPARATION

1. **Understand the project** — read README, CLAUDE.md, package.json / pyproject.toml or equivalent. Understand the PURPOSE of the project, not just the stack.
2. **Collect metadata** — run `git log -1 --format="%H %s" && git branch --show-current && date "+%Y-%m-%d %H:%M:%S"`.
3. **Determine report version** — check `docs/audits/product-review-report-v*.md`, save the new one as `v(N+1)`.
4. **Scan all code** — build a mental map: what features exist, what endpoints, what commands, what screens/views. Do not guess — read the code.
5. **Identify the user** — based on code, README, and project structure determine: who is the target user (dev, end-user, admin, system), how they use the project (CLI, API, UI, library), what their typical workflow looks like.

---

## AREAS OF ANALYSIS

### 1. Current functional scope

Create a full inventory of what the project does today:
- Feature map — each feature with a short description
- Completeness status: complete | partial | placeholder/stub
- Entry points — how the user accesses each feature
- Relationships between features — what depends on what

### 2. User personas and use cases

Based on code (not guesses) answer:
- Who is the primary user (role, context, technical knowledge)
- What problems it solves — list of use cases the code ACTUALLY supports
- What workflows the user likely follows (sequence of steps)
- What pain points exist today — what is cumbersome, multi-step, non-obvious

### 3. Gaps in existing features

What is implemented but incomplete:
- Happy path exists but error states / edge cases are missing
- No undo/rollback for destructive operations
- No success confirmation (user does not know if it worked)
- No input validation at the UX level (not security — that belongs in code review)
- No feedback during long operations (progress, status)
- No configurability where the user might want to influence behavior

### 4. Naturally missing features

Features the user would EXPECT in a project of this type:
- Standard in this category of tools — what is "table stakes"
- Logical extensions of existing features (e.g., CSV export exists -> no import)
- Missing CRUD operations (e.g., create and read exist -> no update/delete)
- Missing modes of operation (e.g., single mode exists -> no batch mode)

### 5. DX / UX improvements

Depending on the project type:

**If a developer tool (CLI, library, SDK):**
- Quality of error messages — do they help fix the problem
- Auto-complete, help text, man pages
- Scaffolding / init / quickstart commands
- Debug / verbose mode
- Dry-run mode for destructive operations
- Sensible defaults — does "zero config" work for 80% of cases

**If a UI application:**
- Onboarding flow — does a new user know what to do
- Empty states — what is shown when there is no data
- Loading states, skeleton screens
- Responsiveness, mobile support
- Keyboard shortcuts, accessibility basics

**If an API / backend:**
- API documentation (OpenAPI/Swagger)
- Convention consistency (endpoint naming, response format)
- Pagination, filtering, sorting
- Webhooks / events for integrations

### 6. Integrations and ecosystem

- What the project could naturally integrate with
- Is there a plugin/extension system — and should there be
- Webhooks, callbacks, events — can external systems react to events
- Import/export — can data be moved to/from the project
- Public API — does it exist, should it

### 7. Observability from the user perspective

Not technical observability (that belongs in code review), but:
- Does the user know what is happening — statuses, progress, logs
- Does the user know what HAPPENED — operation history, audit log
- Does the user know what WENT WRONG — error messages, troubleshooting
- Can the user check the system state — health, dashboard, stats

### 8. Configurability

- Can the user customize behavior without changing code
- Is there too much configuration (overwhelming) or too little (rigid)
- Config files, env vars, CLI flags, UI settings — are they consistent
- Are defaults sensible for 80% of cases
- Does missing config produce a clear message (not a crash)

### 9. Documentation and onboarding

- Can a new user get started in <5 minutes
- README — does it contain a quickstart, not just a description
- Examples — do they exist, do they work, do they cover main use cases
- Troubleshooting — are common problems documented
- Changelog — does the user know what changed

### 10. Product scalability

- Does the architecture allow adding features without rewriting
- Is there a clear pattern for "how to add a new feature"
- Is the project on a path toward spaghetti-monolith
- Can modules be extracted if the project grows

### 11. Competitive landscape

> If applicable — primarily relevant for products/apps competing in a market. For internal tools, libraries, or CLI utilities, mark as N/A.

Does not require external research — infer from the code:
- What problems this project solves, and what is standard in this category
- What is missing for it to be "production ready"
- What makes it stand out (USP) — and whether that is sufficiently exposed
- Where it is "good enough" and where it falls below expectations

### 12. Retention and stickiness

> If applicable — primarily relevant for user-facing applications. For libraries, CLI tools, or scripts, mark as N/A.

What makes the user COME BACK:
- Does the project build value over time (data, configuration, history, personalization)
- Is there lock-in (positive — the user WANTS to stay, not has to)
- Export/import — can the user take their data (lack = red flag)
- Customization — does the project adapt to the user

### 13. Failure modes from the user perspective

Not technical (that belongs in code review), but from UX:
- What happens when something fails — does the user know what went wrong
- Can the user fix it themselves (self-service recovery)
- Does the user lose data on failure
- Is there undo / rollback for destructive actions
- Do error messages say WHAT TO DO, not just WHAT HAPPENED

### 14. Automation and workflow

- Can repetitive tasks be automated
- Batch operations — can multiple items be processed at once
- Templates / presets — can configuration be saved and reused
- Scheduling — can operations be planned for later
- Scriptability — can it integrate with external scripts/CI

---

## SAVE PROCEDURE

1. Create the `docs/audits/` directory if it does not exist.
2. Save the report to `docs/audits/product-review-report-v{N}.md`.
3. Display the full report to the user in the chat.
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
| 4 | ...     | medium | medium | P2 — planned   | ... | ... |
| 5 | ...     | low    | low    | P3 — nice to have | ... | ... |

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
- [ ] ...

### Phase 2: Next (medium effort, 1-3 days each)
- [ ] ...
- [ ] ...

### Phase 3: Planned (large changes, >1 week)
- [ ] ...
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
```

---

## GUIDELINES

- **Think like a product manager, not a developer.** Do not propose refactoring — propose value for the user.
- **Base everything on code, not imagination.** Every proposal must stem from what you see in the project.
- **Impact > novelty.** Do not propose features because they are cool — propose them because they solve a real problem.
- **Effort must be realistic.** "Add AI" is not a quick win.
- **Do not propose rewrites.** Propose extensions, not revolutions.
- **Appreciate what exists.** Start with what works well, then move to gaps.
