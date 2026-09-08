*plumbrule v14.0.0*

# Implementation Guide — the round-23 package

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-1720-round-23-package.md`
**Source:** `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md`
**Source:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md`
**Source:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md`
**Generated:** 2026-09-08 17:45:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`

## Triage notes

Eight cards. Six card the source report's own findings; two card `EFF` rows the round-21 outcome review emitted. Two carry-forward refs are closed by cards of this guide rather than by their own: `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-01` by `IMPL-4` and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-02` by `IMPL-5`, and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02` by `IMPL-7`.

**Deliberately not carded here, and named so the absence is not read as completion.** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01` — the inadmissible observable that counts the guide measuring it — belongs with `OP-03`'s reader work but is a different subject and would widen `IMPL-3` past one agent. `F-75` and `F-94` are `DELIVERED` and unverified; both re-verify beside this guide rather than as cards. The 21 skills `IMPL-7` leaves out are owed and its implementation report says so. The 20 live failure rows the closure audit found are round 24's package.

**Convergence.** No subject here reaches the attempted-cycle gate. `F-94`'s subject has two attempted cycles and `D-47` recorded the gate firing on it; `IMPL-2` does not attempt that subject again — it closes it somewhere else entirely, which is a different subject with zero prior attempts.

**Paperwork spinning.** Not triggered: rounds 21 and 22 both changed tools and tests.

### IMPL-1: A rule governing a toolkit action is enforced by an executable or it is not enforced

**Source:** docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — review-lifecycle.md, gate_scope.py
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_lightweight_contract.py
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

150 prose-presence assertions across 18 test modules. Where the text IS the subject that is legitimate; where the subject is an action the toolkit performs it is not enforcement at all. Six failure rows of this cycle are one instance each and three `EFF` rows measure the consequence. The capture-ordering rule is the sharpest: it shipped this cycle, a test reads it, and the surface that was actually blocked names it zero times.

#### Reading at guide time

`python3 -c "import pathlib;surf=('start-impl/SKILL.md','impl-verify/SKILL.md','outcome-review/SKILL.md','tools/round_evidence.py','tools/wave_driver.py');c={p:pathlib.Path(p).read_text().lower().count('integration capture') for p in surf};print({'integration_capture_mentions':c,'surfaces_naming_it':sum(1 for v in c.values() if v),'surfaces_total':len(surf)})"` — proxy: the literal phrase `integration capture` occurring in a file's text, standing for the surface stating the obligation; negative control: `tools/skill_payload_budget.py` → 0

Value at emission: ``{'integration_capture_mentions': {'start-impl/SKILL.md': 2, 'impl-verify/SKILL.md': 3, 'outcome-review/SKILL.md': 0, 'tools/round_evidence.py': 2, 'tools/wave_driver.py': 0}, 'surfaces_naming_it': 3, 'surfaces_total': 5}``

#### What to do

1. STATE the rule in `references/review-lifecycle.md`: a rule governing a toolkit action is enforced by an executable that fails closed, or its omission is detectable in the round record, or it is not enforced. Name the six failure rows and three `EFF` rows as its measured basis.
2. EXTEND `tests/gate_scope.py` with a declaration in the shape of its existing `gate_scope(...)`: an assertion whose subject is text declares itself `prose-contract`; one whose subject is behaviour must exercise the behaviour. **Undeclared counts as behavioural** — safe while the migration is incomplete, visible when wrong.
3. ADD a reader in `tests/test_lightweight_contract.py` that refuses a NEW prose-presence assertion over an action rule. Prospective: sweep no committed assertion, so the existing 150 are not condemned.
4. Do not migrate the 150 in this card. Its own deliverable is the declaration and the reader.

#### Scope

- Files: `references/review-lifecycle.md`, `tests/gate_scope.py`, `tests/test_lightweight_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] `references/review-lifecycle.md` states the rule with its three admissible enforcement shapes
- [ ] `tests/gate_scope.py` accepts a `prose-contract` declaration and an undeclared assertion counts as behavioural
- [ ] A new prose-presence assertion over an action rule is refused by name; an existing one is not
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A pinned vocabulary or an exact contract wording is legitimately `prose-contract` and must not be refused
- The reader must not condemn the 150 committed assertions — prospective only

