# IMPL-8 implementation note

**Guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`
**Card:** IMPL-8 — Close the class: every reader in `GATE_COMMANDS` must honour the selector, derived not listed
**Worktree:** `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_08e467b1-d5d-1`
**Base:** merged to `77f634fc0b8c363c26348d2d3241291a2b0caa04` (verified `git rev-parse HEAD`)
**Result commit:** `0348ed11be149a1317bb0d4fb22e54dc8cc9713e` (verified `git cat-file -e`)
**Files touched:** `tests/test_lifecycle_gate_dispatch.py` only (exactly the card's declared scope)

## What landed

Added, at the end of `tests/test_lifecycle_gate_dispatch.py`:

- `_markdown_reader_modules(commands=None)` — derives the seven `markdown-*` gate ->
  module-path mapping straight off `dispatch.GATE_COMMANDS`'s own `argv`, filtered only
  by the `markdown-` prefix convention. No module name or gate value is written down
  anywhere in the function body.
- `_reader_scope_defects(dotted_module)` — the real per-module property. Imports the
  module (the actual reader `tools/lifecycle_gate_dispatch.py` launches, not a parse of
  its source), then: (a) if it has no `load_tests`, reports that; (b) computes the
  module's own gate-scope census via `tests/gate_scope.py`'s shared helpers and reports
  any undeclared test; (c) runs `load_tests` under `LIFECYCLE_GATE_SCOPE=staged-artifact`
  and reports a mismatch if the selection differs from what the module's own
  declarations say it should be. Every offending property is reported, not just the
  first.
- `_unscoped_markdown_readers(commands=None)` — `{}` iff the class is closed; otherwise
  maps each offending module path to its list of defects.
- `MarkdownReaderClassClosureTests` (7 tests): the reader set has one entry per gate and
  grows to eight when a `markdown-*` gate is substituted in; the derivation names no
  reader module by string literal (AST-checked); every real reader passes the derived
  property today; the seventh reader
  (`tests/test_report_content_contract.py`, one of the two operator-reserved red
  modules) passes **unmodified** as the negative control; a fabricated eighth
  `markdown-*` gate with no mechanism (stood in by `tests/gate_scope.py`, which has no
  `TestCase` and no `load_tests`) reddens the check; removing `load_tests` from a real
  reader (`tests.test_finding_guard`, mutated on the imported module **object**, not on
  disk, then restored in the same test) reddens the check and names that module; the
  dispatcher half (every derived gate carries the selector env, and every one that does
  receives the staged subject when one is bound) is asserted over the same derived set.

Neither `tests/test_gate_reader_scope_contract.py` nor
`tests/test_report_content_contract.py` was edited. No baseline file was touched.

## DoD verification (measured, not claimed)

1. **Source `Read how`, re-run verbatim, at the final tree:**
   ```
   {'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}
   ```
   Matches the target exactly.

2. **The new check names no module.** `test_the_derivation_names_no_reader_module_by_string_literal`
   AST-walks `_markdown_reader_modules` and asserts none of the seven derived module
   paths or gate values appear as a string literal in its body.
   *Mutation measured*: added the literal
   `modules["tests/test_finding_guard.py"] = "markdown-finding-reader"` inside the
   function. Reddened immediately:
   `AssertionError: 'tests/test_finding_guard.py' unexpectedly found in {...}`.
   Reverted; `md5` of the file before and after matched
   (`3bd99cd0ffea1384fe3ff7ee19d119d0`), confirming a byte-identical restore.

3. **A fabricated eighth `markdown-*` gate with no mechanism reddens the check.**
   `test_a_fabricated_eighth_gate_with_no_mechanism_reddens_the_check` substitutes an
   eighth gate pointing at `tests/gate_scope.py` (real, importable, carries no
   `TestCase` and no `load_tests`) and asserts it is named in the offenders map with
   `"...declares no load_tests..."`.
   *Non-vacuity measured*: temporarily made `_unscoped_markdown_readers` `return {}`
   unconditionally (dead code below it). Reran `MarkdownReaderClassClosureTests`: this
   test and `test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name`
   both failed (`'tests/gate_scope.py' not found in {}` /
   `'tests/test_finding_guard.py' not found in {}`); the other five stayed green. This
   is the reddened set for that mutation. Reverted; `md5` matched the pre-mutation
   value again; full-module rerun green (54/54).

4. **Removing the mechanism from a real reader reddens the check and names it.**
   `test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name` does this
   directly: `del module.load_tests` on the imported `tests.test_finding_guard` module
   object, asserts `tests/test_finding_guard.py` is named with
   `"declares no load_tests"`, restores `module.load_tests = original_load_tests` in a
   `finally`, and asserts the check is green again on the unmutated module in the same
   test. No file on disk is ever touched by this mutation — the real property is
   asserted against the live imported object, so that is what is mutated and restored.

5. **The seventh reader passes unmodified as the negative control.**
   `test_the_seventh_reader_is_an_unmodified_negative_control` resolves
   `markdown-report-reader` via the same derivation, asserts it is
   `tests/test_report_content_contract.py`, and asserts
   `_reader_scope_defects(...)` on it returns `[]`. This module is one of the two
   operator-reserved red modules (`tests.test_report_content_contract`); it imports
   cleanly and its own `load_tests`/gate_scope vocabulary honours the selector, which is
   all this check measures — it does not run that module's ~745 unrelated tests and does
   not depend on them passing.

6. **No baseline created or widened for the two red modules.** `git status --porcelain`
   after the commit is empty; `git diff --stat` against the base showed only
   `tests/test_lifecycle_gate_dispatch.py`. Neither red module, nor
   `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, was read-written.

7. **Existing tests pass; new tests cover the change; Ruff/mypy/lossless guard green.**
   - `python3 -m unittest tests.test_lifecycle_gate_dispatch` (run once, whole module,
     not the whole suite): `Ran 54 tests ... OK` (47 pre-existing + 7 new).
   - `python3 -m ruff format --check tests/test_lifecycle_gate_dispatch.py`: clean
     (one round of `ruff format` applied before the final measurement; PERF102 finding
     from `ruff check` — iterating `.items()` and discarding the value — fixed by
     iterating keys directly).
   - `python3 -m ruff check tests/test_lifecycle_gate_dispatch.py`: `All checks passed!`
   - `python3 -m mypy` (run once, whole configured `files = ["tools", "references"]`,
     which does **not** include `tests/`): `Success: no issues found in 17 source
     files` — unaffected by this card either way, recorded for completeness.
   - `python3 references/finding_guard.py check --root . --base HEAD`: `ok`, `0 changed
     since the base` (this is a code file, not a lifecycle Markdown artifact, so the
     guard's own subject is untouched by this change; run once as instructed).

Import-cost measurement for DoD's "if import cost is prohibitive, record it" bullet:
`test_every_real_reader_passes_the_derived_property` alone (which imports all seven
reader modules plus `tests.gate_scope`) runs in **0.461s** wall clock
(`Ran 1 test in 0.461s`), and the whole `unittest` invocation including interpreter
startup was **0.918s** total (`time` output). Not prohibitive; no tradeoff was taken and
no substring proxy was substituted for the real import-and-run check.

No wall-clock figure above is used as a pass/fail threshold; all are contention-dominated
measurements recorded for the record, per the round's own rule.

## The soundness half the card flagged but did not require (OP-01 context)

The card explicitly named a second property IMPL-2 closed only for its own module
(`tests/test_finding_guard.py`): an AST-derived, non-vacuous guard that a test calling a
live-repository-state helper is never misdeclared `whole-tree` (which would silently drop
it from the staged gate while looking identical on the census/selection assertions this
card's check makes). It asked me to close it within my file set if I could, and to report
it as owed work with a measurement otherwise.

**Measured:** grepping each of the seven readers for the pattern IMPL-2's own guard uses
(`misdeclared` / `live-subject reader`) finds it only in `tests/test_finding_guard.py`
(4 hits). All six others — including `tests/test_report_content_contract.py`, the
"reference implementation" reader — have zero hits. So six of seven readers still lack
this soundness guard; only the module IMPL-2 itself edited has it.

**Why I did not attempt to close it here, even though doing so would touch only my own
file:** IMPL-2's guard works by naming a small, module-specific set of live-state helper
function names (`corpus_subject_paths`, `staged_subject_paths`, `tracked_markdown_paths`,
`tracked_markdown_reads`, `tracked_markdown_texts` — all defined inside
`tests/test_finding_guard.py` itself) and AST-walking that module's own test bodies for
calls to them. Reproducing that soundly for the other six modules from
`tests/test_lifecycle_gate_dispatch.py` needs one of:

- a hand-written per-module list of each module's own live-state helper names — which is
  exactly the kind of hard-coded, per-artifact knowledge this round's own governing
  principle (`tests/gate_scope.py`'s docstring: "a substring heuristic ... silently
  reclassified 17 tests ... the dangerous direction") warns against generalizing without
  a measured need; or
- a fully generic structural heuristic (e.g., "calls a module-level function whose body
  touches `subprocess`/`Path.read_text`/`open`/git") that risks a large false-positive
  rate across six large modules whose `whole-tree` classes legitimately construct and
  read *synthetic* fixture files via `tempfile.TemporaryDirectory()` + `Path(...).read_text()`
  — a shape indistinguishable from "reads live repository state" without module-specific
  context, and one this codebase's own philosophy explicitly treats as the dangerous
  direction for a heuristic to guess wrong on.

Neither is a change I could make with confidence inside a standard-tier card without
its own measured design pass, so I did not attempt it. This is reported as owed work,
scoped as: **one card per remaining reader module** (`tests/test_falsifiable_card_contract.py`,
`tests/test_goal_loop_contract.py`, `tests/test_lightweight_contract.py`,
`tests/test_review_cycle_change_brief_contract.py`,
`tests/test_runtime_execution_contract.py`, `tests/test_report_content_contract.py`),
each deriving its own live-state helper set from its own module the way IMPL-2 did for
`tests/test_finding_guard.py`, rather than one generic cross-module heuristic card.

## Deviations from the card

None. Scope, DoD, and edge cases were followed as written; no other file was modified.
