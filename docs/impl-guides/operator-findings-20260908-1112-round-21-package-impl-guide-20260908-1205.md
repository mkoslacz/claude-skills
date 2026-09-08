*plumbrule v14.0.0*

# Implementation Guide — the round-21 package

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-1112-round-21-package.md`
**Source:** `docs/audits/operator-findings-20260908-1150-unclosable-finding.md`
**Source:** `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md`
**Generated:** 2026-09-08 12:05:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`

## Triage notes

Twelve cards: eight from the two source reports and four re-carding round 20's own `IV` rows, so no row crosses two round boundaries. Two items of the round's scope are deliberately **not** cards. `D3-A`'s re-measurement of round 12's six partial cards is an `impl-verify` run on that guide, not a card, and is executed beside this guide. `D2-B`'s retirement of `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10` cannot be written at all until `IMPL-8` ships — the refusal that blocks it is what `IMPL-8` exists to repair — so the decision row follows the mechanism rather than preceding it.

**Convergence.** No subject here reaches the attempted-cycle gate. `F-62`, the Codex parity half of `IMPL-3`, was recorded in round 15 and cited as evidence prose; no guide ever carded it, so it counts **zero** attempted cycles — a round that declined to card a subject is not an attempt. `OP-10`, the subject behind `IMPL-8`, has five cards across four rounds and is the one subject with a real attempted count, but `IMPL-8` does not attempt `OP-10`'s own work: it repairs the vocabulary that makes the operator's decision unexecutable, which is a different subject with zero prior attempts.

**Paperwork spinning.** Not triggered. Round 20 changed `tools/round_close.py`, `tools/context_budget_rerecord.py` and three test modules; round 19 changed `impl-guide/SKILL.md` and created `references/impl-guide-areas-01-09.md`. Both cycles changed tool or test files, so the consecutive-paperwork run is zero.

### IMPL-1: The integration capture is taken once a round, and nothing says it is taken last

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** B — SKILL.md pair, review-areas.md
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_runtime_execution_contract.py
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

Round 20 paid for this twice in one round. `F-95`: the capture was taken right after the context re-record, then the implementation report and stage row landed above it and `round_evidence.py admitted-state --probe` refused at `472b235`. `F-96`: the outcome review's admission returned `BLOCKED` on writer provenance, because `af74806` and `491a6b0` carry no terminal evidence writer. The detector `launch_preconditions.py --admission-collection` held in the first case and cost only a re-capture, so what is missing is not a detector but the stated rule the detector enforces.

#### Reading at guide time

`python3 -c "import pathlib,re;paths=['start-impl/SKILL.md','impl-verify/SKILL.md','tools/round_evidence.py','tools/wave_driver.py'];tails=('last','after the','after every','after all');read=lambda p:pathlib.Path(p).read_text();ordering=lambda t:any(re.search('(?s)integration capture[^.]{0,200}'+re.escape(w),t,re.I) for w in tails);print({p:{'mentions':len(re.findall('integration capture',read(p),re.I)),'states_ordering':ordering(read(p))} for p in paths})"`

Value at emission: ``{'start-impl/SKILL.md': {'mentions': 0, 'states_ordering': False}, 'impl-verify/SKILL.md': {'mentions': 1, 'states_ordering': False}, 'tools/round_evidence.py': {'mentions': 2, 'states_ordering': False}, 'tools/wave_driver.py': {'mentions': 0, 'states_ordering': False}}``

#### What to do

1. CHANGE `start-impl/SKILL.md` and `impl-verify/SKILL.md` where each already describes taking the integration capture. State two things in the same sentence: the capture is taken **after** every orchestrator commit the delegation it feeds will run above, and a **further** capture is owed before each admission-requiring delegation of the round, so a round with a verification and an outcome review takes two.
2. ADD a reader to `tests/test_runtime_execution_contract.py` that reads both copies of the rule separately, in the shape of `gate_repetition_defects` in `tests/test_lightweight_contract.py` — deleting the sentence from either file must redden by name.
3. Round 20's own two refusals are the fixtures: name `F-95` and `F-96` in the test docstring so a later reader can find what the rule is made of.

#### Scope

- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] Both skill files state the ordering and the per-delegation obligation in one sentence each
- [ ] The reader fails when the sentence is removed from either file, and the two failures name different files
- [ ] The reading in `#### Reading at guide time` returns `states_ordering` True for both skill files
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A round with one delegation owes one capture, and the rule does not demand a second where none is needed
- A rule stated in only one of the two skill files leaves the other's writer able to take the capture early

#### Test scenarios

- **Unit:** removing the ordering sentence from `start-impl/SKILL.md` reddens a named test; removing it from `impl-verify/SKILL.md` reddens a different named test
- **Integration:** the reading returns `states_ordering` True for both files and `mentions` at least 1 for each

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-2: A stale index entry carries a lifecycle artifact past the gate that should have admitted it

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** D — lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

Measured as `F-94`: round 20's guide was staged for the dispatcher, the dispatcher refused for an unrelated reason, and the stale index entry rode into the next pathspec-free `git commit`, freezing a superseded guide past its own gate. Recovery needed `git reset --soft HEAD~1`. The rule exists in prose — `CLAUDE.md` and `references/review-lifecycle.md` each state it once — but no guard reads the index against the dispatch subject, and `staged_paths_match_dispatch` does not exist.

#### Reading at guide time

`python3 -c "import pathlib;print({'guard_symbol':'staged_paths_match_dispatch' in pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text(),'writer_facing_copies':sum(1 for p in ('start-impl/SKILL.md','impl-verify/SKILL.md','references/worker-execution-protocol.md') if 'pathspec' in pathlib.Path(p).read_text())})"`

