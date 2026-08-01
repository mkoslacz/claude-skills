## HOW TO IMPLEMENT A CARD

These rules govern every card, whether executed by you or by a sub-agent. A
worker never receives this phase document: the compiler carries its executable
parts in cards, `exact_base.verification`, `quality_ladder`, the closed
`output_contract`, and immutable safeguards. Do not append this document to a
worker brief.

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
6. **Run only the `quality_ladder.card` commands** — they are the targeted gates
   selected before launch. The merged and final rungs belong to the orchestrator.
7. **Run the project's linter** only when it appears in that card rung.
8. **Verify DoD** — check every criterion from the card. If you can't satisfy one, note why.
   A criterion marked `**(orchestrator-only)**` or `**(orchestrator-confirms)**` is not
   yours to close and is not a criterion you failed: report it as orchestrator-owned and
   leave it out of your tally, so `DoD: 4/4 met, 1 orchestrator-owned` rather than `4/5`.
   Under `**(orchestrator-confirms)**` your half — the in-process equivalent the card
   names — is still yours, and reporting the item without it is a false report.
   A criterion marked `**(record-required)**` is yours to close, but only with
   the actual output pasted beside the checkbox — the scan result, the
   measurement, the reproduction, or the explicit negative ("scanned `tests/`
   for X, found none"). Its compiler-issued `record_required` key carries that
   one non-empty, card-bound fenced block in `record_evidence`:

   ````markdown
   <!-- start-impl-record-evidence: IMPL-N/record_key -->
   ```text
   actual scan, measurement, reproduction, or explicit negative
   ```
   ````

   The marker's card/key must equal the handoff record's card/key exactly.
   Checking the box on a bare conclusion does not close it; the merge step
   re-reads this and reopens an item that has no pasted output. Use a longer
   outer fence for captured Markdown fences. A negative ("scanned `tests/` for
   X, found none") is valid evidence; an empty block or a bare conclusion is
   refused before merge. Preserve the block unchanged for the final report.
   Output too large to paste whole follows the baseline capture's
   own rule (`### Read the plan and establish a baseline`, step 6) — retention,
   not a byte cap: keep the full run outside the tree and paste the relevant
   stanza, never a summary line.

### Step 5: Quality feedback loop

**The `quality_ladder.card` rung is in your brief.** It was derived once for this
project and is not yours to re-detect, raise, or fill in. Run only its commands;
the `after_merged_workstream` and `finalization_or_cross_cutting_boundary` rungs
belong to the orchestrator. Install nothing.

Follow `references/quality-feedback-loop.md` — Fallback Hierarchy and How to Synthesize Feedback for LLM.

This is the **card rung** — targeted tests, plus coverage on changed files only
when the compiled command names it. Target: <30s. Mutation testing is an
orchestrator finalization gate, never a worker card gate.

1. **Read the card rung from your brief** — it already answers what is available.
   The Fallback Hierarchy is what produced it, not something to re-run here.
2. **Run the targeted commands** and return their actual output. If a command is
   unexpectedly slow, report it rather than widening the scope.
3. **Run coverage** only when the card rung names a coverage command. Its absence
   is a complete fact, not a task to install coverage.
4. **Synthesize** into structured summary (use the format from the reference, not raw logs).
5. **Fix gaps** — missing branches on code *you just wrote*. Max 2 retries.
6. **Stop** — if after 2 retries gaps remain, note them in the workstream report and move on.

### Step 6: Commit

**You MUST commit all changes before finishing.** This is critical when running in a worktree — uncommitted changes risk being lost during worktree cleanup. Commit after each card or after all cards in your workstream are done.

Commit message reflects the actual scope, not just the card title:

- Inline fix: `fix: add input validation to /users endpoint [IMPL-3]`
- Shared mechanism refactor: `refactor: extract shared input validation middleware [IMPL-3, IMPL-7]`
- Fix in shared mechanism: `fix: add schema validation rules to shared middleware [IMPL-3, IMPL-7]`

If multiple cards were merged because of shared root cause — reference all of them.

After committing:
1. Run `git status` — confirm working tree is clean. If not, fix and recommit.
2. Run `git rev-parse HEAD` — note the commit hash.
3. **Tag the commit without overwriting any existing tag**: `git tag "impl-save/{workstream-letter}-$(git rev-parse HEAD)" HEAD` (e.g., `git tag "impl-save/A-$(git rev-parse HEAD)" HEAD`). If the derived tag exists, compare it with `HEAD`: reuse it only when equal; otherwise stop and report the collision. Never use `git tag -f`.
4. Include the **commit hash** and **protection tag** in your workstream report. This allows the orchestrator to cherry-pick your work.

### Step 7: If the root cause is massive

If fixing the root cause means rewriting an entire layer (error handling across
20+ files, introducing a new architectural pattern) — stop and ask the user
before proceeding. The compiler emits this as an immutable safeguard. The card
was scoped small; you discovered something big. Let them decide scope.

### When you're stuck

- Card is unclear → report it as blocked and ask the orchestrator; do not request
  a source report or phase document that is outside the bounded brief.
- Card conflicts with code → trust the code. The card was written before implementation. Note the deviation.
- Card is impossible (dependency missing, API doesn't exist) → mark ❌, explain why, move on.

### What NOT to do

- **Don't wander into unrelated problem classes.** Refactoring error handling architecture is fine when the card is about error handling. Refactoring the database layer "while you're at it" is not.
- **Don't skip tests.**
- **Don't ignore the linter.**
