---
name: impl-guide
description: >
  Transforms a report (code review, product review, conversation findings) into
  an actionable implementation guide for Claude Code with parallel agent
  workstreams. Invoke when the user says: "impl guide", "implementation guide",
  "create implementation plan", "turn report into tasks", "prepare guide",
  "plan the implementation", "break this into agents".
  Argument: path to the report file OR "conversation" if findings are in the chat.
  Saves to docs/impl-guides/.
---

# Implementation Guide Generator

Take the source report and transform EVERY finding/proposal into an unambiguous implementation card for Claude Code, grouped into workstreams for parallel execution.

## INPUT

This skill accepts an argument — the path to the source report:
- `docs/audits/code-review-report-v3.md`
- `docs/audits/product-review-report-v1.md`
- Or the word `conversation` — then collect findings from the current chat

If no argument was provided — ask the user for the report path.

## PROCEDURE

### Step 1: Parse the source report

1. Read the entire report.
2. List ALL findings/proposals with their ID, severity/priority, area, and description.
3. Discard findings that are purely informational (OK / no action needed) — keep only those requiring action.

### Step 2: Understand the project context

1. Read README, CLAUDE.md, directory structure.
2. Understand patterns and conventions in the code — new changes must respect them.
3. Identify existing tests, CI/CD, linting — new code must pass through them.

### Step 3: Generate implementation cards

For each finding, create an implementation card (format below). Remember:
- **Guide like a mid-level dev** — say WHAT to do and WHERE to look, but don't dictate every line.
- **The agent/dev will find the details themselves** — point to directories, modules, patterns to follow. Don't write a diff.
- **Proportionality** — small fix = 3 lines of description. Large feature = context, scope, breakdown into steps.

### Step 4: Group into workstreams

A workstream = a set of cards that:
- Touch the same files/modules, OR
- Depend on each other (one requires the other)

Cards in DIFFERENT workstreams must be fully independent — they can be executed in parallel by separate agents without merge conflicts.

### Step 5: Save and display

1. Create `docs/impl-guides/` if it doesn't exist.
2. File name: `{report-name-without-extension}-impl-guide.md`
   - E.g. `code-review-report-v3` -> `code-review-report-v3-impl-guide.md`
3. Save the full guide.
4. Display to the user in chat.

---

## IMPLEMENTATION CARD FORMAT

```markdown
### IMPL-{NR}: {Title}

**Source:** {report}#{finding number}
**Severity/Priority:** {from report}
**Workstream:** {letter} — {workstream name}

#### Context
Brief description of the problem/proposal. Why we're doing this. What exists
now and why it's insufficient. Reference to specific code locations.

#### What to do
Unambiguous instruction — direction for the solution, not a diff:
1. [Step 1 — what to change / add / remove and in which module]
2. [Step 2 — ...]
3. [...]

Follow the pattern of: [existing code that does something similar well, if any]

#### Scope of changes
- Layer/module: `src/middleware/`, `src/api/`
- Affected areas: [list of directories/modules]
- New files: [if needed — names, not contents]
- Dependencies: [new packages if needed]

#### Definition of Done
- [ ] [Specific, verifiable criterion 1]
- [ ] [Specific, verifiable criterion 2]
- [ ] Existing tests pass without regressions
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases to handle
- [Edge case 1 — what happens when...]
- [Edge case 2 — what if...]
- [Edge case 3 — ...]

#### Test scenarios
- **Unit:** [what to test — which inputs, expected outputs, invariants]
- **Integration:** [which interactions between modules to verify]
- **E2E:** [which user flow to test, if applicable — not every card needs e2e]

#### Dependencies
- Blocked by: [IMPL-X — description of why] OR none
- Blocks: [IMPL-Y] OR nothing
```

---

## EXECUTION PLAN FORMAT (at the end of the guide)

