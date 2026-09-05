# IMPL-5 — Split the lightweight reader (78 tests across 13 classes)

**Guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-5`
**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Module:** `tests/test_lightweight_contract.py`
**Result commit:** `f9b256520812718d0428869e45503bf3ba5957b9` (branched from base `364a309eca9e44c1479fba0117654eefee9d45a0`)

## What was done

Installed `tests/gate_scope.py`'s shared mechanism (landed by `IMPL-1`, already present at
base) into `tests/test_lightweight_contract.py`:

- `load_tests = gate_scope_load_tests()` — one line, no local vocabulary copy.
- Two small local seams added at module top, both built on the shared module's own
  `narrow_to_staged_subject` / `staged_subject_paths`, never re-implementing them:
  `narrow_paths(paths)` for sweeps keyed by repository-relative path, `narrow_skill_names(skills)`
  for sweeps keyed by skill *name* (several derive their subject as `report_template_skills()` /
  `handoff_template_skills()` / `skill_texts()` keys rather than paths), and `narrow_or_skip(test,
  subjects, kind=...)` — the DoD's "worded skip when the narrowed subject is empty" as one shared
  seam, so thirteen sweeps did not each hand-roll their own skip message.
- Every one of the 78 tests across the module's 13 classes now declares exactly one of
  `staged-artifact`, `whole-tree`, `corpus-sweep`.
- Nine corpus-sweep sites were rewritten to narrow their per-item loop to the bound staged
  subject and skip with a worded reason when the narrowed subject is empty: the two
  `self.skill_files()` sweeps and the two `references/*.md` sweeps in `LightweightContractTests`,
  `test_learning_corpus_has_no_unshaped_sample_artifact` (narrows `docs/learnings/*`),
  `test_every_documented_report_template_carries_its_own_handoff` +
  `test_every_materialized_report_template_is_an_active_artifact` +
  `test_every_documented_report_template_passes_the_lossless_check` +
  `test_every_template_pairs_each_finding_row_with_an_expected_effect` +
  `test_every_findings_and_effects_table_has_a_separator_row` +
  `test_dropping_one_expected_effect_row_reddens_every_template` +
  `test_only_the_guide_template_defines_cards_in_a_report` (all in `DocumentedReportTemplateTests`,
  narrowed by skill name), `test_every_expected_effects_author_reaches_all_four_prohibitions`
  (`ObservableProhibitionContractTests`), `test_every_documented_handoff_template_carries_all_five_fields`
  (`HandoffTemplateContractTests`), `test_no_active_instruction_names_a_fixed_output_path` +
  `test_no_active_instruction_mints_a_name_from_its_predecessor` (narrowed over tracked active
  instructions), and `test_no_tracked_path_component_exceeds_the_write_path_ceiling` (narrowed
  over every tracked path, no subTest loop — a direct list filter). One pure-floor corpus-sweep
  with no per-item subject at all
  (`test_template_skills_unions_the_emitters_with_the_delivery_chain`) is instead skipped whole in
  the staged gate via `sweeping_the_whole_corpus()`, since a set-membership/floor property about
  the derived corpus has no single artifact to narrow onto. Every sweep's ungated floor
  (`assertGreater`/`assertGreaterEqual`/vacuity `assertTrue`) stays gated behind
  `sweeping_the_whole_corpus()`, matching the reference module's own pattern.
- `tools/lifecycle_gate_dispatch.py` already carried the frozen `GateId.LIGHTWEIGHT_READER`
  selector entry (landed by `IMPL-1`), so no dispatcher change was needed for this card.

Files touched: only `tests/test_lightweight_contract.py`. No other file in the repository is
changed in the committed result. `ux-review/SKILL.md` was deliberately mutated and then restored
byte-identically as part of the narrowing demonstration below (`git status --porcelain` is empty
for it and for everything else). `tests/test_report_content_contract.py` and
`tests/test_gate_reader_scope_contract.py` (both operator-reserved, red at base) were not opened
for editing.

## Classification method

Read every one of the 13 classes' bodies in full, line by line — not by name or by which helper a
test calls. The working rule: a test whose truth value depends on the real current text of one or a
small **fixed, enumerated** set of real files (a specific skill's `SKILL.md`, `CLAUDE.md`,
`references/baseline-allowlist.md`, `.github/workflows/tests.yml`, `pyproject.toml`,
`.claude/settings.json`) is `staged-artifact` — that exact file could be the one staged, and the
check reads real content, not the reader's own honesty. A test whose subject is a **dynamically
derived** set of live tracked paths (`ROOT.glob("*/SKILL.md")`, `tracked_markdown_records()`,
`(ROOT / "references").glob("*.md")`, `report_template_skills()`/`handoff_template_skills()`
derived from `skill_texts()`, `tracked_records()`, a directory's own `iterdir()`) is `corpus-sweep`.
A test that reads no live repository content that could differ because of what is staged — a
synthetic fixture built in a `TemporaryDirectory`, a literal hard-coded string probed for a
parser's own discrimination, or a **mutation control** that mutates a real string in memory purely
to prove the local checking function still reddens on an absence it constructs — is `whole-tree`.

