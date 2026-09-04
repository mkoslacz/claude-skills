*plumbrule v12.0.1*

# Implementation guide — three guards that pass without checking what they were written to check

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md`
**Generated:** 2026-09-04 06:15:00 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `788b8ca6fa05dfdb9489f61616f3494c32842907`

## What this guide carries

Three cards over the three `OP` rows of one source report: `OP-01` (`critical`), `OP-02` (`high`)
and `OP-03` (`medium`). The `medium` filter excludes nothing here — every row in the source clears
it — so no finding stays open for want of a card.

All three source readings were re-run verbatim at this guide's base commit before it was written,
and all three return the values the report recorded. Each card's `#### Reading at guide time` copies
the source cell and its `Value at emission` verbatim.

### `OP-01` is planned first, alone, and it is the whole of wave 1

`OP-01` is not merely the most severe row; it is the one that damages every artifact written while
it stands. A lifecycle report currently passes its own staged-role gate, is committed, and only a
later whole-tree run can see the corpus defects it carries — by which time the file is immutable and
the only escape is to supersede it. Three artifacts were damaged that way in one night. Every report
this round itself writes — the implementation report, the verification report — is exposed to the
same defect until `IMPL-1` lands, so `IMPL-1` runs before any other card in this guide writes
anything.

### The answer `OP-01` must not receive

`IMPL-15` of `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md` bought 261 s → 123 s of
gate time by taking the corpus sweeps off the staged-role gate, and that prize is kept. Re-running
all 66 `whole-tree` tests whole against the staged gate reintroduces exactly the cost `IMPL-15`
correctly removed, and is planned here as the **wrong answer**. It is also immediately
self-defeating: 14 of those corpus failures are live at this base over three immutable reports, so a
staged gate sweeping the whole corpus would refuse every artifact this round produces, including its
own implementation report. The fix is that the corpus rules run in the staged gate **restricted to
the staged artifact** — same rules, one subject.

### Known-red at this base, and not this guide's work

`tests.test_report_content_contract` (14 corpus failures whose subjects are three immutable reports)
and `tests.test_gate_reader_scope_contract` (15 defects in an immutable guide) are red at
`788b8ca6fa05dfdb9489f61616f3494c32842907`. Their disposition is the operator decision the source
Handoff explicitly reserves — a pre-rule baseline, superseding the artifacts, or leaving the gate
red. **No card here may widen or create a baseline for either**, and no card closes them.

## Cycle count before planning `OP-01` (Step 1.7 gate, and how it was answered)

`OP-01`'s subject — what the staged-role gate actually runs for a staged artifact — has consumed two
prior cycles under two other identities:

- `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-01`/`#OP-02`: memoised the
  corpus history walk and recorded why the three passes stay (`e8beaf8`, `79914bd`). It emitted a
  fresh finding about the subject afterwards — the gate was still running whole modules.
- `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01` → `IMPL-15`:
  split the module by declared class, so the staged gate runs 192 of 258 tests (`e8beaf8`..`de1c060`
  lineage, `IMPL-15` in the v6 guide). It emitted this round's `OP-01` afterwards.

That is the second arm of Step 1.7 — two prior cycles that each emitted a fresh finding about the
subject — so the gate fires and is stated here rather than passed silently. The third arm does not
fire: both cycles changed `tools/lifecycle_gate_dispatch.py` and `tests/test_report_content_contract.py`,
which are tool and test paths, not this lineage's own reports. **Answered by the operator in the
invoking instruction**, which directs that `OP-01` be planned first, alone, in the exact shape above,
and names the wrong answer to refuse. The accumulated cost is two rounds of gate-shape work; what the
count is evidence of is that the *shape* of this gate has not converged, not that the work does not
matter — the third cycle is authorised, not assumed.

`OP-02`'s subject (proxy readings in expected effects) and `OP-03`'s subject (the wave-relation
derivation) each have one prior cycle — `IMPL-12`/`IMPL-14` and `IMPL-1` of the v6 guide
respectively — and neither reaches an arm of the gate.

## The wave axis used here

Composition is by **file-disjointness AND logic**, per
`docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-01` and this toolkit's Step 4.
One derived relation and one declared dependency order the three cards; nothing is packed on the
assumption that disjoint owned paths are enough.