Value at emission: ``{'guard_symbol': False, 'writer_facing_copies': 0}``

#### What to do

1. ADD to `tools/lifecycle_gate_dispatch.py` a predicate that compares the staged set at the moment of a commit-bearing invocation against the subject the dispatcher last admitted, refusing and naming every surplus path rather than the count.
2. Follow the module's own refusal style: `staged_subject_paths` already refuses a hand-written value rather than obeying it, and this predicate is its sibling.
3. ADD tests to `tests/test_lifecycle_gate_dispatch.py` covering a matching set, a surplus path, and an empty index.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- Dependencies: none

#### Definition of Done

- [ ] A surplus staged path is refused by name, not by count
- [ ] A staged set equal to the admitted subject passes
- [ ] The reading returns `guard_symbol` True
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- An empty index is not a surplus and is not refused by this predicate
- A path staged and admitted in the same invocation is not surplus

#### Test scenarios

- **Unit:** staging one path the dispatcher did not admit produces a refusal naming that exact path
- **Integration:** the round's own artifacts, staged by exact path, pass the predicate unchanged

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-3: The delegation route is a two-valued assumption, and the Codex arm has no repair form

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** A — round_evidence.py, codex_wave.py, runtime-execution.md
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

`tools/round_evidence.py` keys on `call.get("runtime")` at four sites, three of them the exclusion `!= "codex"`, so an unregistered third runtime is not refused — it silently takes the branch that means the Claude harness; three further sites compare the launched binary's name against the same literal, and `tools/protected_runtime_record.py` carries two more. Separately `tools/codex_wave.py` has no `--cards`, while `round_evidence.py` and `tools/tier_honouring.py` both publish it, so a Codex repair of one agent cannot be launched and one failed writer costs the whole wave. That is `F-62`, recorded in round 15 and never carded, used as a standing workaround for five rounds. **`F-62`'s own row misattributes** the refusal `launch calls do not cover the guide wave exactly` to `tools/codex_thread.py`; it lives at `tools/round_evidence.py:569` and its sibling branch already handles a card subset, so the parity half is smaller than the row implies. `resolve_codex_pair` already reads its tier arms from `references/runtime-execution.md` and its accepted efforts from a live `model/list`, so no model id or effort list is hard-coded and the registry is a lookup, not a rewrite.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('tools/round_evidence.py').read_text();print({'runtime_exclusions':len(re.findall(r'call\\.get\\(.runtime.\\) != .codex.',s)),'runtime_inclusions':len(re.findall(r'call\\.get\\(.runtime.\\) == .codex.',s)),'binary_name_checks':len(re.findall(r'Path\\([^)]*\\)\\.name [!=]= .codex.',s)),'cards_flag_in_codex_wave':'--cards' in pathlib.Path('tools/codex_wave.py').read_text(),'registry_symbol':'RUNTIME_REGISTRY' in s})"`

Value at emission: ``{'runtime_exclusions': 3, 'runtime_inclusions': 1, 'binary_name_checks': 3, 'cards_flag_in_codex_wave': False, 'registry_symbol': False}``

#### What to do

1. ADD a runtime registry to `tools/round_evidence.py` keyed by the runtime name, each entry declaring its launch adapter, its advisory-table section in `references/runtime-execution.md`, its catalogue probe, its sandbox vocabulary and its capability set. Replace every `call.get("runtime")` literal comparison with a lookup; an unregistered name is refused **by name**, never routed.
2. GENERALISE `resolve_codex_pair` to `resolve_delegated_pair(runtime, tier, profile, catalogue)`, keeping its existing contract-and-catalogue derivation intact so adding a runtime stays a Markdown section plus an adapter.
3. ADD `--cards` to `tools/codex_wave.py`, narrowing `read_wave_agents` at all four of its call sites through the **existing** `wave_card_subset` selector in `round_evidence.py` rather than a second one. A card no agent of the wave owns stays a refusal by name.
4. STATE the capability floor in `references/runtime-execution.md` as a declared property: implementation and probes may be delegated to any registered runtime; guide authoring, verification and review never leave the orchestrator's own runtime. Write one reader per clause in `tests/test_codex_wave.py` and `tests/test_round_evidence.py`, which this card owns, so hollowing out any one clause reddens by name.
5. Do **not** rewrite `F-62`'s register row; a register is append-only. Record the misattribution in the implementation report instead.

#### Scope

