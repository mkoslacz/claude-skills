*plumbrule v12.0.1*

# Implementation guide — the staged gate narrows one reader of seven, and no review subject notices

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`
**Generated:** 2026-09-04 08:20:00 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `8528e24c9442c741b95e441cfbc0e20930bab222`

## What this guide carries

Nine cards over the two `OP` rows of one source report: `OP-01` (`high`) and `OP-02` (`high`). The
`medium` filter excludes nothing — both rows clear it — so no finding stays open for want of a card.
Both source readings were re-run verbatim at this guide's base commit before it was written and
returned exactly the recorded values:

- `OP-01` → `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
- `OP-02` → `{'subjects': 5, 'gate_scope_subjects': 0, 'control_admission_gate_not_counted': True}`

### `OP-01` is one class fix, not six instance fixes

Eight of the nine cards serve `OP-01`, and they are deliberately not "six modules, six repairs".
The mechanism lands **once** (`IMPL-1`), is **applied** module by module (`IMPL-2`…`IMPL-7`, one
owned file each, fully parallel), and is then **closed structurally** (`IMPL-8`) by a check derived
from `GATE_COMMANDS` itself — so an eighth reader added next month without a split is refused rather
than merely unmeasured. Six hand-repairs with no `IMPL-8` would close the measured instance and
leave the class exactly as open as it is today.

### The answer `OP-02` must not receive

`OP-02` names its own wrong answer, and it is worth restating because it is the cheap one: a
hand-written list of six module names in `references/tests-review-areas.md` would make the new
subject read true today and blind tomorrow. The subject's reading must be **derived from the
target repository's own gate declaration** — in this repository, `GATE_COMMANDS` — so a reader added
without a split is reported the first time the skill runs. `IMPL-9` states the derivation and the
refusal that keeps it from importing this toolkit's own vocabulary into a foreign repository.

### The prize `IMPL-15` bought, which no card here may hand back

`IMPL-15` (`5c1a5d36f3824c0a67d0b4233fe75155d086d0a8`) made the staged-role gate's cost proportional
to the staged artifact, and `4796eebabaff2905514bee9297adf986d84c6d56` kept it there while restoring
the corpus rules by **narrowing** them to the staged subject rather than re-running them whole. Every
card below copies that shape: per-artifact checks on the staged path, reader-control checks in the
whole-tree gate, corpus rules narrowed to the staged artifact where they apply. Re-running a
module's corpus sweeps whole on the staged path is the regression this guide exists to avoid.

### No card in this guide makes a timing claim

The same unchanged reader measured **292.3 s, 158.8 s, 101.5 s and 111.5 s** across four dispatcher
runs on this host with no code change between them. Wall clock here is contention, not cost. Every
card's Definition of Done is therefore written against two deterministic readings — **test counts**
and **mechanism presence** — and a card that records seconds records them as an observation labelled
contention-dominated, never as a threshold anything passes or fails on.

## Subject cycle count — the recurrence gate fired, and how it is answered

`impl-guide` Step 1.7 requires this count before a card is written. The subject is *the staged-role
gate's scope*, and it has consumed **three prior cycles**:

1. `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md` → `e8beaf898595b865287fb85639d801a4c7be5c59`
   memoised the report-corpus derivation and recorded why the triple run stays. It changed real
   code. What it emitted afterwards about the subject: the cost was still whole-module, which became
   the next report.
2. `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01` → `IMPL-15`
   at `5c1a5d36f3824c0a67d0b4233fe75155d086d0a8` split `tests/test_report_content_contract.py` by a
   declaration each test carries. It changed real code. What it emitted afterwards: the corpus rules
   had left the staged gate entirely, which became the next report.
3. `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01` →
   `4796eebabaff2905514bee9297adf986d84c6d56` restored those rules, narrowed to the staged subject.
   It changed real code. What it emitted afterwards: nothing about this subject — the operator, not
   a finding, observed that the fix reached one module of seven.

The first arm (three or more prior cycles) and the second (two prior cycles each followed by a fresh
finding) both fire. The third does not: every cycle above changed executable code, not only this
lineage's own reports. The accumulated cost is three delivery rounds spent on one gate's scope.

**How the gate is answered, rather than skipped:** the operator wrote the source report today from a
direct observation — "jeden poprawiony a drugi jest nadal problemem" — explicitly asking for the
class rather than the instance, and its `Handoff` `Next:` line names this exact invocation
(`/impl-guide docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md medium`). That is
the operator's decision to continue, given in this conversation's own input and recorded here. What
the count is evidence of is that **the subject has not converged instance by instance** — which is
precisely why `IMPL-8` exists and why six hand-repairs alone are not an acceptable outcome of this
round.

## The declared-class taxonomy every module card applies

`tests/test_report_content_contract.py` already carries the shape, and its census at this base is the
target every card is measured against: **263 tests — 197 `staged-artifact`, 14 `corpus-sweep`, 52
`whole-tree`, 0 undeclared; 211 selected in the staged gate.** Three classes, exactly one per test:

- **`staged-artifact`** — the test's subject is one artifact's own text, so it can speak about a file
  that was just staged.
- **`corpus-sweep`** — the test's subject is a *set* of live tracked paths. It runs in **both** gates
  over two subjects: the whole corpus in the whole-tree gate, the staged subject alone in the staged
  gate. This is one check with a restrictable subject, never two checks.
- **`whole-tree`** — the test's subject is the reader itself: synthetic fixtures, mutation controls,
  parser unit tests. Nothing it asserts changes because a file was staged, so it cannot speak about
  one and stays off the staged path.