Two deliberate simplifications versus a maximally literal reading, both to avoid inventing new
narrowing machinery beyond what the DoD asks for, and both recorded here rather than left silent:

- `test_coverage_floor_inventory_is_derived_not_published` reads one fixed file (`CLAUDE.md`) and
  cross-checks it against a directory glob of `tools/`+`references/` `*.py` files. It has no
  per-item subTest loop and its subject is one document (`CLAUDE.md` could be the staged file,
  and staging it with a wrong `--include=` pattern is exactly what this catches) rather than a
  corpus that grows/shrinks with skills, so it is `staged-artifact`, not `corpus-sweep`.
- `AllowlistContractTests.test_active_agent_permission_files_reject_clone_approvals`,
  `..._reject_direct_probe_runner_approvals`, and
  `test_active_and_documented_allowlists_reject_the_delegated_bypass_flag` read
  `agent_permission_entries()`, a glob over `.claude/settings*.json` — dynamically derived in
  principle, but this repository has exactly one such file today and none of the three has a
  per-file subTest loop (each builds one aggregate `offending` set across every source and
  asserts it empty). Narrowing a single-file glob with no loop would add complexity for no
  observable behavioural difference, so all three are `staged-artifact` alongside their siblings
  in the same class.

The guide's own "Context" prose for this card ("its whole-tree remainder is the template/allowlist
machinery whose subject is the reader itself") reads, on a full-body pass, as an approximate
sketch rather than a literal per-test rule — `DocumentedTemplateTests` and most of
`AllowlistContractTests` turn out to read real, individually-named, staged-able documents (a
`SKILL.md`'s own template, `.claude/settings.json`, `references/baseline-allowlist.md`) directly,
which is exactly the `staged-artifact` definition; the module's genuine "reader's own honesty"
tests are the ones that build synthetic fixtures or mutate real text in memory purely to probe a
local parsing function, and those are declared `whole-tree` regardless of which class they sit in.
This is the same shape of deviation `IMPL-4`'s note records for its own card's Context prose.

## Census (exact command, run from the repository root)

```
python3 - <<'EOF'
import sys, unittest
sys.path.insert(0, ".")
import tests.test_lightweight_contract as mod
from tests.gate_scope import declared_gate_scopes, gate_scopes_running, flatten_suite, STAGED_ARTIFACT_SCOPE

loader = unittest.TestLoader()
cases = flatten_suite(loader.loadTestsFromModule(mod))
print("total tests:", len(cases))
undeclared = [t for t in cases if not declared_gate_scopes(t)]
print("undeclared:", len(undeclared))
staged_selected = sum(1 for t in cases if STAGED_ARTIFACT_SCOPE in gate_scopes_running(t))
print("staged-selected:", staged_selected)
EOF
```

Output:

```
total tests: 78
undeclared: 0
staged-selected: 58
```

Per-class declared scopes (from the same run, grouped by class):

| Class | Total | staged-artifact | whole-tree | corpus-sweep |
|---|---|---|---|---|
| LightweightContractTests | 19 | 12 | 2 | 5 |
| LearningWorkflowContractTests | 4 | 1 | 2 | 1 |
| DocumentedTemplateTests | 4 | 4 | 0 | 0 |
| DocumentedReportTemplateTests | 9 | 0 | 1 | 8 |
| TriageVerdictDecayContractTests | 1 | 1 | 0 | 0 |
| ObservableProhibitionContractTests | 1 | 0 | 0 | 1 |
| HandoffTemplateContractTests | 1 | 0 | 0 | 1 |
| RepeatableArtifactTests | 10 | 1 | 6 | 3 |
| AllowlistContractTests | 16 | 14 | 2 | 0 |
| PolishOutputProfileContractTests | 1 | 1 | 0 | 0 |
| StartImplRepairInvocationContractTests | 3 | 1 | 2 | 0 |
| ReportStagingBulletTests | 3 | 2 | 1 | 0 |
| GateRepetitionBoundTests | 6 | 2 | 4 | 0 |
| **Total** | **78** | **39** | **20** | **19** |

`undeclared == 0`. Staged selection (39 staged-artifact + 19 corpus-sweep = 58) is strictly
smaller than the total (78), per the DoD.

## With no selector bound (full module, unfiltered)

```
python3 -m unittest tests.test_lightweight_contract
```
```
..............................................................................
----------------------------------------------------------------------
Ran 78 tests in 15.757s

OK
```

78 tests, all green, zero skips, zero failures, zero errors — matches the pre-change count named
in the guide.

## Staged-artifact and whole-tree selectors, no staged path bound

```
LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_lightweight_contract
```
```
..........................................................
----------------------------------------------------------------------
Ran 58 tests in 17.418s

OK
```

```
LIFECYCLE_GATE_SCOPE=whole-tree python3 -m unittest tests.test_lightweight_contract
```
```
.......................................
----------------------------------------------------------------------
Ran 39 tests in 28.871s

OK
```

58 + 39 − 19 (the corpus-sweep tests counted in both) = 78, reconciling exactly with the census.
Zero skips in either run (`grep -ci skip` on `-v` output of both: `0`), because no staged subject
is bound — `narrow_or_skip` only converts an empty narrowed set into a skip when
`staged_subject_paths()` is not `None`.

## Narrowing demonstrated (not claimed)

Mutation applied directly to this repository's own tracked `ux-review/SKILL.md` (backed up first,
`md5` recorded, restored byte-identically afterward — confirmed by a second `md5` match and an
empty `git status --porcelain`/`git diff --stat` for that path):