- Files: `tools/round_evidence.py`, `tools/codex_wave.py`, `references/runtime-execution.md`, `tests/test_round_evidence.py`, `tests/test_codex_wave.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading returns `runtime_exclusions` 0 and `cards_flag_in_codex_wave` True
- [ ] An unregistered runtime name produces a refusal naming it, rather than the Claude branch
- [ ] A single-agent `--cards` subset launch against a two-agent wave declares and collects without the second agent, and a card no agent owns is refused by name
- [ ] Each capability-floor clause is read by its own test, and removing any one clause reddens by name
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A registry with exactly one entry still refuses an unregistered name rather than defaulting to it
- `--cards` naming every card of the wave behaves exactly as the whole-wave form does today
- The capability floor refuses a verification delegated to a registered non-orchestrator runtime, and permits an implementation delegated to the same one

#### Test scenarios

- **Unit:** `resolve_delegated_pair` with an unregistered runtime raises rather than returning the Claude pair
- **Integration:** a two-agent wave launched with `--cards` naming one agent's cards produces a declaration and a collection covering exactly that agent

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-4: The review cycle cannot say where it is

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** E — progress-status, review-cycle, continuous-mode
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

`progress-status` exists and derives one read-only table, but it carries seven fields, names neither the delegated implementer nor any agent tier or model statistic, and nothing emits it after a stage completes — `review-cycle/SKILL.md` has no status heading and no after-each-stage rule. The cost is paid by the operator: answering "what is the status and what is left" in this session required reading four registers and the stage table by hand. Extend the existing skill; a second reader would be the duplicate state store `references/review-lifecycle.md` forbids.

#### Reading at guide time

`python3 -c "import pathlib;p=pathlib.Path('progress-status/SKILL.md').read_text();r=pathlib.Path('review-cycle/SKILL.md').read_text().lower();phrases=('after each stage','after every stage','after each phase','after every phase');print({'progress_status_fields':sum(1 for l in p.splitlines() if l.startswith(chr(124))),'names_delegated_implementer':'implementer' in p.lower(),'names_agent_tier_stats':'tier' in p.lower(),'emits_after_each_stage':any(x in r for x in phrases)})"`

Value at emission: ``{'progress_status_fields': 7, 'names_delegated_implementer': False, 'names_agent_tier_stats': False, 'emits_after_each_stage': False}``

#### What to do

1. EXTEND `progress-status/SKILL.md` so its derived table carries: open cards total in the repository and within this cycle; cards taken this round; cards closed in this cycle; cards added in this cycle from failure rows, `EFF`, new `OP` and `IV`; rounds done, running and planned with a one-line description each; the delegated implementer's identity; implementation-agent statistics by tier and model; statistics for every other agent so the delegated share is visible; `IV`, `EFF` and partial counts; and the current wave.
2. Give it a header, an ELI5 line and a value line, in the operator's own stated format.
3. CHANGE `review-cycle/SKILL.md` to emit it after each cycle stage — round preparation, impl-guide, implementation, impl-verify, repair, outcome review.
4. Every figure is derived from the registers and the graph. None is passed in, and none is a figure a caller may assert.
5. ADD a reader to `tests/test_continuous_mode_contract.py` that pins the field set by reading the label out of the shipped template rather than typing it into the reader, in the shape of `published_wave_gate_field` in `tests/test_worker_terminal_record.py`.

#### Scope

- Files: `progress-status/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_continuous_mode_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading returns `names_delegated_implementer` True, `names_agent_tier_stats` True and `emits_after_each_stage` True
- [ ] Renaming a field in the skill template moves the reader's subject with it rather than disarming the reader
- [ ] No figure in the display is supplied by a caller
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A cycle with zero completed rounds renders the table with zero rows rather than failing
- A stage that emits the display twice is not a defect; a stage that emits it never is

#### Test scenarios

- **Unit:** the reader fails when a mandated field is dropped from the template
- **Integration:** the display rendered against this cycle's own registers names the delegated implementer and the current wave

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-5: The toolkit writes its artifacts into the target project's own docs folders

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** C — finding_guard.py, review-lifecycle.md
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_finding_guard.py
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

On a foreign project `docs/audits/`, `docs/impl-guides/`, `docs/cycle-state/`, `docs/learnings/` and `docs/specs/` sit beside real project documentation and confuse readers who do not know the skillset. Measured here: 1,103 tracked artifacts under `docs/`, 0 under `docs/plumbrule/`, with 26,595 path citations across 900 of those artifacts plus 2,278 more from code, skills and `CLAUDE.md`. Every committed lifecycle artifact is immutable, so a physical move in an established repository would rewrite 900 frozen artifacts and the guard refuses it. The migration is therefore additive, and that is a decision this card implements rather than revisits.

#### Reading at guide time

`python3 -c "import subprocess;g=lambda p:len([f for f in subprocess.run(['git','ls-files',p],capture_output=True,text=True).stdout.split() if f.endswith('.md')]);print({'under_docs_plumbrule':g('docs/plumbrule'),'under_docs_total':g('docs')})"`

Value at emission: ``{'under_docs_plumbrule': 0, 'under_docs_total': 1103}``

#### What to do

1. CHANGE `references/finding_guard.py` so discovery and every path resolution accept **both** roots: the bare `docs/<kind>/` layout and `docs/plumbrule/<kind>/`. A cited path under either resolves; neither is rewritten.
2. CHANGE `references/review-lifecycle.md` to state that artifacts are born under `docs/plumbrule/` in a repository the toolkit newly enters, and that an established repository keeps its existing root, with both resolving.
3. ADD an opt-in automigration entry point that refuses the instant a move would rewrite a committed citation, naming the first such citation, and that succeeds on a repository with no committed citations.
4. ADD tests to `tests/test_finding_guard.py` covering: a repository with only the new root, a repository with only the old root, a repository with both, and an automigration refused by a committed citation.

#### Scope

- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard.py`
- New files: `docs/plumbrule/`
- Dependencies: none

#### Definition of Done

- [ ] A cited artifact path resolves under either root
- [ ] The automigration refuses a repository whose move would rewrite a committed citation, naming the first one
- [ ] The automigration succeeds where no committed citation would be rewritten
- [ ] `finding_guard.py check` stays exit 0 on this repository, whose artifacts do not move
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A repository containing both roots is legal and discovers both, without double-counting an artifact
- The automigration is never implicit: an ordinary run of any skill must not move a file

#### Test scenarios

- **Unit:** a citation naming `docs/audits/x.md` resolves when the file is at `docs/plumbrule/audits/x.md`
- **Integration:** automigration on a fixture repository with one committed citation refuses and names it

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Never blocking is a property of one conversation, not of the toolkit

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** E — progress-status, review-cycle, continuous-mode
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

This session works around a toolkit defect and cards it in the same round because it was told to; a run in a foreign repository through `operator-brief`, `review-cycle`, any review or `start-impl` still stops on the first toolkit refusal. Measured: `references/continuous-mode.md` carries one non-blocking phrase and neither `review-cycle/SKILL.md` nor `tests/test_foreign_repo_gate.py` carries any. `session-learnings` and `ingest-learnings` record the lesson after the fact; neither prevents the stop.

#### Reading at guide time

`python3 -c "import pathlib;terms=('never block','non-blocking','work around','route around');print({p:sum(pathlib.Path(p).read_text().lower().count(t) for t in terms) for p in ('references/continuous-mode.md','tests/test_foreign_repo_gate.py','review-cycle/SKILL.md')})"`

Value at emission: ``{'references/continuous-mode.md': 1, 'tests/test_foreign_repo_gate.py': 0, 'review-cycle/SKILL.md': 0}``

#### What to do

1. ADD to `references/continuous-mode.md` a foreign-repository non-blocking contract with separately readable clauses: the defect is routed around, it is reported against the skill that produced it, it is carded in the current round, and the run continues.
2. ADD a reader in `tests/test_foreign_repo_gate.py` that reads each clause separately, so hollowing out any one reddens by name — the shape `delegated_execution_defects` uses in `tests/test_runtime_execution_contract.py`.
3. EXTEND `tests/test_foreign_repo_gate.py` with a fixture that exercises a real toolkit refusal in a foreign repository and continues rather than stopping.

#### Scope

- Files: `references/continuous-mode.md`, `tests/test_foreign_repo_gate.py`
- Dependencies: none

#### Definition of Done

- [ ] The contract exists with separately readable clauses and the reading returns a non-zero count for `tests/test_foreign_repo_gate.py`
- [ ] Removing any single clause reddens a test that names that clause
- [ ] A foreign-repository fixture meeting a real refusal continues and records it
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- Routing around a defect never means suppressing it: a run that continues without recording is a defect
- A refusal that is the operator's own gate, not a toolkit defect, still stops

#### Test scenarios

- **Unit:** deleting the carding clause reddens a test naming it
- **Integration:** the foreign-repository fixture meets a refusal, records it, and reaches its end state

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Area 1 already says comments explain why, and nothing reads it

**Source:** docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** B — SKILL.md pair, review-areas.md
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

Code-review area 1 states `Comments explain "why", not "what"` beside `Functions: single responsibility, few arguments, keep short`, and it is not operative because nothing reads it. Measured over `references/review-areas.md`, which `extended-code-review`, `redo-code-review` and `latest-changes-review` all cite: 24 areas, exactly 1 executable reading in the whole file, 1 area stating the comment rule, 4 absolute numeric thresholds and 0 thresholds derived from the target repository. The consequence is measurable in what the toolkit produces: in `szallasappsource/app/lib`, 257 Dart files carry 18,832 comment lines against 67,199 code lines, the median file of at least 100 code lines reads 0.18, and the operator's exhibit `app/lib/router/app_router.dart` reads 0.49 with a 24-line contiguous block, with a hand-written tail to 1.83. 53 files carry a block of 25 lines or more.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('references/review-areas.md').read_text();low=t.lower();areas=sum(1 for l in t.splitlines() if l.startswith('### ') and l[4:5].isdigit());print({'areas':areas,'executable_readings':t.count('python3'),'areas_stating_the_comment_rule':low.count('comments explain'),'absolute_thresholds':sum(t.count(x) for x in ('>500 LOC','>1000 LOC','>50 lines','20+ exports')),'derived_from_target_thresholds':sum(low.count(x) for x in (chr(39)+'s own median','target repository'+chr(39)+'s own','own distribution'))})"`

Value at emission: ``{'areas': 24, 'executable_readings': 1, 'areas_stating_the_comment_rule': 1, 'absolute_thresholds': 4, 'derived_from_target_thresholds': 0}``

#### What to do

1. CHANGE area 1 in `references/review-areas.md` so its existing rule carries a reading: per file, the comment-to-code ratio against **the target repository's own median**, the longest contiguous comment block, and for each block past that repository's own tail threshold whether it explains why or restates what. A restated what is reported with the named function it should become.
2. The threshold is derived from the target repository alone. Introduce **no** absolute ratio, and leave area 16's four existing imposed thresholds untouched — widening them is out of scope for this card.
3. CHANGE `start-impl/SKILL.md` to state the writer rule: rationale explaining a decision belongs in the guide, the implementation report or the decision row — the artifacts that are re-read and gated — not in a comment block no gate reads again.
4. ADD a reader in `tests/test_tests_review_contract.py`, beside `gate_scope_lens_defects`, refusing an area whose threshold is a toolkit constant rather than derived from the target.

#### Scope