**An undeclared test runs in BOTH gates, never neither.** That is what makes an incomplete pass safe
and a wrong pass visible: the census, not a promise, is what each card reports.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Shared declared-class gate-scope mechanism (`gate_scope`, `declared_gate_scopes`, `gate_scopes_running`, `staged_subject_paths`, selector-aware `load_tests` factory) | IMPL-1 | `tests/gate_scope.py` | IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7 |
| Staged-subject binding derived from a command's own declared selector rather than a named gate | IMPL-1 | `tools/lifecycle_gate_dispatch.py` | IMPL-8 |
| Reader-set census derived from `GATE_COMMANDS` as an executable refusal | IMPL-8 | `tests/test_lifecycle_gate_dispatch.py` | IMPL-9 (as a review reading, not an import) |

**Note:** `IMPL-1` creates the mechanism every module card consumes and therefore runs alone in wave
1. `IMPL-8` closes the class and therefore runs after every module card.

---

### IMPL-1: One shared gate-scope mechanism, and a dispatcher that binds the selector by declaration

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Shared mechanism
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222` (working tree clean apart from one untracked file under `docs/specs/`). The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both red over immutable artifacts, both operator-reserved and out of scope for every card here.

#### Context

`tests/test_report_content_contract.py` carries the whole mechanism inline: the three scope
constants, `GATE_SELECTORS`, `SCOPE_GATES`, the `gate_scope` decorator, `declared_gate_scopes`,
`gate_scopes_running`, `flatten_suite`, `load_tests`, and `staged_subject_paths`. Six sibling
readers carry none of it. Copying ~140 lines into each of the six is the answer that makes the next
divergence invisible — six copies of a fail-closed parser is six places for one of them to quietly
stop refusing.

The dispatcher half has the same shape today: `commands_for_gate_ids` binds the staged subject with
`if gate is GateId.REPORT_READER`, a named exception rather than a derived rule. That single line is
why the seventh reader is special.

`tests/test_report_content_contract.py` is **red at this base and operator-reserved**: it is not
migrated onto the shared module by this card, and none of its tests are edited. It remains the
reference implementation the shared module is reconciled against.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged. The reading's proxy is the substring
`gate_scope` in a module's source, and this card is exactly where that proxy is weakest: an import
line satisfies it while the module still declares nothing. The census bullets below, not this
reading, are what this card is judged on.

#### What to do

1. Create `tests/gate_scope.py` — a shared, importable, **non-discovered** helper (its name must not
   match `unittest discover`'s `test*.py` pattern, or `tools/concurrent_test_run.py` will collect it
   as a module and demand a coverage shard for it). Move the vocabulary and the seams into it:
   the three class names, `GATE_SCOPES`, `GATE_SELECTORS`, `SCOPE_GATES`, the `gate_scope`
   decorator, `declared_gate_scopes`, `gate_scopes_running`, `flatten_suite`, `staged_subject_paths`,
   and a `load_tests` factory a module installs in one line. Copy the fail-closed behaviour of
   `tests/test_report_content_contract.py` exactly — an unknown scope name raises at import; a
   selector naming a non-gate class is refused; a malformed or unsafe `LIFECYCLE_GATE_STAGED_PATHS`
   raises rather than narrowing onto a subject nobody validated; `None` means "no subject bound" and
   is never an empty set.
2. In `tools/lifecycle_gate_dispatch.py`, add the frozen selector `env` entry to the six
   `GATE_COMMANDS` entries that lack it, and replace the `if gate is GateId.REPORT_READER` staged
   subject binding with a **derived** rule: a command that declares the scope selector receives the
   staged subject. No card, now or later, should have to add a gate name to a list to get the
   binding.
3. Note in the code where you make the binding that `_argv_sha256` digests `argv` only, so the
   executed-gate transcript is unchanged by the six new `env` overlays — deliberately, and not by
   accident.
4. Extend the vocabulary reconciliation in `tests/test_lifecycle_gate_dispatch.py` so the dispatcher
   literals, the shared module's names, and the existing report reader's names are asserted equal in
   one place. Three copies of the vocabulary with two reconciliations is the drift this card is
   preventing; do not add a second copy of the names.
5. Unit-test the shared module on its own in a new `tests/test_gate_scope.py`: both directions of
   the selector, undeclared-runs-in-both, the corpus-sweep-runs-in-both-over-two-subjects rule, and
   every refusal path of `staged_subject_paths`.
6. Land this card **before** any module declares anything. Until a module declares a class, the new
   `env` selector is inert for it (undeclared runs in both gates), so wave 1 changes no gate's
   selection and wave 2 can proceed in parallel.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: `tests/gate_scope.py`, `tests/test_gate_scope.py`
- Dependencies: none

#### Definition of Done

- [ ] `tests/gate_scope.py` exists, is importable from a test module, and is **not** collected by
      `tools/concurrent_test_run.py`'s discovery: the runner's module list is unchanged apart from
      `tests.test_gate_scope`, shown by running its discovery, not asserted.
- [ ] With no selector in the environment, every one of the seven reader modules runs exactly the
      number of tests it runs today; the counts are recorded in the implementation report.
- [ ] Each of the six previously unscoped `GATE_COMMANDS` entries carries the staged-artifact
      selector, and the staged-subject binding names **no gate by identity** — deleting a gate's name
      from the dispatcher source cannot change which commands receive the subject, because no name is
      there to delete.
- [ ] A `LIFECYCLE_GATE_STAGED_PATHS` value the dispatcher did not write (malformed JSON, a bare
      string, an absolute path, a `..` segment, an empty entry) raises in the shared module rather
      than narrowing anything; each refusal has a test.
- [ ] The shared module's vocabulary equals `tools/lifecycle_gate_dispatch.py`'s literals and
      `tests/test_report_content_contract.py`'s names, asserted in one test, and mutating any one of
      the three reddens it.
- [ ] `tests/test_report_content_contract.py` is not edited, and no baseline is created or widened
      for it or for `tests/test_gate_reader_scope_contract.py`.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A module that imports the shared helper but declares nothing runs whole in both gates — safe, and
  visible as `undeclared > 0` in that module's census.
- A selector naming `corpus-sweep` is refused: a class is declarable, a gate is not.
- With no staged subject bound, every sweep reads exactly the corpus it reads today, so the
  whole-tree gate loses nothing.
- Two staged paths in one dispatch bind both; narrowing is membership by exact record, so
  `…/a.md.bak` is not narrowed in by `…/a.md`.
- The helper module name must not start with `test`, or discovery collects it and the runner refuses
  the module for producing no shard.

#### Test scenarios

- **Unit:** `gate_scopes_running` returns both selectors for an undeclared test, both for a
  `corpus-sweep` test, and exactly one for each single-class declaration; `staged_subject_paths`
  returns `None` for an unset environment and raises — with the offending value in the message — for
  each malformed shape.
- **Integration:** `commands_for_gate_ids` over the live table binds the staged subject to every
  command declaring the selector and to no other; `_argv_sha256` over the same call is byte-identical
  to its value before this card.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9

---

### IMPL-2: Split the finding reader — 281 tests, one class, gating every staged role

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** B — Finding reader
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

`markdown-finding-reader` is the reader every substantive staged role runs — `_ROLE_GATES` selects it
for source, guide-package, implementation, verification and outcome/decision/merge alike — so its
281 tests are the largest single block of work any artifact pays for, and the block with the widest
blast radius if the split removes signal. The module is also the hardest to declare: `FindingGuardTests`
alone spans roughly 7,000 lines, so class-level declarations buy almost nothing and most tests must
declare on themselves. The great majority build a synthetic fixture repository and assert the
guard's behaviour on it — that is the reader's own honesty, `whole-tree` by the taxonomy — while a
smaller set reads this repository's live artifacts and is either `staged-artifact` or `corpus-sweep`.

Reddening this reader blocks every staged role including the round that would repair it
(`references/review-lifecycle.md`, "A card can redden the reader that gates its own round"); if that
happens, take the park route recorded there rather than weakening the gate.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged. `tests.test_finding_guard` contributes
**281** of those 745.

#### What to do

1. Install the shared mechanism from `tests/gate_scope.py` (`IMPL-1`) — import the decorator and
   install the `load_tests` factory. Do not re-declare the vocabulary locally.
2. Declare **every** test exactly one class by the taxonomy in this guide's preamble. Declare on the
   class where a whole class shares a subject; declare on the method inside `FindingGuardTests`,
   where the class does not.
3. Narrow every `corpus-sweep` to the bound staged subject, membership by exact record. A sweep whose
   narrowed subject is empty skips with a worded reason naming the staged path and the class — never
   an empty green.
4. Do not infer a class from a test's body, its name, or its use of `tempfile`. The declaration is
   the contract; a heuristic that silently reclassifies tests is the recorded failure of the
   memoisation round.
5. Record the census. If the staged selection comes out empty or near-empty, that is a result to
   **report**, not to fix by inventing declarations: say so in the implementation report and name it
   as an open question about whether this reader belongs on that role's gate at all.

#### Scope

- Files: `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The module's census is recorded in the implementation report, with the exact command:
      total tests, per-class counts, `undeclared == 0`, and the count the staged-artifact selector
      selects. The staged selection is strictly smaller than the total, or the report states why the
      module cannot narrow at all.
