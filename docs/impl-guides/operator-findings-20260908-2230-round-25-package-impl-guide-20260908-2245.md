*plumbrule v14.0.0*

# Implementation Guide — the round-25 package

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
**Generated:** 2026-09-08 22:45:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`

## Triage notes

Twelve cards, one for each of the source report's twelve findings. Nothing is left uncarded: the report's own floor is `medium`, every finding is at it, and every one has a card. This paragraph exists because round 23's guide dropped `#OP-04` without naming it and its own count concealed the drop — which is this round's `IMPL-5`.

**Deliberately not carded here, and named so the absence is not read as completion.** The 21 skills the artifact-root migration leaves out are owed and `IMPL-11` says so in its own text: this card delivers the boundary and the two skills that instruct a save, and the remaining skills are the next round's. `F-75` and `F-94` are `DELIVERED` and unverified; both re-verify beside this guide rather than as cards. `D3-A`'s re-measurement of round 12's six partial cards runs on their own original guide, not here.

**Convergence.** One subject reaches an attempted cycle. The `docs/plumbrule/` migration was carded as round 23's `IMPL-7`, executed, and recorded `blocked` — one attempted cycle, so `attempted=1`. Earlier rounds delivered its reader half and closed their own findings, which makes them converged cycles counted zero. The gate fires at three attempted cycles, or at two each ending in a fresh finding about the subject; it does not fire, and `IMPL-11` proceeds. The status-display subject is at `attempted=1` likewise — round 24's repair delivered its mechanism and `IMPL-12` finishes the row selection, a different defect of the same file.

**Paperwork spinning.** Not triggered: rounds 23 and 24 both changed tools and tests, and this guide changes eight tool or test modules.

### IMPL-1: The admission precondition is instructed and executed by nothing

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — delegation launch
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_codex_wave.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`F-96`, `F-103` and `F-116` are one class across three rounds, and `IV-06` measured it: the precondition is named in two skills' prose and referenced outside its own module by exactly one file, its own test. `F-116` cost a complete verification pass — 301,717 tokens, eleven gates, eight card readings, ten probes — that returned eight `not checked` rows because a capture was taken and never re-collected.

#### Reading at guide time

`python3 -c "import pathlib;w=pathlib.Path('tools/wave_driver.py').read_text();c=pathlib.Path('tools/codex_wave.py').read_text();print({'wave_driver_runs_the_check':'admission_breaches' in w or '--admission-collection' in w,'codex_wave_runs_the_check':'admission_breaches' in c or '--admission-collection' in c})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'wave_driver_runs_the_check': False, 'codex_wave_runs_the_check': False}``

#### What to do

1. MAKE the check a step a delegation cannot skip. The launching tool runs the admission precondition itself against the head it is about to launch above, and refuses to launch when it fails.
2. Decide by reading which tool actually owns the launch. `tools/codex_wave.py` is the live delegated launcher; `tools/wave_driver.py` names the precondition only in a comment. State which you chose and why.
3. A launch with no admission collection to check is not a failure — a probe or a read-only question needs none. Refuse only when a collection is named and stale, and say which case you are in.

#### Scope

- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_codex_wave.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the launching tool running the check rather than naming it
- [ ] A stale collection refuses the launch, demonstrated on a real repository rather than asserted
- [ ] A launch that names no collection still proceeds
- [ ] Existing tests pass; new tests cover both directions

#### Edge cases

- A read-only probe launch must not be blocked by an absent collection
- The refusal must name the stale path, as `launch_preconditions` already does

#### Test scenarios

- **Unit:** a stale collection makes the launcher exit non-zero before spawning anything
- **Integration:** a fresh collection launches normally

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-2: The wave-gate field's reader has never read a report

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** B — report readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_worker_terminal_record.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`wave_gate_record_defects` is correct and refuses a missing field; every one of its call sites passes a hand-built string and the module never opens a `docs/impl-guides/` path. Of the 35 implementation reports added after the rule commit `02e008e`, 12 carry no such field — one of them round 23's own, which passed a five-gate staged dispatch while its wave gate in fact exited 0 (`IV-01`, `F-114`).

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tests/test_worker_terminal_record.py').read_text();print({'live_report_sweep_symbol':'live_wave_gate_field_sweep' in t,'ceiling_mapping':'wave_gate_field' in pathlib.Path('tests/fixtures/runtime-execution/guide-plan-defect-baseline.json').read_text()})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'live_report_sweep_symbol': False, 'ceiling_mapping': False}``

#### What to do

1. POINT the existing reader at the live corpus: committed implementation reports plus any staged as new, the composed scope the guide-plan sweep already uses.
2. Hold the 12 known-defective reports as a per-report ceiling in the separate mapping of `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, the shape this repository already uses. A staged-new report has no adding commit and so has an empty ceiling.
3. Do not widen or weaken `wave_gate_record_defects` itself; its refusal classes are already right.