```diff
 ## Handoff
 - Source: `{base URL or screen set}`
-- Scope: `UX-01`
 - State: `reviewed`
 - Evidence: `{reviewed commit SHA}` or `uncommitted`
 - Next: `/impl-guide docs/audits/ux-review-report-v{N}.md`
```

**Staged subject names the mutated file — reddens, naming the missing field:**

```
LIFECYCLE_GATE_SCOPE=staged-artifact \
LIFECYCLE_GATE_STAGED_PATHS='["ux-review/SKILL.md"]' \
python3 -m unittest tests.test_lightweight_contract.HandoffTemplateContractTests -v
```
```
test_every_documented_handoff_template_carries_all_five_fields ... (skill='ux-review') ... FAIL

AssertionError: Items in the second set but not the first:
'Scope' : ux-review's own documented report template carries ['Evidence', 'Next', 'Source',
'State'] of the five Handoff fields. A report written verbatim from it is an inactive artifact:
its findings never enter the graph, `open` reports 0 and `check` exits 0

Ran 1 test in 0.048s

FAILED (failures=1)
```

**The identical malformation present on disk, but the round's staged subject names a different
skill instead — the staged selection narrows away from it and stays green:**

```
LIFECYCLE_GATE_SCOPE=staged-artifact \
LIFECYCLE_GATE_STAGED_PATHS='["conversion-review/SKILL.md"]' \
python3 -m unittest tests.test_lightweight_contract.HandoffTemplateContractTests -v
```
```
test_every_documented_handoff_template_carries_all_five_fields ... ok

Ran 1 test in 0.039s

OK
```

**Sanity check — the whole-tree gate (unbound, holds the whole corpus) still catches the same
defect, so nothing is silently lost by the narrowing:**

```
LIFECYCLE_GATE_SCOPE=whole-tree python3 -m unittest tests.test_lightweight_contract.HandoffTemplateContractTests -v
```
```
FAILED (failures=1)
```
(same `AssertionError` as above, on `skill='ux-review'`)