- [ ] With no selector bound, the module runs its full **281** tests and is green, shown by
      `python3 -m unittest tests.test_finding_guard` output, not asserted.
- [ ] Narrowing is demonstrated, not claimed: name one defect of a staged artifact this module
      catches today, show the staged-artifact selection still catches it (non-zero exit), and show
      the same defect in an already-**committed** artifact leaves the staged selection green.
- [ ] The source `Read how`, re-run after the change, no longer counts `tests.test_finding_guard`
      among `unscoped_gate_readers`, and `control_report_reader_excluded` is still `True`.
- [ ] No wall-clock figure is used as a pass/fail threshold anywhere in the card's evidence; any
      seconds recorded are labelled contention-dominated.
- [ ] No baseline is created or widened for `tests.test_report_content_contract` or
      `tests/test_gate_reader_scope_contract.py`, and neither module is edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A test that reads a live artifact *and* a synthetic fixture is `corpus-sweep` or `staged-artifact`,
  never `whole-tree`: the class is decided by whether a staged file can change the verdict.
- A test left undeclared runs in both gates, so an incomplete pass costs signal nowhere; the census
  is what reports it.
- A sweep whose narrowed subject is empty skips with a reason; it never passes over an empty set.
- Reddening this reader blocks the round's own commits; the park route in
  `references/review-lifecycle.md` is the only escape, and it emits no decision row.

#### Test scenarios

- **Unit:** loading the module with the staged-artifact selector yields a strictly smaller suite than
  loading it with no selector, and every test in the smaller suite declares a class whose gate set
  contains that selector.
- **Integration:** a fixture repository staging an artifact this reader rejects makes
  `tools/lifecycle_gate_dispatch.py --path <artifact> --execute` exit non-zero and name the rule;
  the identical defect committed to that fixture's HEAD leaves the staged dispatch green.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-3: Split the runtime reader — 205 tests, and the guide-plan sweeps that must narrow, not vanish

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** C — Runtime reader
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