#### Scope

- Files: `tests/test_worker_terminal_record.py`, `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the reader reading live reports and a ceiling mapping existing
- [ ] A new report with no wave-gate field is refused; the 12 committed ones are not
- [ ] Existing tests pass; new tests cover both directions

#### Edge cases

- A report predating the rule commit must stay out of scope
- A staged-new report must have an empty ceiling, never a baseline key

#### Test scenarios

- **Unit:** a synthetic staged report with no field is refused
- **Integration:** the live sweep is clean at HEAD

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-3: One run, two wall clocks, and no reader compares them

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** B — report readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_report_content_contract.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`**Final tests:**` is parsed by a reader; the `## Handoff` `Evidence:` line is not, and nothing checks they agree. Five of the 35 post-rule reports disagree on the wall clock for a single attributed run, round 23's own among them (`240.4s` against `283.7s`). Round 10's `IV-04` asked for this reader and it was never built; `IV-07` asks again.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tests/test_report_content_contract.py').read_text();print({'figure_agreement_symbol':'whole_tree_figure_agreement_errors' in t})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'figure_agreement_symbol': False}``

#### What to do

1. ADD one reader that compares the whole-tree count, wall clock and module count between `**Final tests:**` and the `## Handoff` `Evidence:` line of a produced report, and refuses a disagreement.
2. Make it prospective, the way `tests/test_report_content_contract.py`'s other readers already are — the five committed offenders are immutable and must not be swept.
3. A report that states a figure in one place and not the other is not a disagreement; only two present and different figures are.

#### Scope

- Files: `tests/test_report_content_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the comparison exists
- [ ] Two different figures for one run are refused; one figure, or none, is not
- [ ] Existing tests pass; new tests cover all three cases

#### Edge cases

- A verification report carries no `Final tests:` line and must not be swept
- The five committed offenders must stay untouched

#### Test scenarios

- **Unit:** a synthetic report with 240.4s and 283.7s is refused
- **Integration:** the live prospective sweep is clean at HEAD

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-4: A card's reading can measure only files the card does not own

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** C — guide readers
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_runtime_execution_contract.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

Round 23's `IMPL-1` measured five files, none in its own `Scope` section; its key first moved at `6d9db92`, a sibling's commit, and the report recorded that movement as its evidence. Measured over that guide, **3 of its 8 cards** have a reading disjoint from their own scope. `IV-02`, and the `CLAUDE.md` sibling-card hazard live.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'reading_scope_reader_exists':'reading_at_guide_time' in t and 'scope' in t.lower()})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'reading_scope_reader_exists': False}``

#### What to do

1. ADD a guide reader over the composed staged-plus-committed scope that refuses a card whose `Reading at guide time` section names no path from its own `Scope` section.
2. Prospective: the committed guides carrying this defect are immutable. Bind new material only, the way the post-rule readers already do.
3. A card whose scope is a directory boundary rather than exact paths must still be readable — decide what naming means for a trailing-slash entry and say so.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the reader exists
- [ ] A card whose reading names an owned path passes; one whose reading names none is refused
- [ ] Existing tests pass; new tests cover both directions

#### Edge cases

- A measure-only card with no owned code path must not be trapped by this rule
- A trailing-slash scope entry needs a stated meaning

#### Test scenarios

- **Unit:** two synthetic cards differing only in whether the reading names an owned path
- **Integration:** the reader runs over the live composed scope without sweeping immutable guides

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-5: A guide can drop a finding at its own floor, or claim a closure its cards do not carry

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** C — guide readers
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_report_content_contract_2.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

Round 23's guide neither carded `#OP-04` — `medium`, its own floor — nor named it in the paragraph written so an absence is not read as completion, and its triage count said six where five were carded. Separately its prose said two carry-forward refs were closed by `IMPL-4` and `IMPL-5` while neither card's `**Source:**` carried them, so the checker could not see the closure and both stay `unplanned` with the work verified. `IV-08`, `IV-09`.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tests/test_report_content_contract_2.py').read_text();print({'floor_coverage_symbol':'guide_floor_coverage_errors' in t,'prose_closure_symbol':'guide_prose_closure_errors' in t})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'floor_coverage_symbol': False, 'prose_closure_symbol': False}``

