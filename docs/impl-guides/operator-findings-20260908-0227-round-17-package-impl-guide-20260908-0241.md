*plumbrule v14.0.0*

# Implementation guide — the round-17 package: the discrimination rule gains its forward half, and eleven open failures close

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-0227-round-17-package.md`
**Source:** `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md`
**Generated:** 2026-09-08 02:41:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `85d7f64`

## Why this guide

Rounds 15 and 16 each closed real work and each finished with the open set larger than it started; eleven failure rows survive them. 9 cards, 5 agents, one wave. **Seven cards close those eleven rows**, each citing the rows it makes durable, and **two are re-cards** of the `IV` rows round 16's verification emitted. `IMPL-1` is the round's subject: the discrimination rule in `references/review-lifecycle.md` has a backward half and no forward half, which is what let three cards of round 16 ship with readings that could not fail once the cards were done. Every reading below was executed at `85d7f64` and re-executed independently by the orchestrator. Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 9 refs clear the `medium` filter or are round 16's own `IV` rows. No rejection, `landed` or `discharged` row is proposed. Five of the seven findings are the residue of work rounds 15 and 16 already delivered — their cards verified `partial` because their own observables were inadmissible, not because the work was absent — so each carries a **new** reading this time, drafted under the forward-discrimination rule this round is about. Nothing here is a record-only card: every one of the nine is expected to change bytes.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03`** — IMPL-2: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-05`** — IMPL-3: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-02`** — IMPL-4: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-01`** — IMPL-5: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04`** — IMPL-6: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-02`** — IMPL-7: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06`** — IMPL-8: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07`** — IMPL-9: first carding of this subject. **attempted = 0**.

### Tier (D-15)

Standard by default. Workstream A runs `high`: it carries `OP-01`, `OP-03` and `OP-05`, which together change what the planner refuses, what a card's scope must reach, and how the admission boundary is documented — three rules about what the toolkit will not accept, on two mandatory-path files. Workstream B runs `high` for `OP-02`, which completes the executable launch precondition. Workstream C runs `high` for `OP-04`, which must resolve a contradiction between a card requirement and a committed regression test and say which side moves. D and E are `standard`: one reader and one fixture each.

### Paperwork spinning (Step 1.8)

Derived, and it is why this round is narrow. Five subjects were carded before and their work landed; what did not change is their state, because each card's own reading could not register the change. The gate's *what changed* half therefore reads: the bytes changed, the observables did not, and `OP-01` is the repair for that. A second round of the same shape without `OP-01` would be spinning; with it, the residue closes on readings that can actually fail.

### Hazards for the writers

1. **Your card's reading must be able to fail after you are done.** This round exists because three cards of round 16 shipped readings that could not: one sampled the set its own repair widened, one counted a literal its own card forbade changing, one required an output a committed test pins otherwise. Before you finish, re-run your reading and confirm it returns a value different from its recorded one — and if it does not, say so plainly in your report rather than adjusting the repair to suit the cell.
2. **Mandatory-path files.** `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md` and `references/review-lifecycle.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, and run `python3 tools/skill_payload_budget.py` if you touched any `*/SKILL.md`.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: A card's reading is checked for every property except the one that decides whether the card can ever be closed — that a correct repair moves it — so t

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — SKILL.md, review-lifecycle.md, test_falsifiable_card_contract.py and 3 more
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**A card's reading is checked for every property except the one that decides whether the card can ever be closed — that a correct repair moves it — so the toolkit ships cards whose own steps forbid their own reading from changing.** `references/review-lifecycle.md`'s discrimination bullet asks only that "some tree exists, **or existed**, in which that exact command returns a value other than the one recorded": the pre-defect tree satisfies it, and nothing asks about the tree the repair produces. `impl-guide/SKILL.md:471-477` adds one scope rule, and it constrains only a key literally named `control`; a card's observable keys are unconstrained in both directions. Measured on the live reader module: `tests/test_falsifiable_card_contract.py` carries exactly two module-level readers of a card's `#### Reading at guide time` command, `control_key_scope_defects` and `dod_bullet_scope_defects`, and run on the real committed card `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-1` both return empty — `flagging_readers: []` — even though that card's reading prints `hardcoded_owner_literals` while its own step 4 orders `tools/round_close.py::integrate` to keep "defaulting there to `orchestrator:integration` so the wave path is unchanged", so the key cannot reach 0 while the card stands. The same two readers, same command shape, on `…round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2` return `['control_key_scope_defects']`, so the enumeration is alive and it is this property, not the reading, that nothing checks. Round 16 paid three cards for it: `IMPL-5` sampled the exact set its own repair legitimately widened and read `False` because the repair worked (F-80); `IMPL-1` counted a literal its own card forbade changing and read 1 before and 1 after (F-81); `IMPL-2` required an output `RoundTwelveOwnRangeRegressionTests.test_the_round_12_range_now_reads_zero_collisions` already pins to a different value, unsatisfiable and invisible until someone implemented it (F-82). Each verified `partial` with its property either confirmed only by a substitute reading the verifier had to invent, or not satisfiable at all. Repair shape: the discrimination obligation gains its forward half in `references/review-lifecycle.md`, the planner gains the per-key check against the card's own steps in `impl-guide/SKILL.md`, and `tests/test_falsifiable_card_contract.py` gains one block-level reader beside `control_key_scope_defects` that flags a printed key the card's own instructions pin.

#### Reading at guide time

`python3 -c "import sys,ast,inspect,shlex,pathlib;sys.path.insert(0,'.');import tests.test_falsifiable_card_contract as m;G='docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md';C='IMPL-1';B=dict(m.card_blocks(pathlib.Path(G).read_text(encoding='utf-8')))[C];S=pathlib.Path(m.__file__).read_text(encoding='utf-8');T=ast.parse(S);R=sorted(n.name for n in T.body if isinstance(n,ast.FunctionDef) and n.name!='card_reading_command' and 'card_reading_command' in (ast.get_source_segment(S,n) or ''));K=sorted(k.value for n in ast.walk(ast.parse(m._dash_c_payload(shlex.split(m.card_reading_command(B))))) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='print' for d in n.args if isinstance(d,ast.Dict) for k in d.keys if isinstance(k,ast.Constant));RUN=lambda n:(getattr(m,n)([(C,B)]) if str(list(inspect.signature(getattr(m,n)).parameters.values())[0].annotation).startswith('list') else getattr(m,n)(B));print({'subject':G+'#'+C,'readers_exercised':R,'reading_keys':K,'flagging_readers':sorted(n for n in R if RUN(n))})"` — run from the repository root.

Value at emission: ``{'subject': 'docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-1', 'readers_exercised': ['control_key_scope_defects', 'dod_bullet_scope_defects'], 'reading_keys': ['admission_terms_read', 'admission_tests', 'functions_read', 'hardcoded_owner_literals', 'launch_gate_exit', 'main_flags', 'subject'], 'flagging_readers': []}``

Proxy and control: exact: the reader population is selected by AST over the module's own source (module-level `FunctionDef` nodes whose source segment calls `card_reading_command`), the printed keys are AST `Dict` keys of the card's real reading payload extracted with the module's own `_dash_c_payload`, and the verdict is those real reader functions executed on the real committed card block returned by `card_blocks`; no substring, regex or ordinal match is involved.; negative control → ``{'subject': 'docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2', 'readers_exercised': ['control_key_scope_defects', 'dod_bullet_scope_defects'], 'reading_keys': ['control_alias_pair_today', 'declare_records_the_canonical_id', 'declare_refuses_a_harness_alias'], 'flagging_readers': ['control_key_scope_defects']}``

#### What to do