This reader gates guide-package, implementation and verification roles, and it is the module whose
sweeps are most obviously restrictable: `tracked_guide_additions`, `tracked_guides_added_after` and
`newest_tracked_guides` derive a *set of live guide paths* and check each one's execution plan. That
is the textbook `corpus-sweep` — and it is also the sweep `CLAUDE.md` describes as a composed scope
covering committed guide additions **plus** any guide-shaped path staged as new in the index. The
narrowing must preserve that composition: when a staged subject is bound, the sweep's subject is the
staged guide, which is exactly the artifact the gate was launched about. Its per-guide defect ceiling
in `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is keyed by adding commit, so a
staged-new guide has an empty ceiling either way — narrowing must not turn an empty ceiling into an
unchecked one.

The other eleven classes are mostly contract-text readings over skill Markdown and unit tests over
parsed structures; those divide cleanly between `staged-artifact` (the subject file could itself be
what was staged) and `whole-tree` (the reader's own parsing).

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged. `tests.test_runtime_execution_contract`
contributes **205** of those 745.

#### What to do

1. Install the shared mechanism from `tests/gate_scope.py` (`IMPL-1`); declare every test exactly one
   class by this guide's taxonomy, at class level where a class shares one subject.
2. Give the guide-plan sweeps the `corpus-sweep` class and narrow their **subject list**, not their
   rules: the composed scope stays the composed scope, restricted to the staged paths when a subject
   is bound. A staged guide must still be checked against the full execution-plan template header and
   the empty-cell rule.
3. Leave the per-guide defect ceiling semantics untouched. Narrowing changes which guides are read,
   never which defects are tolerated.
4. Where a sweep's narrowed subject contains no guide-shaped path (a staged report, say), skip with a
   worded reason naming the staged path and the class.
5. Record the census, exactly as `IMPL-2` does.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Census recorded with the exact command: total, per-class counts, `undeclared == 0`, and the
      staged-artifact selection count, which is strictly smaller than the total.
- [ ] With no selector bound, the module runs its full **205** tests and is green, shown by output.
- [ ] Narrowing is demonstrated on this reader's own headline sweep: a staged guide carrying an empty
      execution-plan lane cell reddens the staged-artifact selection; the same defect present only in
      an already-committed guide leaves the staged selection green while the whole-tree run still
      reports it.
- [ ] The source `Read how`, re-run, no longer counts `tests.test_runtime_execution_contract`.
- [ ] `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is unchanged: no ceiling is
      added, raised, or keyed to a new guide by this card.
- [ ] No wall-clock figure is used as a threshold; any seconds recorded are labelled
      contention-dominated.
- [ ] No baseline is created or widened for the two operator-reserved red modules, and neither is
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- The composed scope's staged-new arm is the one the staged gate exists for: narrowing must never
  drop a staged-but-uncommitted guide from the sweep's subject.
- A staged path that is not guide-shaped yields a worded skip, not an empty green sweep.
- Narrowing by exact record, so a `.bak` or a longer path sharing a prefix is not pulled in.
- The whole-tree run still reads every tracked guide, so nothing this sweep covers today is lost.

#### Test scenarios

- **Unit:** the sweep's subject derivation, given a bound staged subject, returns exactly the staged
  guide-shaped paths; given `None` it returns today's composed scope unchanged; given a subject with
  no guide-shaped member it returns the value the caller turns into a worded skip.
- **Integration:** staging a guide with an empty lane cell makes the staged-role dispatch exit
  non-zero and name the cell; removing the defect makes the same dispatch exit 0.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-4: Split the falsifiability reader — 107 tests across 22 classes

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** D — Falsifiability reader
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

This reader gates the implementation and verification roles. Its 107 tests sit in 22 small classes
whose names already state their subject — card walks over live guides, contract text over skill
Markdown, sample groupings, probe-plan rules — so the declaration is mostly a class-level decision
rather than a per-test one. The card-walk and sample classes read a *set* of live guides and reports:
`corpus-sweep`, narrowed to the staged artifact. The classes reading a fixed skill file's text are
`staged-artifact` when that file could be the staged path, and the parser/unit classes are
`whole-tree`.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged.
`tests.test_falsifiable_card_contract` contributes **107** of those 745.

#### What to do

1. Install the shared mechanism from `tests/gate_scope.py` (`IMPL-1`).
2. Declare at class level wherever the class shares one subject; drop to the method only where it
   does not. Every test ends with exactly one class and `undeclared == 0`.
3. Narrow the card-walk and sample sweeps to the bound staged subject by exact record; a narrowed
   subject with no member of that sweep's kind skips with a worded reason.
4. Record the census exactly as `IMPL-2` does.

#### Scope

- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Census recorded with the exact command: total, per-class counts, `undeclared == 0`, staged
      selection strictly smaller than the total.
- [ ] With no selector bound, the module runs its full **107** tests and is green, shown by output.
- [ ] Narrowing is demonstrated: a staged implementation or verification report carrying a defect
      this reader catches reddens the staged selection; the same defect only in a committed report
      leaves the staged selection green.
- [ ] The source `Read how`, re-run, no longer counts `tests.test_falsifiable_card_contract`.
- [ ] No wall-clock figure is used as a threshold; any seconds recorded are labelled
      contention-dominated.
- [ ] No baseline is created or widened for the two operator-reserved red modules, and neither is
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A class whose tests do not share one subject must not take a class-level declaration; the census
  is what catches a lazy one, because the counts stop matching the classes.
- An undeclared test runs in both gates, costing signal nowhere.
- A narrowed subject with no report-shaped member yields a worded skip, never an empty green.

#### Test scenarios

- **Unit:** loading with the staged-artifact selector yields strictly fewer tests than loading with
  none, and every selected test's declared class admits that selector.
- **Integration:** staging a report whose card walk violates one rule reddens the staged-role
  dispatch and names the rule; the identical violation committed to the fixture's HEAD does not.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-5: Split the lightweight reader — 78 tests across 13 classes

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** E — Lightweight reader
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