#### Test scenarios

- **Unit:** a newly added assertion pinning a sentence about an action is refused; the same assertion declared `prose-contract` over a vocabulary is accepted
- **Integration:** the whole suite still passes with the 150 existing assertions untouched

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-2: The toolkit gains a hook mechanism, and F-94 is closed where it actually happens

**Source:** docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** B — hooks/, install.sh
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

`F-94`'s failure is a lifecycle artifact left staged and swept by a bare, pathspec-free `git commit`. Two attempts proved it cannot be closed inside `tools/lifecycle_gate_dispatch.py`: the guard is reached only from `_commit_gated_plan`, which already refuses unless the staged set equals the requested set, so `staged - admitted` is empty for every input — 10 shapes through the real route, 0 refusals. Measured in a throwaway repository, a `pre-commit` hook under `core.hooksPath` refuses exactly that scenario. The guard's own `core.hooksPath` override applies only to its own subprocess calls, so there is no conflict.

#### Reading at guide time

`python3 -c "import subprocess,pathlib;hp=subprocess.run(['git','config','--get','core.hooksPath'],capture_output=True,text=True).stdout.strip();tracked=len([f for f in subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split() if '/hooks/' in f or f.startswith('hooks/')]);print({'core_hooksPath':hp or None,'tracked_hook_files':tracked,'install_sh_sets_it':'core.hooksPath' in pathlib.Path('install.sh').read_text()})"` — proxy: the literal `core.hooksPath` in `install.sh` and the substring `hooks/` in a tracked path, standing for an installed hook mechanism; negative control: a fresh repository with `git config core.hooksPath hooks` → `hooks`

Value at emission: ``{'core_hooksPath': None, 'tracked_hook_files': 0, 'install_sh_sets_it': False}``

#### What to do

1. ADD a tracked `hooks/` directory with a `pre-commit` hook that refuses a commit carrying a lifecycle path the dispatcher did not admit. Read the dispatcher for how admission is recorded rather than inventing a marker.
2. CHANGE `install.sh` to set `core.hooksPath` to that directory, so installing the guard is executed rather than instructed — which is `OP-01`'s rule applied to this card.
3. STATE plainly, in the hook and in `install.sh`, what it does not cover: `--no-verify` bypasses it and a fresh clone has none until `install.sh` runs. It guards accident, which is what `F-94` was.
4. ADD a fixture in `tests/test_foreign_repo_gate.py` that runs the hook over a foreign repository and shows it refusing the `F-94` scenario and permitting an admitted commit.

#### Scope

- Files: `install.sh`, `tests/test_foreign_repo_gate.py`
- New files: `hooks/`
- Dependencies: none

#### Definition of Done

- [ ] The reading returns a configured `core.hooksPath`, a tracked hook file, and `install_sh_sets_it` True
- [ ] The `F-94` scenario is refused by the hook, naming the offending path
- [ ] An admitted commit passes unchanged
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- `--no-verify` bypasses the hook and the card says so rather than claiming coverage it lacks
- A repository that has never run `install.sh` has no hook, and the fixture must not assume one

#### Test scenarios

- **Unit:** a staged lifecycle path with no admission is refused by the hook with that path named
- **Integration:** a foreign-repository fixture installs the hook, meets the scenario, and refuses

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-3: The proxy reader exists and no gate runs it

**Source:** docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** C — lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_falsifiable_card_contract.py
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

`proxy_reading_defects` works: run over round 21's source report it returns 7 undeclared proxies, one per finding, including the reading behind `EFF-02` whose cell read `True` of a sentence. The staged-role dispatcher does not reference it and neither does `tests/gate_scope.py`, so the reader that would have caught the round's own evidence defect shipped before that round and nothing ran it.

#### Reading at guide time

`python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import proxy_reading_defects;d=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();g=pathlib.Path('tests/gate_scope.py').read_text();n=len(proxy_reading_defects(pathlib.Path('docs/audits/operator-findings-20260908-1112-round-21-package.md').read_text()));print({'reader_exists':True,'referenced_by_dispatcher':'proxy_reading_defects' in d,'referenced_by_gate_scope':'proxy_reading_defects' in g,'undeclared_proxies_in_the_newest_source_report':n})"` — proxy: the identifier `proxy_reading_defects` occurring in the dispatcher's or gate-scope's text, standing for the reader being wired into a gate; negative control: the round-20 source report, whose rows declare their proxies → 1

