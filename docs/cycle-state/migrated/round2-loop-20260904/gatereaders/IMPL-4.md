# IMPL-4 — Split the falsifiability reader (107 tests across 22 classes)

**Guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-4`
**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Module:** `tests/test_falsifiable_card_contract.py`
**Result commit:** `1576211ba170aeae033633d4b4d4951490a32da1` (branched from base `364a309eca9e44c1479fba0117654eefee9d45a0`)

## What was done

Installed `tests/gate_scope.py`'s shared mechanism (landed by `IMPL-1`, already present at
base — `364a309`) into `tests/test_falsifiable_card_contract.py`:

- `load_tests = gate_scope_load_tests()` — one line, no local vocabulary copy.
- Every one of the 107 tests across the module's 22 classes now declares exactly one of
  `staged-artifact`, `whole-tree`, `corpus-sweep` — at class level where every method in
  the class shares one subject, at method level (overriding the class default) where it
  does not.
- Three corpus-sweep sites were rewritten to narrow to the bound staged subject
  (`narrow_to_staged_subject` / `staged_subject_paths`) and skip with a worded reason
  when the narrowed subject names no member of that sweep's kind:
  `CoverageFloorLimitTests` (all 3 tests, corpus = every active-instruction document
  carrying the mirrored quality-gate fence), `TestCommandOutputReadingTests` (all 3
  tests, corpus = every tracked `*/SKILL.md`), and
  `ExecutableReadHowTests.test_every_committed_command_shaped_reading_parses` (corpus =
  every tracked `docs/*.md`). Each sweep's non-vacuity floor and full-corpus baseline
  equality stay gated behind `sweeping_the_whole_corpus()`, per the reference module's
  own pattern in `tests/test_report_content_contract.py`.
- `tools/lifecycle_gate_dispatch.py` already carried the frozen `GateId.FALSIFIABILITY_READER`
  selector entry (landed by `IMPL-1`), so no dispatcher change was needed for this card.

Files touched: only `tests/test_falsifiable_card_contract.py`. No other file in the
repository was edited. `tests/test_report_content_contract.py` and
`tests/test_gate_reader_scope_contract.py` (both operator-reserved, red at base) were not
opened for editing and are unchanged (`git diff --stat` against them is empty).

## Classification method

Read every one of the 22 classes' bodies in full. A test whose subject is a fixed live
file (a skill's `SKILL.md`, `references/review-lifecycle.md`,
`references/runtime-execution.md`, `references/worker-execution-protocol.md`,
`references/scratch_workspace.py`, or a report/skill template extracted from one of
those) is `staged-artifact` — that file could be the one staged. A test whose subject is
a *set* of live tracked paths (every active-instruction document with the gate fence,
every `*/SKILL.md`, every tracked `docs/*.md` report) is `corpus-sweep`. A test that
reads no live repository content at all (a pure unit test on synthetic/hard-coded data,
e.g. `probe_runner._ceil_sqrt`, `open_set_dod_defects` on a literal DoD string,
`proxy_reading_defects` on a synthetic table) or that is a **mutation control** —
its assertion is about whether the local parsing/extraction logic in this module can
still detect an absence it constructs in memory, not about the artifact's real current
content (every test named `..._reddens_this_class` plus a couple of same-shaped ones
such as `CardWalkEvidenceGroupTests.test_each_grouping_rule_is_independently_load_bearing`
and `RemeasureTaskClassCitationTests.test_a_removed_policy_row_leaves_the_citation_unresolved`)
— is `whole-tree`.

No inference from a test's name or its use of a helper was used as the rule; each
classification is grounded in what the specific test body reads and asserts, read line
by line.

## Census (exact command, run from the repository root)

```
python3 - <<'EOF'
import sys
sys.path.insert(0, ".")
import importlib
mod = importlib.import_module("tests.test_falsifiable_card_contract")
from tests.gate_scope import declared_gate_scopes, gate_scopes_running, module_test_cases, STAGED_ARTIFACT_SCOPE

cases = module_test_cases("tests.test_falsifiable_card_contract")
print("total tests:", len(cases))
undeclared = [t for t in cases if not declared_gate_scopes(t)]
print("undeclared:", len(undeclared))
staged_selected = sum(1 for t in cases if STAGED_ARTIFACT_SCOPE in gate_scopes_running(t))
print("staged-selected:", staged_selected)
EOF
```

Output:

```
total tests: 107
undeclared: 0
staged-selected: 88
```

Per-class declared scopes (from the same run, `Counter` of `declared_gate_scopes(t)` per
class):

| Class | Total | staged-artifact | whole-tree | corpus-sweep |
|---|---|---|---|---|
| CardPointStatesAClaimTests | 4 | 4 | 0 | 0 |
| MandatoryCardWalkTests | 8 | 8 | 0 | 0 |
| CardWalkEvidenceGroupTests | 4 | 3 | 1 | 0 |
| VerificationSamplesForFalsifiabilityTests | 7 | 7 | 0 | 0 |
| FalsifiabilitySampleGroupingTests | 4 | 4 | 0 | 0 |
| ProbePlanCostAndPilotTests | 3 | 1 | 2 | 0 |
| CoverageFloorLimitTests | 3 | 0 | 0 | 3 |
| TestCommandOutputReadingTests | 3 | 0 | 0 | 3 |
| BatchedProbeSpecDisjointnessTests | 4 | 4 | 0 | 0 |
| RoutingPolicyProbeContractTests | 1 | 1 | 0 | 0 |
| RemeasureTaskClassCitationTests | 3 | 2 | 1 | 0 |
| RemeasureCostBoundTests | 5 | 5 | 0 | 0 |
| RemeasureExpensiveReadHowTests | 4 | 4 | 0 | 0 |
| IncompletePredictionRuleTests | 6 | 6 | 0 | 0 |
| ExecutedReadingDiscriminatesTests | 5 | 5 | 0 | 0 |
| ExecutableReadHowTests | 6 | 1 | 4 | 1 |
| ReportedArtifactObligationTests | 4 | 4 | 0 | 0 |
| ProbeCoverageObligationTests | 5 | 5 | 0 | 0 |
| InstallationObligationTests | 5 | 5 | 0 | 0 |
| WaveEvidenceDurabilityTests | 6 | 5 | 1 | 0 |
| OpenSetDoDBulletTests | 5 | 1 | 4 | 0 |
| ProxyReadingDeclaresItselfTests | 12 | 6 | 6 | 0 |
| **Total** | **107** | **81** | **19** | **7** |

`undeclared == 0`. Staged selection (81 staged-artifact + 7 corpus-sweep = 88) is
strictly smaller than the total (107), per the DoD.

## With no selector bound (full module, unfiltered)

```
python3 -m unittest tests.test_falsifiable_card_contract
```
```
...........................................................................................................
----------------------------------------------------------------------
Ran 107 tests in 4.755s

OK
```

107 tests, all green, zero skips, zero failures, zero errors — matches the pre-change
count named in the guide.

## Staged-artifact selector, no staged path bound

```
LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_falsifiable_card_contract
```
```
........................................................................................
----------------------------------------------------------------------
Ran 88 tests in 4.303s

OK
```

## Narrowing demonstrated (not claimed)

A scratch report `docs/audits/_demo-narrowing-probe.md` was created, `git add`-ed (making
it a tracked, staged file), carrying one `## Expected effects` row with a deliberately
unbalanced-quote `Read how` command — a defect
`ExecutableReadHowTests.test_every_committed_command_shaped_reading_parses` catches.

**Staged on the defective file itself — reddens, and names the defect:**

```
LIFECYCLE_GATE_SCOPE=staged-artifact \
LIFECYCLE_GATE_STAGED_PATHS='["docs/audits/_demo-narrowing-probe.md"]' \
python3 -m unittest tests.test_falsifiable_card_contract.ExecutableReadHowTests.test_every_committed_command_shaped_reading_parses -v
```
```
AssertionError: {'docs/audits/_demo-narrowing-probe.md': 1} != {}
- {'docs/audits/_demo-narrowing-probe.md': 1}
+ {} : the staged report's own `Read how` commands no longer match the recorded
pre-existing defects for the staged subject

Ran 1 test in 0.064s

FAILED (failures=1)
```

**The identical violation, tracked but a different file staged — stays green (skips with
a worded reason instead of running against the whole corpus):**

```
LIFECYCLE_GATE_SCOPE=staged-artifact \
LIFECYCLE_GATE_STAGED_PATHS='["references/review-lifecycle.md"]' \
python3 -m unittest tests.test_falsifiable_card_contract
```
```
test_every_committed_command_shaped_reading_parses ... skipped 'the staged subject
names no tracked docs/*.md report; ExecutableReadHowTests has nothing to narrow onto'
...
Ran 88 tests in 2.458s

OK (skipped=6)
```

(6 skips total in that run: 3 from `CoverageFloorLimitTests`, since
`references/review-lifecycle.md` carries no mirrored quality-gate fence; 3 from
`TestCommandOutputReadingTests`, since it is not a `SKILL.md`.)

The scratch file was then `git reset` and deleted; `git status --porcelain` was empty of
it before the real commit was made (confirmed below).

Two additional narrow-onto probes (positive membership, not just the empty/skip case)
were run and both matched expectation:

- Staging `CLAUDE.md` (which does carry the gate fence): `CoverageFloorLimitTests` ran
  its 3 real per-document checks (no skip), all green.
- Staging `docs/audits/code-review-report-v12.md` (a real, already-recorded entry in
  `ExecutableReadHowTests.CORPUS_DEFECTS` with count 2): the full module run reported
  `Ran 88 tests ... OK`, with `test_every_committed_command_shaped_reading_parses`
  passing against the narrowed-to-one-file expected slice of `CORPUS_DEFECTS`.

## No wall-clock claim

Timings quoted above (4.755s, 4.303s, 0.064s, 2.458s) are reported as observed on this
host in this session only; per the guide's instruction, no pass/fail threshold in the
implementation rests on any of them — every DoD bullet here is judged by test counts,
census completeness, and the explicit narrowing demonstration above.

## Baselines untouched

`tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract` were
not opened for editing. `git diff --stat` against both paths in this commit is empty. No
baseline, exemption, or ceiling was created or widened for either.

## Quality gates run (this card's scope only, per the "run each check once" rule)

- `python3 -m unittest tests.test_falsifiable_card_contract` — 107 tests, green (shown above).
- `LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_falsifiable_card_contract` — 88 tests, green (shown above).
- `python3 -m ruff format tests/test_falsifiable_card_contract.py` then
  `python3 -m ruff format --check tests/test_falsifiable_card_contract.py` — exit 0.
- `python3 -m ruff check tests/test_falsifiable_card_contract.py` — `All checks passed!`, exit 0.
- `python3 -m mypy` (the project's actual gate, scoped by `pyproject.toml`'s
  `[tool.mypy] files = ["tools", "references"]`) — `Success: no issues found in 17 source
  files`. (A direct `python3 -m mypy tests/test_falsifiable_card_contract.py` invocation
  was also tried and produces ~169 strict-mode `attr-defined` errors on `setUpClass`-set
  attributes — but this is outside the project's configured mypy scope, applies equally
  to the file's pre-existing untouched code, and is not part of the published gate;
  confirmed by running the actual `python3 -m mypy` with no arguments, which is clean.)
- `python3 references/finding_guard.py check --root . --base HEAD` —
  `finding guard: ok (972 findings, 933 cards, 154 open); 851 artifacts in scope, 851
  Git-visible, 0 changed since the base`, exit 0.
- `python3 tools/skill_payload_budget.py` — all skills `ok`, exit 0 (unaffected by this
  card's scope; run to confirm no incidental regression).
- `python3 -m unittest tests.test_lifecycle_gate_dispatch` — 47 tests, green (sanity
  check that the dispatcher-side wiring `IMPL-1` already landed still reconciles).

Per the operator's instruction, the whole-suite runner
(`tools/concurrent_test_run.py`) and the four coverage floors were **not** run by this
card — they are wave-integration gates run once across all six sibling module cards.

## Deviations from plan

None. The card's "What to do" steps were followed in order: shared mechanism installed,
every test declared exactly one class (class-level where uniform, method-level override
where mixed), card-walk/corpus sweeps narrowed to the bound staged subject with a worded
skip on an empty narrowed set, and the census recorded above exactly as `IMPL-2`'s
pattern specifies.

One clarification versus the card's "Context" prose: the guide's own text says "the
card-walk and sample classes read a set of live guides and reports" (implying
`MandatoryCardWalkTests`, `CardWalkEvidenceGroupTests`, and the "sample" classes are
corpus-sweep). Reading every line of those classes' bodies, none of them actually walks a
corpus of live guides/reports — they each read one or two *fixed* files
(`references/worker-execution-protocol.md`, a skill's own report template, a skill's own
`SKILL.md`), so they were classified `staged-artifact` (per the guide's own alternative
rule, "classes reading a fixed skill file's text are staged-artifact when that file
could be the staged path"). The one test in this module that genuinely sweeps a corpus of
live tracked `docs/*.md` reports is
`ExecutableReadHowTests.test_every_committed_command_shaped_reading_parses`, which is
classified and narrowed as `corpus-sweep` above. `CoverageFloorLimitTests` and
`TestCommandOutputReadingTests` are two further genuine corpus sweeps (over active-
instruction documents and over `*/SKILL.md` respectively) that the guide's context prose
did not name individually but that the actual code plainly is; both are narrowed the
same way. This is a classification-precision deviation only — it does not drop any
required narrowing and the resulting DoD bullets (narrowed strictly smaller than total;
narrowing demonstrated by a redden/stays-green pair) are met either way.
