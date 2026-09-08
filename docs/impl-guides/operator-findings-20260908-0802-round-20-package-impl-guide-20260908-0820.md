*plumbrule v14.0.0*

# Implementation guide — the round-20 package: the relation reader survives emphasis, and the creation reader learns its verb

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-0802-round-20-package.md`
**Source:** `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md`
**Generated:** 2026-09-08 08:20:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `f1ac6f6`

## Why this guide

Two failure rows remain from this session and both are against the orchestrator's own work rather than any writer's. 5 cards, 4 agents, one wave. Two cards close those rows; three re-card the `IV` rows round 19's verification emitted. `IMPL-1` is the round's subject: the relation reader delivered one round ago returns `do-not-touch` for a plain prohibition and `change` for the emphasised spelling of the same sentence. Every reading below was executed at `f1ac6f6` and re-executed independently by the orchestrator. Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 5 refs clear the `medium` filter or are round 19's own rows. No rejection, `landed` or `discharged` row is proposed. `IMPL-1` carries a constraint its own finding states: the repair must **keep** the creation reader's single true positive on round 12's committed guide while dropping the two false ones, because trading two false positives for one false negative ships a card whose writer cannot satisfy it — a cost this cycle has already paid twice.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-03`** — IMPL-2: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-02`** — IMPL-3: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-01`** — IMPL-4: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-02`** — IMPL-5: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.

### Tier (D-15)

Standard by default. The agent carrying `OP-01` runs `high` for the written architectural reason `D-15` admits: it changes how three shipped readers derive an obligation from prose, on a mandatory-path file, and must do so without losing the one true positive in the live corpus. Every other agent is `standard`.

### Paperwork spinning (Step 1.8)

Derived. Three subjects are second cardings — round 19's three `IV` rows — and each states what changed on its own card. The other two are first cardings of rows round 19 recorded about the orchestrator's own work.

### Hazards for the writers

1. **Your card's reading must be able to fail after you are done.** Re-run it at the end and confirm it returns a value different from its recorded one; if it does not, say so plainly rather than adjusting the repair to suit the cell.
1a. **For every path your steps name, say whether you change it, only cite it, or must not touch it.** Three failure rows of this session exist because neither a human nor a derivation could tell those apart, and this round's own subject is a reader that gets the answer backwards when the sentence is emphasised.
2. **Mandatory-path files.** `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md` and `references/review-lifecycle.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, and run `python3 tools/skill_payload_budget.py` if you touched any `*/SKILL.md`.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: `card_required_new_path_defects` derives a creation obligation from the preposition `into` and never asks the module's own verb reader what the step m

**Source:** docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-01
**Severity/Priority:** high
**Workstream:** A — SKILL.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3271 tests in 237.1s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `cc38c943104d9df048510d74e86a6d34556adf3b`

#### Context

**`card_required_new_path_defects` derives a creation obligation from the preposition `into` and never asks the module's own verb reader what the step meant, so on round 18's committed guide both defects it emits name `references/impl-guide-areas-NN-NN.md` — a placeholder pattern no writer can produce — taken from a step whose own opening imperative is "Do **not** move".** `modification_relation`, the change/cite/do-not-touch reader this module ships, has exactly one caller: `required_modification_paths`. `inspect.getsource(card_required_new_path_defects)` does not contain its name (`creation_reader_consults_modification_relation: False`), and neither does the removal reader. Measured on the round-18 guide (6 cards): `creation_defects: 2`, `claimed_paths: ['references/impl-guide-areas-NN-NN.md']`, and the entire span `CREATION_TARGET` matched before the path is `'into '` — the preposition it lists beside `create`, `creates`, `creating`, not a verb. The sentence that produced it defers the work outright: "Shrinking `impl-guide/SKILL.md` into `references/impl-guide-areas-NN-NN.md` is the content answer D-42 names and stays its own card", and the step it sits in opens `7. Do **not** move`. The claiming `into` is 260 characters downstream of that prohibition. The same shape is why round 17's `IMPL-9` is claimed too: its step opens `3. In tests/test_lightweight_contract.py, add one corpus sweep`, and the `into` that claimed `docs/audits/` is describing what other files commit, not what the card creates — one directory taken from a list of three by ordinal position. The one true positive in the whole live corpus, round 12's `IMPL-67`, has the same `'into '` lead but 29 characters after its own line start, immediately governed by `1. Move the section verbatim`. So the discriminator is the step's governing imperative, and the module already ships that anchoring in `REMOVAL_TARGET` (`^(?:(?:[-*]` plus a numbered form `)\s+)?(?:delete, remove)`) for exactly this problem — the creation reader is the one kind that never adopted it. The writer side has the matching hole: `impl-guide/SKILL.md`'s three-relation sentence ("Say which of the three relations a step means, because only one is a change") sits at the end of the **change** paragraph and governs only it, while the creation paragraph above derives new paths "not from what is on disk" — deliberately disabling the one filter that would have dropped an unproducible name — and the file already names `YYYYMMDD-HHMM` as "a placeholder no writer can produce" without naming the `NN-NN` class beside it. This is the half round 19's own guide wrote out of scope by name ("It belongs to its own card with its own re-record"), and it is `F-90`'s third instance: a placeholder file name read as a required creation, arriving from the derivation side rather than the human one. Repair shape: `CREATION_TARGET`'s match is anchored at the step's own line start the way `REMOVAL_TARGET` is, its lead is passed through `modification_relation` with `POST_VERB_NEGATION` extended to reach a negation carried inside emphasis markers (`Do **not** move` currently returns `None` where `Do not move` matches), a claimed new path carrying an unproducible placeholder run is refused by name, and `impl-guide/SKILL.md`'s three-relation sentence is re-sited to govern the creation paragraph as well as the change one.