1. `references/review-lifecycle.md`, `## Expected effects`: extend the existing discrimination bullet — the one reading "Before it is committed, a row's author **executes** the `Read how` and shows it **discriminates**: some tree exists, or existed, in which that exact command returns a value other than the one recorded" — with its missing forward half. The author must also name the tree the repair produces: the same command must return a different value once the repair lands, and must return the recorded value again if the repair is reverted. Name the two measured shapes that fail it: a reading that samples a set the repair legitimately widens (F-80, round 16 `IMPL-5`, which read `False` because the repair worked), and a reading whose key the card's own instruction pins (F-81, round 16 `IMPL-1`, 1 before and 1 after). State that such a row is inadmissible for the same reason a whole-graph count is, and that it adds no cell to the four-cell table.
2. `impl-guide/SKILL.md`, `#### Reading at guide time` (lines 467-477 today): add one sentence obliging the planner to check every key the copied reading prints against the card's own `#### What to do` and `#### Definition of Done` — a key whose value a step orders unchanged is a defect of the **card**, repaired by planning the reading onto a key the card does change, never by weakening the step. Keep the addition under 707 B: `python3 tools/skill_payload_budget.py` currently reports `largest: impl-guide (47293 B)` against the 48,000 B target, so a longer sentence breaches that gate and would drag a budget file into a card that does not scope one.
3. `tests/test_falsifiable_card_contract.py`: add one module-level reader beside `control_key_scope_defects`, same signature shape `blocks: list[tuple[str, str]]`, and have it call `card_reading_command` so it joins the live reader population this finding's own reading enumerates. It derives, per card, the string constants each printed key's expression compares (AST, exactly as `control_key_scope_defects` already walks `print` dict entries) and flags a key when the card's own `#### What to do` or `#### Definition of Done` requires that same literal to remain. The fixture it must flag is round-16 `IMPL-1`: `hardcoded_owner_literals` counts `'orchestrator:integration'` in `tools/round_close.py`, and step 4 says "defaulting there to `orchestrator:integration` so the wave path is unchanged". Its negative controls are round-8 `IMPL-2` and the round-16 cards that carry no such contradiction, which must stay unflagged.
4. Split the reader from its sweep the way the control-key rule already is. `control_key_scope_defects` is unconditional on any block handed to it, while `control_key_scope_corpus_defects` binds only guides whose adding commit is not an ancestor of `CONTROL_KEY_RULE_COMMIT` via `_paths_added_before`. Reuse that pattern with this rule's own commit constant: without the prospective sweep, the first whole-tree run reddens on committed immutable guides, including the very card this finding measures.
5. Declare the new tests' gate membership with `gate_scope(...)` on the test or its `TestCase`, per the module's existing convention; the prose obligations of steps 1 and 2 are `staged-artifact` subjects and the synthetic-block unit tests are `whole-tree`.
6. Files outside the three named in `area`: **none are required**, and this is stated so no writer is obliged to reach further. `CLAUDE.md` is not required — the rule's home is `references/review-lifecycle.md`, and any `## Conventions` bullet belongs to the round's integration card, not here. `tests/fixtures/skill-behaviour/context-budget.json` is not required: measured headroom is 15,881 B in `experience` for `references/review-lifecycle.md` and 59,109 B in `delivery` for `impl-guide/SKILL.md`. `tools/skill_payload_budget.py` is respected, not edited, per step 2.
7. Corpus check performed before settling the reading, as required: nothing committed pins the required output to a different value. The only card-reader cleanliness assertion in the corpus is `self.assertEqual(control_key_scope_corpus_defects(sources), [])` at `tests/test_falsifiable_card_contract.py:5189`, scoped to keys whose first `_`-separated token is literally `control` over guides added after `a3cf542`; round-16 `IMPL-1` prints no `control`-named key, so it cannot contradict a new reader flagging that card. `grep -rn "round-16" tests/` returns four comment lines and no fixture, so no test pins that guide's cards as clean.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: A guide card's `#### Scope` is derived from its finding's `Files` cell alone, so the toolkit can hand a writer a file set the card's own `#### What to

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03
**Severity/Priority:** high
**Workstream:** A — SKILL.md, review-lifecycle.md, test_falsifiable_card_contract.py and 3 more
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**A guide card's `#### Scope` is derived from its finding's `Files` cell alone, so the toolkit can hand a writer a file set the card's own `#### What to do` cannot be executed inside — and no live reader can see the gap, because the only two instruction-derived path readers cover creation and removal, never modification.** Measured on the current tree at `bec1bc8`: `tests/test_runtime_execution_contract.py` exposes exactly two `card_required_*_path_defects` readers, `card_required_new_path_defects` and `card_required_removal_path_defects`, and run together on round 16's committed guide they report **0** defects; `impl-guide/SKILL.md` carries exactly **2** sentences deriving a path kind from the card's own instruction — the `- New files:` list, and a path the instruction deletes or removes — and none for a path the instruction merely changes. Against that zero, **5 of the guide's 10 cards** name a tracked repository path in `#### What to do` that their own `#### Scope` does not cover: `IMPL-1` names four (`impl-verify/SKILL.md`, `references/runtime-execution.md`, `tools/lifecycle_gate_dispatch.py`, `tools/round_evidence.py`), and `IMPL-3`, `IMPL-4`, `IMPL-6`, `IMPL-9` one each. Two of `IMPL-1`'s are unambiguous change obligations: step 3 "Make `impl-verify/SKILL.md:385` route its pre-launch check through the new precondition" and step 5 "Add a `--capture-owner` argument to `tools/lifecycle_gate_dispatch.py`'s dispatch parser". The second half of the defect is the byte-pinning one: `IMPL-2` step 5 changes `outcome-review/SKILL.md`, which its Scope **does** grant, but the module that asserts those bytes, `tests/test_outcome_review_achieved_contract.py` (20 tests, 7 of whose bodies name that skill file), appears nowhere in the guide at all — in no card's Scope and in no agent line. Workstream A reported all three as deviations and changed nothing outside its line, which is why the round stayed admissible; it is also why `IMPL-1` shipped at DoD 4/5 and `IMPL-2` at 3/5 for a reason the guide created rather than the writer. This is `F-68`'s twin from the other side: `F-68` is a DoD that cannot reach the gate a card reddens, this is a Scope that cannot reach the bytes a card must change. Repair shape: modification joins creation and removal as a third instruction-derived path kind — one derivation clause in `impl-guide/SKILL.md` and one `card_required_modification_path_defects` reader in `tests/test_runtime_execution_contract.py`, made prospective by its own boundary commit the way `GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT` already is, so the reading moves while the committed guides that carry the measured breaches stay immutable. Recorded in this cycle's failure register as `F-77`, observed while round 16 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys; sys.path.insert(0,'.'); import re, pathlib, subprocess; import tests.test_runtime_execution_contract as R; guide, planner = sys.argv[1], sys.argv[2]; tracked = set(subprocess.run(['git','ls-files'],capture_output=True,text=True,check=True).stdout.split()); txt = pathlib.Path(guide).read_text(encoding='utf-8'); blocks = list(R.implementation_card_blocks(txt)); readers = sorted(n for n in dir(R) if n.startswith('card_required_') and n.endswith('_path_defects')); reported = sum(len(getattr(R, n)(txt)) for n in readers); prose = ' '.join(pathlib.Path(planner).read_text(encoding='utf-8').split()); sents = [s for s in re.split(r'(?<=[.]) ', prose) if 'derived' in s and 'instruction' in s]; U = {i: sorted({p for p in [r.split('::')[0].split(':')[0].strip() for r in R._backtick_paths(R.card_subsection(b, 'What to do'))] if R.REPOSITORY_PATH.match(p) and p in tracked and not R._path_covered(p, set(R._backtick_paths(R.card_subsection(b, 'Scope'))))}) for i, b in blocks if R._backtick_paths(R.card_subsection(b, 'Scope'))}; U = {k: v for k, v in U.items() if v}; print({'guide': guide.rsplit('/', 1)[-1], 'planner': planner, 'cards_read': len(blocks), 'functions_read': readers, 'defects_those_readers_report': reported, 'planner_instruction_derivation_sentences': len(sents), 'cards_whose_instruction_names_an_unscoped_tracked_path': len(U), 'unscoped_paths_by_card': U})" docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md impl-guide/SKILL.md` — run from the repository root.

Value at emission: ``{'guide': 'operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md', 'planner': 'impl-guide/SKILL.md', 'cards_read': 10, 'functions_read': ['card_required_new_path_defects', 'card_required_removal_path_defects'], 'defects_those_readers_report': 0, 'planner_instruction_derivation_sentences': 2, 'cards_whose_instruction_names_an_unscoped_tracked_path': 5, 'unscoped_paths_by_card': {'IMPL-1': ['impl-verify/SKILL.md', 'references/runtime-execution.md', 'tools/lifecycle_gate_dispatch.py', 'tools/round_evidence.py'], 'IMPL-3': ['tests/gate_scope.py'], 'IMPL-4': ['tests/test_report_content_contract.py'], 'IMPL-6': ['tools/lifecycle_gate_dispatch.py'], 'IMPL-9': ['tools/worker_terminal_record.py']}}``

Proxy and control: proxy: `planner_instruction_derivation_sentences` matches the two tokens `derived` and `instruction` inside sentences of the planner skill's own text; every other key is exact — `functions_read` is a live attribute census of the reader module, `defects_those_readers_report` calls those real readers on the guide's real bytes, and `unscoped_paths_by_card` is derived with the module's own `implementation_card_blocks`, `card_subsection`, `_backtick_paths`, `REPOSITORY_PATH` and `_path_covered` intersected against `git ls-files`; negative control: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md` with `start-impl/SKILL.md` -> `cards_read` 7, `planner_instruction_derivation_sentences` 0, `cards_whose_instruction_names_an_unscoped_tracked_path` 0, `unscoped_paths_by_card` empty; negative control → ``{'guide': 'operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md', 'planner': 'start-impl/SKILL.md', 'cards_read': 7, 'functions_read': ['card_required_new_path_defects', 'card_required_removal_path_defects'], 'defects_those_readers_report': 0, 'planner_instruction_derivation_sentences': 0, 'cards_whose_instruction_names_an_unscoped_tracked_path': 0, 'unscoped_paths_by_card': {}}``