Value at emission: ``{'reader_exists': True, 'referenced_by_dispatcher': False, 'referenced_by_gate_scope': False, 'undeclared_proxies_in_the_newest_source_report': 7}``

#### What to do

1. WIRE `proxy_reading_defects` into the staged-role gate so a source report carrying an undeclared proxy is refused before it commits.
2. Keep it **prospective**, by the same decision that made the original proxy rule prospective: sweep the staged subject, never the committed corpus.
3. Round 21's seven rows and round 23's own six declared rows are the fixtures — the first must be refused if staged, the second must pass.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_falsifiable_card_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading returns `referenced_by_dispatcher` True
- [ ] A staged report with an undeclared proxy is refused, naming the finding
- [ ] A staged report whose rows declare their proxies passes
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- No committed report is condemned; the sweep is the staged subject only
- A row with no executable reading is not a proxy and must not be refused

#### Test scenarios

- **Unit:** a staged row reaching its observable by substring with no declaration is refused
- **Integration:** round 23's own source report, staged, passes the gate

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-4: The two Codex record kinds are indistinguishable to the reader that consumes them

**Source:** docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** D — codex_wave.py, tier_honouring.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

`codex_wave.py` writes `{label}-events.jsonl` beside `{label}-native.jsonl` into one `--records` directory and `tier_honouring.collect_record_paths` globs every `*.jsonl` there, so the event stream is read as a launch record and refused with exit 2. `close --integration` runs that check, so the close path can never pass for a wave `codex_wave.py` itself launched. Measured in use twice this session: record files had to be copied by hand, and the events file was passed to `capture` by mistake because the two are indistinguishable by name.

#### Reading at guide time

`python3 -c "import pathlib;c=pathlib.Path('tools/codex_wave.py').read_text();t=pathlib.Path('tools/tier_honouring.py').read_text();q=chr(34);print({'codex_wave_writes_an_events_stream':'events.jsonl' in c,'tier_honouring_globs_every_jsonl':('glob('+q+'*.jsonl'+q+')') in t or (chr(39)+'*.jsonl'+chr(39)) in t,'close_integration_exists':'--integration' in c})"` — proxy: the substring `events.jsonl` and the glob literal, standing for the two record kinds being indistinguishable to the reader; negative control: `tools/round_close.py`, which writes no events stream → `False`

Value at emission: ``{'codex_wave_writes_an_events_stream': True, 'tier_honouring_globs_every_jsonl': True, 'close_integration_exists': True}``

#### What to do

1. SEPARATE the two record kinds so a reader cannot confuse them — a distinct directory, or a name the glob excludes. Read both sides before choosing; the fix must not break an existing records directory.
2. ADD a fixture that runs `close --integration` over a wave `codex_wave.py` itself launched, which is the case that can never pass today.
3. This also closes `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-01`; cite it.

#### Scope

- Files: `tools/codex_wave.py`, `tools/tier_honouring.py`, `tests/test_codex_wave.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the two kinds distinguishable to the consuming reader
- [ ] `tier_honouring` resolves a records directory written by `codex_wave.py` without hand-copying
- [ ] `close --integration` passes over a wave the tool launched itself
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- An existing records directory written before this change must still resolve, or the card says why not
- A directory containing only a native record is unaffected

#### Test scenarios

- **Unit:** a records directory holding both kinds resolves to exactly the launch records
- **Integration:** `close --integration` over a self-launched wave exits 0

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-5: A fixed 10 s bound makes the only surviving release gate non-deterministic

**Source:** docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** E — launch_preconditions.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

`tools/launch_preconditions.py:441` bounds `codex --version` at a fixed `timeout=10` and turns expiry into a hard failure. Under the published gate's own 43-way concurrency that is non-deterministic: round 22's independent verification measured 1 failed on this exact test where the orchestrator had measured 0 failed minutes earlier, and it passes alone in 8.294 s. CI has never executed the published block, so this gate is the only release gate this repository has, and it currently fails at random.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tools/launch_preconditions.py').read_text();print({'fixed_numeric_timeouts':len(re.findall(r'timeout='+chr(92)+'d+',t)),'configurable_bound':('--probe-timeout' in t) or ('PROBE_TIMEOUT' in t)})"` — proxy: the regular expression `timeout=\d+` over the module text, standing for a fixed numeric bound; negative control: `tools/skill_payload_budget.py` → 0

