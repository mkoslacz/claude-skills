# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-03 00:30:18
- **Branch:** codex/lightweight-text-pipeline
- **Commit:** b7d7bac — docs: implementation report for the fixed-output-path sweep [IMPL-1]
- **Impl guide:** `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md`
- **Implementation report:** `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021-impl-report-20260803-0024.md`
- **Source reports:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md`
- **Reviewer:** Claude (impl-verify skill) — did not implement this change
- **Toolkit version:** 5.3.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 6 (100%) |
| Tests required | 1 |
| Tests existing | 1 (100%) |
| Tests passing | 94 / 94 |
| Branch coverage (changed files) | N/A — no Python coverage tooling configured |
| Mutation score (changed files) | N/A — 6 hand-built mutants measured instead, all killed |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md#IMPL-1` | verified | `e24eb0e`; I re-derived the enumeration (58 tracked Markdown files, zero under `docs/`, `tests/`, `.review-lineage-archive/` or `.claude/`) and killed the guard with six independent mutants in a scratch clone: the three named reversions (`redo-code-review/SKILL.md`, `references/goal-loop.md:65`, `references/goal-loop.md:98`) each turn it red naming its own path, a planted tracked file whose name carries a space and Polish diacritics is caught with the path rendered correctly, an empty-index repo trips the `> 20` floor, and a tree without Git skips with a stated reason. The same three reversions at base `98fd478` left all 94 tests green, so IV-01 was real and is now closed. All six gates pass |

---

## Per-card verification

### IMPL-1 — the sweep must cover every active instruction file ✅

**Status:** The guard now derives its file list from the invariant instead of a hand-written list, and every reversion the guide asked to be measured is independently reproduced as red.

**DoD checklist:**
- [x] Enumerates tracked Markdown outside `docs/`, `tests/`, `.review-lineage-archive/`, read as NUL
      records — `tests/test_lightweight_contract.py:529-542`. I called
      `tracked_instruction_markdown()` directly: 58 paths, no duplicates, none under an excluded
      prefix, none under `.claude/`. Contents are the 18 `SKILL.md` files, 33 `references/*.md`,
      `AGENTS.md`, `CHANGELOG.md`, `CLAUDE.md`, `README.md`, three `brain-memory/**` docs and
      `design-prototype/tools/README.md`. The `{skill}/references` symlinks are tracked as links,
      not trees, so nothing is inspected twice.
- [x] All three reversions measured red — see the mutation table below; each failure names the
      offending file both in the `subTest` label and in the assertion message.
- [x] Current tree passes with no per-file exemption list — the helper's only filter is the
      three-prefix tuple at `tests/test_lightweight_contract.py:537`. `git grep` for all three fixed
      suffixes across **every** tracked file outside `docs/`, `tests/` and the lineage archive
      (Markdown and non-Markdown alike) returns nothing, so the tree passes on merit, not on
      exemptions.
- [x] Ignored worktrees under `.claude/` are not inspected — verified from both sides below.
- [x] The failure message names the file and the pattern — e.g.
      `redo-code-review/SKILL.md names the fixed output path '-verify-report.md'; repeatable
      artifacts are minute-stamped`.
- [x] Suite, ruff format, ruff check, mypy, payload budget and `finding_guard check --base HEAD`
      all pass — run by me on the real worktree at `b7d7bac`.

**Tests:**
- Contract: ✅ `test_no_active_instruction_names_a_fixed_output_path` exists, passes, and is
  non-vacuous under six independent mutants.
- Full suite: ✅ 94/94 in the real worktree and in a clean scratch clone of `b7d7bac`.

**Mutants I built and ran myself** (scratch clone at `b7d7bac`, restored to clean between runs;
baseline green before and after every mutant):

| Mutant | Result | Message names the file |
|---|---|---|
| `redo-code-review/SKILL.md` glob → `*-verify-report.md` | red, rc=1 | yes — `file='redo-code-review/SKILL.md'` |
| `references/goal-loop.md:65` same reversion | red, rc=1 | yes — `file='references/goal-loop.md'` |
| `references/goal-loop.md:98` (Polish condition line) same reversion | red, rc=1 | yes — `file='references/goal-loop.md'` |
| new tracked `references/raport ąćęłń z spacją.md` carrying a fixed name | red, rc=1 | yes, path rendered intact |
| repo re-`git init` with an empty index (`ls-files` rc=0, no output) | red — `0 not greater than 20 : the sweep found suspiciously few files` | n/a |
| `.git` removed entirely | skipped — `no Git work tree; cannot enumerate tracked instructions` | n/a |

**Before-state control:** the same three reversions applied to a scratch clone at the base commit
`98fd478` left `python3 -m unittest discover -s tests -t .` fully green (94 tests, OK). IV-01 was a
real hole, not a theoretical one, and this card is what closes it.