- `IMPL-3` → `IMPL-2` is **a card's test reads a file it does not own**:
  `tests/test_falsifiable_card_contract.py` reads `impl-guide/SKILL.md`'s card template
  (`template_block("impl-guide", "card")`, and again through the shared heading set), and `IMPL-3`
  rewrites that file. `IMPL-2` also declares `impl-guide/SKILL.md` conservatively, because its rule
  may need one sentence in the card template — plain file ownership then points the same way.
- `IMPL-1` → everything is a **dependency**: the staged-role gate that admits this round's own
  reports is the artifact `IMPL-1` repairs, and every later card's evidence is committed through it.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Staged-subject narrowing seam for corpus sweeps | IMPL-1 | `tests/test_report_content_contract.py` | IMPL-1, every future corpus sweep |
| Declared proxy reading plus its negative control | IMPL-2 | `references/review-lifecycle.md` | every future `## Expected effects` row |

---

### IMPL-1: Run the corpus rules in the staged gate, restricted to the staged artifact

**Source:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — Staged gate scope
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 2498 tests in 244.7s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured by the orchestrating session on an otherwise idle host during the 2026-09-04 round at `721da591839cc869096911865b45c9a56ec0c7fd`. `git diff --name-only 721da59..788b8ca` returns only `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md`, so the figure holds at this guide's base `788b8ca6fa05dfdb9489f61616f3494c32842907`. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

`IMPL-15` split `tests/test_report_content_contract.py` by a declaration each test carries on itself,
and pointed the staged-role gate at the per-artifact class through
`GATE_COMMANDS[GateId.REPORT_READER]`'s frozen `env`. Measured at this base: **192 tests declare
`staged-artifact`, 66 declare `whole-tree`, 0 declare both, 0 declare nothing.** The corpus sweeps —
the checks that read a report *as a member of the committed corpus* — are in the second class, and
that class runs only in the whole-tree gate, which an integrator runs before the report exists. So a
newly staged report is never checked against the rules that apply to it, and the module's own
`tracked_report_corpus` docstring already says the interesting part: a report staged but not yet
committed is post-rule and in scope — "the one moment the defect is still cheap to fix" — a moment
the staged gate currently never takes.

The consequence was measured, not inferred: in one night the merged-review-v6 implementation report
contributed 8 corpus failures, its verification report 4, and a superseded repair report 2. All
three are immutable; the third had its edit correctly refused by the immutability guard and had to
be superseded, and the superseded file stays tracked and fails forever.

The seams needed already exist and should be reused rather than rebuilt: `narrow_to_unsettled` is
the module's existing pure narrowing seam (subjects in, subjects out, membership by exact record),
`tracked_report_corpus` is the one derivation every sweep consumes, and `commands_for_gate_ids` is
the single place where per-invocation identity is bound into an otherwise frozen, toolkit-owned
command table.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import sys,unittest,importlib;sys.path.insert(0,'.');m=importlib.import_module('tests.test_report_content_contract');ldr=unittest.TestLoader();w=lambda s:[x for t in s for x in (w(t) if isinstance(t,unittest.TestSuite) else [t])];ts=w(ldr.loadTestsFromModule(m));from collections import Counter;c=Counter(tuple(sorted(m.declared_gate_scopes(t))) for t in ts);print({'staged_only':c[('staged-artifact',)],'whole_tree_only':c[('whole-tree',)],'both':c[('staged-artifact','whole-tree')],'undeclared':c[()]})"`

`Value at emission`: `{'staged_only': 192, 'whole_tree_only': 66, 'both': 0, 'undeclared': 0}` —
re-run verbatim at this guide's base commit and unchanged.

#### What to do

1. Separate the 66 `whole-tree` tests into the two kinds the module's own comment already names:
   **corpus sweeps**, whose subject is a set of report paths, and **reader-mutation controls**, whose
   subject is the reader itself. Only the first kind has a subject that can be restricted; the second
   stays `whole-tree` and is not touched.
2. Give the corpus sweeps a **third declared class** rather than a dual declaration, so the module's
   existing exactly-one-class rule stays intact and its census stays readable. The class means: the
   whole corpus in the whole-tree gate, and the staged subject alone in the staged gate. Keep the
   declaration on the test and never infer it from the body — the memoisation that silently
   reclassified 17 tests is the recorded reason.