- Files: `references/review-areas.md`, `start-impl/SKILL.md`, `tests/test_tests_review_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading returns `executable_readings` at least 2 and `derived_from_target_thresholds` at least 1
- [ ] Area 1's reading names no absolute ratio
- [ ] `start-impl/SKILL.md` states the writer rule and a reader pins it
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A repository whose median is itself high is judged against its own median, not against another repository's
- A genuine why block past the threshold is reported as legitimate rather than as a defect
- A file with zero comments produces no finding rather than a division by zero

#### Test scenarios

- **Unit:** a fixture file at twice its repository's median is reported; the same file in a repository whose median is twice as high is not
- **Integration:** the reader refuses an area whose threshold is a literal number from this toolkit

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-8: A finding four rounds carded and never closed cannot be retired at all

**Source:** docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01
**Severity/Priority:** medium
**Workstream:** C — finding_guard.py, review-lifecycle.md
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_finding_guard_2.py
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

The operator answered `D2-B` that the work behind `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10` should not be done. Writing that as a decision row is refused with `a rejection closes only work no active guide plans`, naming five cards across five immutable guides — none of which ever recorded `verified`. The other words miss too: `discharged` needs a substantive card independently `verified`, `landed` needs a resolvable `Delivery commit` for work that was done, and `verified` needs a card to satisfy a Definition of Done the operator has decided must not be satisfied. The finding is held open in perpetuity by its own abandoned cards. This is the same class of measured failure that authorised `landed`, and the vocabulary clause requires exactly that before a new word.

#### Reading at guide time

`python3 -c "import subprocess,re,pathlib;R='operator-findings-20260901-1043-flow-speed-gaps.md#OP-10';B=chr(124);Q=chr(96);NL=chr(10);W=('verified','partial','failed','blocked','not checked');rd=lambda g:pathlib.Path(g).read_text();gs=[g for g in subprocess.run(['git','ls-files','docs/impl-guides'],capture_output=True,text=True).stdout.split() if g.endswith('.md')];plan=[g for g in gs if 'verify-report' not in g and 'impl-report' not in g];nx=lambda t,i:t.find(NL+'### ',i+5) if t.find(NL+'### ',i+5)>0 else len(t);blocks=lambda t:[(m.group(1),t[m.start():nx(t,m.start())]) for m in re.finditer('^### (IMPL-'+chr(92)+'d+):',t,re.M)];pairs={(g,c) for g in plan for c,b in blocks(rd(g)) if R in b};ids={c for _g,c in pairs};outs={w for g in gs if 'verify-report' in g for c in ids for w in W if re.search(re.escape(c)+Q+'? '+re.escape(B)+' '+re.escape(w)+' '+re.escape(B),rd(g))};print({'planning_cards':len(pairs),'recorded_outcomes':sorted(outs),'ever_verified':'verified' in outs})"`

Value at emission: ``{'planning_cards': 5, 'recorded_outcomes': ['blocked', 'failed', 'not checked', 'partial'], 'ever_verified': False}``

#### What to do

1. DECIDE, and record the derivation in the implementation report, between two shapes — do not implement both: **(a)** narrow the `rejected` conflict rule so a card whose every recorded outcome is terminal and non-verified, in a guide no later guide supersedes, does not count as actively planned; or **(b)** a fifth decision word with its own bar, in the shape the vocabulary clause requires.
2. Prefer (a) unless a measured case shows it closes something it should not: it needs no new word, and the vocabulary's own rule is that a new word needs its own measured failure that no existing word can carry. Record which you chose and the reading that decided it.
3. IMPLEMENT the chosen shape in `references/finding_guard.py` and state it in `references/review-lifecycle.md`.
4. ADD tests to `tests/test_finding_guard_2.py` covering: the five-card case closing, a card still open in a current guide **not** closing, and a card with a `verified` outcome **not** closing by this route.
5. Do **not** write the decision row for `OP-10` in this card. The card delivers the mechanism; the operator's row is written afterwards, once the mechanism admits it.

#### Scope

- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard_2.py`
- Dependencies: none

#### Definition of Done

- [ ] The chosen shape is implemented and the alternative is recorded as considered with its reason
- [ ] A finding whose every card is terminal and non-verified can be retired by an operator decision
- [ ] A finding with any active card, or any `verified` card, is **not** retirable by this route
- [ ] The reading still returns `planning_cards` 5 and `ever_verified` False, because this card changes no guide
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A finding with one terminal card and one card in a live guide stays open
- The route never closes a finding no operator decision names
- A superseded guide is identified by a later guide of the same lineage, not by age

#### Test scenarios

- **Unit:** a fixture finding with only `failed` and `partial` outcomes is retirable; one with a `verified` outcome is not
- **Integration:** a decision row naming the fixture finding is admitted, and one naming a live-carded finding is still refused

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-9: Card of IV-01: the truncated-cell refusal is pinned by no test

**Source:** docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-01
**Severity/Priority:** medium
**Workstream:** F — round_close.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

`IMPL-4` of round 20 added a `render_report` refusal for a `## Card results` Evidence cell whose mapping literal closes but whose text ends in trailing whitespace, and no test names it. Measured as a declared green control, `PROBE-12`: replacing the guard with `if False:` leaves all 49 tests of `tests.test_round_close` green. The discriminating control is in the same file — making round 19's sibling refusal inert reddens `test_evidence_quoting_an_unterminated_mapping_literal_refuses` — so the module does pin refusals of this class and this one alone is unpinned.

#### Reading at guide time

``python3 -c "import sys,io,types,unittest,pathlib;sys.path.insert(0,'.');import tools;src=pathlib.Path('tools/round_close.py').read_text(encoding='utf-8');old='        if (\n            open_brace > -1\n            and close_brace > open_brace\n            and evidence != evidence.rstrip()\n        ):';assert src.count(old)==1;mod=types.ModuleType('tools.round_close');mod.__file__='tools/round_close.py';mod.__package__='tools';exec(compile(src.replace(old,'        if False:'),'tools/round_close.py','exec'),mod.__dict__);sys.modules['tools.round_close']=mod;setattr(tools,'round_close',mod);import tests.test_round_close as T;assert T.subject is mod;r=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(T));print({'module':'tests.test_round_close','tests_run':r.testsRun,'failures_plus_errors':len(r.failures)+len(r.errors),'tests_naming_the_inert_refusal':sorted(t[0].id().rsplit('.',1)[-1] for t in r.failures+r.errors)})"`` — run from the repository root. exact: the reading compiles the real module with one byte-exact substitution whose single occurrence it asserts, installs it as the module the test file actually binds (the `assert T.subject is mod` line is what proves the substitution reached the tests rather than being silently bypassed), and reads the real `unittest` result — no substring, regex or ordinal stands between the command and the observable. Named control, executed at emission: the same command with `old` set to the sibling refusal `        if open_brace > -1 and close_brace <= open_brace:` and its replacement `        if False:` → `{'module': 'tests.test_round_close', 'tests_run': 49, 'failures_plus_errors': 1, 'tests_naming_the_inert_refusal': ['test_evidence_quoting_an_unterminated_mapping_literal_refuses']}`, so the reading does discriminate a pinned refusal from an unpinned one.