#### What to do

1. ADD a reader that derives, per report a guide names as `**Source:**`, the open findings at or above the guide's own severity floor, and refuses a ref that is neither carded nor named in the deliberate-omission paragraph.
2. ADD a second reader that refuses a guide whose prose names a ref as closed by a card whose `**Source:**` line omits it.
3. Both prospective. State how the floor is read from the guide, not guessed.

#### Scope

- Files: `tests/test_report_content_contract_2.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows both readers exist
- [ ] A guide omitting a floor-level finding without naming it is refused; one that names it in the omission paragraph is not
- [ ] A guide whose prose claims a closure its card does not carry is refused
- [ ] Existing tests pass; new tests cover each direction

#### Edge cases

- A finding below the floor must not be demanded
- A guide with no deliberate-omission paragraph and no omission must still pass

#### Test scenarios

- **Unit:** synthetic guides for each of the four directions
- **Integration:** the live prospective sweep is clean

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-6: The prose-presence reader is blind to the shape its own card's test uses

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** D — prose-presence reader
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_lightweight_contract.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

The reader recognises a prose-presence assertion only when the needle is a string literal at the call site. Round 23's own new `prose-contract` test is written as a loop over a literal tuple, so the reader could not have classified the assertion of the round that introduced it. `IV-03`; the verb-blindness family `F-87`, `F-90`, `F-92`, `F-93`, `F-109`.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_lightweight_contract import prose_presence_assertion_defects as f;h='import pathlib, unittest'+chr(10)+'class T(unittest.TestCase):'+chr(10)+'    def test_x(self):'+chr(10)+'        lifecycle = pathlib.Path('+chr(39)+'references/review-lifecycle.md'+chr(39)+').read_text()'+chr(10);b='import pathlib, unittest'+chr(10)+'class T(unittest.TestCase):'+chr(10)+'    pass'+chr(10);lit=h+'        self.assertIn('+chr(39)+'the rule is stated'+chr(39)+', lifecycle)'+chr(10);lo=h+'        for p in ('+chr(39)+'the rule is stated'+chr(39)+',):'+chr(10)+'            self.assertIn(p, lifecycle)'+chr(10);print({'literal_needle_defects':len(f('tests/t.py',lit,b)),'loop_over_literal_tuple_defects':len(f('tests/t.py',lo,b))})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'literal_needle_defects': 1, 'loop_over_literal_tuple_defects': 0}``

#### What to do

1. RESOLVE a loop target bound to a tuple or list of string constants in the same function body and treat each element as a needle.
2. Keep the current behaviour for a target the reader cannot resolve statically — a name bound elsewhere is not a needle it may invent.
3. Assert both directions: the loop form refused when undeclared, and an unresolvable target left alone.

#### Scope

- Files: `tests/test_lightweight_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows both shapes read 1
- [ ] An unresolvable loop target is still ignored
- [ ] Existing tests pass; new tests cover both directions