3. Add the narrowing as a pure seam beside `narrow_to_unsettled`, so both directions are testable
   without a fixture repository. Membership by exact record, never by prefix. `tracked_report_corpus`
   applies it only when a staged subject is bound and otherwise returns exactly what it returns
   today.
4. Bind the staged path set into `REPORT_READER`'s frozen `env` at the seam where
   `commands_for_gate_ids` already substitutes `_TARGET_ROOT` into `argv`. The value is the
   dispatcher's own validated `--path` set — which already refuses foreign, untracked and unstaged
   paths before any subprocess — and never a caller-supplied environment. Note where you make the
   binding that `_argv_sha256` digests `argv` only, so the executed-gate transcript is unchanged
   unless you deliberately extend it.
5. Fail closed in every direction: no subject bound, an unreadable subject, or a subject the sweep's
   own class cannot speak about runs the sweep whole or skips it with a worded reason naming the path
   and the class. An empty narrowed subject set is never a silent green.
6. Keep the vocabulary sync in `tests/test_lifecycle_gate_dispatch.py` — the tool holds literals, the
   reader owns the names, one test reconciles them. Extend that reconciliation to the new selector
   instead of adding a second copy of the vocabulary.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_report_content_contract.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A fixture repository staging a report that violates one corpus rule makes the staged-role
      dispatcher exit non-zero, naming the violated rule and the staged path; with the violation
      removed the same dispatch exits 0.
- [ ] The same violation in an **already committed** report of that fixture does not fail the staged
      gate, so the staged gate stays a statement about the artifact being staged.
- [ ] The source `Read how`, re-run verbatim after the change, is recorded in the implementation
      report together with the module's total test count. Its four numbers no longer sum to that
      total, and the difference is exactly the corpus sweeps now carrying the third declaration;
      `undeclared` is still `0`.
- [ ] Cost is recorded, not asserted: run `LIFECYCLE_GATE_SCOPE`-selected
      `python3 -m unittest tests.test_report_content_contract` with one staged report bound, and
      record the wall clock and the number of report subjects each narrowed sweep actually read. The
      subject count per sweep is at most the staged set and never the 229-report corpus; the wall
      clock stays in the same order as today's 192-test selection (18.2 s at `c466267`, the module's
      own recorded figure) rather than the whole-module figure (151.4 s at the same commit).
- [ ] No baseline is created or widened for `tests.test_report_content_contract`'s 14 corpus failures
      or for `tests/test_gate_reader_scope_contract.py`; neither module's known-red subjects are
      edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- With no subject bound, `tracked_report_corpus` returns the same subject list it returns today, so
  the whole-tree gate loses nothing.
- A staged artifact outside a sweep's subject class makes that sweep skip with a message naming the
  path and the class, instead of passing over an empty set.
- An environment variable naming a path the dispatcher did not validate is refused rather than
  obeyed; the gate's subject comes from the dispatcher's own validated `--path` set.
- Two staged reports in one dispatch bind both, and each narrowed sweep reads exactly those two.
- A path that is a string prefix of a staged subject (`…/a.md.bak` against `…/a.md`) is not narrowed
  in.

#### Test scenarios

- **Unit:** the narrowing seam given `[("docs/impl-guides/a.md", "…"), ("docs/impl-guides/a.md.bak", "…")]`
  and the subject `{"docs/impl-guides/a.md"}` returns exactly the first pair; given `None` it returns
  its input unchanged; given a subject naming nothing in the list it returns a value the caller turns
  into a worded skip, never an empty green sweep.
- **Integration:** in a fixture repository, staging a report carrying a known corpus-rule violation
  makes `tools/lifecycle_gate_dispatch.py --path <report> --execute` exit non-zero and name the rule;
  reverting the violation makes the same command exit 0; the identical violation committed to that
  fixture's HEAD leaves the staged dispatch green.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3

---

### IMPL-3: Derive the wave relation from what a card's tests and DoD actually touch

**Source:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — Wave-relation derivation
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2498 tests in 244.7s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured by the orchestrating session on an otherwise idle host during the 2026-09-04 round at `721da591839cc869096911865b45c9a56ec0c7fd`, and holding at this guide's base `788b8ca6fa05dfdb9489f61616f3494c32842907` (`git diff --name-only 721da59..788b8ca` returns only the source report). The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

