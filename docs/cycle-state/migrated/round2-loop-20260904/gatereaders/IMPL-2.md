# IMPL-2 — split the finding reader

**Guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-2`
**Card:** `IMPL-2` — `tests/test_finding_guard.py`
**Base:** `364a309eca9e44c1479fba0117654eefee9d45a0`
**Result commit:** `422691c115ad4decd275471c48abf090f8e49056` (worktree branch `worktree-wf_07fa3691-684-1`)
**Files changed:** `tests/test_finding_guard.py` only. `git status --porcelain` is empty.

## Census

Exact command, run from the repository root:

```bash
python3 -c "
import sys, os, unittest
from collections import Counter
sys.path.insert(0, '.')
import tests.test_finding_guard as m
from tests.gate_scope import declared_gate_scopes, flatten_suite, module_test_cases
cases = module_test_cases(m.__name__)
census = Counter(declared_gate_scopes(t) or ('undeclared',) for t in cases)
loader = unittest.TestLoader()
selected = {}
for scope in ('staged-artifact', 'whole-tree'):
    os.environ['LIFECYCLE_GATE_SCOPE'] = scope
    selected[scope] = len(flatten_suite(loader.loadTestsFromModule(m)))
print({'total': len(cases), 'by_class': {k[0]: v for k, v in census.items()}, 'selected': selected})
"
```

```
{'total': 285, 'by_class': {'whole-tree': 265, 'staged-artifact': 14, 'corpus-sweep': 6},
 'selected': {'staged-artifact': 20, 'whole-tree': 271}}
```

`undeclared` does not appear, so it is `0`. The staged selection is **20 of 285** —
strictly smaller than the total.

### Reconciliation with the card's `281`

The card's baseline is 281 pre-existing tests. All 281 are present, declared and
green; the module now reports **285** because the card's own "new tests cover the
change" bullet is served by four added guards, all in the new
`GateScopeDeclarationTests`:

- `test_no_live_subject_reader_here_is_declared_whole_tree`
- `test_every_test_declares_exactly_one_gate_class`
- `test_each_selection_is_its_declared_class_and_no_selection_is_everything`
- `test_a_bound_subject_narrows_the_corpus_before_a_single_document_is_parsed`

281 + 4 = 285. No pre-existing test was deleted, renamed or skipped.

### How the classes were decided

- **`whole-tree` (265)** — the test builds a synthetic fixture repository, or drives
  the guard's CLI against a temporary directory, and asserts the reader's own
  behaviour. Nothing it asserts changes because a file was staged here. Five of these
  mention `ROOT`, but only to locate `references/finding_guard.py` as the script they
  execute against a temp root (`test_a_missing_parser_fails_loud_once_and_never_falls_back`,
  the two `OptimizationObserverTests`, and the two retired-route tests).
- **`staged-artifact` (14)** — the test's subject is a live tracked file's own text or
  AST: `references/finding_guard.py`, `references/review-lifecycle.md`, two `SKILL.md`
  files, two committed guides, plus the four new declaration guards.
- **`corpus-sweep` (6)** — the subject is a *set* of live tracked paths: the five
  `tracked_markdown_reads()` sweeps and `test_discovery_reaches_the_whole_corpus_in_this_repository`.

## Narrowing, and where it happens

`OP-02` measured this module's redundancy as the **parse** (~7.8 s over the corpus)
rather than the read (~0.13 s), so narrowing inside each sweep's own loop would have
left a whole-corpus parse on the staged path. The new `corpus_subject_paths()`
narrows the tracked path list by exact record *before* either cached stage
(`_markdown_texts`, `_markdown_reads`) runs; both caches are keyed on the subject
tuple, so the `OP-02` memoisation is intact. `narrow_to_staged_subject` from
`tests/gate_scope.py` is the membership seam — no second copy.

A bound subject naming no tracked `*.md` raises `SkipTest` naming the paths and the
class. The ungated floors (`len(corpus) > 400`, `shown_lines > 50_000`, `ranges > 200`,
`len(skills) > 10`, …) are properties of a whole corpus and are guarded by
`sweeping_the_whole_corpus()`; the whole-tree gate runs every sweep whole on every
push, so no floor is lost.

`test_discovery_reaches_the_whole_corpus_in_this_repository` narrows differently
because `_discover` walks directories rather than a path list: with a subject bound it
asks the one question a staged artifact can answer — is my file among the artifacts
this reader will guard at all? — and skips by name when the staged path is outside
`docs/audits/` and `docs/impl-guides/`.

## DoD bullet 3 — narrowing demonstrated, not claimed

**The defect:** a report under `docs/audits/` whose `## Findings` section sits inside
a fence. `GUARD._swallowed_lifecycle` refuses it and
`test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` reddens.