The lightweight reader checks the five-field Handoff block, documented templates, repeatable-artifact
stamping, the allowlist contract and the staging bullets — the per-artifact rules a newly staged
report most often violates. This is the module whose `staged-artifact` class should be the largest
share of the six, and its `whole-tree` remainder is the template/allowlist machinery whose subject is
the reader itself. Its 13 classes give the declaration a natural granularity.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged. `tests.test_lightweight_contract`
contributes **78** of those 745.

#### What to do

1. Install the shared mechanism from `tests/gate_scope.py` (`IMPL-1`).
2. Declare every test exactly one class; prefer class-level declarations where the class shares one
   subject.
3. Narrow the sweeps that read a set of live artifacts to the bound staged subject, by exact record,
   with a worded skip when the narrowed subject is empty.
4. Record the census exactly as `IMPL-2` does.

#### Scope

- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Census recorded with the exact command: total, per-class counts, `undeclared == 0`, staged
      selection strictly smaller than the total.
- [ ] With no selector bound, the module runs its full **78** tests and is green, shown by output.
- [ ] Narrowing is demonstrated: staging a report with a malformed Handoff block reddens the staged
      selection, and the same malformation in a committed report leaves it green.
- [ ] The source `Read how`, re-run, no longer counts `tests.test_lightweight_contract`.
- [ ] No wall-clock figure is used as a threshold; any seconds recorded are labelled
      contention-dominated.
- [ ] No baseline is created or widened for the two operator-reserved red modules, and neither is
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A per-artifact rule must not be declared `whole-tree` merely because it currently reads a fixed
  path; if a staged file can change its verdict, it is `staged-artifact`.
- An undeclared test runs in both gates.
- A narrowed subject with no member of the sweep's kind yields a worded skip.

#### Test scenarios

- **Unit:** every Handoff-shape test is selected by the staged-artifact selector, and the template
  and allowlist machinery tests are not.
- **Integration:** staging a report missing one of the five Handoff fields makes the staged-role
  dispatch exit non-zero and name the field.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-6: Split the goal reader — 34 tests, long ones, with live baseline sweeps

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** F — Goal reader
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_goal_loop_contract.py`
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

Only 34 tests, but 3,029 lines: these are long tests, and two of the seven classes —
`LcrOpenSetBaselineContractTests` and `MarkdownLinkDestinationCacheTests` — read live derived state
(the open set, link destinations across tracked Markdown) rather than a fixture. Those are the
subtle ones: their subject is a set of live paths, so they are `corpus-sweep` and must narrow, and a
careless `whole-tree` declaration would take a real per-artifact check off the staged gate for a
role (`guide-package`, `outcome-decision-merge`) where this reader is one of only a few.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged. `tests.test_goal_loop_contract`
contributes **34** of those 745.

#### What to do

1. Install the shared mechanism from `tests/gate_scope.py` (`IMPL-1`).
2. Declare every test exactly one class. Treat the open-set and link-destination classes as
   `corpus-sweep` unless you can show their verdict cannot change when a file is staged — and if you
   show that, record the demonstration rather than asserting it.
3. Narrow those sweeps to the bound staged subject by exact record, with a worded skip on an empty
   narrowed subject.
4. Record the census exactly as `IMPL-2` does.

#### Scope

- Files: `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Census recorded with the exact command: total, per-class counts, `undeclared == 0`, staged
      selection strictly smaller than the total.
- [ ] With no selector bound, the module runs its full **34** tests and is green, shown by output.
- [ ] Narrowing is demonstrated: staging a guide-package artifact with a defect this reader catches
      reddens the staged selection; the same defect only in a committed artifact leaves it green.
- [ ] The link-destination and open-set classes are shown, by their declared class and by a run, to
      still see a staged artifact — this is the specific loss this card is written to avoid.
- [ ] The source `Read how`, re-run, no longer counts `tests.test_goal_loop_contract`.
- [ ] No wall-clock figure is used as a threshold; any seconds recorded are labelled
      contention-dominated.
- [ ] No baseline is created or widened for the two operator-reserved red modules, and neither is
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A cache or memoisation inside a sweep must be keyed by the narrowed subject, or the second call
  answers about the first call's corpus.
- An undeclared test runs in both gates.
- A narrowed subject with no member of the sweep's kind yields a worded skip.

#### Test scenarios

- **Unit:** with a staged subject bound, the open-set and link-destination sweeps read exactly the
  staged paths; with none bound they read what they read today.
- **Integration:** staging a goal-package artifact with a broken Markdown link destination reddens
  the staged-role dispatch and names the destination.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-7: Split the review-cycle reader — 40 tests across 4 classes

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** G — Review-cycle reader
**Wave:** 2
**Reasoning tier:** economy
**Gate reader:** `tests/test_review_cycle_change_brief_contract.py`
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

The smallest of the six: 40 tests, 1,490 lines, four classes whose subjects are already separated by
class — the change-brief contract, the handover exclusion, routing consumption, and scheduling. By
the time this card runs, the mechanism exists (`IMPL-1`) and five siblings have applied it, so this
is the most mechanical instance of the pattern in the guide: declare four classes, narrow whatever
sweep reads a set of live paths, record the census. No design decision is left to the executor; the
taxonomy, the fail-closed rules and the evidence shape are all fixed above.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged.
`tests.test_review_cycle_change_brief_contract` contributes **40** of those 745.

#### What to do

1. Install the shared mechanism from `tests/gate_scope.py` (`IMPL-1`).
2. Declare each of the four classes exactly one class of the taxonomy; drop to method level only
   where a class genuinely mixes subjects.
3. Narrow any sweep over a set of live paths to the bound staged subject by exact record, with a
   worded skip on an empty narrowed subject.
4. Record the census exactly as `IMPL-2` does.