#### Edge cases

- A loop over a non-constant sequence must not be guessed at
- A comprehension is the same shape and should behave the same way

#### Test scenarios

- **Unit:** the two sources of the reading, plus an unresolvable-target control
- **Integration:** the live post-rule assertion sweep stays clean

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-7: A control set claimed in a commit message and held by no test

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** E — pinned-literal reader
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_falsifiable_card_contract.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`d425258` records that the repaired reader *holds a four-case control set* and adds **0** assertion lines, so nothing reddens if the repair regresses. The same message records a measured false negative — a pin missed when the retention word precedes the literal — still unrepaired. `IV-05`.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import _literals_ordered_unchanged as f;print({'retention_after_the_literal':sorted(f('Keep the literal '+chr(96)+'alpha.md'+chr(96)+' unchanged.')),'retention_before_the_literal':sorted(f('Leave unchanged the literal '+chr(96)+'beta.md'+chr(96)+'.'))})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'retention_after_the_literal': ['alpha.md'], 'retention_before_the_literal': []}``

#### What to do

1. ENCODE the four control cases as four assertions: two true positives still flagged, the false positive gone, the no-retention control silent.
2. EXTEND the window to a bounded span before the literal under the same clause-boundary rule, and add the preceding-retention case as a fifth assertion.
3. Do not widen the clause-boundary rule itself; `F-109` measured it and it is right.

#### Scope

- Files: `tests/test_falsifiable_card_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the preceding-retention case now flagged
- [ ] Five assertions exist and each reddens when its own case regresses, demonstrated
- [ ] The live post-rule guide sweep stays clean
- [ ] Existing tests pass

#### Edge cases

- Widening the window must not resurrect the false positive `F-109` removed
- A clause boundary before the literal must still stop the match

#### Test scenarios

- **Unit:** the five control cases
- **Integration:** `test_every_post_rule_guide_is_swept_and_clean` stays green

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-8: The Node gate cannot pass here and blocks every foreign repository without a Node project

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-08
**Severity/Priority:** medium
**Workstream:** F — gate dispatch and foreign repositories
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_lifecycle_gate_dispatch.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`_internal_node` runs `npm ci` at the target root unconditionally, and staging any executable-role path selects the full integration block containing it. `git ls-files '*package.json'` returns 0 since `design-prototype` left on 2026-09-07, so the dispatcher spends 403 s and then fails on every staged executable path — unseen because 62 `tools/`/`tests/` commits since were ordinary commits. `F-112`. The same defect is what blocks the toolkit in any foreign repository that is not a Node project, which is the operator's own scope item.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();print({'node_gate_resolves_a_project_first':'package.json' in t,'node_gate_exists':'_internal_node' in t})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'node_gate_resolves_a_project_first': False, 'node_gate_exists': True}``

#### What to do

1. RESOLVE whether the target repository has a Node project before running anything, and make a target with none a recorded skip with its reason rather than a failure.
2. A skip must be visible in the dispatcher's own output — a silent skip turns a dead gate into a blind one, which is `IMPL-5`'s rule from round 23.
3. STATE the foreign-repository non-blocking contract where a skill can cite it: a gate whose subject the target does not have is skipped by name, never a refusal.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the gate resolving a project before running
- [ ] A target with no `package.json` skips with a named reason and the dispatcher exits 0
- [ ] A target with a Node project still runs the full Node gate
- [ ] Existing tests pass; new tests cover both, including through `tests/test_foreign_repo_gate.py`

#### Edge cases

- A malformed `package.json` is a failure, not a skip
- The skip must not weaken the Python or shell gates

#### Test scenarios

- **Unit:** the resolver on a tree with and without a Node project
- **Integration:** the foreign-repository end-to-end gate passes on a non-Node target

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-9: A delegated writer cannot perform the recovery its own brief instructs

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-09
**Severity/Priority:** medium
**Workstream:** G — worker protocol
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_worker_execution_protocol_contract.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

Every brief carries *a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs `git merge --ff-only <base>` and PROCEEDS*. Under `--sandbox workspace-write` that writes `ORIG_HEAD` under the primary checkout's Git administration and fails `Operation not permitted`, which is how round 23's `IMPL-7` re-run stopped before bootstrap. `F-107`.

#### Reading at guide time

`python3 -c "import pathlib;w=pathlib.Path('references/worker-execution-protocol.md').read_text();print({'recovery_clause_names_ff_only':'merge --ff-only' in w,'names_a_sandbox_safe_alternative':any(c in w for c in ('reset --hard','checkout --detach'))})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'recovery_clause_names_ff_only': True, 'names_a_sandbox_safe_alternative': False}``