A probe artifact `docs/audits/probe-impl2-swallowed-20260904-1200.md` was written and
`git add`-ed, the three readings below taken, then the file was unstaged and deleted;
`git status --porcelain` was empty again before the commit.

| # | Run | Result |
|---|---|---|
| a | `LIFECYCLE_GATE_SCOPE=staged-artifact LIFECYCLE_GATE_STAGED_PATHS='["docs/audits/probe-impl2-swallowed-20260904-1200.md"]' python3 -m unittest tests.test_finding_guard` | **EXIT=1**, `Ran 19 tests`, `FAILED (failures=1)` — `AssertionError: Lists differ: ['docs/audits/probe-impl2-swallowed-20260904-1200.md'] != []` |
| b | same, subject `["docs/audits/code-review-report-v15.md"]` (a committed artifact), the defect still present in the tracked corpus | **EXIT=0**, `Ran 19 tests`, `OK` |
| c | `LIFECYCLE_GATE_SCOPE=whole-tree python3 -m unittest tests.test_finding_guard` | **EXIT=1**, `Ran 271 tests`, `FAILED (failures=1)` |

No run reported a skip.

**Deviation, stated rather than hidden.** The card words (b) as "the same defect in an
already-**committed** artifact". Committing a swallowed report would permanently redden
the whole-tree gate on this branch and violate the artifact-immutability rule, so (b) is
measured as *the defect present in the tracked corpus but not named as the staged
subject* — which is byte-identically what the narrowed reader sees for a defect it did
not introduce. (c) is the extra reading that proves the check moved rather than vanished.

## Mutation testing — measured reddened sets, never predicted

Each mutation was applied to the committed content, measured, and restored
byte-identically (`shasum -a 256` matched before and after every restore). No mutation
turned a failure into a skip; every run below reported `failures`, not `skipped`.

| # | Mutation | Reddened set (measured) |
|---|---|---|
| M1 | Delete `@gate_scope(WHOLE_TREE_SCOPE)` from `test_the_listing_is_byte_identical_on_an_unchanged_tree` | `test_every_test_declares_exactly_one_gate_class`, `test_each_selection_is_its_declared_class_and_no_selection_is_everything` — `Ran 4 tests`, `FAILED (failures=2)` |
| M2 | Move `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` from `corpus-sweep` to `whole-tree` | **First measurement: `Ran 3 tests`, `OK` — nothing reddened.** See below. After the repair: `test_no_live_subject_reader_here_is_declared_whole_tree` — `Ran 4 tests`, `FAILED (failures=1)` |
| M3 | Remove `if sweeping_the_whole_corpus():` from that sweep's `len(corpus) > 400` floor, with a one-file subject bound | `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` — `AssertionError: 1 not greater than 400`, `FAILED (failures=1)` |
| M4 | Make `corpus_subject_paths()` return the whole tracked set even with a subject bound | `test_a_bound_subject_narrows_the_corpus_before_a_single_document_is_parsed` — `Ran 4 tests`, `FAILED (failures=1)` |
| M5 | Rename `load_tests = gate_scope_load_tests()` so the selector is not installed | `test_each_selection_is_its_declared_class_and_no_selection_is_everything` — `Ran 4 tests`, `FAILED (failures=1)` |

### What M2 found, and the repair it forced