#### Reading at guide time

`python3 -c "import sys,inspect;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as m;p='docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md';t=(m.ROOT/p).read_text(encoding='utf-8');d=m.card_required_new_path_defects(t);h=[(x.group(0)[:-(len(x.group(1))+2)],x.group(1)) for i,b in m.implementation_card_blocks(t) for x in m.CREATION_TARGET.finditer(m.card_subsection(b,'What to do')) if m.REPOSITORY_PATH.match(x.group(1))];print({'cards':len(m.implementation_card_blocks(t)),'creation_defects':len(d),'claimed_paths':[c for l,c in h],'lead_that_claimed_them':[l for l,c in h],'unproducible_placeholder_paths':[c for l,c in h if 'NN-NN' in c],'creation_reader_consults_modification_relation':'modification_relation' in inspect.getsource(m.card_required_new_path_defects)})"` — run from the repository root.

Value at emission: ``{'cards': 6, 'creation_defects': 2, 'claimed_paths': ['references/impl-guide-areas-NN-NN.md'], 'lead_that_claimed_them': ['into '], 'unproducible_placeholder_paths': ['references/impl-guide-areas-NN-NN.md'], 'creation_reader_consults_modification_relation': False}``

Proxy and control: proxy: the substring `NN-NN` stands for the class of claimed path names no writer can produce, the same class `impl-guide/SKILL.md` already names as `YYYYMMDD-HHMM`; negative control: round 12's guide, whose claimed path is `references/managed-probe-worktrees.md` -> `unproducible_placeholder_paths: []` while `creation_defects` stays 2. Every other key is exact — `card_required_new_path_defects`, `CREATION_TARGET`, `REPOSITORY_PATH`, `implementation_card_blocks` and `card_subsection` are the shipped readers themselves, run over the committed guides' own bytes, and `creation_reader_consults_modification_relation` reads the function's real source.; negative control → ``{'cards': 78, 'creation_defects': 2, 'claimed_paths': ['references/managed-probe-worktrees.md'], 'lead_that_claimed_them': ['into '], 'unproducible_placeholder_paths': [], 'creation_reader_consults_modification_relation': False}``

#### What to do