#### What to do

1. MEASURE which recovery commands a delegated writer can actually run under `--sandbox workspace-write` in a linked worktree — at least `git merge --ff-only`, `git reset --hard` and `git checkout --detach`. Record the measurement; do not argue it.
2. REPLACE the clause with a command the measurement shows works, keeping the same semantics: a clean tree behind the base moves to the base, a divergent or dirty tree stops.
3. If no command works, say so and make the clause a stop rather than an unexecutable instruction.

#### Scope

- Files: `references/worker-execution-protocol.md`, `tests/test_worker_execution_protocol_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows a sandbox-safe alternative named
- [ ] The measurement of each candidate command is recorded with its literal result
- [ ] A divergent or dirty tree still stops
- [ ] Existing tests pass; a new test binds the clause to the measured command

#### Edge cases

- A worktree whose HEAD is ahead of the base is divergent and must stop
- The clause must not silently discard a writer's uncommitted work

#### Test scenarios

- **Unit:** the clause names a command the protocol's own reader accepts
- **Integration:** a linked worktree behind the base recovers under the chosen command

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-10: A refusal that has a narrower admissible form does not name it

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-10
**Severity/Priority:** medium
**Workstream:** H — wave evidence refusals
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_round_evidence.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

Round 23's Agent 7 wrote an unreadable rollout, so `collect` refused the whole wave and `tier_honouring` refused the whole wave, while both tools document the escape — `--cards` and explicit `--record`. Neither refusal names it, so the orchestrator recorded the wave blocked and wrote a false finding (`F-113`, corrected by `F-115`). The gate in fact exits 0 through that route.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('tools/round_evidence.py').read_text();h=pathlib.Path('tools/tier_honouring.py').read_text();a=re.search(chr(34)+'[^'+chr(34)+']*do not cover every wave agent[^'+chr(34)+']*'+chr(34),r);b=re.search(chr(34)+'[^'+chr(34)+']*cannot read launch record[^'+chr(34)+']*'+chr(34),h);print({'collect_refusal_names_cards':bool(a) and '--cards' in a.group(0),'tier_refusal_names_record':bool(b) and '--record' in b.group(0)})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'collect_refusal_names_cards': False, 'tier_refusal_names_record': False}``

#### What to do

1. MAKE each refusal name the narrower form that admits the work, in its own message, with the exact flag.
2. Do not weaken either refusal — the default must still refuse an incomplete wave; only the message changes.
3. Check whether any other refusal in these two modules has a documented narrower form and give it the same treatment; say which you found.

#### Scope

- Files: `tools/round_evidence.py`, `tools/tier_honouring.py`, `tests/test_round_evidence.py`, `tests/test_tier_honouring.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows both refusals naming their flag
- [ ] The refusals still fire in the same cases
- [ ] Existing tests pass; new tests assert both message contents