Value at emission: ``{'fixed_numeric_timeouts': 1, 'configurable_bound': False}``

#### What to do

1. CHANGE the bound so it does not race the runner: a configurable limit, a bounded retry, or a skip that names itself. Decide by reading what the probe is for; a longer fixed number is not a fix.
2. A skip must be visible — a silent skip turns a flaky gate into a blind one.
3. This also closes `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-02`; cite it.

#### Scope

- Files: `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the bound configurable or the expiry no longer a hard failure
- [ ] The test passes under concurrent load, demonstrated rather than asserted
- [ ] A genuine probe failure is still a failure
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A real unavailable Codex must still fail the precondition, not skip silently
- The fix must not simply raise the number — that moves the race rather than removing it

#### Test scenarios

- **Unit:** an expired probe under the chosen policy produces the named outcome rather than a hard failure
- **Integration:** the module passes while the whole-tree runner is saturated

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Card of EFF-01: the capture rule is stated where it is not consumed

**Source:** docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-01
**Severity/Priority:** medium
**Workstream:** F — outcome-review, round_evidence.py, wave_driver.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_runtime_execution_contract.py
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

`IMPL-1` of round 21 put the integration-capture obligation into `start-impl` and `impl-verify`. The outcome review measured that the two tools which actually take the capture still read `states_ordering: False`, and that `outcome-review/SKILL.md` — the delegation surface that was blocked — contains the phrase zero times. Its own admission was then refused at HEAD for exactly that reason, three times in one day.

#### Reading at guide time

`python3 -c "import pathlib,re;paths=['start-impl/SKILL.md','impl-verify/SKILL.md','outcome-review/SKILL.md','tools/round_evidence.py','tools/wave_driver.py'];tails=('last','after the','after every','after all');read=lambda p:pathlib.Path(p).read_text();ordering=lambda t:any(re.search('(?s)integration capture[^.]{0,200}'+re.escape(w),t,re.I) for w in tails);print({p:{'mentions':len(re.findall('integration capture',read(p),re.I)),'states_ordering':ordering(read(p))} for p in paths})"` — proxy: a regular expression matching the phrase `integration capture` followed within 200 non-sentence-ending characters by one of `last`, `after the`, `after every`, `after all`; negative control: `references/worker-execution-protocol.md`, a writer-facing protocol file that never uses the phrase → `{'mentions': 0, 'states_ordering': False}`, executed at emission

Value at emission: `{'start-impl/SKILL.md': {'mentions': 2, 'states_ordering': True}, 'impl-verify/SKILL.md': {'mentions': 3, 'states_ordering': True}, 'outcome-review/SKILL.md': {'mentions': 0, 'states_ordering': False}, 'tools/round_evidence.py': {'mentions': 2, 'states_ordering': False}, 'tools/wave_driver.py': {'mentions': 0, 'states_ordering': False}}`

#### What to do

1. STATE the obligation on the surfaces that consume it: `outcome-review/SKILL.md`, and in `tools/round_evidence.py` and `tools/wave_driver.py` where the capture is taken.
2. GIVE it a behavioural fixture, not a text one: a collection whose head is two commits stale must refuse, and the same collection re-captured to HEAD must be admitted. That is `OP-01`'s rule applied to this card.
3. Do not restate it in `start-impl` or `impl-verify`; those already carry it and are another agent's files.

#### Scope

- Files: `outcome-review/SKILL.md`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_runtime_execution_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows every consuming surface naming the obligation
- [ ] A stale collection refuses and a re-captured one is admitted, by test rather than by prose
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A round with one delegation owes one capture and the rule must not demand a second
- The fixture must fail if the behaviour is removed, not merely if the sentence is

#### Test scenarios

- **Unit:** a collection two commits stale is refused by name
- **Integration:** the same collection re-captured to HEAD is admitted

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Card of EFF-03: the artifact root has a reader half and no writer half

**Source:** docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03
**Severity/Priority:** medium
**Workstream:** G — artifact-roots.md, impl-guide, operator-brief
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

`IMPL-5` of round 21 made both roots resolve and `migrate` refuse by name — both real. The writer half did not land: 0 of 30 skills name `docs/plumbrule/`, 23 still name the bare root, and the only artifact under the new root is a 604 B `README.md` marker, which the count cannot tell from a migration. A repository the toolkit newly enters today still gets its artifacts in the project's own `docs/` folders — the entire problem the operator raised.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;skills=sorted(pathlib.Path('.').glob('*/SKILL.md'));born=[f for f in subprocess.run(['git','ls-files','docs/plumbrule/audits','docs/plumbrule/impl-guides'],capture_output=True,text=True).stdout.split() if f.endswith('.md')];print({'skills':len(skills),'skills_naming_the_toolkit_root':sum(1 for p in skills if 'docs/plumbrule/' in p.read_text()),'artifacts_born_under_the_toolkit_root':len(born)})"` — the second half is exact (a Git path-set count under the two artifact directories, so a marker at the root cannot enter it); proxy: `skills_naming_the_toolkit_root` matches the literal `docs/plumbrule/` in a skill's text; negative control: the text `see docs/plumbrule-notes/audits/report.md`, a near-miss root sharing the prefix → not matched, executed at emission