Value at emission: ``{'module': 'tests.test_round_close', 'tests_run': 49, 'failures_plus_errors': 0, 'tests_naming_the_inert_refusal': []}``

#### What to do

1. ADD a test to `tests/test_round_close.py` naming the truncated-cell refusal, beside the sibling that already pins the unterminated case.
2. Falsify it: make the guard inert in memory and confirm the new test reddens, then restore. Record the measurement in your workstream report.

#### Scope

- Files: `tools/round_close.py`, `tests/test_round_close.py`
- Dependencies: none

#### Definition of Done

- [ ] Making the truncated-cell guard inert reddens a named test in `tests/test_round_close.py`
- [ ] The sibling unterminated-case test still passes unchanged
- [ ] The reading's `failures_plus_errors` moves above 0 when the guard is inert
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A cell that is terminated and not truncated is accepted
- A cell that is unterminated is still refused by the sibling guard, not by the new test

#### Test scenarios

- **Unit:** a Card results cell whose literal closes with trailing whitespace is refused, naming the card
- **Integration:** `tests.test_round_close` runs green on the delivered tree and red with the guard inert

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Card of IV-02: the stale-provenance refusal is pinned by no test

**Source:** docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-02
**Severity/Priority:** medium
**Workstream:** G — context_budget_rerecord.py, skill-behaviour fixture
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

`IMPL-5` of round 20 added a `Refusal` to `apply` — refusing to move `measured_max_bytes` while `measured_at_commit` resolves and disagrees — and no test names it. Measured as a declared green control, `PROBE-15`: the guard replaced by `if False:` leaves all 20 tests of `tests.test_context_budget_rerecord` green, while making the sibling handover `Refusal` inert reddens `test_handover_needs_explicit_allowance`.

#### Reading at guide time

``python3 -c "import sys,io,types,unittest,pathlib;sys.path.insert(0,'.');import tools;src=pathlib.Path('tools/context_budget_rerecord.py').read_text(encoding='utf-8');old='    if (\n        before.maxima != live.maxima\n        and head_commit(root) is not None\n        and not provenance_matches_head(root, budget)\n    ):';assert src.count(old)==1;mod=types.ModuleType('tools.context_budget_rerecord');mod.__file__='tools/context_budget_rerecord.py';mod.__package__='tools';exec(compile(src.replace(old,'    if False:'),'tools/context_budget_rerecord.py','exec'),mod.__dict__);sys.modules['tools.context_budget_rerecord']=mod;setattr(tools,'context_budget_rerecord',mod);import tests.test_context_budget_rerecord as T;assert T.writer is mod;r=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(T));print({'module':'tests.test_context_budget_rerecord','tests_run':r.testsRun,'failures_plus_errors':len(r.failures)+len(r.errors),'tests_naming_the_inert_refusal':sorted(t[0].id().rsplit('.',1)[-1] for t in r.failures+r.errors)})"`` — run from the repository root. exact: same structural form as `IV-01` — one byte-exact substitution whose single occurrence is asserted, the mutated module bound into the test file (`assert T.writer is mod`), and the real `unittest` result read. Named control, executed at emission: the same command with `old` set to the sibling handover refusal `        if skill != recorded[1] and not allow_handover:` and its replacement `        if False:` → `{'module': 'tests.test_context_budget_rerecord', 'tests_run': 20, 'failures_plus_errors': 1, 'tests_naming_the_inert_refusal': ['test_handover_needs_explicit_allowance']}`.

Value at emission: ``{'module': 'tests.test_context_budget_rerecord', 'tests_run': 20, 'failures_plus_errors': 0, 'tests_naming_the_inert_refusal': []}``

#### What to do

1. ADD a test to `tests/test_context_budget_rerecord.py` naming the stale-provenance refusal, beside the handover sibling that is already pinned.
2. The module's sandboxes are fresh `git init` repositories where HEAD never resolves; the refusal fires only when HEAD resolves **and** disagrees, so the test must construct a resolvable, disagreeing HEAD rather than relying on the default sandbox.
3. Falsify it: make the guard inert in memory, confirm the new test reddens, restore, and record it.

#### Scope

- Files: `tools/context_budget_rerecord.py`, `tests/test_context_budget_rerecord.py`
- Dependencies: none

#### Definition of Done

- [ ] Making the stale-provenance guard inert reddens a named test
- [ ] A sandbox whose HEAD does not resolve still passes, as it does today
- [ ] The reading's `failures_plus_errors` moves above 0 when the guard is inert
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- An unresolvable HEAD is not a stale provenance and must not fire the refusal
- A resolvable HEAD that agrees does not fire it either

#### Test scenarios

- **Unit:** a resolvable HEAD disagreeing with `measured_at_commit` refuses the maxima move
- **Integration:** all existing tests of the module pass unchanged beside the new one

#### Dependencies

- Blocked by: none
- Blocks: IMPL-12

---

### IMPL-11: Card of IV-03: the unexercised-branch reader is blind to the shape its sibling produced

**Source:** docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-03
**Severity/Priority:** medium
**Workstream:** H — test_lightweight_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_lightweight_contract.py
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

`unexercised_warning_branch_defects`, the reader round 20's `IMPL-3` added so the `F-91` class cannot ship unexecuted, matches only an `ast.If` whose test is a bare `ast.Name`. The repaired guard in `tests/test_skill_payload_budget.py` is `if binding is not None and shortfall:`, an `ast.BoolOp`, because `mypy` requires the `None` narrowing. Measured on the shipped reader: the live shape returns `[]` and the bare shape returns `['test_live_shape']` for otherwise identical source, so a future author reintroducing the offending assertion behind the narrowing guard is invisible to it.