`ux-review/SKILL.md` was then restored from the pre-mutation backup; `md5` of the restored file
equals `md5` of the backup (`7899bf286b07efcef48350f2458e2fc3` both), and `git status --porcelain`
/ `git diff --stat` for the path are both empty before the commit above was made.

## Source finding's Read how, re-run

```
python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u, 'modules': sorted(u)})"
```
```
{'unscoped_gate_readers': 5, 'tests_they_run_whole': 667, 'control_report_reader_excluded': True,
 'modules': ['tests.test_falsifiable_card_contract', 'tests.test_finding_guard',
 'tests.test_goal_loop_contract', 'tests.test_review_cycle_change_brief_contract',
 'tests.test_runtime_execution_contract']}
```

`tests.test_lightweight_contract` no longer appears in `modules`. `unscoped_gate_readers` fell
from 6 to 5 and `tests_they_run_whole` fell from 745 to 667 — a drop of exactly 78, this module's
own count. (The other four modules still listed there belong to sibling cards `IMPL-3`, `IMPL-6`,
`IMPL-7`, and `tests.test_finding_guard` to `IMPL-2`; none of those files were touched here.)

## No wall-clock claim

Timings quoted above (15.757s, 17.418s, 28.871s, and the sub-second single-test runs) are reported
as observed on this host in this session only. Per the guide's instruction, no pass/fail threshold
in this implementation rests on any of them — every DoD bullet here is judged by test counts,
census completeness, and the explicit narrowing demonstration above.

## Baselines untouched

`tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract` were not opened
for editing. `git diff --stat` against both paths for this commit is empty. No baseline, exemption,
or ceiling was created or widened for either.

## Quality gates run (this card's scope only, per the "run each check once" rule)

- `python3 -m unittest tests.test_lightweight_contract` — 78 tests, green (shown above).
- `LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_lightweight_contract` — 58
  tests, green (shown above).
- `LIFECYCLE_GATE_SCOPE=whole-tree python3 -m unittest tests.test_lightweight_contract` — 39 tests,
  green (shown above).
- `python3 -m ruff format tests/test_lightweight_contract.py` then
  `python3 -m ruff format --check tests/test_lightweight_contract.py` — exit 0 ("1 file already
  formatted").
- `python3 -m ruff check tests/test_lightweight_contract.py` — `All checks passed!`, exit 0.
- `python3 -m mypy` (the project's actual gate, scoped by `pyproject.toml`'s
  `[tool.mypy] files`) — `Success: no issues found in 17 source files`.
- `python3 references/finding_guard.py check --root . --base HEAD` —
  `finding guard: ok (972 findings, 933 cards, 154 open); 851 artifacts in scope, 851 Git-visible,
  0 changed since the base`, exit 0 (0 changed is expected: this card touches a test module, not a
  lifecycle artifact under `docs/audits/`/`docs/impl-guides/`).

Per the operator's instruction, the whole-suite runner (`tools/concurrent_test_run.py`), the four
coverage floors, and a full run of `tests.test_report_content_contract` (the other module known-red
at base, slow, and out of this card's scope) were **not** run by this card.

## Deviations from plan

None from the card's "What to do" steps: shared mechanism installed, every test declared exactly
one class, the nine genuine per-item corpus sweeps narrowed to the bound staged subject with a
worded skip on an empty narrowed set, the one pure-floor corpus-sweep (no per-item subject) skipped
whole in the staged gate instead, and the census recorded above exactly as `IMPL-2`'s pattern
specifies.

One classification-precision deviation from the card's "Context" prose is recorded and justified
above (`test_coverage_floor_inventory_is_derived_not_published` and three
`AllowlistContractTests` glob-based tests classified `staged-artifact` rather than `corpus-sweep`,
since none has a per-item loop over more than one real file today; and the prose's "whole-tree
remainder is the template/allowlist machinery" read as an approximate sketch rather than a literal
per-test assignment, mirroring the same kind of deviation `IMPL-4`'s note records). It does not
drop any required narrowing, and the DoD bullets it bears on (staged selection strictly smaller
than total; narrowing demonstrated by a redden/stays-green pair) are met either way.