1. In `tests/test_runtime_execution_contract.py`, anchor `CREATION_TARGET` at the step's own line start the way `REMOVAL_TARGET` already is — an optional bullet or numbered prefix, then the step's governing verb — instead of matching a bare `into` anywhere in a card's prose. The three live matches are the whole evidence set: round 12's is 29 characters after its line start behind `1. Move the section verbatim`, round 18's is 260 characters after a step opening `7. Do **not** move`, and round 17's is mid-clause behind a step opening `3. In tests/test_lightweight_contract.py, add one corpus sweep`.
2. In the same file, pass the matched lead through `modification_relation` exactly as `required_modification_paths` does, so `change`, `cite` and `do-not-touch` govern creation too. Extend `POST_VERB_NEGATION` to reach a negation carried inside emphasis markers: today `POST_VERB_NEGATION.search('Do not move')` matches and `POST_VERB_NEGATION.search('Do **not** move')` returns `None`, which is the exact byte difference between the two forms of the same prohibition. Add both forms as cases so the repair is read, not assumed.
3. In the same file, refuse a claimed new path whose name carries an unproducible placeholder run rather than emitting it as an obligation, and name the refusal in the defect text so a writer sees which class was rejected. Round 19's `EFF-01` created a real instance of that naming pattern under `references/`; the placeholder is still not it, which is why an existence filter is not the answer and the paragraph in `impl-guide/SKILL.md` that forbids one stays as written.
4. In the same file at line 11047, move `BoundarySkippedGuideTests.test_each_boundary_skipped_guide_carries_its_recorded_defects` from `len(skipped[self.ROUND_18_GUIDE]) == 5` to 3, and re-read `len(skipped[self.ROUND_17_GUIDE]) == 10` at line 11046 in the same card. Round 17's `IMPL-9` `docs/audits/` pair sits inside that 10 and is claimed by the same preposition, so this repair is expected to move it as well; the card re-records the measured figure rather than preserving it. The two `assertIn` assertions in `test_the_round_18_record_names_its_own_scope_floor_defects` read source-finding defects only and must still pass unchanged. `test_the_round_17_record_names_the_iv_01_pairs_and_the_creation_pairs` asserts the `IMPL-9` creation pair is present; decide it explicitly in the card, with the measurement, rather than letting it fail as a side effect.
5. In the same file, keep the round-12 true positive green: `RequiredNewPathTests.test_the_round_12_guide_carries_the_measured_defect` must still report both `references/managed-probe-worktrees.md` defects after the change, and `test_this_guide_declares_every_path_its_cards_must_create` must still read `[]`. That test pair is the repair's own regression floor.
6. In `impl-guide/SKILL.md`, re-site the existing sentence "Say which of the three relations a step means, because only one is a change: a path a step merely cites as its source, or forbids touching, is not a required change and is unioned into neither the `Scope` section nor the agent line" so it governs the `- New files:` paragraph as well as the change paragraph it currently ends, and add the `NN-NN` form beside the `YYYYMMDD-HHMM` placeholder clause the file already carries. Do this by re-siting and extending existing text, not by adding a paragraph: the file is at 47,412 B with 588 B of headroom against the 48,000 B target, and `D-42` is due again below 500 B. Do not move `TARGET_BYTES`.
7. Verb per path this recommendation names, so no derived scope has to guess. CHANGE: `tests/test_runtime_execution_contract.py`, `impl-guide/SKILL.md`. MUST NOT TOUCH, immutable committed artifacts read only as measurement subjects: `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`, `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md`. CITE ONLY, named as evidence and left untouched: `references/impl-guide-areas-01-09.md`, `tests/test_lightweight_contract.py`, `references/managed-probe-worktrees.md`, `docs/audits/`. `tests/gate_scope.py` is named here for one reason only, that `F-90`'s failed derivation swept it in: it is not in this repair's scope and must not be touched.
8. Grep of the test corpus for anything pinning the required output, as run: `grep -rn "impl-guide-areas" tests/` returns no test file, only a `headroom_acknowledgement` string in `tests/fixtures/skill-behaviour/context-budget.json`, so the placeholder defect itself is unpinned. `grep -rn "ROUND_18_GUIDE" tests/` returns only `tests/test_runtime_execution_contract.py` lines 11031, 11043, 11047 and 11071. The single pin on this output is the `== 5` at line 11047, which step 4 moves. `grep -rn "round-18-package-impl-guide-20260908-0438" tests/` returns nothing, so no other module names that guide.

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

### IMPL-2: Card of IV-03: A missing test against `IMPL-2`'s delivered relation reader

**Source:** docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-03
**Severity/Priority:** ⚠️ med.
**Workstream:** A — SKILL.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3271 tests in 237.1s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `cc38c943104d9df048510d74e86a6d34556adf3b`

#### Context

**Emitted by round 19's verification and carded here without exception.** A missing test against `IMPL-2`'s delivered relation reader.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-03' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output. 2. Repair only what the row names, and never outside this card's the Scope section. 3. Re-run the reading and record whether it moved.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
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