#### Scope

- Files: `tests/test_review_cycle_change_brief_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Census recorded with the exact command: total, per-class counts, `undeclared == 0`, staged
      selection strictly smaller than the total.
- [ ] With no selector bound, the module runs its full **40** tests and is green, shown by output.
- [ ] Narrowing is demonstrated: staging a guide-package artifact with a defect this reader catches
      reddens the staged selection; the same defect only in a committed artifact leaves it green.
- [ ] The source `Read how`, re-run, no longer counts
      `tests.test_review_cycle_change_brief_contract`.
- [ ] No wall-clock figure is used as a threshold; any seconds recorded are labelled
      contention-dominated.
- [ ] No baseline is created or widened for the two operator-reserved red modules, and neither is
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A class that mixes subjects must not take one class-level declaration; the census reveals it.
- An undeclared test runs in both gates.
- A narrowed subject with no member of the sweep's kind yields a worded skip.

#### Test scenarios

- **Unit:** each of the four classes resolves to the gate set its declaration implies, and the
  staged-artifact selection is strictly smaller than the whole module.
- **Integration:** staging a change-brief-bearing artifact with a defect this reader catches reddens
  the staged-role dispatch and names the rule.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-8

---

### IMPL-8: Close the class — every reader in `GATE_COMMANDS` must honour the selector, derived not listed

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`
**Severity/Priority:** high
**Workstream:** H — Class closure
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

Without this card the round closes the six measured instances and leaves the class open: the eighth
reader someone adds next month arrives whole, and nothing refuses it. `IMPL-15` is the proof — it
fixed one module correctly and the toolkit noticed nothing for a day.

The derivation already has a worked precedent to copy: `gate_reader_modules()` in
`tests/test_gate_reader_scope_contract.py` maps each `markdown-*` gate to its module path straight
off `GATE_COMMANDS`, and its own test shows an eighth entry changing the subject with no edit. Copy
that derivation shape — not that module, which is red and operator-reserved, and which this card does
not touch.

The check must assert the **real** property, not the `gate_scope` substring the source reading uses
as a proxy: for every module the table names, loading it with the staged-artifact selector must
select by declaration, and its census must carry no undeclared test.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"`

`Value at emission`: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}`
— re-run verbatim at this guide's base commit and unchanged. This card is the one whose completion
drives `unscoped_gate_readers` to `0` and keeps it there.

#### What to do

1. In `tests/test_lifecycle_gate_dispatch.py`, derive the reader set from `GATE_COMMANDS` — every
   `markdown-*` gate's module — with no module name written down anywhere in the assertion.
2. For each derived module, assert the two real properties: (a) it honours the staged-artifact
   selector, so loading under the selector selects by declaration rather than returning everything;
   and (b) its census carries **no undeclared test**. Report every offending module in one failure
   message naming each, not the first.
3. Assert the dispatcher half from the same derivation: every `markdown-*` command carries the
   selector `env`, and every command declaring it receives the staged subject.
4. Show the refusal is alive: a substituted table carrying a fabricated eighth `markdown-*` gate whose
   module lacks the mechanism must redden the check, in the shape
   `test_an_eighth_markdown_gate_changes_the_subject_with_no_edit_here` already uses.
5. Prefer importing each derived module over parsing its source: the import is the real reader, the
   parse is another proxy. If import cost is prohibitive on this host, record the measured cost and
   the tradeoff in the implementation report rather than swapping silently to a substring test.
6. Do not edit `tests/test_gate_reader_scope_contract.py` or `tests/test_report_content_contract.py`.

#### Scope

- Files: `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source `Read how`, re-run verbatim, returns
      `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`,
      and the value is recorded in the implementation report.
- [ ] The new check names no module: deleting any module name from the assertion is impossible
      because none is there, shown by the derivation reading `GATE_COMMANDS`.
- [ ] A fabricated eighth `markdown-*` gate pointing at a module with no mechanism reddens the check,
      demonstrated by a test, not claimed.
- [ ] Removing the mechanism from any one real reader reddens the check and the failure names that
      module; the mutation is shown for at least one module and reverted.
- [ ] The seventh reader, `tests/test_report_content_contract.py`, passes the new check unmodified —
      it is the negative control that the check measures the property and not this round's edits.
- [ ] No baseline is created or widened for the two operator-reserved red modules, and neither is
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A future non-`markdown-*` gate (an integration gate) is outside the subject and must not be
  demanded a split; the derivation selects by gate ID prefix, as the precedent does.
- A reader whose every test legitimately declares `staged-artifact` still passes: the check demands a
  complete census and a honoured selector, never a minimum narrowing ratio.
- Importing seven large modules in one process is the cost of asserting the real property; if it is
  paid, it is recorded.
- The two red modules stay red; this check must not depend on either being green.

#### Test scenarios

- **Unit:** the derived reader set has one entry per `markdown-*` gate and grows to eight against a
  substituted table; a module stub with no `load_tests` and a stub with an undeclared test each
  produce a named failure.
- **Integration:** over the live tree after wave 2, the check passes for all seven readers and the
  source reading returns zero unscoped readers.

#### Dependencies

- Blocked by: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7
- Blocks: nothing

---

### IMPL-9: Give `tests-review` a gate-scope subject whose reading is derived, never listed