#### Reading at guide time

``python3 -c "import sys;sys.path.insert(0,'.');import tests.test_lightweight_contract as L;live='class T:\n    def test_live_shape(self):\n        measurements = [budget.measure(p) for p in budget.discover(ROOT)]\n        binding = budget.binding_measurement(measurements)\n        shortfall = budget.headroom_shortfall(measurements)\n        if binding is not None and shortfall:\n            self.assertIn(f\"{shortfall:,} B\", headroom[0])\n';bare=live.replace('if binding is not None and shortfall:','if shortfall:');print({'reader':'unexercised_warning_branch_defects','live_guard_shape_if_binding_is_not_None_and_shortfall':L.unexercised_warning_branch_defects(live),'bare_guard_shape_if_shortfall':L.unexercised_warning_branch_defects(bare)})"`` — run from the repository root. exact: the shipped reader is called directly on two literal sources that differ in exactly one clause, so the return values are the reader's own and nothing is matched, sliced or counted by the reading. The bare-shape result is the reading's own internal control: it must stay non-empty for the empty live-shape result to mean anything.

Value at emission: ``{'reader': 'unexercised_warning_branch_defects', 'live_guard_shape_if_binding_is_not_None_and_shortfall': [], 'bare_guard_shape_if_shortfall': ['test_live_shape']}``

#### What to do

1. CHANGE `unexercised_warning_branch_defects` in `tests/test_lightweight_contract.py` to reach an `ast.BoolOp` whose operands include the guard name, not only a bare `ast.Name`.
2. Keep the reader's own negative control: a construct that is genuinely not such a guard must still return `[]`.
3. ADD a case for each shape — the bare name, the `is not None and` conjunction, and a non-guard control.

#### Scope