Value at emission: `{'skills': 30, 'skills_naming_the_toolkit_root': 0, 'artifacts_born_under_the_toolkit_root': 0}`

#### What to do

1. ADD `references/artifact-roots.md` declaring the root list once, with the rule that a repository the toolkit newly enters is born under `docs/plumbrule/` and an established one keeps its root, both resolving.
2. CHANGE `impl-guide/SKILL.md` and `operator-brief/SKILL.md` — the two skills that mint the artifacts this cycle creates — to resolve their save destination against that list rather than hard-coding `docs/audits/`.
3. The remaining 21 skills are **out of scope for this card** and are named in the implementation report as owed, so the count does not read as complete when it is not.
4. This also closes `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02`; cite it.

#### Scope

- Files: `impl-guide/SKILL.md`, `operator-brief/SKILL.md`
- New files: `references/artifact-roots.md`
- Dependencies: none

#### Definition of Done

- [ ] `references/artifact-roots.md` declares the list and the birth rule
- [ ] Both scoped skills resolve their destination against it, naming no bare root
- [ ] The reading distinguishes an artifact born under the new root from the README marker
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- An established repository keeps its root and nothing moves
- The reading must count artifacts under `docs/plumbrule/audits/` and `docs/plumbrule/impl-guides/`, never every `.md` under the root

#### Test scenarios

- **Unit:** a skill's save destination resolves to the new root in a repository with no prior artifacts
- **Integration:** an established repository's destination is unchanged

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Card of EFF-02: the status display is a sentence, and the operator found the absence

**Source:** docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-02
**Severity/Priority:** medium
**Workstream:** H — review-cycle, progress-status
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`

#### Context

The `emits_after_each_stage` key is an undeclared substring proxy over `review-cycle/SKILL.md` satisfied by one heading, so the cell read `True` of a sentence and was believed of a behaviour that does not exist: no executable emits the display, zero rendered displays exist in the tree, and five committed stages passed with none shown. The operator asked why it was not displaying; no gate did.

#### Reading at guide time

re-run this skill's admissibility check, whose mechanical half is the shipped reader: `python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import proxy_reading_defects;print(len(proxy_reading_defects(pathlib.Path('docs/audits/operator-findings-20260908-1112-round-21-package.md').read_text())))"`

Value at emission: inadmissible — 7 undeclared-proxy rows, `#OP-04` among them

#### What to do

1. MAKE the emission observable rather than instructed. Choose by reading what the round record already carries: either the round record or stage row carries the rendered display, or an executable renders it. State which you chose and why in your workstream report.
2. REPLACE the finding's reading with one that observes an emission, not a heading — an artifact that exists, or a command that renders. A substring over a `SKILL.md` cannot distinguish the two and must not be used.
3. Keep `progress-status`'s own table shape; this card is about whether it is emitted, not what it contains.

