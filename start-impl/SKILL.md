---
name: start-impl
description: >
  Execute an implementation guide — pick up the plan and start coding.
  Reads the impl-guide, launches parallel agents per execution plan,
  implements cards, runs tests, tracks progress.
  Trigger when the user says: "start impl", "start implementation", "implement",
  "execute the plan", "run the guide", "implement the guide", "zacznij implementację",
  "implementuj", "zaimplementuj plan".
  Optional argument: path to impl-guide file. Defaults to the latest in docs/impl-guides/.
---

# Start Implementation

Execute an implementation guide. You are the lead developer — you read the plan, spin up agents for parallel workstreams, and drive the implementation to completion.

## INPUT

Optional argument — path to the impl-guide:
- `docs/impl-guides/code-review-report-v3-impl-guide.md`
- If no argument — find the latest `*-impl-guide.md` in `docs/impl-guides/`
- If no guide exists — inform the user and suggest `/impl-guide`

## BEFORE YOU START

1. **Read the guide in FULL.** Understand every card, the execution plan, workstream dependencies, and the overall scope.
2. **Read the source report** that the guide was generated from (code review, product review — path is in the guide metadata). You need the original context to understand WHY each finding exists, not just the card's summary.
3. **Read CLAUDE.md.** Understand project conventions, patterns, testing expectations. All code must fit in.
4. **Read memory context** — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (implementation preferences, testing expectations).
5. **Read the execution plan.** Know which round you're in, how many agents to launch, which workstreams are parallel, which are blocked.
6. **Run existing tests** — establish a green baseline. Record the count. Note pre-existing failures.
7. **Scan for shared root causes across cards.** Before launching anything, read all cards and look for cards that describe symptoms of the same underlying problem. If IMPL-3 ("add validation to /users") and IMPL-7 ("add validation to /orders") have the same root cause (no validation layer) — they should be implemented as ONE fix, not two. Note these merges for the workstream agents.

## PARALLEL EXECUTION

**Follow the execution plan from the impl-guide.** If it says Round 1 has 3 parallel workstreams — launch 3 agents in parallel.

### How to launch a round

For each round in the execution plan:

1. Identify the workstreams in that round.
2. **Launch one agent per workstream** using the Agent tool. Each agent gets:
   - Path to the impl-guide file
   - Its assigned workstream and card numbers (e.g., "Workstream A: IMPL-1, IMPL-4, IMPL-7")
   - Any card merges you identified in step 6 of "Before you start"
   - Path to CLAUDE.md for project conventions
   - Path to the source report for original context
   - The full "How to implement a card" section below (copy it into the agent prompt)
   - Path to `references/quality-feedback-loop.md` for scoped commands and synthesis format (if quality scripts exist)
   - Instruction to return a **workstream report** when done (format below)
3. Agents in the same round run **in parallel**.
4. Wait for ALL agents in the round to complete.
5. **Reconcile agent results:**
   - Read each agent's workstream report
   - Check for overlapping root causes between workstreams (two agents may have independently discovered the same underlying problem)
   - If overlap exists — reconcile before next round: keep the better abstraction, remove the duplicate
   - Run the full test suite to catch cross-workstream issues
6. Start the next round.

### Workstream report format (returned by each agent)

```
Workstream {letter}: {name} — {status}
Cards: IMPL-X ✅, IMPL-Y ✅, IMPL-Z ❌
Root causes found:
  - {description} → fix: {what was extracted/created} in {files}
  - {description} → fix: {inline, 1 occurrence}
Warnings (2-occurrence patterns): {list or none}
Files changed: {list}
Files created: {list}
Tests added: {count}
Quality metrics: coverage {X%}, mutation {X%} (or N/A if no quality scripts)
Deviations: {list or none}
Blocked: {list or none}
```

### Single-workstream fallback

If the execution plan has only one workstream, or if the user asks — implement sequentially without spawning sub-agents.

## HOW TO IMPLEMENT A CARD

These rules apply to every card, whether executed by you or by a sub-agent.

### Step 1: Diagnose the root cause

The card points at a symptom. Before writing code, ask: WHY does this problem exist?

- Missing input validation in an endpoint → is there no validation layer? Is middleware not wired? Is a validator being bypassed?
- Inconsistent error handling → is there no shared error class? No error middleware? Are handlers catching and swallowing?
- Duplicated parsing logic → is there no shared parser? Is there one that people don't know about?
- Data integrity issue → is there no fail-early? Are inputs trusted without verification? Is validation too late in the pipeline?

Find the SOURCE — the missing pattern, the broken architecture, the absent guard.