Step 4 tells a planner to derive the three relations "from what a card already declares — its
`- Files:` list, its Definition of Done, and its `#### Test scenarios`", and never says the
declaration may be incomplete. Measured this round: `IMPL-45` and `IMPL-61` of
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` both wrote
`tests/fixtures/skill-behaviour/context-budget.json`, which **neither card names anywhere** — not in
`- Files:`, not in its DoD, not in its scenarios. They were packed into the same wave as disjoint,
collided on cherry-pick with two recordings of the same measurement (`607910/303436` against
`608266/303792`), and the integrated tree's true value was a third (`608002/303528`); `ce70355`
repaired it, exactly as `bd6263d` had to in the round before.

The reason neither card named the file is worth reading before writing the fix: both edit a
`SKILL.md` on a mandatory invocation path, and the context-budget fixture records that family's
measured maximum, so *either* card's byte change forces a write to a fixture neither author had any
reason to mention. The missing derivation is therefore not "read the card harder" — it is that the
repository binds files to files, and a planner must read that binding, not only the card's prose.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import re,pathlib;t=pathlib.Path('impl-guide/SKILL.md').read_text();s=t.split('### Step 4:')[1].split('### Step 5:')[0];f=lambda p:len(re.findall(p,s,re.I));print({'declares_files_line':f(r'- Files:')+f(r'declared file'),'tests_actually_touch':f(r'test[^.]{0,60}actually touch')+f(r'beyond its declared')})"`

`Value at emission`: `{'declares_files_line': 2, 'tests_actually_touch': 0}` — re-run verbatim at
this guide's base commit and unchanged.

#### What to do

1. In `impl-guide/SKILL.md` Step 4, extend the derivation: a card's scheduling surface is the paths
   its own text names **plus** the paths this repository's tests and fixtures bind to them — a
   recorded measurement, fixture, or baseline whose value the card's edit forces to move belongs to
   that card even when no author would think to name it. Keep the existing fail-closed sentence
   governing whatever remains underivable.
2. Extend `step_four_relation_reading` in `tests/test_runtime_execution_contract.py` with a key for
   the new clause, and pin the new sentence load-bearing the way `STEP_FOUR_EXTENDS_SENTENCE` and
   `STEP_FOUR_FAIL_CLOSED_SENTENCE` already are: removing it must drive the new key to zero.
3. Spend bytes carefully — prefer rewriting existing sentences to adding a paragraph. `impl-guide`
   is at 35,765 B against `TARGET_BYTES` 37,000, so there are 1,235 B of headroom and no waiver.

#### Scope

- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source `Read how`, re-run verbatim, returns `tests_actually_touch` greater than 0 with
      `declares_files_line` still greater than 0; the reading is recorded in the implementation
      report.
- [ ] Deleting the newly added sentence from `impl-guide/SKILL.md` drives the new key in
      `step_four_relation_reading` to zero and reddens a named test; the mutation is shown, not
      claimed.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and the report records `impl-guide`'s new byte
      count against the 37,000 B target (35,765 B at this base).
- [ ] The worked replay is recorded: applied to `IMPL-45` and `IMPL-61` of
      `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, the new derivation names
      `tests/fixtures/skill-behaviour/context-budget.json` as a shared owned path, and the
      implementation report states which clause names it.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A card that names every path it writes is unaffected: the new clause adds paths, and never removes
  one a card declared.
- A pair whose shared path is derivable only through a fixture binding takes an ordered wave or one
  agent, not a concurrent slot.
- A pair that remains underivable after both readings still shares an agent or takes an ordered wave,
  so the fail-closed rule is narrowed by nothing.
- The added text leaves `impl-guide/SKILL.md` under 37,000 B, so the payload gate stays green without
  a new exemption.

#### Test scenarios

- **Unit:** `step_four_relation_reading` over the shipped `impl-guide/SKILL.md` returns a non-zero
  value for the new key, and returns zero for it when the new sentence is removed from the text
  passed in.
- **Integration:** the Step 4 section still satisfies every existing `WaveAxisRelationTests`
  assertion — the three relation keys, the same-agent sentence, and the fail-closed sentence are all
  still load-bearing after the edit.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-2

---

### IMPL-2: A proxy reading declares itself and carries a negative control

**Source:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-02`
**Severity/Priority:** high
**Workstream:** C — Expected-effect admissibility
**Wave:** 3
**Reasoning tier:** high
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2498 tests in 244.7s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured by the orchestrating session on an otherwise idle host during the 2026-09-04 round at `721da591839cc869096911865b45c9a56ec0c7fd`, and holding at this guide's base `788b8ca6fa05dfdb9489f61616f3494c32842907` (`git diff --name-only 721da59..788b8ca` returns only the source report). The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