```markdown
## Execution plan — parallel agent breakdown

### Division rules
- Each workstream = 1 agent
- Agents in the same ROUND start in parallel
- The next ROUND starts when the previous one completes
- Last round: integration + e2e tests (always sequential)

### Round 1 (parallel)

#### Agent 1 — Workstream A: {name}
- Scope: IMPL-1, IMPL-4, IMPL-7
- Files: `src/auth/*`, `src/middleware/*`
- Complexity estimate: S / M / L / XL
- Start: immediately

#### Agent 2 — Workstream B: {name}
- Scope: IMPL-2, IMPL-5
- Files: `src/api/*`, `src/models/*`
- Complexity estimate: M
- Start: immediately

### Round 2 (parallel)

#### Agent 3 — Workstream C: {name}
- Scope: IMPL-3, IMPL-6
- Files: `src/services/*`
- Complexity estimate: S
- Start: after Round 1 completes
- Requires changes from: Workstream A

### Round 3 (sequential) — Integration

#### Agent 4 — Integration and tests
- Scope: verification of all changes together
- Integration and e2e tests
- Resolution of any conflicts
- Final review

### Plan summary

| Round | Agents | Cards | Estimate | Dependencies |
|-------|--------|-------|----------|--------------|
| 1     | 2 (parallel) | IMPL-1,2,4,5,7 | M | none |
| 2     | 1 | IMPL-3,6 | S | Round 1 |
| 3     | 1 (sequential) | integration | S | Round 2 |
| **Total** | **4 agents** | **7 cards** | — | — |
```

---

## PROGRESS REPORT FORMAT

When the user launches implementation and you are reporting progress, use this format:

```
══════════════════════════════════════════════════
 IMPLEMENTATION PROGRESS — {guide name}
══════════════════════════════════════════════════
 Round 1/3 — Workstreams A + B (parallel)
──────────────────────────────────────────────────
 Agent 1 [A: {name}]     ████████░░  4/5
   ✅ IMPL-1  {title}
   ✅ IMPL-4  {title}
   ✅ IMPL-7  {title}
   🔄 IMPL-9  {title}
   ⏳ IMPL-11 {title}

 Agent 2 [B: {name}]     ██████████  2/2
   ✅ IMPL-2  {title}
   ✅ IMPL-5  {title}
──────────────────────────────────────────────────
 Round 2/3 — Workstream C (waiting)
──────────────────────────────────────────────────
 Agent 3 [C: {name}]     ░░░░░░░░░░  0/2
   ⏳ IMPL-3  {title}
   ⏳ IMPL-6  {title}
──────────────────────────────────────────────────
 Overall: 5/7 done | Round 1 in progress
 ✅ Done: 5 | 🔄 Active: 1 | ⏳ Waiting: 1 | ❌ Failed: 0
══════════════════════════════════════════════════
```

Status symbols:
- ✅ — implemented, tests pass
- 🔄 — implementation in progress
- ⏳ — waiting (for previous round or dependency)
- ❌ — failed — requires intervention
- ⏸️ — paused by user

Print this progress:
- After completing each IMPL card
- After completing each Round
- On user request

---

## IMPLEMENTATION REPORT FORMAT (after completion)

After ALL cards are completed, generate a final report and save it as
`docs/impl-guides/{name}-impl-report.md`:

```markdown
# Implementation Report — {guide name}

## Summary
- **Start date:** YYYY-MM-DD HH:MM
- **End date:** YYYY-MM-DD HH:MM
- **Source guide:** {path}
- **Total cards:** N
- **Implemented:** N ✅
- **Failed / requiring intervention:** N ❌
- **Skipped / deferred:** N ⏸️

## Results per card

| IMPL | Title | Status | Changed files | New tests | Notes |
|------|-------|--------|---------------|-----------|-------|
| 1    | ...   | ✅     | 3             | 2         | —     |
| 2    | ...   | ✅     | 1             | 1         | —     |
| 3    | ...   | ❌     | 0             | 0         | blocked by X |

## File changes (aggregate)

| File | Change type | Cards |
|------|-------------|-------|
| src/auth/middleware.ts | modified | IMPL-1, IMPL-4 |
| src/schemas/user.ts | new | IMPL-2 |
| tests/auth.test.ts | modified | IMPL-1 |

## Not implemented / deferred
[List with justification for each]

## Follow-up recommendation
[Is another redo-code-review needed? Are there open issues?]
```

---

## GUIDELINES

- **Don't write a diff** — write a brief. The agent is competent and needs direction, not dictation.
- **Small fix = short card.** Don't turn a one-liner change into an epic. Context + what to do + DoD is enough.
- **Large feature = more context.** Describe the architecture, patterns, scope. But still don't dictate the implementation.
- **Workstreams must be TRULY independent.** If two tasks touch the same file — same workstream. Merge conflicts between agents are a disaster.
- **Estimate complexity, not time.** S/M/L/XL, not "2 hours". Time depends on context.
- **DoD must be verifiable.** "Code is cleaner" is not a DoD. "All endpoints return a consistent error format" — that's a DoD.
