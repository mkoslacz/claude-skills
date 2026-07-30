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
   A criterion marked `**(orchestrator-only)**` or `**(orchestrator-confirms)**` is not
   yours to close and is not a criterion you failed: report it as orchestrator-owned and
   leave it out of your tally, so `DoD: 4/4 met, 1 orchestrator-owned` rather than `4/5`.
   Under `**(orchestrator-confirms)**` your half — the in-process equivalent the card
   names — is still yours, and reporting the item without it is a false report.
   A criterion marked `**(record-required)**` is yours to close, but only with the
   actual output pasted beside the checkbox — the scan result, the measurement, the
   reproduction, or the explicit negative ("scanned `tests/` for X, found none").
   Checking the box on a bare conclusion does not close it; the merge step re-reads
   this and reopens an item that has no pasted output. Output too large to paste
   whole follows the baseline capture's own rule (`### Read the plan and establish a
   baseline`, step 6) — retention, not a byte cap: keep the full run outside the
   tree and paste the relevant stanza, never a summary line.

### Step 5: Quality feedback loop

**The quality tier line is in your prompt.** It was detected once for this
project and is not yours to re-detect, raise, or fill in. Run the gates it names,
skip the ones it marks `none`, and install nothing.

Follow `references/quality-feedback-loop.md` — Fallback Hierarchy and How to Synthesize Feedback for LLM.

This is the **fast tier** run — unit tests, plus coverage on changed files where the tier line names a coverage command. Target: <30s. Mutation testing runs only in the final check (full tier), and only at tier 3.

1. **Read the tier line from your prompt** — it already answers "what's available". The Fallback Hierarchy is what produced it, not something to re-run here.
2. **Run fast test suite** (unit tests — no I/O, no network). If >1 min, profile slowest tests and optimize (max 2 iterations).
3. **Run coverage** scoped to changed files — only if the tier line names a coverage command. At tier 1 skip this step and step 5, report `Coverage: N/A (tier 1)`, and treat that as a complete run rather than a gap.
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
3. **Tag the commit** to protect it from worktree cleanup: `git tag -f impl-save/{workstream-letter} HEAD` (e.g., `git tag -f impl-save/A HEAD`). This is critical — worktree cleanup deletes branches but NOT tags. `-f` overwrites a tag left by an interrupted earlier run instead of failing.
4. Include the **commit hash** in your workstream report under `Commit:`. This allows the orchestrator to cherry-pick your work.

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