#### What to do

1. In `impl-guide/SKILL.md`, beside the two existing instruction-derivation sentences (the `- New files:` sentence and the "delete or remove" sentence, both in the agent-line section that precedes `## IMPLEMENTATION CARD FORMAT`), add a third of the same shape: a tracked repository path a card's own `#### What to do` requires it to **change** is derived from that instruction and unioned into both the card's `#### Scope` and its agent line, exactly as `New files` and required removal paths already are — the finding's `Files` cell is the starting set, never the answer. State the byte-pinning half in the same clause: when a scoped file's target bytes are asserted by a test module, that module is unioned in too, derived by reading which tracked `tests/*.py` name the scoped path, never from a written list of module names.
2. Add `MODIFICATION_TARGET` and `card_required_modification_path_defects(guide)` to `tests/test_runtime_execution_contract.py`, modelled directly on `CREATION_TARGET` / `card_required_new_path_defects` (lines 2094-2125) and `REMOVAL_TARGET` / `card_required_removal_path_defects` (lines 2103-2179): take every backtick path in `#### What to do` that a change verb introduces within the same backtick-free run, keep only those matching the module's own `REPOSITORY_PATH` and tracked by `git ls-files`, and emit one defect per missing side — absent from `#### Scope`, absent from the agent line — with the same message wording the two existing readers use.
3. Give the new reader its own prospective boundary constant, `GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT`, beside `GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT` at line 1013, and sweep it in a new `@gate_scope(CORPUS_SWEEP_SCOPE)` test using `tracked_guide_additions()`, `tracked_guides_added_after(...)`, `narrowed_records(...)` and `staged_subject_paths()`, mirroring `test_every_guide_after_the_rule_satisfies_both_removal_readers`. Do **not** append the new reader to that existing test: round 16's guide is committed and immutable and carries the measured breaches, so an unbounded sweep would redden on artifacts nobody may edit. No entry in `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is needed or wanted — the boundary commit is the mechanism, not a ceiling.
4. Pin the measured case the way `test_the_round_12_guide_carries_the_measured_defect` pins `IMPL-67`: one `@gate_scope(STAGED_ARTIFACT_SCOPE)` test asserting `card_required_modification_path_defects` names `IMPL-1`'s `impl-verify/SKILL.md` and `tools/lifecycle_gate_dispatch.py` on the round-16 guide, so the reader can never be quietly narrowed back to reporting nothing.
5. Add the new clause verbatim to `CARD_FORMAT_PROVENANCE_CLAUSES` **only** if it is written inside `CARD_FORMAT_SPAN_BOUNDS`. If it lands in the earlier agent-line section, where the two existing derivation sentences live, give it its own `assertIn` plus `without_clause` mutation pair instead — `assert_card_format_binds_context_and_dod` slices the span, so a clause outside it fails by construction; note that the relocation loop's `CARD_FORMAT_PROVENANCE_CLAUSES[:2] + [3:]` slice does already cover a fifth entry.
6. Budget: `impl-guide/SKILL.md` is 47,293 B against the 48,000 B target and the 50,000 B hard cap — 707 B of headroom. Keep the new clause inside that or trim an existing sentence in the same edit, and re-run `python3 tools/skill_payload_budget.py`. Context budget is not the constraint here: the binding family is `delivery` with 59,109 B of headroom.
7. Files outside the two named in `area` that this repair requires: **none are changed**. The steps do name read-only inputs, which must stay out of `#### Scope` because nothing edits them — `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md` and its `…-impl-report-20260908-0100.md` (the measured subject and its Deviations 1), `tests/test_lifecycle_gate_dispatch.py` (its `tracked_recipe_carriers()` is only read), `tests/gate_scope.py`, `tests/test_outcome_review_achieved_contract.py` and `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` (named to say it is deliberately not touched). Separately, because `impl-guide/SKILL.md` is one of the 81 carriers `tracked_recipe_carriers()` returns, the round-16 `IMPL-3` clause obliges this card's `#### Definition of Done` to name `python3 -m unittest tests.test_lifecycle_gate_dispatch` beside `tests.test_runtime_execution_contract` — a DoD obligation, not a Scope grant.
8. Grep evidence that no committed test pins the required outputs to a different value: `card_required_modification`, `MODIFICATION_TARGET` and `modification_path_defects` have zero hits anywhere in the repository, no test asserts the count of `impl-guide/SKILL.md` derivation sentences, and `tests/test_version_consistency.py` checks only family `ceiling_bytes` and `headroom_rule`, never a measured maximum, so a sub-707 B growth moves nothing there. The reading calls `card_required_modification_path_defects` directly on the guide rather than through the prospective sweep, so `defects_those_readers_report` moves from 0 to a positive count the moment the reader exists, and returns to 0 if the reader is reverted, while the sweep itself stays green on immutable history.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: The fourth source of the integration writer's boundary widens it from argv and is written into no artifact, so a round's collection cannot say what wi

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-05
**Severity/Priority:** high
**Workstream:** A — SKILL.md, review-lifecycle.md, test_falsifiable_card_contract.py and 3 more
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**The fourth source of the integration writer's boundary widens it from argv and is written into no artifact, so a round's collection cannot say what widened its own admission — and the finding that added that source measured the boundary with a reading that samples exactly the set its own repair widened it by.** Executed at HEAD `bec1bc8`: the shipped `tools.round_evidence.generate_round`, run twice over one real fixture round — once with `declared=['ops/declared-only.txt']` and once without — returns byte-identical canonical JSON (`collection_changes_when_the_input_is_supplied` False) while `integration_boundary` confirms that same declaration is load-bearing in that run (`input_is_load_bearing_in_this_run` True); both collections carry the same four top-level keys `manifest`, `receipts`, `terminal_records`, `writers`. The silence belongs to the declaration alone: the identical differential over the identical fixture with the sibling input `closed={'IMPL-2': 'IMPL-1'}` returns True and a fifth key. This is not hypothetical — round 16's own integration capture was admitted with `--integration-path tests/test_codex_wave.py`, recorded in its implementation report's `**Integration writer:**` and `**Wave gate exit status:**` lines, and the retained `docs/cycle-state/evidence/round-16/collected2.json` carries that writer's 7 paths with the string `integration-path` appearing 0 times. Re-deriving today which of the 7 the declaration admitted needs the guide plus `INTEGRATION_BOUNDARY` plus `context_budget_rerecord.OUTPUTS` as they stand now, and returns exactly `['tests/test_codex_wave.py']` — an answer that moves whenever that third, deliberately live-derived source moves, so a past round's declaration is not merely unrecorded but unreconstructible. Three shipped texts nevertheless assert the property the code does not provide: `references/review-lifecycle.md:444` ("reviewable in the round's own evidence exactly as an agent line is"), the `integration_boundary` docstring at `tools/round_evidence.py:161-163` ("reviewable text the round carries in its own evidence"), and the `--integration-path` help at `tools/round_evidence.py:1052` ("reviewable exactly as an agent line is") — while an agent line is committed guide text and a declaration is an argv string that survives nowhere. The measurement half is the same defect one level up: OP-04's own `Read how`, run verbatim at HEAD, returns `integration_ownership_refusal` False, `integration_outcome` 'RoundEvidenceError', `named_ownership_refusal` True and the same three `ungranted_paths`, 7 of its 8 keys byte-identical to its `value_at_emission`, because those three paths are exactly `context_budget_rerecord.OUTPUTS` — the set that card's own repair added to the boundary; the eighth key, `ownership_guard_line`, moved 739 to 794 and still finds `        if name:` there, now the unrelated card-closure fan-out. So the cell that reported the boundary work reads its defect value on a repaired tree. Repair shape: `generate_round` records the declaration in the collection exactly as it already records `closed`, the three texts state that record instead of claiming a reviewability nothing supplies, and the rule that would have refused OP-04's cell becomes text beside them. Recorded in this cycle's failure register as `F-67`, observed while round 15 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import json;import tests.test_round_evidence as T;from tools import round_evidence as R;t=T.RoundEvidenceTests('test_an_integration_capture_inside_the_admitted_union_still_passes');t.setUp();plan,snaps,produced,admitted=t.two_commit_fixture();D='ops/declared-only.txt';own=R.plan_ownership(plan,1);wide=R.generate_round(t.root,plan,1,snaps,admitted,None,None,[D]);plain=R.generate_round(t.root,plan,1,snaps,admitted);retained=json.load(open('docs/cycle-state/evidence/round-16/collected2.json'));print({'reader':'tools.round_evidence.generate_round','functions_read':['plan_ownership','integration_boundary','generate_round'],'substituted_input':'--integration-path declaration','input_is_load_bearing_in_this_run':D in R.integration_boundary(own,[D]),'collection_changes_when_the_input_is_supplied':R.canonical_json(wide)!=R.canonical_json(plain),'collection_top_level_keys':sorted(wide),'round_16_retained_collection_keys':sorted(retained)})"` — run from the repository root.

