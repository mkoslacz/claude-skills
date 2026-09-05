# IMPL-6 — Split the goal reader (`tests/test_goal_loop_contract.py`)

Guide: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-6`
Source: `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
Worktree: `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_07fa3691-684-5`

## What changed

`tests/test_goal_loop_contract.py` only. Installed the shared mechanism from
`tests/gate_scope.py` (`load_tests = gate_scope_load_tests()`), declared every one of
its 34 tests exactly one class, and narrowed the six `corpus-sweep` tests to the bound
staged subject.

## Census (exact command from the card, run against this module)

```
python3 -c "
import sys; sys.path.insert(0, '.')
import tests.test_goal_loop_contract as m
from tests.gate_scope import module_test_cases, declared_gate_scopes, gate_scopes_running, STAGED_ARTIFACT_SCOPE
cases = module_test_cases('tests.test_goal_loop_contract')
...
"
```

Result: **total 34** — `staged-artifact: 13`, `whole-tree: 15`, `corpus-sweep: 6`,
**undeclared: 0**. Staged-gate selection (`staged-artifact` + `corpus-sweep`) = **19**,
strictly smaller than 34.

## With no selector bound

`python3 -m unittest tests.test_goal_loop_contract` — `Ran 34 tests ... OK`, zero
skips, zero errors. Run twice during this work (before and after `ruff format`); both
green.

## Read how, re-run after the change

```
{'unscoped_gate_readers': 5, 'tests_they_run_whole': 711,
 'control_report_reader_excluded': True, 'goal_reader_excluded': True}
```