`references/review-lifecycle.md`'s `## Expected effects` section already demands a great deal of a
row: four mandatory cells, four inadmissible shapes, and an author who **executes** the `Read how`
before commit and shows it discriminates. What it does not demand is that a reading which reaches its
observable through a **substring, regex, first-occurrence or ordinal proxy** say so, or prove it
excludes what it must exclude. Four instances were measured in a single round: a classifier keyed on
`'corpus' in body` that a memoisation silently moved 17 tests across; a recipe that replaced the
*first* `proceed` in a file rather than the recovery block it meant, and passed for the wrong reason
from its own base; a control counting a possessive **mention** of `GATE_COMMANDS` as a documented
invocation; and a control counting a retrospection skill that only *reads* launch evidence as a file
that instructs a launch. Three of the four were moved by sibling cards of the finding's own guide,
and three repair agents spent full rounds proving their bullets unmeetable and correctly changed
nothing.

The four cited instances are evidence here, not work: `…-1405#OP-01`, `…-2044#IV-23`, `…-1818#IMPL-74`
and `…-1818#IMPL-75` live in immutable reports and are not repaired by this card.

#### Reading at guide time

`Read how` (copied from the source report, run from the repository root):

`python3 -c "import re,pathlib;t=pathlib.Path('references/review-lifecycle.md').read_text();f=lambda p:len(re.findall(p,t,re.I));print({'negative_control':f('negative control'),'proxy_declared':f(r'substring[^.]{0,80}proxy')+f(r'proxy[^.]{0,80}declare'),'must_not_match':f(r'must not match')})"`

`Value at emission`: `{'negative_control': 0, 'proxy_declared': 0, 'must_not_match': 0}` — re-run
verbatim at this guide's base commit and unchanged.

#### What to do

1. Add the rule to `## Expected effects` in `references/review-lifecycle.md`, beside the existing
   inadmissible-shapes bullet and the "executes it and shows it discriminates" bullet: a `Read how`
   that reaches its observable through a substring, regex, first-occurrence or ordinal proxy declares
   that it is one, and carries a **negative control** — a named input the reading must not match —
   executed at emission with its result. Keep it in the same voice and the same list; this is a fifth
   admissibility condition, not a new section.
2. Make the rule falsifiable in `tests/test_falsifiable_card_contract.py`, which already reads this
   section and already pins several of its sentences. A row that declares a proxy and names no
   negative control is a defect the reader names; an exact structural reading (parsing the table,
   running the suite) needs neither declaration nor control, and the rule must say so or the reader
   will start refusing legitimate rows.
3. Apply it prospectively. If the new reader sweeps tracked reports, give it a post-rule boundary of
   the kind `tests/test_report_content_contract.py` already uses; a rule applied to the immutable
   corpus would redden reports nobody can edit — including this guide's own source.
4. Do not let the new reader be the defect it forbids: read the parsed `## Expected effects` table
   rather than the whole file, or declare the proxy and carry a negative control for it.
5. `impl-guide/SKILL.md` is declared in scope because the rule may need one sentence in the card
   template. If you edit it, `python3 tools/skill_payload_budget.py` must still exit 0 — there are
   1,235 B of headroom at this base and `IMPL-3` spends some of them first.

#### Scope

- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`, `impl-guide/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source `Read how`, re-run verbatim, returns a non-zero `negative_control` and a non-zero
      value for at least one proxy key; the reading is recorded in the implementation report.
- [ ] Removing the new rule sentence from `references/review-lifecycle.md` reddens a named test in
      `tests/test_falsifiable_card_contract.py`; the mutation and the test name are recorded.
- [ ] A synthetic row whose `Read how` counts a substring and declares nothing yields exactly one
      defect naming that row; the same row carrying the declaration and an executed negative control
      yields none.