Value at emission: ``{'reader': 'tools.round_evidence.generate_round', 'functions_read': ['plan_ownership', 'integration_boundary', 'generate_round'], 'substituted_input': '--integration-path declaration', 'input_is_load_bearing_in_this_run': True, 'collection_changes_when_the_input_is_supplied': False, 'collection_top_level_keys': ['manifest', 'receipts', 'terminal_records', 'writers'], 'round_16_retained_collection_keys': ['manifest', 'receipts', 'terminal_records', 'writers']}``

Proxy and control: exact: the shipped `tools.round_evidence.generate_round` is executed twice over one real fixture round, once with a `--integration-path` declaration and once without, and its two canonical-JSON collections are compared whole rather than searched, while the round-16 figures are the committed collection JSON's own top-level keys; negative control → ``{'reader': 'tools.round_evidence.generate_round', 'functions_read': ['plan_ownership', 'integration_boundary', 'generate_round'], 'substituted_input': 'closed-by card mapping', 'input_is_load_bearing_in_this_run': True, 'collection_changes_when_the_input_is_supplied': True, 'collection_top_level_keys': ['closed', 'manifest', 'receipts', 'terminal_records', 'writers'], 'round_16_retained_collection_keys': ['manifest', 'receipts', 'terminal_records', 'writers']}``

#### What to do

1. In `tools/round_evidence.py`, at the tail of `generate_round` where `result["closed"] = closed_norm` is already written under `if closed_norm:`, add the symmetric record: under `if declared:` write `result["integration_declaration"] = sorted({str(path) for path in declared})`, taken from the argument as passed and independent of whether any writer produced those paths — an unused declaration is precisely the one a reviewer most needs to see. Leave the key absent when nothing is declared. 2. Keep that key conditional for a measured reason: `tests/test_round_evidence.py:706-709` asserts `set(result)` equals exactly `manifest`, `terminal_records`, `receipts`, `writers` for a `collect` run carrying no `--integration-path`, and an unconditional key would redden it. I grepped the corpus before choosing the shape — the only two key-set assertions on a result mapping are that one and `tests/test_review_route_plan.py:210`, which belongs to a different tool, and `integration_declaration` occurs 0 times in `tools/` and `tests/`, so nothing pins the new key to a different value. 3. In the same file, repair the two claims the code itself makes about this source: the `integration_boundary` docstring at lines 161-163 ("Anything beyond that is `declared`: reviewable text the round carries in its own evidence, exactly as an agent line is") and the `--integration-path` help string at line 1052 ("reviewable exactly as an agent line is") must name the collection key that carries the declaration rather than assert a reviewability the collection does not supply. 4. In `references/review-lifecycle.md`, rewrite source 4 at line 444 so the sentence states an obligation rather than a property: a declaration widens the boundary only when that round's collection records it under `integration_declaration`, and a retained collection that widened its boundary while recording no declaration is not admissible evidence of its own ownership result. State in the same paragraph why after-the-fact derivation is not a substitute — source 3 is deliberately live-derived from `context_budget_rerecord.OUTPUTS`, so which paths a past round declared changes whenever that tool changes, measured here as `['tests/test_codex_wave.py']` for round 16 under today's declaration set. 5. In `tests/test_round_evidence.py`, add the differential this finding's reading performs — `generate_round` over `two_commit_fixture` with a declaration and without, asserting the two collections differ and that the declared path appears under `integration_declaration` — plus its mirror asserting the key is absent when `declared` is empty, which is what keeps line 708's four-key assertion exact. 6. Files outside this finding's area: only step 7 needs one, and it is optional. 7. If the effect-reading rule is to get a reader rather than remain text, it belongs in `tests/test_falsifiable_card_contract.py`, which this area does not grant — the refusal being that a `Read how` may not draw its subject set from the paths the same finding's own recommendation widens a boundary by, with the OP-04 cell of `docs/audits/operator-findings-20260907-2340-round-16-package.md` as its measured case. Either grant that file in the card's scope or ship step 4's sentence alone and leave the reader to a later round; no committed report may be edited to fix the cell, since those artifacts are immutable.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_round_evidence.py`, `tools/round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_evidence` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Round 16's capture-owner mechanism is inert by construction and its admission half never reached the skill that pays for it: `tools/round_close.py` co

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-02
**Severity/Priority:** critical
**Workstream:** B — SKILL.md, test_lifecycle_gate_dispatch.py, lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**Round 16's capture-owner mechanism is inert by construction and its admission half never reached the skill that pays for it: `tools/round_close.py` computes, validates and conditionally forwards the report's capture owner, but forwards it only when `tools/lifecycle_gate_dispatch.py` registers `--capture-owner` — and that round never touched the dispatcher, so every report capture is still taken under `orchestrator:integration`, the exact collision `F-72` names, while `impl-verify/SKILL.md` still routes its pre-launch check through `round_evidence.py admitted-state --probe` rather than the executable precondition `F-71` asked for.** Measured at HEAD `bec1bc8`: the reading returns `round_close_reader_sees_the_dispatcher_flag: False`, `dispatcher_integration_owner_literals: 1`, `skill_names_the_precondition_tool: False`, `skill_names_the_admission_flag: False`, over `functions_read: 22`. The round-16 repair commit `5043b51` changed exactly two files — `tools/round_close.py` +93 lines and `tests/test_launch_preconditions.py` +122 — and `tools/lifecycle_gate_dispatch.py` is untouched since `fd6b14e` of an earlier round. Consequently `tools/lifecycle_gate_dispatch.py:920` still hands `round_evidence.capture` the literal `integration_owner="orchestrator:integration"`, `main()` registers no such option, and `tools/round_close.py:657-671` therefore takes its `else []` branch every time, prints its own warning that the capture "collides with the wave's own integration capture", and returns `capture_owner_forwarded: False` with `capture_owner_effective: 'orchestrator:integration'`. 215 lines of delivered mechanism sit behind a condition that has never once been true, and the tool still produces the artifact `F-72` says a round has to discard and re-make by hand. On the other half, the string `launch_preconditions` occurs 0 times in `impl-verify/SKILL.md`; its line 385 names only the `admitted-state --probe` form, while `tools/launch_preconditions.py`'s own docstring now reads "three launch preconditions" and its `--admission-collection` option exists — so the skill that measured `F-71`'s 184,764 tokens, 62 tool uses and 517 s of discovering staleness at the verifier still never names the one-second command that forecloses it. Simulated in a scratch copy: registering the option with an `orchestrator:integration` default, threading it through `_commit_gated_plan` into `round_evidence.capture`, and appending one routing sentence to `impl-verify/SKILL.md` moves the reading to `True, 0, True, True` with `functions_read` unchanged at 22; `verifier_admission_defects` still returns `[]`, and 57 of `tests/test_lifecycle_gate_dispatch.py`'s 69 tests still pass (the 12 errors are `InstalledToolkitRecipeSweepTests`, which need a git index the scratch copy lacks). Repair shape: the dispatcher accepts and threads the owner, its own test module proves the flag reaches the captured owner while the default stays put, and `impl-verify/SKILL.md` gains one sentence — added after the byte-pinned admission sentence, never replacing it — routing the pre-launch check through `tools/launch_preconditions.py --admission-collection`.

#### Reading at guide time

`python3 -c "import sys,ast,pathlib;sys.path.insert(0,'.');from tools import round_close;d=pathlib.Path('tools/lifecycle_gate_dispatch.py');t=ast.parse(d.read_text(encoding='utf-8'));k=[w for n in ast.walk(t) if isinstance(n,ast.Call) for w in n.keywords if w.arg=='integration_owner'];s=pathlib.Path('impl-verify/SKILL.md').read_text(encoding='utf-8');print({'round_close_reader_sees_the_dispatcher_flag':round_close.dispatcher_forwards_capture_owner(),'dispatcher_integration_owner_literals':sum(1 for w in k if isinstance(w.value,ast.Constant)),'skill_names_the_precondition_tool':'launch_preconditions.py' in s,'skill_names_the_admission_flag':'--admission-collection' in s,'functions_read':sum(1 for n in ast.walk(t) if isinstance(n,ast.FunctionDef))})"` — run from the repository root.

Value at emission: ``{'round_close_reader_sees_the_dispatcher_flag': False, 'dispatcher_integration_owner_literals': 1, 'skill_names_the_precondition_tool': False, 'skill_names_the_admission_flag': False, 'functions_read': 22}``

Proxy and control: proxy: the two `skill_names_*` keys match the literal strings `launch_preconditions.py` and `--admission-collection` anywhere in `impl-verify/SKILL.md`; keys `round_close_reader_sees_the_dispatcher_flag` and `dispatcher_integration_owner_literals` are exact — the first is the shipped `tools/round_close.py::dispatcher_forwards_capture_owner()` return value that actually decides forwarding, the second the AST node class of every `integration_owner=` keyword argument in the dispatcher; negative control: `references/runtime-execution.md` as the skill subject plus `tools/round_close.py` as the flag reader and `tools/codex_wave.py` as the dispatcher -> `{'round_close_reader_sees_the_dispatcher_flag': True, 'dispatcher_integration_owner_literals': 0, 'skill_names_the_precondition_tool': True, 'skill_names_the_admission_flag': False, 'functions_read': 32}`, differing from the emission value in four of five keys.; negative control → ``{'round_close_reader_sees_the_dispatcher_flag': True, 'dispatcher_integration_owner_literals': 0, 'skill_names_the_precondition_tool': True, 'skill_names_the_admission_flag': False, 'functions_read': 32}``

#### What to do

1. In `tools/lifecycle_gate_dispatch.py::main`, register `parser.add_argument("--capture-owner", default="orchestrator:integration", help=...)` beside the existing `--capture-base` and `--capture-output`, so `tools/round_close.py::dispatcher_forwards_capture_owner` — which walks this module's AST for that exact constant — answers True. Keep the default string identical to `tools/round_close.py::INTEGRATION_CAPTURE_OWNER`.
2. In the same module, give `_commit_gated_plan` a `capture_owner: str = "orchestrator:integration"` parameter and replace the literal at line 920, `integration_owner="orchestrator:integration"`, with `integration_owner=capture_owner`; pass `args.capture_owner` from `main`'s `_commit_gated_plan(...)` call. Do not delete the default: it is what keeps the no-flag path behaving exactly as today.
3. In `tests/test_lifecycle_gate_dispatch.py`, add one test that a `--then-commit` dispatch given `--capture-owner orchestrator:report` writes `owner` as `orchestrator:report` into the `--capture-output` JSON, and one that a dispatch with no `--capture-owner` still writes `orchestrator:integration`. The existing assertion at line 1301, `self.assertEqual(capture["owner"], "orchestrator:integration")`, exercises the no-flag path and must stay green unedited — it is the reason step 2 keeps the default rather than making the option required.
4. In `impl-verify/SKILL.md`, immediately after the existing pre-launch sentence at line 385 and without changing one byte of it, add one sentence naming the executable route: run `python3 <resolved-toolkit>/tools/launch_preconditions.py --expected-base <HEAD> --admission-collection <the round's collection JSON>` and emit no verifier launch while it exits non-zero. Both `launch_preconditions.py` and `--admission-collection` must appear literally, because the third and fourth keys read exactly those strings.
5. Re-run the finding's `Read how` from the repository root and require `{'round_close_reader_sees_the_dispatcher_flag': True, 'dispatcher_integration_owner_literals': 0, 'skill_names_the_precondition_tool': True, 'skill_names_the_admission_flag': True, 'functions_read': 22}`; `functions_read` staying 22 is the proof the same dispatcher was read. Then run `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_launch_preconditions tests.test_lightweight_contract tests.test_skill_behaviour`.