### IMPL-3: Round 19's F-91 repair replaced an unconditional pin with a guarded branch that has never executed and cannot pass, so `tests/test_skill_payload_budge

**Source:** docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-02
**Severity/Priority:** high
**Workstream:** B — test_lightweight_contract.py, test_skill_payload_budget.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 3271 tests in 237.1s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `cc38c943104d9df048510d74e86a6d34556adf3b`

#### Context

**Round 19's F-91 repair replaced an unconditional pin with a guarded branch that has never executed and cannot pass, so `tests/test_skill_payload_budget.py` still asserts nothing at all on the side of the floor it was rewritten to cover.** The rewrite left `TargetExemptionTests.test_main_reports_no_exemption_when_the_list_is_empty` holding a derived count, `assertEqual(1 if shortfall else 0, len(headroom))`, plus a guarded figure check, `assertIn(f"{shortfall:,} B", headroom[0])` at `tests/test_skill_payload_budget.py:417`. At HEAD `impl-guide` binds at 47,412 B against `TARGET_BYTES` 48,000 B, so headroom is 588 B, `HEADROOM_FLOOR_BYTES` is 500 B and `headroom_shortfall` returns 0 — the guard is false and the branch is dead. Force only the condition the warning reports — saturate the binding measurement to `TARGET_BYTES - 1`, giving headroom 1 B and shortfall 499 B — and run the real test method through `unittest.TextTestRunner`: the outcome is `failure`, `AssertionError: '499 B' not found in 'headroom: impl-guide leaves 1 B under the 48000 B target, under the 500 B floor; the recorded rule re-derives 53000 B, over the 50000 B hard cap, ...'`. The cause is exact rather than incidental: `main` at `tools/skill_payload_budget.py:332` prints the headroom `TARGET_BYTES - binding.bytes`, the target, the floor and the re-derived rule target, and never prints the shortfall at all. Swept over all 500 reachable shortfall values the assertion passes at 4 and every one of those is a substring accident — headroom 0 matching the literal `500 B floor`, headroom 250 matching its own `250 B`, `50 B` inside `450 B`, `5 B` inside `495 B` — and fails at the other 496. The correct shape already exists one class away: the sibling `HeadroomRuleTests.test_main_prints_one_headroom_line_when_the_floor_is_breached` asserts `f"1 B under the {TARGET_BYTES} B target"`, a figure `main` really emits, and passes under identical forcing. Round 19's own verification saw the unreachability and recorded it verbatim as "Recorded rather than claimed as exercised" (`docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md:143`) without asking whether the branch would pass. That is F-91's own lesson arriving one level up: the writer asked what the test should say once the warning was gone, and nobody asked what it should say when the warning comes back — an answer that is unreadable precisely because the tree is currently on the healthy side of the floor. FORWARD DISCRIMINATION: the reading executes the real test method and reads `TestResult.wasSuccessful()`; it returns `failure` on this pre-repair tree and `pass` once step 1 lands. It samples no set the repair widens (the class and method are named literally in the command), counts nothing the recommendation forbids changing, and requires no output another committed test pins. GREP OF THE TEST CORPUS FOR ANYTHING PINNING THE REQUIRED OUTPUT: `shortfall:,` occurs exactly once under `tests/` — `tests/test_skill_payload_budget.py:417`, the line being repaired — and otherwise only inside two committed prose reports under `docs/impl-guides/`; `test_main_reports_no_exemption_when_the_list_is_empty` appears in no other `.py` file; the module is referenced only by path, at `tools/gate_depth.py:62` as a `fast` depth-lane member, at `tests/test_goal_loop_contract.py:1465` inside a guide's expected file set, and in a comment at `tests/test_version_consistency.py:133`. Nothing pins the assertion's text or its output. Repair shape: correct the guarded assertion to a figure `main` actually emits, add a test that executes the warning side on demand instead of waiting for the tree to breach, and give the class its own reader in `tests/test_lightweight_contract.py` beside `literal_skill_growth_defects` so the next warning-side branch cannot ship unexecuted.

#### Reading at guide time