- [ ] No committed report is reddened by the new rule: the implementation report names the boundary
      or scoping that keeps the pre-rule corpus out, and the whole-tree run shows no new failure in
      any module that reads tracked reports.
- [ ] `references/review-lifecycle.md` grows by less than its tightest live context-budget headroom,
      19,278 B in the `experience` family, read with the derivation `CLAUDE.md` publishes; the figure
      before and after is recorded. If `impl-guide/SKILL.md` is edited,
      `python3 tools/skill_payload_budget.py` exits 0 and its byte count is recorded.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A `Read how` that parses a table, runs a named suite, or reads a structured field needs no proxy
  declaration and no negative control, and the rule text says so.
- A row declaring a proxy without a negative control is inadmissible, and the reader names the row
  rather than the report.
- A negative control the reading *does* match is a defect of the row at emission, not a warning.
- The rule reaches no report committed before it landed.
- The new reader's own reading is either structural or declares its proxy, so it cannot be the class
  of defect it exists to catch.

#### Test scenarios

- **Unit:** a synthetic `## Expected effects` table with one substring-proxy row and one structural
  row yields exactly one defect, naming the proxy row; adding the declaration and the executed
  negative control to that row yields no defect.
- **Integration:** the shipped `references/review-lifecycle.md` yields no defect under the new
  reader, while the same text with the new rule sentence removed reddens the pinning test; the
  committed report corpus yields no new failure.

#### Dependencies

- Blocked by: IMPL-1, IMPL-3
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composition is by
file-disjointness and logic — declared ownership, the dependency graph, and the three relations Step
4 names — and never by reasoning tier. All three waves remain inside this guide's initial
`/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify completes one
round, and a dirty exact repair starts the next. Each agent owns its listed files, and no agent line
carries a tier range.

Every wave is single-tier, so no mixed-bundle line is owed. The lane cells are fail-closed: this
repository publishes its gate block in `CLAUDE.md` and declares no `fast` or `wave` lane —
`references/gate-depth.md` records that the seeded-defect recall comparison was run once and no gate
point earned a depth below `full` — so every row records the full lane and the reason. A recorded
command stays inert until `start-impl` receives the per-invocation opt-in for project-supplied
execution.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Staged gate scope** — IMPL-1 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_report_content_contract.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: L — reasoning: high

`IMPL-1` is alone in wave 1 by operator direction and by consequence: until it lands, every report
this round writes passes a gate that cannot see the corpus defects it carries, and becomes immutable
carrying them.

### Guide execution wave 2 (after wave 1)
- Relation forced by: dependency — the staged-role gate `IMPL-1` repairs is the gate every later card's own evidence is committed through
- **Agent 2 — Workstream B: Wave-relation derivation** — IMPL-3 — files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: high

### Guide execution wave 3 (after wave 2)
- Relation forced by: a card's test reads a file it does not own — `tests/test_falsifiable_card_contract.py` reads `impl-guide/SKILL.md`'s card template, which `IMPL-3` rewrites; `IMPL-2` also declares that file conservatively, so plain file ownership points the same way
- **Agent 3 — Workstream C: Expected-effect admissibility** — IMPL-2 — files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`, `impl-guide/SKILL.md` — complexity: M — reasoning: high

### Guide execution wave 4 (sequential; after wave 3) — Integration
- Relation forced by: dependency — the integrated tree is the only place the whole gate block, the four coverage floors and the staged-role dispatcher can be run as the verdict of record
- Verify all changes together: the whole published gate block, the four coverage floors, the lossless
  check, and the staged-role dispatcher on each new artifact by exact path. No agent's green run on
  its own worktree replaces the orchestrator's run here. The two known-red modules stay red and no
  baseline is added for them.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 sequential | integration | S | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md`
- Scope: `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01`, `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-02`, `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-03`
- State: `planned`
- Evidence: `788b8ca6fa05dfdb9489f61616f3494c32842907` — the base commit this guide is written against, read from `git rev-parse HEAD`; every SHA here resolves under `git cat-file -e`. All three source readings were re-run verbatim at that commit and returned their recorded values. The `medium` filter excludes no row of the source. `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract` are red at this base over immutable artifacts; their disposition is the operator decision the source Handoff reserves, and no card here widens or creates a baseline for either.
- Next: `/start-impl docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md`