Test-corpus grep, run before settling the reading, and what it found: (a) `tests/test_lightweight_contract.py:5005-5233` pins the current pre-launch sentence byte-for-byte, whitespace-collapsed, in BOTH `start-impl/SKILL.md` and `impl-verify/SKILL.md` through `VERIFIER_ADMISSION_SENTENCE`, `verifier_admission_defects`, `test_removing_the_admission_sentence_names_only_that_file` and `test_op_06_published_reading_names_the_probe_form_in_both_skills` — which is precisely why step 4 says add, never replace; simulated, `verifier_admission_defects` returned `[]` after the addition. (b) `tests/test_launch_preconditions.py:1416-1443` exercises `dispatcher_forwards_capture_owner` only against synthetic temporary files, so nothing pins the shipped dispatcher's answer to False. (c) `tests/test_skill_behaviour.py:3388-3399` pins `delivery["measured_max_skill"]` to the live maximum and asserts `invocation_bytes("start-impl") == 208710` exactly; `impl-verify`'s live invocation is 188,134 B, 20,576 B below it, and `impl-verify/SKILL.md` is 36,136 B against the 48,000 B target, so a roughly 200 B addition moves no pinned figure. Nothing in the corpus pins any of the five keys to the value the repair must produce.

Files these steps require that are NOT in the granted list: none. Deliberately excluded, each checked rather than assumed: `tools/round_close.py` needs no edit — its conditional forwarding flips on its own the moment the dispatcher registers the option, confirmed in the scratch simulation where only the dispatcher and the skill were patched; `tests/fixtures/skill-behaviour/context-budget.json` needs no edit per (c) above; `start-impl/SKILL.md:586` carries the identical pinned sentence and is left untouched, which breaks nothing because `verifier_admission_defects` only requires that sentence to be present — a symmetric routing sentence there would need its own scope grant; and `review-cycle/SKILL.md:383` still reads "the two launch preconditions" while `tools/launch_preconditions.py`'s docstring now says three, an observation for a separate card and not a step here.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-verify/SKILL.md`, `tests/test_lifecycle_gate_dispatch.py`, `tools/lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Re-card of IV-01: No reader binds an implementation report's `## Card results` evidence cell to the tree: falsifying a quoted va

