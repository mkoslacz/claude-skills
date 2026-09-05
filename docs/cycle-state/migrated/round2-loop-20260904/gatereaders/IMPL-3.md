# IMPL-3 — split the runtime reader

**Guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-3`
**Module:** `tests/test_runtime_execution_contract.py` (only file changed)
**Base:** `364a309eca9e44c1479fba0117654eefee9d45a0`
**Result commit:** see `Commit` below.

No wall-clock figure below is a threshold. Seconds are recorded only as observations and
this host's timings are contention-dominated.

## Census

Exact command, run from the repository root:

```
python3 -c "import sys; sys.path.insert(0,'.');
import importlib
from collections import Counter
from tests.gate_scope import module_test_cases, declared_gate_scopes, gate_scopes_running, STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE
importlib.import_module('tests.test_runtime_execution_contract')
cases = module_test_cases('tests.test_runtime_execution_contract')
c = Counter(declared_gate_scopes(t) or ('undeclared',) for t in cases)
print({'total': len(cases), **{'/'.join(k): v for k, v in c.items()},
 'undeclared': sum(1 for t in cases if not declared_gate_scopes(t)),
 'doubled': sum(1 for t in cases if len(set(declared_gate_scopes(t)))>1),
 'staged_selected': sum(1 for t in cases if STAGED_ARTIFACT_SCOPE in gate_scopes_running(t)),
 'whole_selected': sum(1 for t in cases if WHOLE_TREE_SCOPE in gate_scopes_running(t))})"
```

Measured:

```
{'total': 206, 'staged-artifact': 144, 'whole-tree': 53, 'corpus-sweep': 9,
 'undeclared': 0, 'doubled': 0, 'staged_selected': 153, 'whole_selected': 62}
```

`staged_selected` 153 < `total` 206. `153 + 62 = 215 = 206 + 9`: the nine tests both
gates run are exactly the declared corpus sweeps.

## Unselected run — green, zero skips

```
$ python3 -m unittest tests.test_runtime_execution_contract
Ran 206 tests in 12.413s
OK
```

Output was all dots — no `s`. Both selector arms, also zero skips with nothing staged:

```
$ LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_runtime_execution_contract
Ran 153 tests in 6.799s / OK
$ LIFECYCLE_GATE_SCOPE=whole-tree python3 -m unittest tests.test_runtime_execution_contract
Ran 62 tests in 9.172s / OK
```

## Source `Read how`, re-run verbatim

```
{'unscoped_gate_readers': 5, 'tests_they_run_whole': 540,
 'control_report_reader_excluded': True}
```

Was `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, ...}`. The drop is exactly
205 — this module's contribution. Remaining five: `tests.test_falsifiable_card_contract`,
`tests.test_finding_guard`, `tests.test_goal_loop_contract`,
`tests.test_lightweight_contract`, `tests.test_review_cycle_change_brief_contract` (the
five sibling cards).

## Narrowing demonstrated on the headline sweep — measured, not predicted

### A. Staged guide with an empty execution-plan lane cell reddens the staged selection

Copied the newest tracked guide to
`docs/impl-guides/…-gate-readers-run-whole-impl-guide-20260904-2359.md` (a later minute
stamp, so it becomes the newest), emptied the `Fast lane` cell of execution-plan row 1,
`git add`-ed it, and ran the staged selection with the dispatcher's own binding:

```
$ LIFECYCLE_GATE_SCOPE=staged-artifact \
  LIFECYCLE_GATE_STAGED_PATHS='["docs/impl-guides/…-impl-guide-20260904-2359.md"]' \
  python3 -m unittest tests.test_runtime_execution_contract
Ran 153 tests / FAILED (failures=1, skipped=6)

FAIL: test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template
  (record='docs/impl-guides/…-impl-guide-20260904-2359.md')
  …-impl-guide-20260904-2359.md: execution-plan row 1 has empty cell 'Fast lane'
```

A **failure**, not a skip. All six skips are the other corpus sweeps, each with a worded
reason naming the staged path and the class, e.g.

```
skipped "the staged subject ['docs/impl-guides/…-impl-guide-20260904-2359.md'] holds no
active-instruction Markdown, so this corpus-sweep has nothing to read in the staged gate;
the whole-tree gate still sweeps the corpus"
```

### A2. The empty ceiling is still checked, not merely empty

Second mutation on the same staged guide — removed its one `**Start profile:** default`
row — to prove narrowing did not turn a staged-new guide's empty ceiling into an
unchecked one:

```
FAIL: test_every_post_rule_guide_satisfies_header_contract
  (record='docs/impl-guides/…-impl-guide-20260904-2359.md')
  …: defect 'guide has no single mandatory Start profile' occurs 2 time(s),
     exceeding recorded ceiling 0
Ran 153 tests / FAILED (failures=2, skipped=6)
```

`recorded ceiling 0` is the empty ceiling being compared against, in the narrowed gate.
Fixture and staged file were then removed (`git rm --cached`, `rm`).

### B. The same defect in an already-committed guide leaves the staged selection green

Injected the identical empty `Fast lane` cell into the **committed** newest guide's
working copy (unstaged), bound the staged subject to a different path
(`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`):

```
$ LIFECYCLE_GATE_SCOPE=staged-artifact \
  LIFECYCLE_GATE_STAGED_PATHS='["docs/audits/…-gate-readers-run-whole.md"]' \
  python3 -m unittest tests.test_runtime_execution_contract