`python3 -c "import io,sys,unittest,contextlib;sys.path.insert(0,'.');from unittest import mock;from tools import skill_payload_budget as b;import tests.test_skill_payload_budget as t;CLS,TEST='TargetExemptionTests','test_main_reports_no_exemption_when_the_list_is_empty';orig=b.binding_measurement;sat=lambda ms:(lambda m: None if m is None else b.Measurement(m.skill,b.TARGET_BYTES-1,m.status))(orig(ms));ms=[b.measure(p) for p in b.discover(b.Path('.').resolve())];live=b.headroom_shortfall(ms);o=io.StringIO();p=mock.patch.object(b,'binding_measurement',sat);p.start();s=b.headroom_shortfall(ms);q=mock.patch.object(sys,'argv',['x','--root','.']);q.start();e=contextlib.redirect_stdout(o);e.__enter__();f=contextlib.redirect_stderr(io.StringIO());f.__enter__();b.main();f.__exit__(None,None,None);e.__exit__(None,None,None);q.stop();r=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.TestSuite([getattr(t,CLS)(TEST)]));p.stop();ln=[x for x in o.getvalue().splitlines() if x.startswith('headroom:')];bad=r.failures+r.errors;print({'test':TEST,'live_shortfall':live,'forced_shortfall':s,'asserted_figure':format(s,',')+' B','asserted_figure_printed_by_main':(format(s,',')+' B') in ln[0],'outcome_when_the_floor_is_breached':'pass' if r.wasSuccessful() else 'failure','failure_detail':bad[0][1].strip().splitlines()[-1] if bad else ''})"` — run from the repository root.

Value at emission: ``{'test': 'test_main_reports_no_exemption_when_the_list_is_empty', 'live_shortfall': 0, 'forced_shortfall': 499, 'asserted_figure': '499 B', 'asserted_figure_printed_by_main': False, 'outcome_when_the_floor_is_breached': 'failure', 'failure_detail': "AssertionError: '499 B' not found in 'headroom: impl-guide leaves 1 B under the 48000 B target, under the 500 B floor; the recorded rule re-derives 53000 B, over the 50000 B hard cap, which has no waivers — re-deriving the target is unavailable'"}``

Proxy and control: exact: the observable is produced by executing the real test method through `unittest.TextTestRunner` and reading `TestResult.wasSuccessful()`; no substring, regex or ordinal stands between the command and the `outcome_when_the_floor_is_breached` key. The two informational keys reproduce the assertion's own `assertIn` and the test's own `headroom:` prefix filter rather than substituting for them.; negative control → ``{'test': 'test_main_prints_one_headroom_line_when_the_floor_is_breached', 'live_shortfall': 0, 'forced_shortfall': 499, 'asserted_figure': '499 B', 'asserted_figure_printed_by_main': False, 'outcome_when_the_floor_is_breached': 'pass', 'failure_detail': ''}``

#### What to do

