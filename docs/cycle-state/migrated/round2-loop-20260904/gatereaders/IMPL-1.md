# IMPL-1 — One shared gate-scope mechanism, and a dispatcher that binds the selector by declaration

**Guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1`
**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Base commit:** `9ddf5d1876ed456f5925216848fcf10510de376b` (reached by the verbatim `git merge --ff-only`; `git rev-parse HEAD` printed it)
**Result commit:** `40292469b3a8f464c1d9ca2db594b0f915e05ff0` (`git cat-file -e` resolves both)
**Worktree:** `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_b90e6822-802-1`, branch `worktree-wf_b90e6822-802-1`
**Final `git status --porcelain`:** empty

## Files

| Path | State |
|---|---|
| `tests/gate_scope.py` | new — the shared mechanism |
| `tests/test_gate_scope.py` | new — 39 unit tests over it |
| `tests/test_lifecycle_gate_dispatch.py` | modified — reader-set + derived-binding + one-place vocabulary reconciliation |
| `tools/lifecycle_gate_dispatch.py` | modified — six selector overlays, derived staged-subject binding |

`tests/test_report_content_contract.py` is **not** in the commit; no baseline file
was created, edited or widened for it or for `tests/test_gate_reader_scope_contract.py`.

## No timing claim

Nothing below rests on wall clock. Every reading is a test count, a census, or a
reddened set.

## Definition of Done — one measurement per bullet

### 1. `tests/gate_scope.py` exists, is importable, and is not collected by the published runner's discovery

Shown by **running** `tools/concurrent_test_run.py`'s own `discover_modules`, before
and after the card:

```
before 51   after 52
added   ['tests.test_gate_scope']
removed []
```

`tests.gate_scope` is absent from the collected set. It is importable: both
`tests/test_gate_scope.py` and `tests/test_lifecycle_gate_dispatch.py` import it and
both are green.

**Mutation (A).** Renamed `tests/gate_scope.py` → `tests/test_gate_scope_support.py`
and rewrote the two import sites. Reddened set (`ran=39`, `skipped=0`, exit 1):

- `tests.test_gate_scope.DiscoveryTests.test_the_shared_helper_is_not_collected_by_the_published_runner`
  — `AssertionError: 'tests.test_gate_scope_support' unexpectedly found in {...}`

Restored byte-identically (sha256 compared on all three touched files; the renamed
path no longer exists). The guard reads the helper's module name **derived from the
imported module object**, not spelled, which is why the rename reddens it instead of
sliding past a hard-coded string.

### 2. With no selector, every one of the seven reader modules runs exactly the number of tests it runs today

Measured by running each module, `LIFECYCLE_GATE_SCOPE` and
`LIFECYCLE_GATE_STAGED_PATHS` removed from the environment, at the base commit and
again after the change:

| Module | Before | After |
|---|---|---|
| `tests.test_finding_guard` | 281 | 281 |
| `tests.test_falsifiable_card_contract` | 107 | 107 |
| `tests.test_goal_loop_contract` | 34 | 34 |
| `tests.test_lightweight_contract` | 78 | 78 |
| `tests.test_report_content_contract` | 263 (12 failures) | 263 (12 failures) |
| `tests.test_review_cycle_change_brief_contract` | 40 | 40 |
| `tests.test_runtime_execution_contract` | 205 | 205 |

The six unscoped readers total **745**, which is exactly `OP-01`'s
`tests_they_run_whole`. `tests.test_report_content_contract` is the known-red
operator-reserved module; its 12 failures are identical before and after and are over
immutable artifacts.

**The selector is inert until a module declares.** Same seven modules with
`LIFECYCLE_GATE_SCOPE=staged-artifact`:

| Module | Selected |
|---|---|
| `tests.test_finding_guard` | 281 (whole) |
| `tests.test_falsifiable_card_contract` | 107 (whole) |
| `tests.test_goal_loop_contract` | 34 (whole) |
| `tests.test_lightweight_contract` | 78 (whole) |
| `tests.test_report_content_contract` | **211** — the reference reader's existing narrowing, unchanged |
| `tests.test_review_cycle_change_brief_contract` | 40 (whole) |
| `tests.test_runtime_execution_contract` | 205 (whole) |

So wave 1 changes no gate's selection, and wave 2 can proceed in parallel. The 211
is the prize `IMPL-15` bought and this card hands nothing back.

### 3. Each of the six previously unscoped entries carries the selector, and the binding names no gate by identity

Two tests, and the reader set is **derived** from the gate IDs' own `markdown-`
prefix rather than listed, so an eighth reader added without the selector reddens it.

**Mutation (B).** Removed `env=…` from `GateId.GOAL_READER`. Reddened
(`ran=46`, `skipped=0`):

- `…test_every_markdown_reader_carries_the_frozen_selector_and_no_one_else_does`
- `…test_the_staged_subject_reaches_every_command_declaring_the_selector`

**Mutation (C).** Restored the old named binding
`if gate is GateId.REPORT_READER and subject is not None:`. Reddened
(`ran=47`, `skipped=0`):

- `…test_the_staged_subject_binding_names_no_gate_by_identity` — an AST walk over
  `commands_for_gate_ids` finds `GateId.REPORT_READER` member access where there must
  be none. (`GateId` as a **type** is still referenced — `type(gate) is not GateId` is
  the closed-identity check, not a named exception — so only member access is refused,
  and the read is by AST so the docstring's own mention of the old branch is not
  mistaken for one.)
- `…test_the_staged_subject_reaches_every_command_declaring_the_selector` — asserts
  over the **live** table that {commands declaring the selector} equals {commands
  receiving the subject}; both sets are 7.

Both restored byte-identically.

### 4. A `LIFECYCLE_GATE_STAGED_PATHS` value the dispatcher did not write raises rather than narrowing anything; each refusal has a test

Every refusal path exercised in `StagedSubjectRefusalTests`, and each one measured:

| Mutation | Reddened (`skipped=0` throughout) |
|---|---|
| (D) unsafe-path loop iterates `[]` | `test_an_unsafe_path_is_refused_and_named`, `test_one_unsafe_path_refuses_the_whole_subject`, `test_the_selector_vocabulary_matches_the_reader_that_reads_it` |
| (E) non-empty-array check → `if False` | `test_a_shape_that_is_not_a_non_empty_array_of_strings_is_refused`, `test_the_selector_vocabulary_matches_the_reader_that_reads_it` |
| (F) malformed-JSON branch returns `None` | `test_malformed_json_raises_rather_than_narrowing`, `test_the_selector_vocabulary_matches_the_reader_that_reads_it` |

Shapes covered: malformed JSON (`[`, `not json`, `{'a': 1}`), a bare string, `[]`,
`{}`, `null`, `[1]`, a `null` element, an absolute path, `../outside.md`,
`docs/../../outside.md`, a Windows separator, leading and trailing whitespace, and
an empty entry. Plus: `None` for unset and for blank (never an empty set), and one
unsafe path refusing the **whole** subject rather than being dropped — a shortened
subject would narrow every sweep onto less than was staged.

Each of D/E/F also reddened the cross-copy reconciliation, which is the point of
adding it: a shared parser that quietly stops refusing one shape keeps every constant
equal and would otherwise pass.

### 5. The shared module's vocabulary equals the dispatcher's literals and the reference reader's names, asserted in one test, and mutating any one of the three reddens it

One test — `test_the_selector_vocabulary_matches_the_reader_that_reads_it` — compares
all three copies over nine names (`STAGED_ARTIFACT_SCOPE`, `WHOLE_TREE_SCOPE`,
`CORPUS_SWEEP_SCOPE`, `GATE_SCOPES`, `GATE_SELECTORS`, `SCOPE_GATES`,
`GATE_SCOPE_ATTRIBUTE`, `GATE_SCOPE_ENVIRONMENT`, `STAGED_SUBJECT_ENVIRONMENT`), plus
a round trip of what the dispatcher actually writes through both readers, plus
equality of the **refusal messages** both readers raise for the same five bad inputs.
No fourth copy of the names was added.

| Mutated copy | Change | Reddened |
|---|---|---|
| (G) dispatcher | `STAGED_SUBJECT_ENVIRONMENT` → `LIFECYCLE_GATE_STAGED_PATH` | that one test, and only it |
| (H) `tests/gate_scope.py` | `WHOLE_TREE_SCOPE` → `whole-tree-scope` | that one test, and only it |
| (I) reference reader | `CORPUS_SWEEP_SCOPE` → `corpus-sweeps` | that one test, and only it |

All three restored byte-identically (sha256 verified); `git status --porcelain` at
commit time listed only the card's own four files.

### 6. `tests/test_report_content_contract.py` is not edited, and no baseline is created or widened

`git status --porcelain` before staging listed exactly
`M tests/test_lifecycle_gate_dispatch.py`, `M tools/lifecycle_gate_dispatch.py`,
`?? tests/gate_scope.py`, `?? tests/test_gate_scope.py`. The commit contains four
files. `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is
untouched, and no new baseline file exists.

### 7. Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green

| Check | Result |
|---|---|
| `python3 -m unittest tests.test_gate_scope tests.test_lifecycle_gate_dispatch` | `Ran 85 tests … OK` (39 + 46; 47 after the final AST test was added — re-run `Ran 47 … OK`) |
| `python3 -m unittest tests.test_concurrent_test_run tests.test_gate_depth tests.test_suite_entrypoint_contract` | `Ran 52 tests … OK` |
| `python3 -m unittest tests.test_version_consistency tests.test_gate_reader_scope_contract` | `Ran 48 tests`, 1 failure — the known-red operator-reserved module, over immutable `docs/impl-guides/merged-review-v6-*` artifacts, unchanged by this card (its derivation reads `argv[-1]`, and argv is byte-identical: the dispatcher's exact-argv test is green) |
| `python3 -m ruff format --check .` | `194 files already formatted` |
| `python3 -m ruff check .` | `All checks passed!` |
| `python3 -m mypy` | `Success: no issues found in 17 source files` |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (969 findings, 933 cards, 151 open); 850 artifacts in scope, 850 Git-visible, 0 changed since the base` |

The whole suite and the coverage floors were **not** run, per the worker instruction.

## Test scenarios from the card

- **Unit.** `gate_scopes_running` returns both selectors for an undeclared test
  (mutation J: returning `frozenset()` instead reddened four tests including
  `test_an_undeclared_test_runs_in_both_gates_never_neither`), both for a
  `corpus-sweep` test (mutation K: mapping the sweep to one gate reddened three), and
  exactly one for each single-class declaration. A selector naming `corpus-sweep`, or
  naming nothing at all, is refused by name (mutation L: dropping the
  `GATE_SELECTORS` membership check reddened both refusal tests). `staged_subject_paths`
  returns `None` for an unset environment and raises with the offending value in the
  message for each malformed shape — see bullet 4.
- **Integration.** `commands_for_gate_ids` over the live table binds the staged
  subject to every command declaring the selector and to no other (7 = 7).
  `_argv_sha256` is byte-identical with and without the binding — asserted by the
  pre-existing `test_the_staged_subject_binding_leaves_the_executed_transcript_unchanged`,
  still green, and the dispatcher's exact-argv table test is green, so the six new
  `env` overlays moved no digest.

## Edge cases from the card, and where each is covered

| Edge case | Covered by |
|---|---|
| Imports the helper, declares nothing → runs whole in both gates | `test_an_undeclared_test_runs_in_both_gates_never_neither`; and measured live — all six readers still run whole under the selector |
| A selector naming `corpus-sweep` is refused | `test_a_selector_naming_the_sweep_class_is_refused` |
| No staged subject bound → every sweep reads today's corpus | `test_an_unset_environment_binds_no_subject_and_is_not_an_empty_set`, `sweeping_the_whole_corpus()` is `True`; `test_no_bound_subject_keeps_every_subject` |
| Two staged paths bind both; membership by exact record, `…/a.md.bak` not narrowed in by `…/a.md` | `test_two_staged_paths_bind_both_in_the_original_order`, `test_narrowing_is_membership_by_exact_record_never_by_prefix` |
| Helper name must not start with `test` | bullet 1, mutation A |

## Notes for the six sibling cards

- Install the selection with one line: `load_tests = gate_scope_load_tests()`.
- Compute a census with `module_test_cases(__name__)`, **not** by loading your own
  module through `load_tests` — the census must count what the module has, not what
  the gate selected, or an undeclared test the selector already dropped becomes
  invisible. `test_module_test_cases_bypasses_the_running_selection` pins that.
- `narrow_to_staged_subject` and `sweeping_the_whole_corpus` are exported too, so a
  corpus sweep narrows to the staged subject rather than being re-run whole.
- Nothing in the shared module is copied from the reference reader by hand at your
  call site; if you need a name, import it.

## Deviations

None affecting the DoD. Two additions beyond the card's literal name list, both
inside `tests/gate_scope.py` and both to stop the six sibling cards from
re-implementing them six times: `module_test_cases(module_name)` (census seam) and
`narrow_to_staged_subject` / `sweeping_the_whole_corpus` (the sweep-narrowing seams
the reference reader already had). Each has its own tests.