- Files: `tests/test_lightweight_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading returns the defect for both the bare and the conjunction shapes
- [ ] A construct that is not a guard still returns `[]`
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A conjunction whose operands do not include the guard name is not a match
- Widening to any `ast.BoolOp` would match unrelated conditionals and is a defect, not a fix

#### Test scenarios

- **Unit:** source with `if binding is not None and shortfall:` returns the defect; source with `if other and unrelated:` does not
- **Integration:** the live tree returns `[]` because the assertion it guards is genuinely exercised

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-12: Card of IV-04: a test pins a defect state and breaks when the defect is repaired

**Source:** docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-04
**Severity/Priority:** medium
**Workstream:** G — context_budget_rerecord.py, skill-behaviour fixture
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3290 tests in 263.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `b8f12064b7f6106230be93dd1773e9208b408165`

#### Context

Round 20's `IMPL-5` changed `test_the_fixture_provenance_resolves_and_tracks_its_own_ceilings` from `assertEqual(fixture_provenance_defects(self.budget), [])` to asserting the live fixture carries exactly one defect naming all four families. It now pins a defect state: simulating the repaired fixture makes the method `failure` with `AssertionError: 0 != 1 : []`. That is the `F-80`/`F-91` shape — an assertion that breaks because the repair worked — introduced in the same round whose `IMPL-3` exists to close it. The underlying drift is live: `measured_at_commit` names `9a05b21070aa775c035aa328d5fd7652c5b291fb` while all four families' `measured_max_bytes` have moved past it.

#### Reading at guide time

``python3 -c "import sys,io,unittest;sys.path.insert(0,'.');from unittest import mock;import tests.test_skill_behaviour as B;p=mock.patch.object(B,'fixture_provenance_defects',lambda budget: []);p.start();r=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.TestSuite([B.ContextCostTests('test_the_fixture_provenance_resolves_and_tracks_its_own_ceilings')]));p.stop();bad=r.failures+r.errors;print({'test':'test_the_fixture_provenance_resolves_and_tracks_its_own_ceilings','outcome_when_the_drift_is_repaired':'pass' if r.wasSuccessful() else 'failure','detail':bad[0][1].strip().splitlines()[-1] if bad else ''})"`` — run from the repository root. exact: the real test method is executed through `unittest.TextTestRunner` with the module-level reader it calls replaced by one returning the repaired state `[]`, and `TestResult.wasSuccessful()` is read; no substring or regex stands between the command and the outcome. Named control, executed at emission: the identical command without the `mock.patch.object` line, on the unrepaired tree → `outcome_when_the_drift_is_repaired: 'pass'`, so the failure is caused by the repair and not by the harness.

Value at emission: ``{'test': 'test_the_fixture_provenance_resolves_and_tracks_its_own_ceilings', 'outcome_when_the_drift_is_repaired': 'failure', 'detail': 'AssertionError: 0 != 1 : []'}``

#### What to do

1. CHANGE the assertion to read a **relation** that holds in both states, in the shape round 20's payload-budget repair used: derive the expected defect count from the fixture's own live provenance rather than from the literal 1.
2. REPAIR the drift in `tests/fixtures/skill-behaviour/context-budget.json` by bringing `measured_at_commit` and `current_remeasure` to the tree the four `measured_max_bytes` were actually measured on, or record in your workstream report exactly why the prose cell cannot be moved mechanically and leave it — but then the assertion must still hold in both states.
3. Your sibling `IMPL-10` changes the writer that produces this drift; the fixture is this card's, the writer is that card's, and you share an agent so the ordering is yours to sequence.

#### Scope

- Files: `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`
- Dependencies: none

#### Definition of Done

- [ ] The assertion holds both with the drift present and with it repaired
- [ ] The reading's `outcome_when_repaired` is no longer `failure`
- [ ] Either the drift is repaired, or the workstream report records why and the assertion is state-independent
- [ ] Existing tests pass; new tests cover the change; the local gate block passes

#### Edge cases

- A fixture with no provenance defect passes, and so does one with a defect
- The relation must not be satisfied by asserting nothing

#### Test scenarios

- **Unit:** the method passes against the live fixture and against a simulated repaired fixture
- **Integration:** `tests.test_skill_behaviour` runs green on the delivered tree

#### Dependencies

- Blocked by: IMPL-10
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Runtime registry keyed by runtime name | IMPL-3 | `tools/round_evidence.py` | every future delegated runtime |
| Dual-root artifact path resolution | IMPL-5 | `references/finding_guard.py` | every reader of a cited artifact path |
| A closure route for a finding whose cards are all terminal | IMPL-8 | `references/finding_guard.py` | every future operator retirement |
| A review-area threshold derived from the target repository | IMPL-7 | `references/review-areas.md` | the three code-review skills |

**Note:** `IMPL-3`, `IMPL-5` and `IMPL-8` create mechanisms other work will depend on. `IMPL-5` and `IMPL-8` share an agent because they share `references/finding_guard.py` and `references/review-lifecycle.md`.

### Hazards for the writers

- **Bar characters.** A literal `|` inside any Markdown table cell splits the row and the lifecycle readers refuse it. Write an alternation as a tuple plus `any(...)`, and build one in a command with `chr(124)`.
- **Measure at the right tree state.** Three failure rows this round (`F-95`, `F-96`, `F-97`) are one error: a gate input read at a tree that is not the one the answer is about. Do not read the finding graph on a tree holding your own uncommitted draft.
- **Check sibling cards before trusting a reading.** A sibling in your own agent can invalidate your observable; `CLAUDE.md` records the git-shim case where a sibling made a recorded recipe measure 0.
- **Grep the readers before amending prose.** Bold spans, recipe strings and field sets are pinned byte-for-byte across `tests/`; a rewording that reads better can redden a reader that pins the old bytes.
- **The payload budget has 517 B of headroom** on `impl-guide/SKILL.md` against a 48,000 B target. `IMPL-1`, `IMPL-4` and `IMPL-7` all grow a `SKILL.md`; none is the binding file, but run `python3 tools/skill_payload_budget.py` before you finish.
- **You do not commit.** Leave every change uncommitted; the orchestrator re-measures your bytes and commits them verbatim.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by ownership and dependencies first; no wave is split by tier. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- **Agent 1 — Workstream A: round_evidence.py, codex_wave.py, runtime-execution.md** — IMPL-3 — files: `tools/round_evidence.py`, `tools/codex_wave.py`, `references/runtime-execution.md`, `tests/test_round_evidence.py`, `tests/test_codex_wave.py` — complexity: S — reasoning: high
- **Agent 2 — Workstream B: SKILL.md pair, review-areas.md** — IMPL-1, IMPL-7 — files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`, `references/review-areas.md`, `tests/test_tests_review_contract.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: finding_guard.py, review-lifecycle.md** — IMPL-5, IMPL-8 — files: `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard.py`, `docs/plumbrule/`, `tests/test_finding_guard_2.py` — complexity: M — reasoning: high
- **Agent 4 — Workstream D: lifecycle_gate_dispatch.py** — IMPL-2 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: progress-status, review-cycle, continuous-mode** — IMPL-4, IMPL-6 — files: `progress-status/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_continuous_mode_contract.py`, `references/continuous-mode.md`, `tests/test_foreign_repo_gate.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: round_close.py** — IMPL-9 — files: `tools/round_close.py`, `tests/test_round_close.py` — complexity: S — reasoning: standard
- **Agent 7 — Workstream G: context_budget_rerecord.py, skill-behaviour fixture** — IMPL-10, IMPL-12 — files: `tools/context_budget_rerecord.py`, `tests/test_context_budget_rerecord.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: standard
- **Agent 8 — Workstream H: test_lightweight_contract.py** — IMPL-11 — files: `tests/test_lightweight_contract.py` — complexity: S — reasoning: standard

All eight agents own disjoint file sets, derived from each card's own `#### Scope` unioned with its `- New files:` before any existence filter, so wave 1 is the only wave. Two pairs share an agent rather than an ordered wave, each for a named relation:

- Relation forced by: file ownership — the agent carrying `IMPL-5` and `IMPL-8` packs them together because both cards change `references/finding_guard.py` and `references/review-lifecycle.md`.
- Relation forced by: a card's edit moves a value recorded elsewhere — the agent carrying `IMPL-10` and `IMPL-12` packs them together because `IMPL-10` repairs the writer that produces the provenance drift while `IMPL-12` repairs the fixture and the assertion that read it, so the two cannot run concurrently and `IMPL-12` declares `- Blocked by: IMPL-10`.
- Relation forced by: file ownership — the agent carrying `IMPL-1` and `IMPL-7` packs them together because both change `start-impl/SKILL.md`.

### Guide execution wave 2 (sequential) — Integration

- Orchestrator: whole-tree run, five coverage floors, context-budget re-record, wave gate, tier honouring, the integration commit, then the independent verification.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 8 | 12 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The wave row's `Reasoning` cell names `high, standard` because agents 1 and 3 carry `high` and the other six carry `standard`; that ordered pair is a subsequence of the agent lines' tiers in agent order. Tier is an agent property and partitions no wave.

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-1112-round-21-package.md`, `docs/audits/operator-findings-20260908-1150-unclosable-finding.md`, `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md`
- Scope: `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-01`, `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-02`, `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-03`, `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-04`, `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-05`, `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-06`, `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-07`, `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01`, `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-01`, `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-02`, `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-03`, `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md#IV-04`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`