**Worktree immunity, checked from both sides:** `.claude/worktrees/` holds three agent worktrees
(`agent-a35b889c4c661ac59`, `agent-a39e6431c79479016`, `agent-ade04605cf4c19aee`), ignored at
`.gitignore:6`. Outside their own `docs/` and lineage archives they contain 18 instruction files
carrying the old fixed names (51 occurrences), including stale copies of `README.md`,
`impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `redo-code-review/SKILL.md`
and `references/goal-loop.md`. None of those paths appears in the helper's output, and the suite is
green with the debris in place — so a filesystem walk really would have been permanently red, and
tracked-only enumeration really is immune.

**NUL parsing is real, not decorative:** the helper runs `git ls-files -z -- '*.md'` and splits on
`"\0"` (`tests/test_lightweight_contract.py:530,540`). I proved it end to end rather than by
reading: staging `references/raport ąćęłń z spacją.md` with a fixed name inside made the sweep fail
and printed the path intact. The counterfactual holds too — without `-z`, Git's default
`core.quotepath` emits that path as `"references/\304\205 b.md"`, which a line-splitting reader
would turn into a nonexistent path that the `.is_file()` filter drops in silence. That is exactly
the documented CLAUDE.md gotcha, and here it would have shrunk the sweep instead of raising.

**Edge cases:**
- ✅ Tracked-but-deleted file — `rm references/goal-loop.md` in the clone, test still OK, no crash
  (`.is_file()` filter, `tests/test_lightweight_contract.py:541`).
- ✅ `CHANGELOG.md` in scope with no exemption; the docstring records the intended resolution
  (quote a future entry differently) as the guide's edge case asked.

**Architecture:** ✅ One helper plus one test method in the single owned file
`tests/test_lightweight_contract.py`; `e24eb0e` touches nothing else. No new dependency, no new
file, no persisted state.

**Notes:** The guide's step 5 asked for a skip when `git ls-files` is unavailable; the
implementation additionally hard-fails a Git-present-but-empty enumeration through the `> 20` floor.
That is the correct split — absent Git is an environment limitation, an empty result from a working
Git is a broken sweep — and both branches were exercised.

---

## Holistic audit

### Consistency across cards — ✅
Single-card round. `TEMPLATE_SKILLS` is no longer used by this test but is still consumed at
`tests/test_lightweight_contract.py:364`, so the narrowing left no dead constant behind.

### Regressions — ✅
94/94 Python tests pass at `b7d7bac`; `finding_guard.py check --root . --base HEAD` reports
`ok (16 findings, 16 cards)`; `tools/skill_payload_budget.py` ok (largest `design-prototype`
38729 B, under the 50000 B cap); `ruff format --check .` 365 files formatted; `ruff check .` clean;
`mypy` clean. The Node gates under `design-prototype/tools` were not run: the change is one Python
test file and cannot reach them.

### Missed aspects — ✅
IV-01 was the only open finding routed into this guide, and its recommendation ("widen the sweep to
every active instruction file … so the invariant the DoD states is the invariant the test enforces")
is satisfied more broadly than written — the sweep covers every tracked Markdown file outside the
three excluded prefixes, not just `*/SKILL.md` and `references/*.md`.

### Implementation cleanliness — ✅
No debug output, no commented-out code, no TODOs. The docstring documents the three design choices
rather than restating the code. No CLAUDE.md change was needed: the invariant is already under
Conventions and this card only widened its guard.

### Quality metrics — ⚠️ (tooling, not the change)
No Python coverage or mutation tooling is configured, so the dashboard values are N/A; the six
hand-built mutants above stand in for a mutation score on the changed lines. Two accuracy notes,
neither a defect: `mypy` is configured over `tools` and `references/finding_guard.py` only
(`pyproject.toml`), so the new `-> list[Path]` annotation is linted by ruff but not type-checked;
and the implementation report's warning describes the worktree debris as "26 hits across 18 files"
where I measure 18 files and 51 occurrences — the file count that carries the argument is right,
the occurrence count is not, and nothing depends on it.

### Security & performance of new code — ✅
One extra `git ls-files` invocation per test run and 58 small file reads; suite runtime unchanged at
~4.4 s. `subprocess.run(..., check=False)` with an explicit return-code branch, no shell, no
untrusted input. A hostile decoding environment (`LC_ALL=C`) was tried and behaved identically.

---

## Recommendation

- ✅ **Implementation complete** — the single card is verified against all six DoD points with
  independently reproduced evidence, every gate is green, and no new finding was raised. The
  iteration can be closed.

## Next step

No fix plan is needed. Optional follow-up for the repository owner, explicitly *not* a lifecycle
finding: the three stale worktrees under `.claude/worktrees/` are leftover debris from an earlier
session and can be deleted as housekeeping.

## Handoff
- Source: `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md`, `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021-impl-report-20260803-0024.md`
- Scope: `docs/impl-guides/fixed-path-sweep-impl-guide-20260803-0021.md#IMPL-1`
- State: `verified`
- Evidence: `e24eb0e verified at b7d7bac; 94/94 python3 -m unittest discover -s tests -t ., finding_guard check --base HEAD ok, payload budget ok, ruff format/check and mypy clean; six independent mutants in a scratch clone all killed, and the three named reversions confirmed invisible at base 98fd478`
- Next: `none`