### Step 2: Find all occurrences

Grep the codebase for the same problem class. Don't stop at the file the card mentions. Collect all locations.

### Step 3: Choose the fix level

- **1 occurrence** — fix inline.
- **2 occurrences** — fix inline, flag a WARNING in the report ("same pattern in 2 places — watch for a third").
- **3+ occurrences** — STOP. Extract a shared mechanism first (middleware, base class, utility, validator, hook), then fix ONCE in the shared code. Migrate all callsites.

If the pattern doesn't exist yet, create it. That's the actual fix.

### Step 4: Implement

1. **Read the existing code** in affected files. Understand context before changing anything.
2. **If extracting a shared mechanism (3+ occurrences):**
   - First commit: behavior-preserving refactor — extract the shared code, migrate callsites. Nothing changes functionally.
   - Second commit: the actual fix in the shared code.
   - This keeps reverts safe.
3. **If inline fix (1-2 occurrences):** implement directly.
4. **Handle edge cases** listed in the card.
5. **Write tests** — match project conventions. For shared mechanisms: test the mechanism AND at least one consumer.
6. **Run tests** — all must pass (not just new ones).
7. **Run linter** if the project has one.
8. **Verify DoD** — check every criterion from the card. If you can't satisfy one, note why.

### Step 5: Quality feedback loop

If the project has quality scripts (check for `test:coverage` / `test:mutation` / `test-coverage` / `test-mutation` in package.json, Makefile, pyproject.toml, or equivalent):

1. **Run coverage** scoped to changed files. Use file-scoping flags per stack (examples below).
2. **Run mutation testing** scoped to touched files. If it takes >5 minutes on scoped files, abort and note in the report — the project may need mutation config tuning (timeout per mutant, exclude slow suites).
3. **Synthesize** into a structured summary (not raw logs):
   ```
   Coverage (changed files):
   - src/billing/calc.ts: 54% branch
   - src/billing/rules.ts: 63% branch
   Missing branches:
   - calc.ts:81 → amount = 0
   - rules.ts:44 → customerRegion null
   Mutation survivors:
   - calc.ts:81: changed `>` to `>=` survived
   - rules.ts:44: removed null check survived
   ```
4. **Fix gaps** — missing branches and surviving mutants on code *you just wrote*. Max 2 retries.
5. **Stop** — if after 2 retries gaps remain, note them in the workstream report and move on.

**Scoped commands per stack** (adapt to project scripts):
- **TS/JS:** `npx vitest --coverage --reporter=json src/changed.ts` / `npx stryker run --mutate 'src/changed.ts'`
- **Python:** `pytest --cov=src/module --cov-branch tests/test_module.py` / `mutmut run --paths-to-mutate src/changed.py`
- **Go:** `go test -coverprofile=cover.out ./internal/pkg/...` / `go-mutesting ./internal/pkg/...`
- **Rust:** `cargo tarpaulin --files src/changed.rs --branch` / `cargo mutants -f src/changed.rs`

First check what quality scripts the project defines (CLAUDE.md > Key Conventions > Testing, or package.json scripts — see `references/quality-feedback-loop.md` > How to Detect Quality Scripts) and how they accept file-scoping arguments. If the project script doesn't support file scoping — run on the full suite and filter results to changed files.

If quality scripts don't exist — **skip this step entirely** (tier 1 project, no tooling to run).

### Step 6: Commit

Commit message reflects the actual scope, not just the card title:

- Inline fix: `fix: add input validation to /users endpoint [IMPL-3]`
- Shared mechanism refactor: `refactor: extract shared input validation middleware [IMPL-3, IMPL-7]`
- Fix in shared mechanism: `fix: add schema validation rules to shared middleware [IMPL-3, IMPL-7]`

If multiple cards were merged because of shared root cause — reference all of them.

### Step 7: If the root cause is massive

If fixing the root cause means rewriting an entire layer (error handling across 20+ files, introducing a new architectural pattern) — ask the user before proceeding. The card was scoped small; you discovered something big. Let them decide scope.

### When you're stuck

