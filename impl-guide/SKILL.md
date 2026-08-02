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
  Add the flag "--goal" to also emit a handoff package for Claude Code's /goal command
  so the implement → verify → re-plan loop runs autonomously until a verifiable end state
  (e.g., "/impl-guide --goal", "/impl-guide conversation --goal", "goal mode", "run in a loop", "pętla goal").
  Saves to docs/impl-guides/.
---

# Implementation Guide Generator

Follow `references/review-lifecycle.md`. Bind every `IMPL-nn` card to one or more exact source
`path#finding-ID` references, include those exact refs in Handoff Scope, and run the lossless check
after saving.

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
- Or the word `conversation` — first persist actionable chat items as an operator findings report

Optional second argument — minimum severity filter:
- `critical` — only ❌ critical findings become cards
- `medium` — ❌ critical + ⚠️ medium findings become cards
- `low` (default) — all findings become cards (existing behavior)

Optional flag — `--goal` (anywhere in the arguments):
- In addition to the normal guide, emit a **goal handoff package** for Claude Code's built-in `/goal` command — so the implement → verify → re-plan loop runs autonomously until a verifiable end state.
- Works with any source: a report path, `conversation`, or just a loose description in the chat.
- Triggers **Step 7** below. Follow `references/goal-loop.md` (relative to this skill) for the full procedure, templates, and guardrail rationale — it is the single source of truth.

If no path argument, consider only reports carrying the lightweight `## Handoff` block with all
five fields: Source, Scope, State, Evidence, and Next. Choose one only when the user's request and
document metadata make it unambiguous; otherwise list candidates and ask for an exact path.
Pre-5.0 reports remain readable only when named explicitly. Before planning one, import its selected
actionable rows into a new operator findings report so the new guide never points at an untracked ID.

## PROCEDURE

### Step 1: Parse the source report

1. For `conversation` or a legacy report, first save
   `docs/audits/operator-findings-YYYYMMDD-HHMM.md` with one `OP-nn` row per actionable item in a
   canonical `## Findings` table and a complete Handoff. Run the lossless check, then use that file
   as the source. Do not silently summarize multiple items into one row.
2. Read the resulting active source report in full.
3. List every finding/proposal with ID, severity/priority, area, and description. Discard only
   informational rows (`OK` / no action needed).
4. If a severity filter was provided, create cards only above the threshold and record the filter.
   Lower rows remain open in their source report; never remove them from source or its Handoff Scope.
5. If the input is a merge report, follow its exact original finding refs. Never bind a card to a
   presentation-only merge row.
6. If a source row is persisting/worsened/regression vs. an earlier audit, add a `**Source:**` ref
   for every open recurrence (`finding_guard.py open` lists them) — skip ones closed by verification.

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
4. Save, run the lossless check, and display to the user.

### Step 7: Goal handoff package (only with `--goal`)

Skip this step entirely unless `--goal` was passed. When it was, **follow `references/goal-loop.md` (relative to this skill)** — it is the single source of truth for the procedure, templates, and guardrail rationale. In short:

1. **Confirm a verifiable end state.** Loose work descriptions are fine, but the success criterion must be concrete and checkable from a transcript. If it isn't derivable from the input, ask the user 1–2 questions to pin down acceptance criteria before generating anything.
2. **Extract goal-level business acceptance criteria** (BC-1…) — the emergent outcome, NOT per-card DoD (impl-verify already covers per-card DoD).
3. **Write the stable goal-doc** `docs/impl-guides/{name}-goal.md` (BC + loop playbook + guardrails) using the template in the reference. This file persists across all loop iterations; the per-iteration guide churns, the goal-doc does not.
4. **Emit the paste-ready `/goal` condition string** in a fenced block for the user to copy. It encodes the directive, the transcript-surfaced check, the guardrails, and the iteration bound — with success and every stop branch all framed as "condition met" so `/goal` terminates instead of looping forever.

Inside the loop, impl-guide runs in **normal mode** (no flag) on verify-reports — never re-extract BC; they live immutably in the goal-doc.

---

## IMPLEMENTATION CARD FORMAT

```markdown
### IMPL-{NR}: {Title}

**Source:** {exact report path}#{stable finding ID}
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

## Handoff
- Source: `{exact report path or operator request}`
- Scope: `{every exact source report path#finding-ID covered by this guide}`
- State: `planned`
- Evidence: `{guide commit or uncommitted}`
- Next: `/start-impl {this exact guide path}`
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

**Normal mode:** Suggest to the user: `/start-impl` in a **new session** to execute the guide. Fresh context = agent reads the code without assumptions from the planning phase. The user should review the guide and execution plan first — remove or reprioritize cards if needed.

**Goal mode (`--goal`):** Tell the user to review the goal-doc and acceptance criteria, then **paste the emitted condition string after `/goal`** to start the autonomous loop. `/goal` becomes the orchestrator — it re-runs start-impl → impl-verify → business-verify → impl-guide each turn until the condition (success or a guardrail stop) is met. No `/start-impl` step needed first; the loop's iteration 1 runs it.