1. CHANGE `tests/test_skill_payload_budget.py`. In `TargetExemptionTests.test_main_reports_no_exemption_when_the_list_is_empty`, keep the derived count `self.assertEqual(1 if shortfall else 0, len(headroom), out.getvalue())` byte-for-byte, and replace the guarded `self.assertIn(f"{shortfall:,} B", headroom[0])` with an assertion on a figure `main` actually emits for that state. Bind `binding = budget.binding_measurement(measurements)` from the same `measurements` list the `shortfall` line already builds, and assert `f"{budget.TARGET_BYTES - binding.bytes} B under the {budget.TARGET_BYTES} B target"` is in `headroom[0]` — the exact substring the correct sibling `HeadroomRuleTests.test_main_prints_one_headroom_line_when_the_floor_is_breached` already asserts. Update the comment block above it so it records that the branch was wrong as well as unreachable, and that its figure is now one the producer prints.
2. CHANGE the same file by adding one method to `HeadroomRuleTests` that executes the warning side on demand instead of waiting for the tree to breach: patch `binding_measurement` so it returns the live binding saturated to `TARGET_BYTES - 1` (or drive `run_main` against a scratch root built by `self.skill`), then assert the repaired relation from step 1 holds there — one headroom line, and the headroom figure present in it. This is the step that answers the question F-91 named: what the test says when the warning comes back. Without it step 1 is still an unexecuted branch.
3. CHANGE `tests/test_lightweight_contract.py`. Add `unexercised_warning_branch_defects(source: str) -> list[str]` immediately beside `literal_skill_growth_defects` (module line 5767) and a `unittest.TestCase` in the shape of `ContextBudgetGrowLiteralAuditTests`, its live-module test carrying `@gate_scope(WHOLE_TREE_SCOPE)` exactly as `test_the_live_module_carries_no_hand_tuned_skill_growth` does, plus the two mutation tests that class already models (a reintroduced offender is named; a correct shape is not flagged). The reader parses `tests/test_skill_payload_budget.py` with `ast`, walks each `ast.FunctionDef` whose name starts `test_`, finds every `ast.If` whose test is a bare `ast.Name` assigned from a `headroom_shortfall` call in the same function, and flags any `assertIn` inside that branch whose first argument is an f-string interpolating that same condition name — the F-91 class stated as a shape, refusable before it ships rather than caught once. Read the module source through the existing `ROOT` constant, not a new path helper.
4. CITE only, do not modify: `tools/skill_payload_budget.py` and its `main`, `headroom_shortfall`, `binding_measurement`, `TARGET_BYTES` and `HEADROOM_FLOOR_BYTES` — the producer is correct and the assertion is what is wrong, so a change here would move the observable instead of repairing it; and `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md` (lines 143 and 402), the committed, immutable record that named the branch unreachable and is the evidence the question went unasked.
5. MUST NOT TOUCH: `tools/gate_depth.py` — `tests.test_skill_payload_budget` is a declared `fast` lane member at line 62 and moving it would change what the shallow gate runs, which is outside this repair; `tests/test_goal_loop_contract.py` (line 1465) and `tests/test_version_consistency.py` (line 133), which name the module by path and in a comment only; and the floor itself — neither `HEADROOM_FLOOR_BYTES`, nor `TARGET_BYTES`, nor the size of `impl-guide/SKILL.md` may move, because the whole point is an assertion that holds on both sides of the floor without the floor being adjusted to suit it.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_lightweight_contract.py`, `tests/test_skill_payload_budget.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_skill_payload_budget` exits 0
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

### IMPL-4: Card of IV-01: The round that made an *unterminated* Evidence cell a refusal shipped a *terminated but truncated* one in its

**Source:** docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-01
**Severity/Priority:** ⚠️ med.
**Workstream:** C — test_report_content_contract.py, round_close.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 3271 tests in 237.1s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `cc38c943104d9df048510d74e86a6d34556adf3b`

#### Context

**Emitted by round 19's verification and carded here without exception.** The round that made an *unterminated* Evidence cell a refusal shipped a *terminated but truncated* one in its own report: braces balance and the commit is named, so no shipped reader sees it. Recurrent — rounds 15, 16 and 17 carry the same shape.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output. 2. Repair only what the row names, and never outside this card's the Scope section. 3. Re-run the reading and record whether it moved.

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

### IMPL-5: Card of IV-02: That round's own `apply` moved all four `measured_max_bytes` and left the provenance pair describing the tree

**Source:** docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-02
**Severity/Priority:** ⚠️ med.
**Workstream:** D — test_skill_behaviour.py, context_budget_rerecord.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3271 tests in 237.1s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `cc38c943104d9df048510d74e86a6d34556adf3b`

#### Context

**Emitted by round 19's verification and carded here without exception.** That round's own `apply` moved all four `measured_max_bytes` and left the provenance pair describing the tree before the move.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-02' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output. 2. Repair only what the row names, and never outside this card's the Scope section. 3. Re-run the reading and record whether it moved.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_skill_behaviour` exits 0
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
- **Agent 1 — Workstream A: SKILL.md, test_runtime_execution_contract.py** — IMPL-1, IMPL-2 — files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: test_lightweight_contract.py, test_skill_payload_budget.py** — IMPL-3 — files: `tests/test_lightweight_contract.py`, `tests/test_skill_payload_budget.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: test_report_content_contract.py, round_close.py** — IMPL-4 — files: `tests/test_report_content_contract.py`, `tools/round_close.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: test_skill_behaviour.py, context_budget_rerecord.py** — IMPL-5 — files: `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 19's, retain this round's generated inputs under `docs/cycle-state/evidence/round-20/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 4 | 5 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-0802-round-20-package.md`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md`
- Scope: `docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-01`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-03`, `docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-02`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-01`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-02`
- State: `planned`
- Evidence: `f1ac6f6aefea645b3e05f1d83f7f72faf97edbdd`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820.md`