Ran 153 tests / OK (skipped=9)

$ python3 -m unittest tests.test_runtime_execution_contract      # whole-tree, no selector
Ran 206 tests / FAILED (failures=1)
FAIL: test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template
  (record='docs/impl-guides/…-impl-guide-20260904-0820.md')
  …: execution-plan row 1 has empty cell 'Fast lane'
```

Restored byte-identically from a pre-mutation copy; `sha256` before and after both
`c62694a65ea9329d0b3fb235411b7df85a25e7403a11f3c65cbceb7050b60f7f`, and
`git status --porcelain` shows only `tests/test_runtime_execution_contract.py`.

## What the nine corpus sweeps are, and what narrowing preserved

| Sweep | Subject narrowed | Floor kept in the whole-tree gate |
|---|---|---|
| `test_every_post_rule_guide_satisfies_header_contract` | composed guide scope | fixture-key scope/ancestry validation, non-empty corpus |
| `test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template` | newest stamped guides | "a stamped guide exists" |
| `test_every_admission_mandating_skill_requires_a_launched_sub_agent` | tracked `*/SKILL.md` | `>= 3` skills resolve |
| `test_the_uplift_rule_has_exactly_one_home` | active-instruction Markdown | `> 20` files; home exists |
| `test_the_effort_rule_has_exactly_one_home` | active-instruction Markdown | `> 20` files; home exists |
| `test_active_instructions_expose_no_lower_level_probe_route` | active-instruction Markdown | — |
| `test_every_documented_managed_route_uses_the_fixed_grammar` | active-instruction Markdown | all three route spellings present |
| `test_no_active_instruction_contains_an_executable_clone_route` | active-instruction Markdown | the one home is present |
| `test_a_probe_table_written_since_head_carries_the_documented_columns` | new `docs/*.md` | — |

Narrowing is a **subject list**, never a rule: the composed scope
(`tracked_guide_additions` = committed additions plus guide-shaped paths staged as new in
the index) is derived whole and then restricted by exact record. `scope`, the membership
set the anchor tests each subject against, is deliberately **not** narrowed — narrowing it
would make "inside the composed scope" trivially true for whatever was staged. The
per-guide defect ceiling is untouched:
`tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is byte-unchanged.

## Deviations

1. **206 tests, not the DoD's 205.** The card's own Test scenarios require a unit test for
   the sweep's subject derivation, so the post-change total is 205 + 1. The new test is
   `RuntimeExecutionContractTests.test_sweep_subjects_narrow_to_the_staged_records_and_never_by_prefix`
   (`whole-tree`: it is a pure seam test over `narrowed_records`). All 205 pre-existing
   tests still run when no selector is bound, and the unselected run is green.
2. **Three Node-suite sweeps declared `whole-tree`, not `corpus-sweep`.**
   `test_the_root_subtest_split_agrees_with_each_calls_own_source_line`,
   `test_every_reddened_test_set_the_node_runner_prints_has_an_admitted_member` and
   `test_a_one_word_title_is_refused_and_prints_under_an_admitted_root` sweep
   `design-prototype/tools/test/**` `.js` files. A staged `.js` path resolves to
   `StagedRole.EXECUTABLE` (`_fallback_role` in `references/finding_guard.py`), whose
   `_ROLE_GATES` entry is `_EXECUTABLE_FULL` and does **not** include
   `GateId.RUNTIME_READER` — so no staged file these sweeps read can ever reach this
   reader, and by the taxonomy they "cannot speak about one". Their assertions are
   calibration floors for `NODE_TITLE_MIN_WORDS` against the live corpus, i.e. the
   reader's own honesty. Declaring them `corpus-sweep` would have required gating four
   non-vacuity floors that a one-file narrowed subject makes trivially satisfiable, buying
   no staged-gate signal.
3. **The card's Integration test scenario is demonstrated by measurement, not committed as
   a test.** Sections A/A2/B above run the real reader against a real staged index rather
   than a proxy; a committed test doing the same would have to stage into this repository's
   own index during a suite run.

## Gates

| Gate | Result |
|---|---|
| `python3 -m unittest tests.test_runtime_execution_contract` | `Ran 206 tests … OK`, zero skips |
| `python3 -m unittest tests.test_runtime_execution_contract tests.test_gate_scope tests.test_lifecycle_gate_dispatch tests.test_suite_entrypoint_contract` | `Ran 307 tests in 34.335s … OK` |
| `python3 -m ruff format --check` / `python3 -m ruff check` (module) | unchanged / all checks passed |
| `python3 -m mypy` | `Success: no issues found in 17 source files` |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (972 findings, 933 cards, 154 open)` |

Not run (out of card scope, per the worker brief): the whole suite and the coverage floors.

## Untouched

`tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`,
`tests/test_report_content_contract.py`, `tests/test_gate_reader_scope_contract.py`. No
baseline was created or widened for the two operator-reserved red modules.

## Commit

``9fc5df298a9705664df8bec8fe0b265910f875bc` on branch `wf_07fa3691-684-2` (worktree `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_07fa3691-684-2`), parent `364a309eca9e44c1479fba0117654eefee9d45a0`. Verified with `git cat-file -e 9fc5df298a9705664df8bec8fe0b265910f875bc`. One file changed, 446 insertions(+), 45 deletions(-).`