`tests.test_goal_loop_contract` no longer appears among `unscoped_gate_readers`
(6→5) and `tests_they_run_whole` dropped by exactly 34 (745→711 measured against
whatever siblings had already landed at the time this was run — the drop is my
module's own 34, not a claim about the other five).

## Per-class classification and why

**`GoalConditionLengthContractTests`** (18 tests): 10 `staged-artifact` (direct reads
of one live spec doc — `references/goal-loop.md`, `review-cycle/SKILL.md`,
`impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
`references/runtime-execution.md` — whose own text the assertion is about), 3
`whole-tree` (two are declared, pure in-memory mutation controls with no file I/O at
all; the third,
`test_lcr_successor_execution_plan_has_single_tier_waves_and_serial_handoff`, is a
regression check pinned to one already-completed 2026-08-16 historical guide — a
control over a fixed artifact, not the artifact this round is authoring), 5
`corpus-sweep` (two are a MAX-over-the-whole-tracked-goal-doc-corpus computation that
would be *weakened*, not narrowed, by binding it to one staged doc — guarded by
`sweeping_the_whole_corpus()` and skipped, worded, in the staged gate, exactly like the
report reader's own ungated floors; one sweeps `active_instruction_markdown()` and is
narrowed with a restructured assertion — see "Narrowing detail" below; one reads a
tracked `*-goal-condition.txt` corpus with a real per-item loop, narrowed directly; one
(`test_lcr_successor_run_plan_has_one_activated_direct_driver_package`) globs and reads
**636** files under `docs/impl-guides/` today — narrowed to the pinned LCR
legacy/successor roots its own fixed assertions require, unioned with whatever
`docs/impl-guides/*.md` path is staged).

**`IndependentMeasurementRoutingTests`** (8 tests): 3 `staged-artifact` (each contains
at least one assertion that is a direct, non-duplicated read of the live spec docs —
`protected_admission_contract_defects(self.runtime, self.actors, self.goal) == []`,
`terminal_projection_integration_defects(...) == []`, and the per-task-class policy-row
/ condition-fragment checks), 5 `whole-tree` (pure synthetic-envelope mutation
sensitivity tests — `self.envelope()`/`copy.deepcopy` dicts and `.replace()`-mutated
copies of the spec text; none of them adds a live-check the three `staged-artifact`
tests do not already cover).

**`LcrOpenSetBaselineContractTests`** (1 test, the card's first named "subtle" class):
`corpus-sweep`. Reads two currently-committed files by fixed path
(`LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"]`,
`LCR_SUCCESSOR_OPEN_SET_BASELINE_PATH`) plus one PAST commit's git-archived snapshot
(`_open_refs_at_commit(LCR_SUCCESSOR_OPEN_SET_EMISSION_COMMIT)` — a fixed historical
SHA, immune to today's staged content). Narrowed: when a staged subject is bound and
names neither of the two live paths, skip with a worded reason; when it names either,
run the test in full (it reads both regardless, since the check is about their joint
consistency).

**`MarkdownLinkDestinationCacheTests`** (4 tests, the card's second named "subtle"
class) and **`MechanicalTerminalAttestationTests`** (3 tests): both declared
`whole-tree`, using the card's own escape hatch ("unless you can show their verdict
cannot change when a file is staged — and if you show that, record the demonstration
rather than asserting it"). See "Deviation" below.

## Narrowing detail — `test_the_char_bound_has_exactly_one_home`

The original assertion (`homes == ["references/goal-loop.md"]`) assumes the full
corpus is present, so narrowing it verbatim to a one-file staged subject would
falsely redden whenever the staged file is not `references/goal-loop.md` itself (the
expected home would be absent from the narrowed set). Restructured: when narrowed,
assert only that no *unexpected* home appears (`[h for h in homes if h !=
"references/goal-loop.md"] == []`), preserving the real defect this test exists to
catch (the 4000-char bound's wording leaking into a second file) while not producing a
false positive when the staged file legitimately doesn't carry the wording.

## Narrowing demonstrated (measured, not asserted)

All demonstrations below were run with the real environment variables the dispatcher
sets (`LIFECYCLE_GATE_SCOPE=staged-artifact`, `LIFECYCLE_GATE_STAGED_PATHS=<json
array>`), against this actual worktree, with every injected defect restored
byte-identically afterward (`git status --porcelain` empty after each).

1. **`test_tracked_goal_condition_artifacts_stay_under_the_bound`** (a real
   `docs/impl-guides/*-goal-condition.txt` — a guide-package-shaped emitted artifact):
   - Staged subject = the one tracked artifact, content unchanged: `Ran 1 test in
     0.091s ... OK`.
   - Same file bloated to 4778 chars (over the 4000 bound) *on disk, uncommitted*,
     staged subject still = that file: `FAIL` — `AssertionError: 4625 not less than
     4000 : docs/impl-guides/review-cycle-delivery-20260806-1542-goal-condition.txt is
     4625 chars against the 4000-char bound...` (a real failure, not a skip).
   - Same bloated file, staged subject = a *different* unrelated goal doc: `skipped
     "staged subject [...] names no tracked docs/impl-guides/*-goal-condition.txt
     artifact this sweep can speak about"` — the defect (still on disk, uncommitted)
     does not redden the staged gate for an unrelated artifact.
   - File restored: SHA-256 `0d19ca27752bcaa6d74e86d747e93743e8342a9d93ac73dc65dcfeec0577563f`
     before and after, `git status --porcelain` empty.

2. **`test_the_char_bound_has_exactly_one_home`** (`AGENTS.md`, an active-instruction
   markdown file):
   - Staged subject = `["AGENTS.md"]`, unmodified: `OK`.
   - `AGENTS.md` given an extra line containing the forbidden "4000 characters"
     wording, staged subject = `["AGENTS.md"]`: `FAIL` —
     `AssertionError: Lists differ: ['AGENTS.md'] != []` naming the offending file.
   - Same defect, staged subject = `["references/goal-loop.md"]` (a different file):
     `OK` — the defect in the unstaged file does not redden.
   - `AGENTS.md` restored: SHA-256 `f11d84d5f492e7c9738f5348f1e2274c797709b98235e6eace80b7f70bc322e7`
     before and after, `git status --porcelain` empty.

3. **`test_lcr_successor_run_plan_has_one_activated_direct_driver_package`** (the
   636-file corpus glob):
   - Staged subject = `["AGENTS.md"]` (unrelated): `Ran 1 test in 0.160s ... OK`
     (narrowed).
   - No staged subject (`LIFECYCLE_GATE_SCOPE` unset): `Ran 1 test in 42.646s ... OK`
     (full 636-file glob) — confirms the narrowing is not merely correct but the actual
     cost win this card exists to deliver (0.16s vs 42.6s for the identical assertions
     over an irrelevant staged file).
   - A synthetic `docs/impl-guides/zz-impl6-narrow-defect-demo.md` (untracked, deleted
     immediately after each run) carrying a `**Migration predecessor:**` row
     duplicating the real LCR legacy predecessor tuple, staged subject = that one new
     file: `ERROR` — `GoalPackageResolutionBlocked: BLOCKED: first guide must carry
     exactly one Goal doc value`, raised from inside
     `_require_unique_active_migration_successors`, unguarded — a real redden, not a
     skip.
   - Same file present on disk (untracked) but staged subject = `["AGENTS.md"]`
     instead: `Ran 1 test in 0.215s ... OK` — the conflicting file is excluded from the
     narrowed corpus and cannot redden an unrelated staged gate.
   - File deleted after each use; `git status --porcelain` confirmed clean.

4. **`LcrOpenSetBaselineContractTests.test_successor_plan_persists_the_canonical_emission_open_set`**
   (the card's first named "subtle" class):
   - Staged subject = `["AGENTS.md"]` (unrelated): `skipped "staged subject
     ['AGENTS.md'] names no O(0) baseline artifact this sweep can speak about
     (['docs/impl-guides/review-cycle-delivery-20260816-1314-open-set.md',
     'docs/impl-guides/review-cycle-delivery-20260816-1314.md'])"` — `Ran 1 test in
     0.001s`.
   - Staged subject = `["docs/impl-guides/review-cycle-delivery-20260816-1314-open-set.md"]`:
     runs in full, `Ran 1 test in 13.302s ... OK` — the class does "still see a staged
     artifact" when that artifact is one it can speak about.

## Deviation from the DoD's literal wording, recorded per the card's own instruction

DoD item 4 says the link-destination and open-set classes must be "shown, by their
declared class and by a run, to still see a staged artifact." Demonstration 4 above
shows this holds for `LcrOpenSetBaselineContractTests`. It does **not** hold for
`MarkdownLinkDestinationCacheTests`, and I am recording that measurement rather than
forcing a `corpus-sweep` declaration the class cannot honestly carry:

- All four of its tests call only `_markdown_link_destinations` /
  `_parsed_markdown_link_destinations` on the class's own hardcoded `MARKDOWN` literal
  or inline string constants (`"[x](docs/audits/c.md)"`, `""`). None reads `ROOT`, a
  tracked path, or any file from disk — confirmed by
  `grep -n 'ROOT\|read_text\|Path(' ` over the class body returning nothing (the only
  hits are inside the docstring quoting that same grep).
- Declaring it `corpus-sweep` without a genuine notion of a "subject list" to narrow
  would itself violate the card's own required behaviour ("Narrow every corpus-sweep to
  the bound staged subject... with a worded skip on an empty narrowed subject") — there
  is nothing here to narrow.
- The escape hatch in the card's "What to do" step 2 ("unless you can show their
  verdict cannot change when a file is staged — and if you show that, record the
  demonstration rather than asserting it") is what I am exercising here, with the
  measurement above as the demonstration, recorded in the class's own docstring as well
  as here.
- The underlying corpus-shaped subject the guide's context paragraph describes
  ("link destinations across tracked Markdown") is real, but it belongs to the
  *callers* of `_markdown_link_destinations` elsewhere in this module (e.g.
  `_attempt_report_legacy_guide_links`, exercised inside the already-`staged-artifact`
  and `corpus-sweep` tests of `GoalConditionLengthContractTests`), not to this class,
  which only unit-tests the shared memoization primitive with synthetic input.

No per-artifact check is silently lost by this declaration: the four tests' own
assertions are, by measurement, invariant to any staged file's content.

## DoD checklist

- [x] Census recorded with the exact command: total 34, per-class counts
      (13/15/6), `undeclared == 0`, staged selection 19 < 34.
- [x] With no selector bound, the module runs its full 34 tests and is green
      (`Ran 34 tests ... OK`, zero skips), shown by output above.
- [x] Narrowing demonstrated for a guide-package artifact defect (goal-condition.txt
      bloat, and the migration-predecessor conflict) reddening the staged selection;
      the same defect present only off the staged subject leaves it green.
- [x] The link-destination and open-set classes: the open-set class is shown to still
      see a staged artifact (demonstration 4); the link-destination class is shown, by
      measurement, to be invariant to any staged artifact, and is declared `whole-tree`
      under the card's own escape hatch, with the demonstration recorded (see
      "Deviation" above) rather than asserted.
- [x] The source `Read how`, re-run, no longer counts `tests.test_goal_loop_contract`
      (`goal_reader_excluded: True`, count dropped by exactly 34).
- [x] No wall-clock figure used as a pass/fail threshold; the 0.16s/42.6s and
      0.001s/13.3s pairs above are reported as measured observations of the narrowing
      win and the skip/run split, not as thresholds anything is judged against.
- [x] No baseline created or widened for `tests.test_report_content_contract` or
      `tests/test_gate_reader_scope_contract.py`; neither file touched (`git diff
      --stat` shows only `tests/test_goal_loop_contract.py`).
- [x] Existing tests pass (`Ran 34 tests ... OK`, twice); new/changed narrowing logic
      is exercised by the demonstrations above; `ruff format --check` and `ruff check`
      both clean; `mypy` produces the identical 1442 errors, at identical (line-shifted)
      locations, before and after this change (verified with `git stash`/`git stash
      pop`) — pre-existing on this file, not a regression introduced here; the lossless
      guard (`python3 references/finding_guard.py check --root . --base HEAD`) reports
      `ok`.

## Files touched

- `tests/test_goal_loop_contract.py` (only file changed; `git diff --stat`: 1 file,
  +192/-12).

## Commit

`9f281a68eb91c96d426289db8e669ce907a51b89` on branch `worktree-wf_07fa3691-684-5`
(read via `git rev-parse HEAD`, verified with `git cat-file -e
9f281a68eb91c96d426289db8e669ce907a51b89`). `git status --porcelain` empty after
commit.