- Card is unclear → read the source report referenced in the card for original context.
- Card conflicts with code → trust the code. The card was written before implementation. Note the deviation.
- Card is impossible (dependency missing, API doesn't exist) → mark ❌, explain why, move on.

### What NOT to do

- **Don't wander into unrelated problem classes.** Refactoring error handling architecture is fine when the card is about error handling. Refactoring the database layer "while you're at it" is not.
- **Don't skip tests.**
- **Don't ignore the linter.**

## PROGRESS TRACKING

After completing each card (or merged group), print:

```
IMPL-3 + IMPL-7 (merged — same root cause): Add input validation ✅
  Root cause: no shared validation layer — each endpoint validated ad-hoc or not at all
  Fix: extracted src/middleware/validate.ts, created src/schemas/shared.ts, migrated 5 endpoints
  DoD: 3/3 met (IMPL-3), 2/2 met (IMPL-7)
  Tests: 4 new, all passing
  Files: src/middleware/validate.ts (new), src/schemas/shared.ts (new), 5 endpoint files
  Warning: same ad-hoc date parsing in 2 places (src/utils/date.ts, src/api/reports.ts)

Progress: 5/7 done | Round 1: 5/5 | Round 2: 0/2
✅ IMPL-1, IMPL-2, IMPL-4, IMPL-3+7
⏳ IMPL-5, IMPL-6
```

Status symbols:
- ✅ implemented, tests pass
- 🔄 in progress
- ⏳ waiting
- ❌ failed
- ⏸️ paused by user

## AFTER ALL CARDS

### Final check

1. Run the full test suite.
2. Run the linter on the entire project.
3. Compare test count: baseline vs final.
4. Verify no regressions — if tests that passed before now fail, fix them.
5. If quality scripts exist — run coverage and mutation on all files changed during this implementation round. Record summary metrics (branch coverage %, mutation score %) for the implementation report.

### Update CLAUDE.md (mandatory)

Update CLAUDE.md with what this implementation round produced. This is NOT optional — every implementation round changes the project in ways the next session must know about. Specifically:

- **Architecture** — new layers, middleware, shared mechanisms
- **Key Conventions** — new patterns that all future code should follow (e.g., "all input validation goes through src/middleware/validate.ts")
- **Module Template** — if the module pattern changed
- **Project Intelligence / Gotchas** — anything non-obvious about the new code
- **Root causes found** — if multiple cards shared a root cause, document the problem and fix pattern in Project Intelligence > Gotchas (e.g., "No shared validation layer existed — created src/middleware/validate.ts. All endpoint validation goes through it.")
- **Patterns extracted** — shared mechanisms (3+ occurrence rule) go in Key Conventions so future code uses them instead of reimplementing
- **Known Issues & Tech Debt** — close the loop:
  - **Remove** items that were fixed by implemented cards
  - **Add** 2-occurrence patterns not yet extracted (warnings) as low priority
  - **Add** failed cards (❌) as new issues if they represent real problems that need future attention

This prevents the next session from bypassing your shared mechanisms and going back to ad-hoc patterns.

### Implementation report

Save as `docs/impl-guides/{guide-name}-impl-report.md`:

```markdown
# Implementation Report — {guide name}

## Summary
- **Source guide:** {path}
- **Source report:** {path}
- **Baseline tests:** {count before}
- **Final tests:** {count after} ({+N new})
- **Branch coverage (changed files):** {X%} (or N/A if no quality scripts)
- **Mutation score (changed files):** {X%} (or N/A if no quality scripts)
- **Total cards:** N | ✅ N | ❌ N | ⏸️ N
- **Cards merged (shared root cause):** {list of merged groups}

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|

Fix level: inline (1 occ.) | inline+warning (2 occ.) | shared mechanism (3+ occ.)

## Architectural changes
[Shared mechanisms introduced, patterns extracted, layers added/changed — with rationale]

## Warnings
[2-occurrence patterns that didn't trigger refactor yet — watch for growth]

## CLAUDE.md Changes Made
[What was updated in CLAUDE.md as part of the mandatory post-implementation update — sections modified, patterns added, conventions documented]

## Deviations from plan
[Cards where implementation differed from the guide — what and why]

## Failed / skipped cards
[Cards that couldn't be implemented — what and why]

## Suggested Memory Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for format and scope. Focus on implementation preferences and anti-patterns observed.]

[Omit this section if nothing personal was discovered.]

## Follow-up
- Run `/impl-verify` to check DoD compliance
- Run `/redo-code-review` if this was a major implementation round
```

### Summary to user

```
Implementation complete: X/Y cards done
  ✅ X implemented | ❌ N failed | ⏸️ N skipped
  Merged: N card groups (shared root causes)
  Architectural changes: N shared mechanisms introduced
  Warnings: N patterns to watch
  Tests: N passing (+M new)
  Report: docs/impl-guides/{name}-impl-report.md
  Next: /impl-verify to check compliance
```

## NEXT STEP

Suggest to the user: `/impl-verify` in a **new session** to verify DoD compliance with fresh eyes. If the implementation was large, also suggest `/redo-code-review` after verification to measure progress against the original audit.