#### Edge cases

- A refusal with no narrower form must not invent one
- The message must name the flag, not merely mention repairs

#### Test scenarios

- **Unit:** each refusal's message contains its flag
- **Integration:** an incomplete wave still refuses

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-11: docs/plumbrule has a reader half and no writer half

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-11
**Severity/Priority:** medium
**Workstream:** I — artifact root migration
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_artifact_roots.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`references/finding_guard.py` resolves both roots and `migrate` refuses by name, and **0 of 30 skills name the new root** while the only tracked path under it is a README marker. A repository the toolkit newly enters still gets its artifacts in the project's own `docs/` folders, which is the problem the operator raised. Round 23's `IMPL-7` carded this and was blocked; its DoD also demanded new test coverage while its Scope named no test file (`F-119`), so it could not have been verified even had it integrated. **This card's Scope names its test file.**

#### Reading at guide time

`python3 -c "import pathlib,subprocess;s=subprocess.run(['git','ls-files','*/SKILL.md'],capture_output=True,text=True).stdout.split();print({'artifact_roots_reference_exists':pathlib.Path('references/artifact-roots.md').exists(),'skills_resolving_through_it':sum('artifact-roots' in pathlib.Path(p).read_text() for p in s)})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'artifact_roots_reference_exists': False, 'skills_resolving_through_it': 0}``

#### What to do

1. ADD `references/artifact-roots.md` as the one declared root list, stating the new root, the legacy root, and how a skill resolves a save destination against it.
2. MAKE the two skills that instruct a save — `impl-guide` and `operator-brief` — resolve through that reference instead of hard-coding `docs/audits/`.
3. Backward compatibility is not optional: an existing repository whose artifacts live under the legacy root keeps working with no change. State how a reader finds both.
4. This card is the boundary and the two skills only. The remaining skills are the next round's; say so in your report rather than widening scope.

#### Scope

- Files: `references/artifact-roots.md`, `impl-guide/SKILL.md`, `operator-brief/SKILL.md`, `tests/test_artifact_roots.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the reference existing and both skills resolving through it
- [ ] An existing repository under the legacy root is unaffected, demonstrated
- [ ] A newly born artifact resolves to the new root
- [ ] Existing tests pass; `tests/test_artifact_roots.py` covers both directions

#### Edge cases

- A repository with artifacts under both roots must not be broken
- The lossless guard already resolves both roots and must not be duplicated

#### Test scenarios

- **Unit:** resolution under each root and under both
- **Integration:** the lossless check still passes over a legacy-root tree

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-12: The status reader does not read the newest observation, and its card could not own the file

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12
**Severity/Priority:** medium
**Workstream:** J — status emission
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_continuous_mode_contract.py
**Test baseline:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`

#### Context

`read_progress_cell` uses `_table_bounds`, which finds the first `| Iter |` table and stops at its blank line; this cycle's ledger carries iterations 7-12 and 20 appended after two prose sections with no header of their own, so before round 24's rows were written the reader returned iteration 19's cell while 20 was the newest (`F-117`). Round 24 worked around it by writing into the main table. Separately `IMPL-8`'s Scope named three files while its instruction required a fourth, so `collect` refused the repair on ownership and round 24's verification could not be admitted (`F-119`, `D-54`). **This card owns `tools/round_close.py`, so the delivery already in the tree can finally be verified under a card that owns it.**

#### Reading at guide time

`python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools import round_close as rc;t=pathlib.Path('tools/round_close.py').read_text();print({'read_progress_cell_exists':'read_progress_cell' in t,'reads_the_newest_row_not_the_first_table':'newest' in t.lower()})"` — an exact structural reading over this card's own scoped files, no proxy

Value at emission: ``{'read_progress_cell_exists': True, 'reads_the_newest_row_not_the_first_table': False}``

#### What to do