**Source:** docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-01
**Severity/Priority:** ⚠️ high
**Workstream:** B — SKILL.md, test_lifecycle_gate_dispatch.py, lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**Emitted by round 16's verification and carded here without exception.** No reader binds an implementation report's `## Card results` evidence cell to the tree: falsifying a quoted value changes 0 of 7 report-text readers, while falsifying a `## Follow-up` register id changes 1. Round 16's own report shipped a reading taken before its integration correction because of it.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste the exact output; change bytes only where the row's own repair requires it, and never outside this card's `#### Scope`.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Step 6's recipe reports only the collisions it found and never the corpus it searched, and the committed regression test that pins the round-12 range 

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04
**Severity/Priority:** high
**Workstream:** C — SKILL.md, test_outcome_review_achieved_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**Step 6's recipe reports only the collisions it found and never the corpus it searched, and the committed regression test that pins the round-12 range to the bare string `0 collisions` makes adding that report impossible without editing the test in the same commit — an unsatisfiable pair that stays invisible until a writer implements it.** Measured now, from the repository root, through the committed test module's own extractor and runner rather than a copy of them: the shipped block run against the committed round-12 guide and range returns exactly `0 collisions` on 1 line (`step6_stdout '0 collisions'`, `stdout_lines 1`). An AST walk over that same block shows the identifiers its `print` calls reference are exactly `commit`, `first`, `hits`, `len`, `second` — every one a property of the hits it found, not one a property of what it searched, so no count of concurrent pairs, of pairs sharing a declared file, or of commit subjects naming two cards can reach the output at all. The other half is the contradiction: `RoundTwelveOwnRangeRegressionTests` asserts exactly one string constant, `0 collisions`, and it is byte-equal to the block's whole stdout (`pinned_constants ['0 collisions']`, `pinned_equals_stdout True`). Appending in memory the single non-vacuity line F-76 asks for, `print(f"arms: {len(pairs)} concurrent pairs")`, and running the real committed module fails **4 of its 20 tests**: `RoundTwelveOwnRangeRegressionTests.test_the_round_12_range_now_reads_zero_collisions`, `SubjectOrSharedFileCollisionTests.test_a_commit_whose_prose_names_a_disjoint_sibling_is_not_a_collision`, `test_a_commit_touching_the_jointly_owned_file_is_a_collision_unnamed`, and `test_a_subject_naming_both_cards_is_a_collision_off_their_own_files`. The tagless guard `test_rewriting_the_shipped_print_to_zero_collisions_is_rejected` stays green, because its branch reaches `raise SystemExit(0)` first. This is F-76 made durable: the round-15 outcome reviewer ran the recipe over `1e5cf07..1f0d5fa`, recorded `0 collisions`, and then had to state in prose what the recipe itself could not — 486 concurrent pairs of which **0 share a declared file**, 6 commits of which 4 name in their subject only their own agent's nine cards, so "Both arms of the collision test are therefore structurally unable to fire over this round's range", and `0 collisions` "is not evidence that packing was checked and found sound" (`docs/audits/outcome-review-operator-findings-20260907-1910-round-15-package-20260907-2211.md` lines 233-238). The same class is already settled one iteration earlier and is recorded here so it stays durable: F-75, `tools/round_close.py observe`'s `--previous` fallback to `— (first observation)` in both movement cells, silently at exit 0, which wrote `O(15)` as the cycle's first observation at iteration 15 with both movement cells empty — the exact cells the loop's stall terminator reads — reconstructed from the ledger's own arithmetic (O(13)'s 133 retained refs plus the seven refs `O(14)`'s `entered` cell names = 140, matching `O(14)`'s cardinality) to `left(15)` 32 and `entered(15)` 2. F-75 needs no work: the current tree already refuses it at `tools/round_close.py:841`, `if previous is None and iteration != 0:` raising `observe/previous: iteration {n} has no predecessor snapshot`, whose docstring cites `OP-02` and states the rule verbatim — "a movement nobody measured is never it". Step 6 is the same defect one round later, with an obstacle F-75's repair did not have to clear: a committed test byte-locked to the output that must grow. Repair shape: the block's terminal output gains the corpus figures beside the hit count while its first line stays byte-identical, Step 6's prose and the report template gain the arms-cannot-fire rule, and the four full-stdout equality assertions in `tests/test_outcome_review_achieved_contract.py` move to the collision-count line by position — the shape `test_the_full_scenario_names_exactly_the_two_real_collisions` already uses — with one new test that reddens if the figures are ever deleted again.

#### Reading at guide time

`python3 -c "import sys,ast,pathlib; sys.path.insert(0,'.'); import tests.test_outcome_review_achieved_contract as m; text=pathlib.Path('outcome-review/SKILL.md').read_text(encoding='utf-8'); tt=pathlib.Path('tests/test_outcome_review_achieved_contract.py').read_text(encoding='utf-8'); b=m.READING_BLOCK.search(text); src=b.group(1) if b else ''; out=m.run_reading_block(src, m.RoundTwelveOwnRangeRegressionTests.ROUND_12_GUIDE, m.RoundTwelveOwnRangeRegressionTests.ROUND_12_RANGE, cwd=m.ROOT).stdout.strip() if b else ''; printed=sorted({n.id for c in ast.walk(ast.parse(src)) if isinstance(c, ast.Call) and getattr(c.func, 'id', '')=='print' for arg in c.args for n in ast.walk(arg) if isinstance(n, ast.Name)}) if b else []; pinned=sorted({a.value for node in ast.walk(ast.parse(tt)) if isinstance(node, ast.ClassDef) and node.name=='RoundTwelveOwnRangeRegressionTests' for c in ast.walk(node) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr=='assertEqual' for a in c.args if isinstance(a, ast.Constant) and isinstance(a.value, str)}); print({'blocks_found': 1 if b else 0, 'step6_stdout': out, 'stdout_lines': len(out.splitlines()), 'printed_names': printed, 'pinned_constants': pinned, 'pinned_equals_stdout': bool(out) and pinned==[out], 'chars_read': len(text)+len(tt)})"` — run from the repository root.

Value at emission: ``{'blocks_found': 1, 'step6_stdout': '0 collisions', 'stdout_lines': 1, 'printed_names': ['commit', 'first', 'hits', 'len', 'second'], 'pinned_constants': ['0 collisions'], 'pinned_equals_stdout': True, 'chars_read': 58150}``

Proxy and control: proxy: the Step 6 block is located inside `outcome-review/SKILL.md` by the committed test module's own `READING_BLOCK` regular expression — the production extractor the shipped tests use, not a stand-in — and everything downstream is exact: the block is executed as a real subprocess by that module's own `run_reading_block` against the committed round-12 guide and range, its printed identifiers come from an AST walk of the `print` call arguments, and the asserted constants come from an AST walk of the `ClassDef` whose `name` equals `RoundTwelveOwnRangeRegressionTests`, with no substring, ordinal or line-number selection anywhere. Negative control: `impl-verify/SKILL.md` plus `tests/test_falsifiable_card_contract.py` -> `blocks_found 0`, `printed_names []`, `pinned_constants []`, `pinned_equals_stdout False`, `chars_read 275612`.; negative control → ``{'blocks_found': 0, 'step6_stdout': '', 'stdout_lines': 0, 'printed_names': [], 'pinned_constants': [], 'pinned_equals_stdout': False, 'chars_read': 275612}``

#### What to do

1. In `outcome-review/SKILL.md` Step 6, extend the shipped heredoc block so its output names the corpus it searched beside the hits it found. Keep the first line byte-identical to what it prints today — the count form and the `0 collisions` form — and print after it, on their own lines, three figures derived from data the block already computes: `len(pairs)` concurrent pairs; the number of those pairs for which `owned.get(first, set()) & owned.get(second, set())` is non-empty; and the number of commits in the range whose subject names two or more distinct card ids. Compute the third from the `named` set the existing loop already builds, so no second `git log` is added.
2. Leave the tagless early return untouched. The `unmeasurable - no per-wave agent card tags` branch must still reach `raise SystemExit(0)` before any of the new figures, because `assert_prints_the_tagless_literal` and `test_rewriting_the_shipped_print_to_zero_collisions_is_rejected` read that branch's output as the block's only output; measured, appending a figures line after the loop leaves that test green precisely because of this early return.
3. In the same file, state the rule the figures serve, in the prose above the block and in the report template's `- **Concurrent-pair collisions:**` field (currently lines 255-258 and 388-389): a run where both arms are structurally unable to fire records the three figures and says so out loud, exactly as a proxy owes a negative control. The template's enumeration of legal values must admit the figures beside the verbatim count so a future report author is not told to record a string the recipe no longer emits.
4. In `tests/test_outcome_review_achieved_contract.py`, move the four assertions that pin the block's whole stdout onto the collision-count line by position, the shape `test_the_full_scenario_names_exactly_the_two_real_collisions` already uses (`result.stdout.strip().splitlines()[0]`). The four are `RoundTwelveOwnRangeRegressionTests.test_the_round_12_range_now_reads_zero_collisions` and, in `SubjectOrSharedFileCollisionTests`, `test_a_commit_whose_prose_names_a_disjoint_sibling_is_not_a_collision`, `test_a_commit_touching_the_jointly_owned_file_is_a_collision_unnamed` and `test_a_subject_naming_both_cards_is_a_collision_off_their_own_files`. The last two also assert `len(lines) == 2`; replace that length assertion with an explicit index of the collision detail line, never a new fixed length, or the same lock returns in a different shape.
5. In the same module, add one test that reddens when the figures are absent: run the real shipped block over `PACKING_FIXTURE_GUIDE` and its `PackingCollisionRepo`, assert the output names a non-zero concurrent-pair count and a non-zero shared-file pair count; then add a second case over a guide whose agents own disjoint file sets, asserting the shared-file pair count is 0 and that the output says so — the round-15 shape, where `0 collisions` was true and carried no information. Read the figure labels out of the skill text the way `TAGLESS_BRANCH` and `ZERO_COLLISION_BRANCH` already do, so deleting a label from the skill reddens this module instead of silently degrading the reading.
6. Re-run `python3 -m unittest tests.test_outcome_review_achieved_contract`, then the published gate block in `CLAUDE.md`.
Files outside the granted two: none are required, and this was checked rather than assumed. No other test module extracts or asserts this block — `extract_reading_block` and `READING_BLOCK` appear in no other `tests/*.py`, and the other `Step 6` hits in the suite belong to `impl-guide`'s unrelated `### Step 6: Save and display`. No budget artifact is touched: `outcome-review/SKILL.md` measures 32,510 B against the 48,000 B target, and its binding context family is `delivery` with 100,165 B of headroom, so neither `tools/skill_payload_budget.py` nor `tests/fixtures/skill-behaviour/context-budget.json` is in scope. The 14 committed reports carrying a `**Concurrent-pair collisions:**` line are immutable lifecycle artifacts and must not be edited; the format change is prospective from this round's report onward. `tools/round_close.py` is explicitly NOT in scope — F-75's fallback is already refused there at line 841 and needs no work.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_outcome_review_achieved_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Re-card of IV-02: `wave_gate_record_defects` has 0 callers outside its own module across 85 tracked Python files and returns 1 d

**Source:** docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-02
**Severity/Priority:** ⚠️ med.
**Workstream:** C — SKILL.md, test_outcome_review_achieved_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**Emitted by round 16's verification and carded here without exception.** `wave_gate_record_defects` has 0 callers outside its own module across 85 tracked Python files and returns 1 defect on round 16's own `Wave gate exit status` field — a reader that is never run by anything that gates.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-02' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste the exact output; change bytes only where the row's own repair requires it, and never outside this card's `#### Scope`.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Nothing in the toolkit reads a `## Card results` evidence cell, so a reading copied from a writer worktree ships unchallenged into a tree where it is 

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** D — test_report_content_contract.py, round_close.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**Nothing in the toolkit reads a `## Card results` evidence cell, so a reading copied from a writer worktree ships unchallenged into a tree where it is false.** Round 16's implementation report (`docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-impl-report-20260908-0100.md`) records `IMPL-5`'s evidence as `ownership_guard_line: 759` with `integration_ownership_refusal: True`; the round's verifier dated that line number across the round's own commits — 739 at `0f38834`, 759 at `6b51f9b`, `3a4eef8` and `7165b92`, 794 at `31a76eb` and `9fd7acc` — and showed the recorded value is the reading at `6b51f9b`, taken before the integration boundary correction and unobtainable at the report's own declared `**Result commit:** 9fd7acced24cd47ff2af4b8fc819058bf9545719`. The cell names no commit at all: zero backticked 7-to-40 hex spans occur in that row, and the row is even truncated mid-sentence, ending "`ownership_guard_line: 739` — the ". Measured now over the live readers: `tests/test_report_content_contract.py` exposes 7 report-text readers whose first parameter is `text`; neutering every mapping literal across the whole 6,854-character `## Card results` section of that report (10 rows, 10 opening and 9 closing braces) changes the output of 0 of the 7, and their combined baseline error count on the unmutated report is 0. The writer side is equally open: `tools.round_close.render_report` accepts a card whose evidence quotes `{'ownership_guard_line': 424242}` with no commit named and ships the fabricated figure verbatim into the rendered report. The negative control shows the harness is alive and that the toolkit already knows how to bind a reading — doing the same to the `## Summary` section flags 1 of the same 7 readers (`whole_tree_reading_errors`), because `**Final tests:**` must name its measurement commit while a card's re-run reading need not. Repair shape: `render_report` refuses a card evidence cell that quotes a mapping literal without naming the report's own result commit, and a new prospective report-text reader beside `register_claim_errors` refuses the same thing over a report's committed bytes. Recorded in this cycle's failure register as `F-79`, observed while round 16 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,inspect,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as M;import tools.round_close as RC;P='docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-impl-report-20260908-0100.md';G='docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md';t=pathlib.Path(P).read_text();R=[f for n,f in vars(M).items() if n.endswith('_errors') and inspect.isfunction(f) and list(inspect.signature(f).parameters)[:1]==['text']];b={f.__name__:f(t) for f in R};i=t.index('## Card results');j=t.index(chr(10)+'## ',i+1);m=t[:i]+t[i:j].replace('{','(').replace('}',')')+t[j:];flagged=sorted(f.__name__ for f in R if f(m)!=b[f.__name__]);T=RC.report_template(pathlib.Path('start-impl/SKILL.md'));L,S=RC.template_shape(T);q=chr(39);PG=pathlib.Path(G);facts={'title':'probe','delivery_round':'1 of 1','source':chr(96)+G+chr(96),'summary':dict.fromkeys(L,'recorded'),'sections':dict.fromkeys(S,'none'),'cards':[{'card':G+'#IMPL-5','outcome':'implemented','evidence':'reading re-run: {'+q+'ownership_guard_line'+q+': 424242}'}]};er='';exec('try:\n out=RC.render_report(T,PG,facts)\nexcept Exception as e:\n out=str();er=type(e).__name__');print({'readers_run':len(R),'baseline_errors':sum(len(v) for v in b.values()),'mutation_applied':m!=t,'card_results_flagged_by':flagged,'render_report_accepted_unstamped_reading':er=='','render_refusal':er,'fabricated_value_shipped':'424242' in out})"` — run from the repository root.

Value at emission: ``{'readers_run': 7, 'baseline_errors': 0, 'mutation_applied': True, 'card_results_flagged_by': [], 'render_report_accepted_unstamped_reading': True, 'render_refusal': '', 'fabricated_value_shipped': True}``

Proxy and control: proxy: the reader set is matched by the name suffix `_errors` plus a first parameter literally named `text` over the real imported `tests.test_report_content_contract`, and the `## Card results` span is located by exact index of its heading up to the next section marker rather than by a parser; the mutation inside that span, the `render_report` call and every printed count are exact operations on real bytes and the real writer. negative control: the `## Summary` section and a guide-checked Scope claim substituted for the card section and the quoted reading -> `summary_flagged_by` `['whole_tree_reading_errors']` with `render_report_accepted_unstamped_reading` False, against `card_results_flagged_by` `[]` with True, executed at emission.; negative control → ``{'readers_run': 7, 'baseline_errors': 0, 'mutation_applied': True, 'summary_flagged_by': ['whole_tree_reading_errors'], 'render_report_accepted_unstamped_reading': False, 'render_refusal': 'RoundCloseError', 'fabricated_value_shipped': False}``

#### What to do

1. In `tools/round_close.py`, extend `render_report`'s per-card loop, beside the existing `SCOPE_EVIDENCE_CLAIM` check, with a reading-stamp refusal: when a card's `evidence` string contains a mapping literal (an opening brace with a matching closing brace), require the same cell to carry a backticked 7-to-40 hex span, and require that span to be a prefix-compatible match of the value the facts' `summary` carries under the template's own `Result commit` label. Raise `RoundCloseError` naming the card and both commits otherwise. Refuse a strict ancestor of the result commit by name too, because round 16's defect was precisely a reading taken at ancestor `6b51f9b` of result commit `9fd7acc`. Scope the rule to cells that quote a mapping literal, never to every cell.
2. In `tests/test_round_close.py`, add four cases to `RoundCloseReportTests`: a stamped mapping cell renders, an unstamped one refuses naming the card, one stamped with a commit that is not the declared result commit refuses, and a cell with no mapping literal is still unchecked. This file is NOT in the finding's originally named repair set and must be granted in the card's Scope.
3. In `tests/test_report_content_contract.py`, add `card_result_reading_errors(text, *, record=None, root=ROOT)` beside `register_claim_errors`, reusing that neighbourhood's existing helpers (`_visible_section_lines`, `MEASUREMENT_COMMIT_SPAN`, `_report_field_value` with `RESULT_COMMIT_FIELD_LINE`, `_commit_is_ancestor`). It walks each `## Card results` row, and for every Evidence cell carrying a mapping literal returns an error unless the cell names a commit equal to the report's own `**Result commit:**`. Its unit tests carry `gate_scope(STAGED_ARTIFACT_SCOPE)`.
4. Give the sweep its OWN rule commit. Add a new `CARD_READING_RULE_COMMIT` set to round 17's base commit and a new `CORPUS_SWEEP_SCOPE` test class for it. Do NOT add the reader to `ClaimResolutionBindingTests`: its `CLAIM_RESOLUTION_RULE_COMMIT` is `0f38834`, the round-16 report was added at `1645771` which is a descendant of it, so reusing that constant would sweep an immutable committed artifact the new rule condemns and leave the suite permanently red with no legal repair.
5. Amend the writer-facing contract so the refusal is not a surprise: `start-impl/SKILL.md` beside its existing line "A `## Card results` DoD figure may not exceed the bullets evidenced.", and `references/review-lifecycle.md` at its `## Card results` block, each gain one sentence saying a cell quoting a re-run reading names the commit it was read at and that commit is the report's own result commit. Both files are NOT in the finding's originally named repair set and must be granted in the card's Scope. `start-impl/SKILL.md` is 44,987 bytes against the 48,000-byte target, so one sentence fits; re-run `python3 tools/skill_payload_budget.py` and the `delivery` context-budget family check afterwards.
6. Files this repair requires beyond the two named in the finding's expected set, stated so a card's Scope grants them up front: `tests/test_round_close.py`, `start-impl/SKILL.md`, `references/review-lifecycle.md`. No committed lifecycle artifact is edited, and the round-16 report stays immutable.
7. Grep result for committed pins on the required outputs, run before proposing this: `tests/test_round_close.py` builds evidence cells as the plain string "a commit" at lines 764 and 951 and asserts at `test_evidence_naming_no_scope_claim_is_unchecked` that a cell with no scope claim renders, plus two Scope-claim fixtures at lines 803 and 817; none of the five quotes a mapping literal, so a mapping-scoped rule leaves every one of them green. No test pins the number of `_errors` readers in `tests/test_report_content_contract.py`; the pinned counts in `tests/test_gate_reader_scope_contract.py` at lines 312, 313, 328 and 335 count gate-reader MODULES (10, 7, 11, 10), which adding a reader inside an existing module does not move.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: The round record `tests/test_codex_wave.py` commits is still a shape the system never produces: the toolkit's own classifier reads its lifecycle role 

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** E — test_codex_wave.py, test_lightweight_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 3192 tests in 272.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `020a5f360f6d185d781617f5abd6639f700f828b`

#### Context

**The round record `tests/test_codex_wave.py` commits is still a shape the system never produces: the toolkit's own classifier reads its lifecycle role as `unknown`, and the module stays green only because the integration boundary admits by bare directory prefix and asks nothing about what the artifact is.** Measured now at `bec1bc8`: `references/finding_guard.py`'s `_classify_lifecycle`, run over the two records the module commits through its module-level `git()` helper (lines 786-790 and 948-952, both the path `docs/impl-guides/report.md` with the body `# round record` and a newline), returns role `unknown` with reason `unsupported lifecycle shape selects the full safe superset`; the same reader, in the same run, returns `implementation` for a real committed integration record (`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-impl-report-20260803-1021.md`), so the reader discriminates and it is the fixture that is off-shape. The looseness that hides it is exact: `INTEGRATION_BOUNDARY` at `tools/round_evidence.py:128` is three directory strings, and `outside_ownership` at `tools/round_evidence.py:136-146` admits a path when it equals a boundary or starts with a boundary ending in a slash — a prefix test with no notion of role, so any name under `docs/impl-guides/` carrying any bytes passes. That is the whole distance round 16's `F-78` repair travelled: the record moved from `report.md` at the repository root to `docs/impl-guides/report.md`, far enough to satisfy the prefix and no further, which left the fixture modelling the integration writer's own record as a file no lifecycle role recognises. Scope of the class today, from the same AST reading run over all 60 Python files under `tests/`: exactly one of them commits any path under `docs/audits/`, `docs/cycle-state/` or `docs/impl-guides/` — this module — and its derived role set is `['unknown']`; `tests/test_round_evidence.py`, the module that owns the `outside guide ownership` refusal tests, commits none at all (36 `write_text` constants read, zero records), so nothing else in the corpus exercises a real integration record either. The consequence is the F-78 consequence unrepaired: `CodexWaveCloseTests` is the only end-to-end proof that a wave's integration pass admits exactly the bytes a real round produces, and the artifact it uses to prove it is one a real round cannot produce, so any future rule that reads the record rather than its directory will fail here for a fixture reason and be indistinguishable from a regression in the delivered card. Repair shape: give the fixture record the shape of the thing it stands for — a real implementation-report blob whose derived role is `implementation` — and add one corpus reader that refuses an `unknown` or `ambiguous` lifecycle role for any record a test fixture commits into a lifecycle directory, so the next fixture that models an impossible artifact reddens by name instead of passing on a prefix.

#### Reading at guide time

`python3 -c "import ast,importlib.util,pathlib,sys;s=importlib.util.spec_from_file_location('fg','references/finding_guard.py');g=importlib.util.module_from_spec(s);sys.modules['fg']=g;s.loader.exec_module(g);r='docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-impl-report-20260803-1021.md';p=pathlib.Path('tests/test_codex_wave.py');t=ast.parse(p.read_bytes().decode());W=sorted((n.lineno,n.args[0].value) for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='write_text' and n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str));P=sorted({(n.lineno,a.value) for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='git' for a in n.args if isinstance(a,ast.Constant) and isinstance(a.value,str) and a.value.startswith(('docs/audits/','docs/cycle-state/','docs/impl-guides/'))});R=[(q,[c for l,c in W if l<k][-1]) for k,q in P if [c for l,c in W if l<k]];print({'module':str(p),'write_text_constants_read':len(W),'committed_records':R,'derived_roles':sorted({str(g._classify_lifecycle(q,c)[0]) for q,c in R}),'derived_reasons':sorted({g._classify_lifecycle(q,c)[2] for q,c in R}),'real_record_role':str(g._classify_lifecycle(r,pathlib.Path(r).read_text(encoding='utf-8'))[0])})"` — run from the repository root.

Value at emission: ``{'module': 'tests/test_codex_wave.py', 'write_text_constants_read': 11, 'committed_records': [('docs/impl-guides/report.md', '# round record\n'), ('docs/impl-guides/report.md', '# round record\n')], 'derived_roles': ['unknown'], 'derived_reasons': ['unsupported lifecycle shape selects the full safe superset'], 'real_record_role': 'implementation'}``

Proxy and control: proxy: each lifecycle-directory path argument of a module-level `git()` call, paired with the nearest preceding `write_text` string constant in source order; a path assembled segment-wise or a body built from a non-constant expression is not reached by the pairing; negative control → ``{'module': 'tests/test_round_evidence.py', 'write_text_constants_read': 36, 'committed_records': [], 'derived_roles': [], 'derived_reasons': [], 'real_record_role': 'implementation'}``

#### What to do

1. In `tests/test_codex_wave.py`, replace the round record both `CodexWaveCloseTests` sites write. At lines 786-790 (`test_a_two_writer_wave_closes_through_the_tool_end_to_end`) and 948-952 (`test_the_integration_pass_refuses_a_dirty_primary_and_a_tier_mismatch`), keep the path under `docs/impl-guides/` so `INTEGRATION_BOUNDARY` still admits it, but give it a name and a body a real integration record has: a minute-stamped `-impl-report-` name, and a blob carrying a `## Card results` section over the fixture's own `IMPL-1` and `IMPL-2` plus the five-field `## Handoff` block. Do not retype that blob from memory — the smallest valid implementation report already exists in this repository as the `REPEAT_IMPL_REPORT` constant in `tests/test_lightweight_contract.py` (defined just below `REPEAT_GUIDE_PATH`); build the fixture body from that shape. Verified before writing this: `_classify_lifecycle` returns `(StagedRole.IMPLEMENTATION, 'handoff+results', 'Card results shape in staged blob')` for that shape at a `…-impl-report-20260802-2330.md` path, so the reading moves from `['unknown']` to `['implementation']`.
2. In the same file, update the one committed assertion that pins the old literal: line 822 asserts the integration capture's `owned_paths` union is `a.py`, `b.py` and `docs/impl-guides/report.md`. Change that third element to the new path. Corpus grep for `impl-guides/report.md` before doing so returns exactly four hits: `tests/test_codex_wave.py:789`, `:822`, `:951`, and one prose cell in the immutable failure register `docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md:92` recording the F-78 repair. No other test module pins this literal and no committed test pins the required `implementation` outcome to a different value, so the rename is confined to the granted file and the register stays untouched.
3. In `tests/test_lightweight_contract.py`, add one corpus sweep that makes this class visible for the next fixture. Derive, for every tracked Python file under `tests/`, the records that file commits into `docs/audits/`, `docs/cycle-state/` or `docs/impl-guides/` — the same AST pairing this finding's `Read how` uses — and assert that `GUARD._classify_lifecycle` returns neither `StagedRole.UNKNOWN` nor `StagedRole.AMBIGUOUS` for any of them, failing with the offending module, path and derived reason. `GUARD` is already bound at line 65 of that file and `gate_scope` plus `CORPUS_SWEEP_SCOPE` are already imported at lines 43-48, so declare the new test `@gate_scope(CORPUS_SWEEP_SCOPE)` — its subject is a set of live tracked paths. Leaving it undeclared is also safe (an undeclared test runs in both gates), so no edit to `tests/gate_scope.py` is needed.
4. Guard the sweep against the failure mode this finding's own reading has: a path assembled segment-wise, or a body built from an f-string, is not reached by the pairing. Fail closed rather than silently skipping — where a lifecycle-directory path is committed but no constant body can be paired with it, the sweep should report that pair as unreadable and fail, so a fixture cannot escape by interpolating its record.
5. Files this repair requires beyond the two granted: none. The reader and the fixture both live in `tests/test_codex_wave.py` and `tests/test_lightweight_contract.py`; `references/finding_guard.py`, `tools/round_evidence.py` and `references/review-lifecycle.md` are read by the repair but not changed by it — the repair is the fixture's, not the rule's, exactly as F-78 recorded.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_codex_wave.py`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_codex_wave tests.test_lightweight_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: SKILL.md, review-lifecycle.md, test_falsifiable_card_contract.py and 3 more** — IMPL-1, IMPL-2, IMPL-3 — files: `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_round_evidence.py`, `tests/test_runtime_execution_contract.py`, `tools/round_evidence.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: SKILL.md, test_lifecycle_gate_dispatch.py, lifecycle_gate_dispatch.py** — IMPL-4, IMPL-5 — files: `impl-verify/SKILL.md`, `tests/test_lifecycle_gate_dispatch.py`, `tools/lifecycle_gate_dispatch.py` — complexity: M — reasoning: high
- **Agent 3 — Workstream C: SKILL.md, test_outcome_review_achieved_contract.py** — IMPL-6, IMPL-7 — files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py` — complexity: M — reasoning: high
- **Agent 4 — Workstream D: test_report_content_contract.py, round_close.py** — IMPL-8 — files: `tests/test_report_content_contract.py`, `tools/round_close.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: test_codex_wave.py, test_lightweight_contract.py** — IMPL-9 — files: `tests/test_codex_wave.py`, `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 16's, retain this round's generated inputs under `docs/cycle-state/evidence/round-17/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 5 | 9 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-0227-round-17-package.md`, `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md`
- Scope: `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-01`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-05`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-02`, `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-01`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04`, `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-02`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07`
- State: `planned`
- Evidence: `85d7f6441cee775d3ee9eb74663471b9d6388b0c`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md`
