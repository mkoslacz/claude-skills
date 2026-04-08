---
name: impl-guide
description: >
  Transforms a report (code review, product review, conversation findings) into
  an actionable implementation guide for Claude Code with parallel agent
  workstreams. Invoke when the user says: "impl guide", "implementation guide",
  "create implementation plan", "turn report into tasks", "prepare guide",
  "plan the implementation", "break this into agents".
  Argument: path to the report file OR "conversation" if findings are in the chat.
  Optional second argument: minimum severity filter — "critical", "medium", or "low" (default).
  Only findings at or above this severity become cards (e.g., "/impl-guide docs/audits/code-review-report-v3.md critical").
  Saves to docs/impl-guides/.
---

# Implementation Guide Generator

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path → parent dir → `version.txt`). Include `**Toolkit version:** {version}` in the guide metadata header. If version.txt is missing, skip silently.

Take the source report and transform EVERY finding/proposal into an unambiguous implementation card for Claude Code, grouped into workstreams for parallel execution.

## GOVERNING PRINCIPLE

**Give direction, not code.** The executing agent is a competent mid-level developer. Tell them WHAT to do, WHERE to look, and WHAT PATTERNS to follow. Do NOT write the implementation for them — they'll read the code and figure out the details.

Good: "Add input validation to /users endpoint using the zod schema pattern from src/schemas/"
Bad: writing out the full 30-line schema in the card

## INPUT

Accepts an argument — the path to the source report:
- `docs/audits/code-review-report-v3.md`
- `docs/audits/product-review-report-v1.md`
- Or the word `conversation` — collect findings from the current chat

Optional second argument — minimum severity filter:
- `critical` — only ❌ critical findings become cards
- `medium` — ❌ critical + ⚠️ medium findings become cards
- `low` (default) — all findings become cards (existing behavior)

If no path argument — auto-detect the latest report in `docs/audits/`:
1. List all `*-v{N}.md` files in `docs/audits/`.
2. Prefer `merged-review-v{N}.md` (highest N) if it exists.
3. Otherwise pick the single report with the highest version number.
4. If multiple report types exist at the same version (e.g., code-review + product-review) and no merged report — ask the user which one to use, or suggest `/merge-reviews` first.
5. If `docs/audits/` is empty or missing — then ask the user for the report path.

## PROCEDURE

### Step 1: Parse the source report

1. Read the entire report.
2. List ALL findings/proposals with ID, severity/priority, area, description.
3. Discard purely informational findings (OK / no action needed).
4. If a severity filter was provided — discard findings below the threshold. Note the filter in the guide header (e.g., "Severity filter: medium — 💡 low findings excluded").

### Step 2: Understand the project context

1. Read README, CLAUDE.md, directory structure.
2. Understand patterns and conventions — new changes must respect them.
3. Identify existing tests, CI/CD, linting — new code must pass through them.
4. Read memory context — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (implementation preferences, scoping style, testing expectations) that should influence how cards are written and grouped.

### Step 3: Generate implementation cards

For each finding, create a card (format below). Proportionality matters:
- **Small fix** = 3-5 lines of description. Context + what to do + DoD.
- **Large feature** = more context, scope breakdown, architecture notes. But still direction, not dictation.

### Step 4: Group into workstreams

A workstream = cards that touch the same files/modules OR depend on each other.
Cards in DIFFERENT workstreams must be fully independent — parallel execution without merge conflicts.

### Step 5: Identify new patterns this guide will introduce

Scan all cards for changes creating NEW shared mechanisms, patterns, or architectural precedents:
- Cards creating new files in shared locations (middleware, utils, schemas)
- Cards establishing a convention multiple others will follow
- Cards changing the module template or architecture layers

Summarize these in the output (format below) so implementing agents know what architecture changes to expect and can implement foundations first.

### Step 6: Save and display

1. Create `docs/impl-guides/` if needed.
2. File name: `{report-name-without-extension}-impl-guide.md`
3. Include `**Toolkit version:** {version}` in the guide's metadata header (alongside Source, Generated, Severity filter).
4. Save and display to the user.

---

## IMPLEMENTATION CARD FORMAT

```markdown
### IMPL-{NR}: {Title}

**Source:** {report}#{finding number}
**Severity/Priority:** {from report}
**Workstream:** {letter} — {workstream name}
**Model:** {opus OR sonnet}

#### Context
Why we're doing this. What exists now and why it's insufficient. Point to specific code.

#### What to do
Direction, not a diff:
1. [What to change/add/remove and in which module]
2. [...]
Follow the pattern in: [existing code that does something similar, if any]

#### Scope
- Files: `src/middleware/`, `src/api/`
- New files: [if needed — names only]
- Dependencies: [new packages if needed]

#### Definition of Done
- [ ] [Specific, verifiable criterion]
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- [What happens when...]

#### Test scenarios
- **Unit:** [inputs, expected outputs]
- **Integration:** [module interactions to verify]

#### Dependencies
- Blocked by: [IMPL-X] OR none
- Blocks: [IMPL-Y] OR nothing
```

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| {e.g., Shared validation middleware} | IMPL-3 | src/middleware/validate.ts | IMPL-3, IMPL-7 |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

[Omit this section if no new patterns are introduced.]

---

## EXECUTION PLAN (at the end of the guide)

```markdown
## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: {name}** — IMPL-1, IMPL-4, IMPL-7 — files: `src/auth/*` — complexity: M — model: opus
- **Agent 2 — Workstream B: {name}** — IMPL-2, IMPL-5 — files: `src/api/*` — complexity: S — model: sonnet

### Round 2 (after Round 1)
- **Agent 3 — Workstream C: {name}** — IMPL-3, IMPL-6 — requires: Workstream A — complexity: S — model: sonnet

### Round 3 (sequential) — Integration
- Verify all changes together, integration + e2e tests, resolve conflicts

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 2 parallel | 5 | M | opus, sonnet | none |
| 2     | 1 | 2 | S | sonnet | Round 1 |
| 3     | 1 sequential | integration | S | opus | Round 2 |
```

---

## MODEL ASSIGNMENT

Each card gets a `Model` field — `opus` or `sonnet`. This controls which model the executing agent uses in start-impl. The orchestrator always runs on the session model (typically opus).

**Assign `sonnet` when ALL of these are true:**
- Card touches ≤3 files
- Complexity is S or M
- The change follows an existing pattern (add endpoint like existing ones, add field, rename, move)
- No cross-module reasoning needed — the card is self-contained

**Assign `opus` when ANY of these is true:**
- Card touches >3 files or multiple modules
- Complexity is L or XL
- Refactoring, architectural change, or new shared mechanism
- Card creates a pattern others depend on (listed in "New Patterns This Guide Introduces")
- Cross-cutting concern (auth, error handling, middleware) affecting multiple layers

**Default: `opus`** — when uncertain, prefer the stronger model. The cost difference is worth it for correctness.

## GUIDELINES

- **Direction > code.** The agent is competent. Point to directories, modules, patterns. Don't write the code for them.
- **Small fix = short card.** Don't turn a one-liner into an epic.
- **Workstreams must be TRULY independent.** Same file = same workstream. Merge conflicts between agents are a disaster.
- **Estimate complexity, not time.** S/M/L/XL.
- **DoD must be verifiable.** "Code is cleaner" is not a DoD. "All endpoints return consistent error format" is.

## NEXT STEP

Suggest to the user: `/start-impl` in a **new session** to execute the guide. Fresh context = agent reads the code without assumptions from the planning phase. The user should review the guide and execution plan first — remove or reprioritize cards if needed.
