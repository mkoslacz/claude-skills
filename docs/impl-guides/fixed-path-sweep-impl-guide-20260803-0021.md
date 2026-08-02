# Implementation Guide — widen the fixed-output-path sweep

**Source:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md`
**Generated:** 2026-08-03 00:21
**Severity filter:** none — the single open finding becomes one card
**Toolkit version:** 5.3.0
**Predecessor guide:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`

One card. The invariant IMPL-2 established is repository-wide; the regression guard that protects
it is not, so three files that had to be corrected by hand can silently regress.

---

## Workstream A — regression guard scope

Owns exactly: `tests/test_lightweight_contract.py`.

### IMPL-1: the sweep must cover every active instruction file

**Source:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md#IV-01`
**Severity/Priority:** 💡 low
**Workstream:** A
**Reasoning tier:** standard
**Requires:** no special capability

#### Context
[test_lightweight_contract.py:514-523](tests/test_lightweight_contract.py) asserts that no fixed
output path (`-impl-guide.md`, `-impl-report.md`, `-verify-report.md`) appears in the three delivery
`SKILL.md` files or `README.md` — the files that were already correct when the sweep was written.
The three that actually had to be corrected to satisfy IMPL-2's DoD sit outside it:
`redo-code-review/SKILL.md:64`, `references/goal-loop.md:65`, and `references/goal-loop.md:98`.
Reverting any of them leaves the suite green while a lookup silently matches nothing. Same
silent-miss class as the previous round's IV-02, one level up: there the fix was untested, here the
test is narrower than the invariant it guards.

#### What to do
1. Replace the hardcoded file list with an enumeration of **Git-tracked** Markdown files, excluding
   `docs/` (committed historical artifacts legitimately name the old paths), `tests/` (this module
   holds the patterns as fixture constants), and `.review-lineage-archive/` (inert history).
2. Enumerate with `git ls-files -z` and split on NUL, not on newlines — the repository's own
   documented gotcha is that line splitting silently mangles paths with spaces or non-ASCII
   characters, and this sweep decides whether a file is inspected at all.
3. Tracked-only matters beyond tidiness: `.claude/worktrees/` currently holds three ignored agent
   worktrees whose stale copies of these very skills still contain the old names. A filesystem walk
   would report them and the sweep would be permanently red on untracked debris.
4. Keep the failure message naming the offending file and the pattern, so the next person sees
   which of ~40 files broke it without re-running a grep.
5. Skip the whole assertion with a clear reason if `git ls-files` is unavailable (no work tree), the
   way the repository already treats a missing Git context elsewhere — a checkout without Git must
   not fail this test, but it must not silently pass either.

#### Scope
- Files: `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] The sweep enumerates tracked Markdown outside `docs/`, `tests/`, and
      `.review-lineage-archive/`, read as NUL records
- [ ] Reverting `redo-code-review/SKILL.md:64` or either `references/goal-loop.md` line turns the
      test red — measure all three and state the result in the implementation report
- [ ] The current tree passes without any per-file exemption list
- [ ] Ignored worktrees under `.claude/` are not inspected
- [ ] The failure message names the file and the pattern
- [ ] Suite, ruff, mypy, payload budget, and `finding_guard check --base HEAD` pass

#### Edge cases
- `CHANGELOG.md` is tracked and outside the excluded prefixes. It currently contains no fixed-path
  literal, so it needs no exemption — but if a future entry must quote one, that is a signal to
  quote it differently, not to add an exemption list. State this in the test as a comment.
- A file that is tracked but deleted from the working tree must not crash the sweep.

#### Test scenarios
- **Contract:** the widened sweep itself, plus the three measured reversions above.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Execution plan

Runtime: Claude Code, shared working directory, single agent — one card touching one file needs no
parallelism, and `references/runtime-execution.md` requires recording that choice rather than
implying isolation that was not used. The orchestrator implements, then hands verification to an
agent that did not.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 1 sequential | 1 | S | standard | none |

## Handoff
- Source: `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md`
- Scope: `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md#IV-01`
- State: `planned`
- Evidence: `planned at d9ffc31; lossless check passed`
- Next: `/start-impl docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md`