**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-02`
**Severity/Priority:** high
**Workstream:** I — Tests-review gate subject
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, reported by the orchestrating session for this round's tree at this guide's base `8528e24c9442c741b95e441cfbc0e20930bab222`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

`references/tests-review-areas.md` declares five subjects — pyramid shape, flakiness, per-test
economics, host reproducibility, lane assignment — and `gate-scope` or narrowing-to-staged appears
zero times. Subject 5 measures *which lane* a test runs in; nothing measures whether a gate that
runs a test module to certify **one artifact** can narrow to that artifact. That absence is why
`OP-01` was possible and invisible: one module was split, six were left, and the one review whose
subject is the suite's cost would have reported nothing.

The hard part of this card is the ownership boundary, and subject 5 already states the rule this one
must obey: this lens ships **no taxonomy of its own** into a repository the toolkit did not write. So
the new subject may not carry this toolkit's `GATE_COMMANDS`, `staged-artifact` or `LIFECYCLE_GATE_*`
vocabulary as a requirement. It reads whatever the **target repository** declares as its gate
commands — in this repository that declaration is `GATE_COMMANDS` — and reports, per declared gate
that runs a test module to certify one artifact, whether that module can narrow to the artifact, and
what it runs when it cannot.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import re,pathlib;t=pathlib.Path('references/tests-review-areas.md').read_text();subj=len(re.findall(r'(?m)^### \d+\.',t));scope=len(re.findall(r'gate[- ]scope',t,re.I))+len(re.findall(r'narrow[^.]{0,40}staged',t,re.I));print({'subjects':subj,'gate_scope_subjects':scope,'control_admission_gate_not_counted':scope==0 and 'admission gate' in t.lower()})"`

`Value at emission`: `{'subjects': 5, 'gate_scope_subjects': 0, 'control_admission_gate_not_counted': True}`
— re-run verbatim at this guide's base commit and unchanged. The proxy is the substring `gate-scope`
/ `narrow…staged` standing for "a declared subject about gate scoping"; the negative control is the
file's existing `## The admission gate` heading, which must not be counted. Note the control's own
shape: it reads `True` only while `gate_scope_subjects` is `0`, so after this card the control cell
is no longer meaningful and the subject count plus the new lens's own tests are what carry the
evidence.

#### What to do

1. Add subject 6 to `references/tests-review-areas.md` in the shape the other five use — the reading,
   the two outputs kept separate, the refusal, and the boundary. Its core rule: **derive the gate set
   from the target repository's own declaration** of what each gate runs, and report per gate whether
   the module it launches can restrict itself to the artifact the gate is about. A hand-written list
   of module names is the answer this subject exists to refuse, and the file should say so.
2. Report two readings separately, never collapsed: (1) the **unnarrowed set** — every declared gate
   whose module runs whole — with the test count each runs; and (2) whether the narrowing mechanism,
   where one exists, is **declared per test** or inferred, since an inferred one silently
   reclassifies.
3. State the refusal explicitly: this lens ships no narrowing mechanism, no scope vocabulary and no
   threshold of its own, and it never proposes deleting a test to make a gate cheaper — that is
   `pragmatic-review`'s subject, exactly as the file's existing three refusals say.
4. Update `tests-review/SKILL.md` where it says "the five subjects" so the count is right, and add
   the new subject to the subject-verdict guidance the same way the other five appear. Change
   **nothing** in the frontmatter `description:` — see the edge cases; the frontmatter must still
   claim no area count.
5. Extend `tests/test_tests_review_contract.py` with a lens for subject 6, in the shape
   `flake_lens_defects` / `lane_lens_defects` already use: one function returning named defects, with
   mutation tests showing each required part is load-bearing. Its live assertion must be **stable
   across `OP-01`'s outcome** — assert that the subject demands a derived reading and refuses a
   listed one, not that this repository currently has N unnarrowed gates. A test asserting today's
   count would be an `OP-01` duplicate and would redden or go vacuous as the six cards land.

#### Scope

- Files: `references/tests-review-areas.md`, `tests-review/SKILL.md`, `tests/test_tests_review_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source `Read how`, re-run verbatim, returns `subjects: 6` and `gate_scope_subjects` greater
      than 0; the reading is recorded in the implementation report together with the note that
      `control_admission_gate_not_counted` is `False` by construction once the subject exists.
- [ ] The new lens's required parts are load-bearing: removing the derivation sentence, the
      unnarrowed-set output, or the refusal each reddens a named test; the mutations are shown, not
      claimed.
- [ ] The subject names no module of this repository and no `LIFECYCLE_GATE_*` or `GATE_COMMANDS`
      identifier as a requirement of a target repository; a grep for those names in the areas file
      returns nothing, or returns only an explicitly-labelled example of this repository's own
      declaration.
- [ ] `tests-review/SKILL.md`'s subject count reads six, and
      `test_the_frontmatter_claims_no_area_count` and
      `test_the_skill_payload_is_under_target_with_no_exemption` are both still green; the skill's new
      byte count is recorded against the 37,000 B target (13,124 B at this base).
- [ ] The frontmatter `description:` is byte-identical to its value at this base, so
      `tests/fixtures/skill-behaviour/routing-briefs.json` needs no re-derivation and is unchanged.
- [ ] `tests/fixtures/skill-behaviour/context-budget.json` is unchanged, and the implementation report
      records why: `tests-review`'s invocation is 68,587 B against the `review` family's recorded
      maximum of 145,643 B (`redo-code-review`), so this card cannot move `measured_max_bytes`; and
      `mandated_delivery_round`'s chain (`impl-guide`, `start-impl`, `impl-verify`, `outcome-review`)
      reads neither file this card edits.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A target repository declaring **no** gates yields `N/A` with the command that found none — a
  declared non-measurement, spelled the way the file's third refusal already requires.
- A repository whose gates run a whole suite by design (no per-artifact gate at all) yields the
  unnarrowed set as empty and a stated reason, not a finding.
- Editing the `description:` frontmatter would change every token's document frequency across the
  30-skill corpus and force a whole re-derivation of `routing-briefs.json`; this card owns that
  fixture only if it touches that line, and it must not.
- Renaming the areas file to `tests-review-areas-NN-NN.md` pulls it into `review_area_families()` and
  imposes contiguity rules it is deliberately outside of; the file keeps its name.
- The `tier`-vocabulary rule in the areas file is live: the new subject must say `lane`/`gate` and
  must not mint a third meaning for `tier`, or `lane_vocabulary_defects` reddens with the line number.

#### Test scenarios

- **Unit:** the subject-6 lens over the shipped areas file returns no defects; over a mutated copy
  with the derivation sentence removed it returns a defect naming the derivation; over a copy whose
  reading is a hand-written module list it returns a defect naming the listed form.
- **Integration:** the whole `tests/test_tests_review_contract.py` module stays green with six
  subjects — the frontmatter still claims no area count, the areas file is still one unsuffixed file,
  and the payload budget still passes with no exemption.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composition is by
file-disjointness and logic — declared ownership, the dependency graph, and the four relations Step
4 names — and never by reasoning tier. All four waves remain inside this guide's initial
`/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify completes one
round, and a dirty exact repair starts the next. Each agent owns its listed files, and no agent line
carries a tier range.