1. MAKE the reader's subject the newest observation in the ledger, however the file is laid out — the highest iteration among all rows carrying the ledger's own column shape, not the last row of the first table.
2. Keep the prose refusal exactly as it is; only the row selection changes.
3. Do not restructure the ledger. A reader that needs its input tidied first is the defect.

#### Scope

- Files: `tools/round_close.py`, `tests/test_continuous_mode_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the reader selecting the newest row rather than the first table's last
- [ ] A ledger whose newest row sits outside the first table is read correctly, demonstrated on a synthetic file with that exact shape
- [ ] The prose refusal and the rendered-display acceptance both still hold
- [ ] Existing tests pass; new tests cover the split-table shape

#### Edge cases

- A ledger with one table must behave exactly as today
- A row that is not an iteration row must not be mistaken for one

#### Test scenarios

- **Unit:** a synthetic split-table ledger whose newest row is in the second block
- **Integration:** the live ledger still reads its own newest row

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by ownership and dependencies first; no wave is split by tier. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- **Agent 1 — Workstream A — delegation launch** — IMPL-1 — files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_codex_wave.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B — report readers** — IMPL-2 — files: `tests/test_worker_terminal_record.py`, `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` — complexity: M — reasoning: standard
- **Agent 3 — Workstream B — report readers** — IMPL-3 — files: `tests/test_report_content_contract.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream C — guide readers** — IMPL-4 — files: `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: high
- **Agent 5 — Workstream C — guide readers** — IMPL-5 — files: `tests/test_report_content_contract_2.py` — complexity: M — reasoning: high
- **Agent 6 — Workstream D — prose-presence reader** — IMPL-6 — files: `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream E — pinned-literal reader** — IMPL-7 — files: `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning: standard
- **Agent 8 — Workstream F — gate dispatch and foreign repositories** — IMPL-8 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py` — complexity: M — reasoning: high
- **Agent 9 — Workstream G — worker protocol** — IMPL-9 — files: `references/worker-execution-protocol.md`, `tests/test_worker_execution_protocol_contract.py` — complexity: M — reasoning: high
- **Agent 10 — Workstream H — wave evidence refusals** — IMPL-10 — files: `tools/round_evidence.py`, `tools/tier_honouring.py`, `tests/test_round_evidence.py`, `tests/test_tier_honouring.py` — complexity: M — reasoning: standard
- **Agent 11 — Workstream I — artifact root migration** — IMPL-11 — files: `references/artifact-roots.md`, `impl-guide/SKILL.md`, `operator-brief/SKILL.md`, `tests/test_artifact_roots.py` — complexity: M — reasoning: high
- **Agent 12 — Workstream J — status emission** — IMPL-12 — files: `tools/round_close.py`, `tests/test_continuous_mode_contract.py` — complexity: M — reasoning: standard

All twelve agents own disjoint file sets, derived from each card's own `Scope` section unioned with the files its `What to do` section and Definition of Done require — the closure round 23's `IMPL-7` and `IMPL-8` both lacked, which is `F-119`. No pair shares an agent and no relation forces an ordering: no card's test reads a file it does not own, none records a measurement over another card's bytes, none extends an artifact a sibling creates this round, and none moves a value recorded elsewhere. Each card's `Reading at guide time` section names at least one path from that card's own Scope, which is the rule `IMPL-4` makes structural.

### Guide execution wave 2 (sequential) — Integration

- Orchestrator: whole-tree run, five coverage floors, context-budget re-record, wave gate, tier honouring, the integration commit, then the independent verification.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 12 | 12 | M | high, standard, high, standard, high, standard, high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The wave row's `Reasoning` cell names `high, standard, high, standard, high, standard, high, standard` because that is the ordered subsequence of the agent lines' own tiers read in agent order.

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full`, so both shallower lanes record `full` with that reason and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- Scope: `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-01`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-02`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-03`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-04`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-05`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-06`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-07`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-08`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-09`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-10`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-11`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`