The first M2 measurement is the important one: reclassifying the module's only
per-report defect check as `whole-tree` **passed** the census and both selection
assertions while silently removing it from the staged gate. That is precisely the
failure class the guide names ("mis-declaring a per-artifact check as whole-tree
silently removes it from the staged gate"). Predicting a redden here would have been
wrong.

The repair is `test_no_live_subject_reader_here_is_declared_whole_tree`: it derives,
from this module's own AST, every test whose body calls a helper that reads live
repository state (`corpus_subject_paths`, `staged_subject_paths`,
`tracked_markdown_paths`, `tracked_markdown_reads`, `tracked_markdown_texts`) and
refuses any of them declared `whole-tree`. It is derived, not listed — a sweep written
tomorrow is swept in — and it carries a non-vacuity floor (`>= 6`) so a helper rename
reddens the floor instead of emptying the rule in silence. Measured membership today:
7 tests (the six sweeps plus the narrowing-seam guard).

## Gate readings

| Gate | Reading |
|---|---|
| `python3 -m unittest tests.test_finding_guard` (no selector) | **EXIT=0**, `Ran 285 tests`, `OK`, 0 skips |
| `LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_finding_guard` | **EXIT=0**, `Ran 20 tests`, `OK`, 0 skips |
| `python3 -m unittest tests.test_lifecycle_gate_dispatch` | `Ran 47 tests`, `OK` |
| `python3 -m unittest tests.test_lightweight_contract` (imports `SPLITLINES_ONLY_BREAKS` from this module) | `Ran 78 tests`, `OK` |
| `python3 references/finding_guard.py check --root . --base HEAD` | **EXIT=0** — `ok (972 findings, 933 cards, 154 open); 851 artifacts in scope, 851 Git-visible, 0 changed since the base` |
| `python3 -m ruff format --check tests/test_finding_guard.py` | `1 file already formatted` |
| `python3 -m ruff check tests/test_finding_guard.py` | `All checks passed!` |
| `python3 -m mypy` | `Success: no issues found in 17 source files` |
| `python3 tools/skill_payload_budget.py` | exit 0 |

Wall-clock figures are recorded nowhere as a threshold. For the record only, and
contention-dominated on this host: the whole-module run measured 166.5 s and 239.4 s on
two identical trees, and the 19-test staged selection measured 198.2 s, 1.4 s and 1.6 s
depending on what else was running. Nothing in this card passes or fails on seconds.

## Source `Read how`, re-run after the change

Command as copied from `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`:

```
{'unscoped_gate_readers': 5, 'tests_they_run_whole': 464,
 'control_report_reader_excluded': True,
 'remaining': ['tests.test_falsifiable_card_contract', 'tests.test_goal_loop_contract',
               'tests.test_lightweight_contract', 'tests.test_review_cycle_change_brief_contract',
               'tests.test_runtime_execution_contract']}
```

`tests.test_finding_guard` is no longer counted: 6 → 5 readers, 745 → 464 tests, the
difference being exactly this module's 281. `control_report_reader_excluded` is still
`True`. The five remaining readers are the sibling cards' files, untouched here.

## Reserved modules

`tests/test_report_content_contract.py` and `tests/test_gate_reader_scope_contract.py`
were **not edited**, and no baseline was created or widened for either. The commit
touches one file, `tests/test_finding_guard.py`
(`git show --stat 422691c115ad4decd275471c48abf090f8e49056`).

## Open observation for the verifier

Of this module's 285 tests, 265 assert the reader's own honesty on synthetic fixtures
and cannot speak about a staged file at all. The finding guard's real per-artifact
enforcement on the staged path is the **lossless** gate
(`references/finding_guard.py check`), which is never narrowed, not this test module —
so the 20 tests the staged gate now selects are the whole of what this reader can
honestly say about one staged artifact. That is a result to report, not a shortfall to
paper over with invented declarations; whether this reader belongs on every substantive
role's gate at all is a question for `IMPL-8`/`IMPL-9`, not for this card.