Every wave is composed of single-tier agent lines, so no mixed-bundle line is owed; waves 2 and 3
carry agents of different tiers side by side, which is an agent property and never a wave boundary.
The lane cells are fail-closed: this repository publishes its gate block in `CLAUDE.md` and declares
no `fast` or `wave` lane — `references/gate-depth.md` records that the seeded-defect recall comparison
was run once and no gate point earned a depth below `full` — so every row records the full lane and
the reason. A recorded command stays inert until `start-impl` receives the per-invocation opt-in for
project-supplied execution.

**Relation 4, derived rather than assumed.** No card here writes
`tests/fixtures/skill-behaviour/context-budget.json`, and that was derived by running the readers
that write its values, not by reading the cards' prose: `invocation_bytes('tests-review')` is
68,587 B against the `review` family's recorded maximum 145,643 B (`redo-code-review`), so `IMPL-9`
cannot move `measured_max_bytes`; and `invocation_files()` for each member of
`mandated_delivery_round`'s chain — `impl-guide`, `start-impl`, `impl-verify`, `outcome-review` —
contains neither `tests-review/SKILL.md` nor `references/tests-review-areas.md`, so no card moves
that figure either. The one fixture `IMPL-9` could move is
`tests/fixtures/skill-behaviour/routing-briefs.json`, which is derived from skill `description:`
frontmatter; the card forbids touching that line, which is why it does not own the fixture.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: Shared mechanism** — IMPL-1 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/gate_scope.py` (new), `tests/test_gate_scope.py` (new) — complexity: L — reasoning: high

`IMPL-1` is alone in wave 1 because every module card imports what it creates, and because the
dispatcher's staged-subject binding must stop naming one gate before six more gates need it.

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — every card here imports `tests/gate_scope.py`, which wave 1 creates
- **Agent 2 — Workstream B: Finding reader** — IMPL-2 — files: `tests/test_finding_guard.py` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: Runtime reader** — IMPL-3 — files: `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: high
- **Agent 4 — Workstream D: Falsifiability reader** — IMPL-4 — files: `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: Lightweight reader** — IMPL-5 — files: `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: Goal reader** — IMPL-6 — files: `tests/test_goal_loop_contract.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: Review-cycle reader** — IMPL-7 — files: `tests/test_review_cycle_change_brief_contract.py` — complexity: S — reasoning: economy

Six agents, six disjoint owned files, no shared path and no cross-declaration: an undeclared test
runs in both gates, so no card's partial state can break a sibling's run.

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: a card's test reads a file it does not own — `IMPL-8` loads all seven reader modules that wave 2 rewrites, and `IMPL-9`'s lens reads the same modules and the dispatcher table wave 1 rewrites
- **Agent 8 — Workstream H: Class closure** — IMPL-8 — files: `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 9 — Workstream I: Tests-review gate subject** — IMPL-9 — files: `references/tests-review-areas.md`, `tests-review/SKILL.md`, `tests/test_tests_review_contract.py` — complexity: M — reasoning: high

`IMPL-8` and `IMPL-9` are file-disjoint from each other. `IMPL-8` shares
`tests/test_lifecycle_gate_dispatch.py` with `IMPL-1`, which is why it is a later wave and not a
parallel slot.

### Guide execution wave 4 (sequential; after wave 3) — Integration
- Relation forced by: dependency — the integrated tree is the only place the whole gate block, the four coverage floors and the staged-role dispatcher can be run as the verdict of record
- Verify all changes together: the whole published gate block, the four coverage floors, the lossless
  check, and the staged-role dispatcher on each new artifact by exact path. Record every reader's
  census in one table. No agent's green run on its own worktree replaces the orchestrator's run here.
  The two known-red modules stay red and no baseline is added for them.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 6 | 6 | L | high, standard, economy | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 3 | 2 | 2 | M | standard, high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 sequential | integration | S | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`
- Scope: `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`, `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-02`
- State: `planned`
- Evidence: `8528e24c9442c741b95e441cfbc0e20930bab222` — the base commit this guide is written against, read from `git rev-parse HEAD`; every SHA here resolves under `git cat-file -e`. Both source readings were re-run verbatim at that commit and returned their recorded values. The `medium` filter excludes no row of the source. The subject-recurrence gate fired at three prior cycles and is answered by the operator's own source report and its `Next:` line, recorded above. `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract` are red at this base over immutable artifacts; their disposition is the operator decision the previous round reserved, and no card here widens or creates a baseline for either, nor edits them. No card makes a wall-clock claim: the same unchanged reader measured 292.3 s, 158.8 s, 101.5 s and 111.5 s across four dispatcher runs on this host.
- Next: `/start-impl docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`
