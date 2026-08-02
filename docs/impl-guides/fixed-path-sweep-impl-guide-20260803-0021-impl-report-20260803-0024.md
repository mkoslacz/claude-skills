# Implementation Report — widen the fixed-output-path sweep

## Summary
- **Source guide:** `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md`
- **Source report:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md`
- **Result commit:** `e24eb0e`
- **Base commit:** `98fd478`
- **Toolkit version:** 5.3.0 (unchanged — a test-scope fix, no contract or capability change)
- **Baseline tests:** 94 Python, 69 Node
- **Final tests:** 94 Python, 69 Node (the widened sweep replaces the narrow one; no new test count)
- **Branch coverage (changed files):** N/A — no Python coverage tooling configured
- **Mutation score (changed files):** N/A — 3 targeted reversions measured by hand, all killed
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0

## Runtime and workspace

- **Runtime:** Claude Code.
- **Workspace mode:** shared directory, single agent, no isolation and none claimed. One card
  touching one file needs no parallelism; `references/runtime-execution.md` requires recording the
  choice rather than implying isolation that was not used.
- **Reasoning tier applied:** standard, as planned. No degradation.
- **HEAD precondition:** implemented by the orchestrator directly from `98fd478`; no agent was
  provisioned, so there was no base to reconcile.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md#IMPL-1` | implemented | `e24eb0e`; sweep now enumerates tracked Markdown via `git ls-files -z`; all three hand-corrected files measured as killing the test when reverted, each naming its own path |

### Per-card notes

**IMPL-1 — sweep scope.** Root cause: the guard was written from the list of files that happened to
be correct, not from the invariant. `tracked_instruction_markdown()` now enumerates tracked Markdown
through `git ls-files -z --  '*.md'`, excluding `docs/` (committed artifacts that legitimately name
the old paths), `tests/` (this module holds the patterns as fixture constants), and
`.review-lineage-archive/` (inert history). No per-file exemption list exists, and a comment records
that a future CHANGELOG entry needing a fixed name should quote it differently rather than earn one.

Three design points that are not incidental:

- **NUL records, not lines.** The repository's own documented gotcha is that line splitting mangles
  paths with a space or a non-ASCII character. Here that decides whether a file is *inspected at
  all*, so a mangled path would silently shrink the sweep — the exact failure mode the sweep exists
  to prevent.
- **Tracked, not walked.** `.claude/worktrees/` currently holds three ignored agent worktrees whose
  stale copies of `start-impl`, `impl-guide`, `impl-verify`, `redo-code-review`, `goal-loop.md`, and
  `README.md` still contain the old fixed names — 26 hits across 18 files. A filesystem walk would
  make this test permanently red on untracked debris. Measured before choosing the enumeration.
- **A floor on the file count.** `assertGreater(len(paths), 20)` fails if the enumeration ever
  returns a near-empty list, so a broken `git ls-files` invocation cannot make the sweep pass by
  inspecting nothing.

Missing Git context calls `skipTest` with a stated reason rather than passing silently.

**Measured non-vacuity — 3 reversions, all killed.** Run against a scratch `git clone`, never the
real worktree; baseline green, each reversion applied and restored in turn, green again afterwards:

| Reverted | Result | Message names the file |
|---|---|---|
| `redo-code-review/SKILL.md` `*-verify-report-*.md` → `*-verify-report.md` | test red (rc=1) | yes |
| `references/goal-loop.md:65` same reversion | test red (rc=1) | yes |
| `references/goal-loop.md:98` (Polish condition string) | test red (rc=1) | yes |

Before this change all three reverted cleanly with the suite still green — that was IV-01.

DoD 6/6.

## Architectural changes

None. One test method plus a helper; no new dependency, no new file, no persisted state.

## Warnings

- **The stale worktrees under `.claude/worktrees/` are real debris**, not a test artifact: three
  agent worktrees left by an earlier session, holding pre-reset copies of the skills. They are
  gitignored and harmless to every gate, and this card's tracked-only enumeration is deliberately
  immune to them. Cleaning them up is a housekeeping decision for the repository owner, not a
  lifecycle finding.
- The sweep asserts on the literal suffixes `-impl-guide.md`, `-impl-report.md`,
  `-verify-report.md`. A future producer inventing a fourth repeatable artifact would need its
  suffix added; the test cannot infer it. Cheap to extend, and the alternative — inferring artifact
  roles from prose — would be far less reliable than a three-entry tuple.

## CLAUDE.md Changes Made

None. The invariant is already documented under Conventions ("a repeatable artifact carries a minute
stamp, never a day stamp"); this card only widened its guard, and adding prose about test internals
would cost context on every invocation for no behavioural gain.

## Deviations from plan

None. Every "What to do" step and every DoD item was implemented as written.

## Failed / skipped cards

None.

## Out-of-scope findings observed

None beyond the worktree debris noted above, which is environmental rather than a defect in any
tracked artifact.

## Suggested Memory Updates

Nothing personal or preference-bearing was discovered.

## Follow-up
- Run `/impl-verify docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md` with an agent that
  did not implement this change.

## Handoff
- Source: `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md`
- Scope: `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md#IMPL-1`
- State: `implemented`
- Evidence: `e24eb0e; 94 Python and 69 Node tests pass, finding_guard check --base HEAD ok, payload budget ok, ruff format/check and mypy clean; 3 targeted reversions each measured red in a scratch clone`
- Next: `/impl-verify docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md`