#### Scope

- Files: `review-cycle/SKILL.md`, `progress-status/SKILL.md`, `tests/test_continuous_mode_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading observes an emission and cannot be satisfied by a heading
- [ ] Removing the emission mechanism reddens a named test; removing only the sentence does not
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A stage that emits the display twice is not a defect; a stage that emits it never is
- The reading must fail on a tree where the sentence is present and the emission is absent — the exact state measured today

#### Test scenarios

- **Unit:** a tree with the heading and no emission mechanism fails the new reading
- **Integration:** the display is emitted and the reading observes it

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Executable enforcement over prose-presence | IMPL-1 | `references/review-lifecycle.md`, `tests/gate_scope.py` | every future rule about a toolkit action |
| A tracked git hook installed by `install.sh` | IMPL-2 | `hooks/`, `install.sh` | the first executable answer to IMPL-1's rule |
| One declared artifact-root list | IMPL-7 | `references/artifact-roots.md` | every skill that mints an artifact |

### Hazards for the writers

- **Bar characters.** A literal `|` inside a Markdown table cell splits the row and the lifecycle readers refuse it. Write an alternation as a tuple plus `any(...)`; build one inside a command with `chr(124)`.
- **A probe proves what it asks.** Making a call inert proves the call runs; it does not prove the guard is correct. A regression shipped to `main` this cycle behind a correctly-run reachability probe (`F-104`). Falsify **behaviour**: red before your change, green after, both pasted.
- **Measure at the right tree state.** Three failure rows this cycle are one error: a gate input read at a tree that is not the one the answer is about.
- **Grep the readers before amending prose.** Bold spans, recipe strings and field sets are pinned byte-for-byte across `tests/`; a rewording that reads better can redden a reader pinning the old bytes.
- **You do not commit.** Leave every change uncommitted; the orchestrator re-measures your bytes and commits them.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by ownership and dependencies first; no wave is split by tier. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- **Agent 1 — Workstream A: review-lifecycle.md, gate_scope.py** — IMPL-1 — files: `references/review-lifecycle.md`, `tests/gate_scope.py`, `tests/test_lightweight_contract.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: hooks/, install.sh** — IMPL-2 — files: `install.sh`, `tests/test_foreign_repo_gate.py`, `hooks/` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: lifecycle_gate_dispatch.py** — IMPL-3 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: codex_wave.py, tier_honouring.py** — IMPL-4 — files: `tools/codex_wave.py`, `tools/tier_honouring.py`, `tests/test_codex_wave.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: launch_preconditions.py** — IMPL-5 — files: `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py` — complexity: M — reasoning: high
- **Agent 6 — Workstream F: outcome-review, round_evidence.py, wave_driver.py** — IMPL-6 — files: `outcome-review/SKILL.md`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: artifact-roots.md, impl-guide, operator-brief** — IMPL-7 — files: `impl-guide/SKILL.md`, `operator-brief/SKILL.md`, `references/artifact-roots.md` — complexity: M — reasoning: standard
- **Agent 8 — Workstream H: review-cycle, progress-status** — IMPL-8 — files: `review-cycle/SKILL.md`, `progress-status/SKILL.md`, `tests/test_continuous_mode_contract.py` — complexity: M — reasoning: standard

All eight agents own disjoint file sets, derived from each card's own `#### Scope` unioned with its `- New files:` before any existence filter, so wave 1 is the only wave. No pair shares an agent and no relation forces an ordering: no card's test reads a file it does not own, none records a measurement over another's bytes, none extends an artifact a sibling creates, and none moves a value recorded elsewhere.

### Guide execution wave 2 (sequential) — Integration

- Orchestrator: whole-tree run, five coverage floors, context-budget re-record, wave gate, tier honouring, the integration commit, then the independent verification.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 8 | 8 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The wave row's `Reasoning` cell names `high, standard` because agents 1 and 5 carry `high` and the other six carry `standard`; that ordered pair is a subsequence of the agent lines' tiers in agent order.

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full`, so both shallower lanes record `full` with that reason and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-1720-round-23-package.md`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md`, `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md`, `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md`
- Scope: `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-01`, `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-02`, `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-03`, `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-05`, `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-06`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-01`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md`
