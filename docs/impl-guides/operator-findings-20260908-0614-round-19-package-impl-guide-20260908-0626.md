*plumbrule v14.0.0*

# Implementation guide — the round-19 package: the guard stops rewarding truncation, and the session's last three rows close

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-0614-round-19-package.md`
**Source:** `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`
**Source:** `docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md`
**Generated:** 2026-09-08 06:26:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `7e6b903`

## Why this guide

Three failure rows remain from this session and all three were found by guards it delivered, reading its own bytes. 6 cards, 2 agents, one wave. Three cards close those rows; two re-card round 18's `IV` rows and one carries the cycle's **first** `EFF`. `IMPL-1` is the round's subject: both readers policing an Evidence cell skip an unclosed one, so on the module's own fixture a defective closed cell draws 1 error and the same cell truncated draws 0. Every reading below was executed at `7e6b903` and re-executed independently by the orchestrator. Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 6 refs clear the `medium` filter or are round 18's own rows. No rejection, `landed` or `discharged` row is proposed. `IMPL-1`'s rule is **prospective from a fresh boundary that is not this guide's own adding commit** — five already-committed cells sit inside immutable artifacts and a retroactive sweep would redden the tree permanently, while a boundary set on the shipping commit would skip the first artifact it could help, which is round 18's own measured lesson. The `EFF` card is the only one that creates a file.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-02`** — IMPL-2: first carding of this subject. **attempted = 0**.
- **`docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01`** — IMPL-3: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-03`** — IMPL-4: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-01`** — IMPL-5: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-02`** — IMPL-6: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.

### Tier (D-15)

Standard by default. The agent carrying `OP-01` runs `high` for the written architectural reason `D-15` admits: it changes what two shipped readers refuse, on both the test side and the tool side, and must do so prospectively without condemning five committed cells. Every other agent is `standard`.

### Paperwork spinning (Step 1.8)

Derived. Three subjects are second cardings — round 18's two `IV` rows and its `EFF` — and what changed for each is stated on its card: two had their conditions removed at integration without being closed, and the `EFF` names a cost that survived its own finding's closure. The other three are first cardings.

### Hazards for the writers

1. **Your card's reading must be able to fail after you are done.** Re-run it at the end and confirm it returns a value different from its recorded one; if it does not, say so plainly rather than adjusting the repair to suit the cell.
1a. **`impl-guide/SKILL.md` has 6 bytes of headroom and its target cannot legally move** — the recorded rule re-derives 53,000 B against an unwaivable 50,000 B hard cap. If your card grows that file, it must be offset by an equal trim in the same file, and the `EFF` card exists to create the room by moving content to an on-demand reference. Run `python3 tools/skill_payload_budget.py` after every edit to it, not at the end.
2. **Mandatory-path files.** `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md` and `references/review-lifecycle.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, and run `python3 tools/skill_payload_budget.py` if you touched any `*/SKILL.md`.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: An Evidence cell whose mapping literal opens and never closes is invisible to both readers that police such cells, so truncating a defective cell furt

**Source:** docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — SKILL.md, impl-guide-areas-01-09.md, review-lifecycle.md and 7 more
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 3258 tests in 252.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5fe8f55ffebc45617991009cd7888f1eb9e5277`

#### Context

**An Evidence cell whose mapping literal opens and never closes is invisible to both readers that police such cells, so truncating a defective cell further is the cheapest way to make it pass — the guard rewards exactly the damage it exists to catch.** Both readers identify their subject by a matched brace pair: `tests/test_report_content_contract.py:8203-8204` computes `open_brace, close_brace = evidence.find("{"), evidence.rfind("}")` and `continue`s on `open_brace == -1 or close_brace <= open_brace`, and `tools/round_close.py:462-463` computes the identical pair and enters its refusal only on `open_brace != -1 and close_brace > open_brace`. Evaluated from each file's own AST at `open_brace=5, close_brace=-1` (an opening brace, no closing one), `mapping_check_runs_for_an_unclosed_cell` is `False` for both files, so neither branch runs. Measured on the two implementation reports already inside the commit-naming rule's own prospective corpus (its boundary `CARD_READING_RULE_COMMIT` is `020a5f3`): round 17's report carries 4 unclosed cells (`IMPL-2`, `IMPL-3`, `IMPL-4`, `IMPL-9`) beside 3 that close, round 18's carries 1 (`IMPL-2`) beside 4 that close, and all eight `_errors` readers of that module together attribute 0 errors to those 5 cells — `reader_errors_naming_the_unclosed` is 0. The perverse direction is measured on the module's own fixture builder `_card_result_fixture`: a cell reading `re-run: {1: 2}` draws exactly 1 error ("quotes a mapping literal but names no commit"); delete only the closing brace and the same cell draws 0. Round 17's `IMPL-2` cell is a real mid-token cut — it ends `'unscoped_paths_by_card': {'IMPL-1': ['impl-verify/SKILL.m` and then resumes in prose — so the cells do not contain the readings they claim to record, and the rule that binds an evidence cell to its tree shipped in round 17 while round 18's verifier found this hole inside the round that shipped it. Repair shape: an opening brace with no later closing brace becomes a refusal in its own right on both sides, each pinned by its own test, swept from a fresh prospective boundary so the five already-committed cells are not condemned retroactively. Recorded in this cycle's failure register as `F-88`, observed while round 18 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,inspect,pathlib,ast;sys.path.insert(0,'.');import tests.test_report_content_contract as M;R=[f for n,f in vars(M).items() if n.endswith('_errors') and inspect.isfunction(f) and f.__module__==M.__name__ and list(inspect.signature(f).parameters)[:1]==['text']];C=lambda t:[M.table_row_cells(l) for l in M._visible_section_lines(t,M.CARD_RESULTS_HEADING) if M.CARD_RESULTS_ROW.match(l)];U=lambda t:[c[0].strip(chr(96)+' ').rpartition('#')[2] for c in C(t) if len(c)>2 and c[-1].find('{')>-1 and c[-1].rfind('}')<=c[-1].find('{')];D=lambda t:len([c for c in C(t) if len(c)>2 and c[-1].find('{')>-1 and c[-1].rfind('}')>c[-1].find('{')]);N=lambda t,i:sum(len([e for e in f(t) if any(k in e for k in i)]) for f in R);P=('docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-impl-report-20260908-0327.md','docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md');T={p.rpartition('impl-report-')[2]:pathlib.Path(p).read_text(encoding='utf-8') for p in P};F=lambda e:N(M._card_result_fixture(result_commit=chr(96)+'a'*40+chr(96),evidence=e),['IMPL-1']);G=lambda f:[(not eval(ast.unparse(n.test),{'open_brace':5,'close_brace':-1})) if all(isinstance(b,ast.Continue) for b in n.body) else eval(ast.unparse(n.test),{'open_brace':5,'close_brace':-1}) for n in ast.walk(ast.parse(pathlib.Path(f).read_text(encoding='utf-8'))) if isinstance(n,ast.If) and 'close_brace' in ast.unparse(n.test) and 'open_brace' in ast.unparse(n.test)];print({'cells_never_closed':{k:U(t) for k,t in T.items()},'cells_closed':{k:D(t) for k,t in T.items()},'reader_errors_naming_the_unclosed':sum(N(t,U(t)) for t in T.values() if U(t)),'fixture_dateless_cell_closed':F('re-run: {1: 2}'),'fixture_same_cell_truncated':F('re-run: {1: 2'),'mapping_check_runs_for_an_unclosed_cell':{f:G(f) for f in ('tests/test_report_content_contract.py','tools/round_close.py')}})"` — run from the repository root.

Value at emission: ``{'cells_never_closed': {'20260908-0327.md': ['IMPL-2', 'IMPL-3', 'IMPL-4', 'IMPL-9'], '20260908-0521.md': ['IMPL-2']}, 'cells_closed': {'20260908-0327.md': 3, '20260908-0521.md': 4}, 'reader_errors_naming_the_unclosed': 0, 'fixture_dateless_cell_closed': 1, 'fixture_same_cell_truncated': 0, 'mapping_check_runs_for_an_unclosed_cell': {'tests/test_report_content_contract.py': [False], 'tools/round_close.py': [False]}}``

Proxy and control: proxy: an error is attributed to a card by substring-matching the card id inside each reader's own returned error strings, and the reader set is discovered by the name suffix `_errors` plus a first parameter named `text`; the unclosed-cell predicate itself is the two shipped readers' own `evidence.find("{")` and `evidence.rfind("}")` pair applied through the module's own `_visible_section_lines`, `CARD_RESULTS_ROW` and `table_row_cells` on the real committed bytes, and the two guard truth values are evaluated from each file's real AST, not from prose; negative control → ``{'cells_never_closed': {'20260907-1823.md': [], '20260907-2044.md': []}, 'cells_closed': {'20260907-1823.md': 1, '20260907-2044.md': 35}, 'reader_errors_naming_the_unclosed': 0, 'fixture_dateless_cell_closed': 1, 'fixture_same_cell_truncated': 0, 'mapping_check_runs_for_an_unclosed_cell': {'tests/test_report_content_contract.py': [False], 'tools/round_close.py': [False]}}``

#### What to do

Every file the steps require, with what happens to it, is listed at the end; no step touches a file not listed there.

1. CHANGE `tools/round_close.py`. In `render_report`, replace the single gate at lines 462-463. Keep `open_brace, close_brace = evidence.find("{"), evidence.rfind("}")`, then raise `RoundCloseError` when `open_brace > -1 and close_brace <= open_brace`, with a message that names the card and says the cell quotes an unterminated mapping literal; only afterwards run the existing commit-naming branch on `open_brace > -1 and close_brace > open_brace`. Keep the local names `open_brace` and `close_brace` so the AST guard reading in this finding's `Read how` stays addressable. A cell with no brace at all stays unchecked — `tests/test_round_close.py::test_evidence_naming_no_scope_claim_is_unchecked` uses the braceless evidence `"a commit"` and must stay green.

2. CHANGE `tests/test_round_close.py`. Add one test beside `test_evidence_quoting_a_mapping_literal_without_a_commit_refuses` that feeds `render_report` a card whose `evidence` is the same reading with its closing brace deleted (for example `"reading re-run: {'ownership_guard_line': 424242"`) and asserts `RoundCloseError`, that the message names `IMPL-1`, and that it says the literal is unterminated. Without this step the round_close branch of step 1 ships as a live untested branch, which is exactly how round 17's `IMPL-8` failed.

3. CHANGE `tests/test_report_content_contract.py`, adding a new module-level reader — do not widen `card_result_reading_errors` itself, because the existing sweep `CardReadingBindingTests.test_every_post_rule_report_stamps_its_own_copied_readings` runs that function over the corpus after `CARD_READING_RULE_COMMIT` (`020a5f3`), which already contains the five unclosed cells in the immutable round-17 and round-18 reports, and widening it in place would turn that sweep permanently red with no legal repair. Add `card_result_cell_termination_errors(text: str, *, record: str then None = None, root: Path = ROOT) -> list[str]`, discovering rows exactly as `card_result_reading_errors` does through `_visible_section_lines(text, CARD_RESULTS_HEADING)`, `CARD_RESULTS_ROW` and `table_row_cells`, and returning one error per cell where `evidence.find("{") > -1` and `evidence.rfind("}") <= evidence.find("{")`. Three properties are load-bearing for the reading above and must hold: the function is module-level with a name ending `_errors`, its first parameter is named `text` like its eight siblings, and each returned message begins with the card ref so the card id appears in the error string.

4. CHANGE `tests/test_report_content_contract.py` again, for the boundary and the tests. Add a new constant beside `CARD_READING_RULE_COMMIT` — for example `CARD_CELL_TERMINATION_RULE_COMMIT`, set to round 19's own base commit — and never move or reuse `CARD_READING_RULE_COMMIT`, since moving it would silently un-sweep rounds 17 and 18 for the commit-naming rule they currently pass. Add a `gate_scope(CORPUS_SWEEP_SCOPE)` sweep over `tracked_report_corpus(CARD_CELL_TERMINATION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE)` calling the new reader, and three `gate_scope(STAGED_ARTIFACT_SCOPE)` fixture tests built with `_card_result_fixture`: an unterminated mapping cell is refused naming the card, a terminated one is not, and a braceless cell is still unchecked.

5. CHANGE `references/review-lifecycle.md`, one sentence appended to the `## Card results` paragraph at line 104: an Evidence cell that opens a mapping literal must close it, and a cell cut mid-reading is refused rather than exempted, because truncation is the case where dating the reading matters most. Name the new reader on that sentence as its reader, matching how the neighbouring sentence names `RoundCloseReportTests`.

6. CHANGE `start-impl/SKILL.md`, one clause at line 509 beside the existing sibling sentence, saying the same thing to the writer: a mapping literal in an Evidence cell is quoted whole, and an elision is stated as an elision rather than a cut. Round 18's own verification recorded these two files as the rule's two homes.

7. CHANGE `tests/fixtures/skill-behaviour/context-budget.json` only through the round's integration re-record, via `tools/context_budget_rerecord.py`, and only if steps 5 and 6 move a family's `measured_max_bytes`. `references/review-lifecycle.md` sits on four families' mandatory paths, so a one-sentence growth moves `review`, `delivery`, `experience` and `memory` together; derive the component arithmetic from the measured per-file delta rather than from what the round was expected to change, and never hand-edit the recorded maxima.

8. Out of scope here, and named so it is not silently dropped: the upstream truncation that produced these cells lives in the orchestrator's facts file, not in either reader, so this repair stops the cells from shipping unchallenged but does not stop them from being written.

File classification for every step above. CHANGED: `tools/round_close.py` (step 1), `tests/test_round_close.py` (step 2), `tests/test_report_content_contract.py` (steps 3 and 4), `references/review-lifecycle.md` (step 5), `start-impl/SKILL.md` (step 6), `tests/fixtures/skill-behaviour/context-budget.json` (step 7, integration-owned re-record only). ONLY CITED, never edited: `tests/gate_scope.py`, whose `gate_scope`, `CORPUS_SWEEP_SCOPE` and `STAGED_ARTIFACT_SCOPE` the new tests carry, and `tools/context_budget_rerecord.py`, which is run in step 7 rather than modified. MUST NOT BE TOUCHED: the two committed implementation reports `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-impl-report-20260908-0327.md` and `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md`, which are immutable committed lifecycle artifacts and the reason step 4's boundary is prospective; and `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, which owns guide-plan and wave-dependency ceilings this rule has nothing to do with.

Forward discrimination check, and what was found by grepping the corpus. `close_brace` appears in exactly two places in the whole tree, both of them the implementation sites in step 1 and step 3, and no committed test pins either guard's behaviour for an unclosed cell. The only adjacent pins are `test_a_cell_with_no_mapping_literal_is_unchecked` in `tests/test_report_content_contract.py`, whose fixture evidence is `"reading re-run: ownership_guard_line 794, no braces here"` — no brace at all, so it stays green — and `test_evidence_naming_no_scope_claim_is_unchecked` in `tests/test_round_close.py`, whose default evidence is `"a commit"`, also braceless. Nothing pins the output this finding requires to the opposite value. After the repair the reading moves in three independent places: `reader_errors_naming_the_unclosed` 0 to 5 (the new reader is discovered by the module-wide sweep and its message names the card), `fixture_same_cell_truncated` 0 to 1, and `mapping_check_runs_for_an_unclosed_cell` gaining a `True` for `tools/round_close.py`. `cells_never_closed` and `cells_closed` are read from immutable reports the repair forbids editing and are expected to stay put; they are the reading's fixed subject, never its moving half.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `start-impl/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_report_content_contract.py`, `tests/test_round_close.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_round_close` exits 0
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

### IMPL-2: The modification reader derives a card's required change targets from the path a step mentions rather than from the verb that governs it, so a prohibi

**Source:** docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-02
**Severity/Priority:** high
**Workstream:** A — SKILL.md, impl-guide-areas-01-09.md, review-lifecycle.md and 7 more
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3258 tests in 252.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5fe8f55ffebc45617991009cd7888f1eb9e5277`

#### Context

**The modification reader derives a card's required change targets from the path a step mentions rather than from the verb that governs it, so a prohibition and a citation are both read as change obligations and a correct instruction has to be reworded to get past it.** Measured at HEAD by driving the module's own readers over its own `MODIFICATION_PATH_GUIDE_TEMPLATE` with one numbered step substituted: round 18's `IMPL-2` step 5 prohibition, "Add no entry to `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`", makes `required_modification_paths` return that fixture path, and round 18's `IMPL-3` step 1 citation, "the floor cited verbatim to `D-42` of `docs/audits/operator-decisions-...md`", makes it return the register path; `card_required_modification_path_defects` turns the two into 4 defects, every one false, while a genuine change step in the identical frame returns its 2 true defects. The cause is exact: `MODIFICATION_TARGET` at `tests/test_runtime_execution_contract.py:2242` carries four fixed lookbehinds, `(?<!no )(?<!not )(?<!never )(?<!nothing )`, and all four inspect only what precedes the verb, so the reader catches "no edit to `X`" - the shape `test_a_negated_instruction_names_no_modification` pins at line 10676 - and misses "Add no entry to `X`", where the negation follows the verb it negates. Citation has no handling at all: any of the 22 listed change verbs within 120 units of a backticked slash-bearing path claims that path as a change obligation. What the refusal cost is already committed and readable: line 143 of the round-18 guide now states that prohibition with the fixture path deleted, and `tools/skill_payload_budget.py:167` records the floor as cited to "`D-42` of this cycle's decision register" with no register path at all. Two correct instructions lost their exact referents so a reader would pass them. Repair shape: derive the relation from the clause between the verb and the path - change, cite, or do not touch - instead of from the path's bare presence, and state that same three-way distinction once for the guide author. Recorded in this cycle's failure register as `F-87`, observed while round 18 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as M;B=chr(96);P1='tests/fixtures/runtime-execution/guide-plan-defect-baseline.json';P2='docs/audits/operator-decisions-20260906-1254-round-9-walkthrough.md';base=M.MODIFICATION_PATH_GUIDE_TEMPLATE.format(target='PLACEHOLDER',owned='tools/skill_payload_budget.py');L=base.split(chr(10));i=next(k for k,l in enumerate(L) if l.startswith('1. '));swap=lambda s:chr(10).join(L[:i]+[s]+L[i+1:]);blk=lambda g:M.implementation_card_blocks(g)[0][1];T=M.tracked_repository_paths();pro='1. Add no entry to '+B+P1+B+', the boundary is the mechanism, not a ceiling';cit='1. In '+B+'tools/skill_payload_budget.py'+B+', beside '+B+'TARGET_BYTES'+B+', add '+B+'HEADROOM_FLOOR_BYTES = 500'+B+', the floor cited verbatim to '+B+'D-42'+B+' of '+B+P2+B+', not chosen here';gen='1. Add a new argument to '+B+'tools/lifecycle_gate_dispatch.py'+B+' dispatch parser';print({'prohibition_required_paths':M.required_modification_paths(blk(swap(pro)),T),'citation_required_paths':M.required_modification_paths(blk(swap(cit)),T),'false_defects_reported':len(M.card_required_modification_path_defects(swap(pro)))+len(M.card_required_modification_path_defects(swap(cit))),'true_positive_defects_reported':len(M.card_required_modification_path_defects(swap(gen))),'subject_paths_tracked':sum(p in T for p in (P1,P2))})"` — run from the repository root.

Value at emission: ``{'prohibition_required_paths': ['tests/fixtures/runtime-execution/guide-plan-defect-baseline.json'], 'citation_required_paths': ['docs/audits/operator-decisions-20260906-1254-round-9-walkthrough.md'], 'false_defects_reported': 4, 'true_positive_defects_reported': 2, 'subject_paths_tracked': 2}``

Proxy and control: exact: the module's real `MODIFICATION_TARGET` regex driven through its real `required_modification_paths` and `card_required_modification_path_defects` readers, over the module's own `MODIFICATION_PATH_GUIDE_TEMPLATE` with one numbered step substituted, against the tracked set `tracked_repository_paths` derives from `git ls-files` - no substring match over prose, no regex written by the reading itself, no ordinal occurrence; negative control → ``{'prohibition_required_paths': [], 'citation_required_paths': [], 'false_defects_reported': 0, 'true_positive_defects_reported': 2, 'subject_paths_tracked': 0}``

#### What to do

FILES THE STEPS REQUIRE, with the relation stated for each - two changed, one cited, five that must not be touched.

CHANGE (1) `tests/test_runtime_execution_contract.py`. CHANGE (2) `impl-guide/SKILL.md`, bounded at a net +6 B. CITE ONLY, MUST NOT TOUCH (3) `tools/skill_payload_budget.py` - it supplies the constraint on file 2 and none of its bytes move. MUST NOT TOUCH (4) `tests/fixtures/skill-behaviour/context-budget.json` - the `delivery` family measures 210,943 B live against a 255,000 B ceiling, 44,057 B of headroom, so a bounded rewrite of file 2 moves no family maximum and no re-record is owed. MUST NOT TOUCH, all immutable committed guides whose reader output is pinned and must survive unchanged: (5) `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md`, (6) `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md`, (7) `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md`.

1. In `tests/test_runtime_execution_contract.py`, replace `MODIFICATION_TARGET`'s reliance on four pre-verb lookbehinds with a relation derived from the clause between the verb and the path. Keep the four existing lookbehinds - `test_a_negated_instruction_names_no_modification` pins the shape they catch - and add, on the span the regex already walks, two rejections: a negation determiner appearing after the verb and before the path (`no`, `not`, `never`, `nothing`, `no longer`), which makes the step a do-not-touch; and a citation connective introducing the path (`cited to`, `cited verbatim to`, `recorded in`, `stated in`, `named in`, `sourced to`, `per`, and a bare `of` immediately following a backticked span that is not itself a repository path), which makes the step a citation. Implement the span test in `required_modification_paths` over `match.group(0)` rather than by growing the regex further, so each rejection is named in code a reader can follow.

2. In the same file, add a test class covering the three relations against one frame: the prohibition step and the citation step of this finding's `Read how` must both derive no required modification path, and the genuine change step must still derive its two defects. Use `MODIFICATION_PATH_GUIDE_TEMPLATE` so the frame is the module's own, not a second copy.

3. In the same file, assert the repair moves no recorded figure: `BoundarySkippedGuideTests` records 10 defects for the round-17 guide and 5 for the round-18 guide, and `test_the_round_16_guide_carries_the_measured_modification_defect` names four defects on the round-16 guide's `IMPL-1`. All are true positives under verb governance - round 17's is "Amend the writer-facing contract so the refusal is not a surprise: `start-impl/SKILL.md`" - so all three figures must read the same after the change. Note deliberately out of scope: the round-18 guide's `references/impl-guide-areas-NN-NN.md` entry is the same mention-not-verb defect in `CREATION_TARGET` ("Shrinking `impl-guide/SKILL.md` into `references/impl-guide-areas-NN-NN.md` ... stays its own card"), and repairing it here would move the pinned count of 5 on an immutable artifact. It belongs to its own card with its own re-record.

4. In `impl-guide/SKILL.md`, state the writer-side half in one clause beside the existing derivation sentence at line 343: a path a step only cites, or forbids touching, is not a required change and is not unioned into `#### Scope` or the agent line, and the step says which of the three it means. Two hard constraints. Both strings in `SCOPE_MODIFICATION_CLAUSES` (`tests/test_runtime_execution_contract.py:9577-9584`) are pinned whitespace-normalized and must remain byte-identical, so the clause is added beside them, never by rewording them. And `tools/skill_payload_budget.py` measures this file at 47,994 B against `TARGET_BYTES` 48,000, which is 6 B of headroom: any net addition above that exits 1 on the published gate. The card therefore pays for its clause by rewriting unpinned prose in the same paragraph, records the exact byte delta, and re-runs `python3 tools/skill_payload_budget.py` as its own definition of done. If the clause cannot be stated within the 6 B bound, the card stops and books the byte question rather than appending and reddening the gate.

5. Re-run the whole-tree gate, `python3 tools/concurrent_test_run.py`, and re-run this finding's `Read how`; the two path keys must be empty and `false_defects_reported` 0 while `true_positive_defects_reported` stays 2.

GREP OF THE TEST CORPUS FOR ANYTHING PINNING THE REQUIRED OUTPUT: `grep -rn "required_modification_paths" and "MODIFICATION_TARGET" and "card_required_modification_path_defects" --include='*.py' --include='*.md' .` returns 12 hits in exactly one executable file, `tests/test_runtime_execution_contract.py`, and every other hit is immutable prose in `docs/`. The six pins in that module are: line 10649, the template with target not equal to owned, exactly two defects, a true positive that must not move; 10664 and 10673, the granted path and the untracked path, both already empty; 10688, the pre-verb negation shape, already empty and unaffected; 10693, the round-16 guide's four defects, which must survive; and 10722, the post-boundary sweep at 0, which a strictly narrowing repair keeps at 0. Nothing anywhere pins "Add no entry to `X`" or a citation connective as a defect, so no committed test requires the output this repair moves. The only counts at risk are the two in `BoundarySkippedGuideTests`, handled in step 3.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`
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

### IMPL-3: Card of R18-EFF-01: `OP-04` of round 18 closed legitimately — the derivation became executable, the exit status stayed 0 and `TARG

**Source:** docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01
**Severity/Priority:** ⚠️ med.
**Workstream:** A — SKILL.md, impl-guide-areas-01-09.md, review-lifecycle.md and 7 more
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3258 tests in 252.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5fe8f55ffebc45617991009cd7888f1eb9e5277`

#### Context

**The cycle's first effect row, carded here without exception.** `OP-04` of round 18 closed legitimately — the derivation became executable, the exit status stayed 0 and `TARGET_BYTES` did not move — but the cost it was about is unchanged and tighter: `impl-guide/SKILL.md` leaves 6 B under its target against 19 B at emission, and once the finding closed nothing in the open set carried that fact. `D-42`'s own trigger reads that a value under 500 B means the decision is due, and the live value is 6. The two branches it names are moving checklist detail into a contiguous on-demand impl-guide areas reference under `references/`, or a reviewed `TARGET_EXEMPTIONS` entry with its measurement; a fifth target raise is not a branch, because the recorded rule's own answer is 53,000 B against an unwaivable 50,000 B cap.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Move contiguous checklist detail out of `impl-guide/SKILL.md` into a new `references/impl-guide-areas-01-09.md`, cited on demand, until `tools/skill_payload_budget.py` reports at least 500 B of headroom. 2. Do not move `TARGET_BYTES`; the rule's own answer exceeds the hard cap. 3. Re-run the tool and record the headroom line.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/impl-guide-areas-01-09.md`, `tools/skill_payload_budget.py`
- New files: `references/impl-guide-areas-01-09.md`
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

### IMPL-4: Nothing anywhere re-derives the per-file arithmetic a `current_remeasure` entry states, so the one field whose whole purpose is justifying a ceiling m

**Source:** docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-03
**Severity/Priority:** high
**Workstream:** B — test_skill_behaviour.py, context_budget_rerecord.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3258 tests in 252.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5fe8f55ffebc45617991009cd7888f1eb9e5277`

#### Context

**Nothing anywhere re-derives the per-file arithmetic a `current_remeasure` entry states, so the one field whose whole purpose is justifying a ceiling move can credit a file that contributed nothing and call unchanged the file that contributed all of it, and every gate stays green.** Measured now, on the live tree: falsify the round-18 entry exactly the way `F-89` did — `references/review-lifecycle.md` +401 B becomes +0 B, `impl-guide/SKILL.md` +13 B becomes +401 B, two substitutions whose anchors each occur exactly once in the field — then run the whole of `tests.test_skill_behaviour` over the falsified fixture through the module's own `load_fixture`: `Ran 267 tests`, `failures_plus_errors: 0`, `tests_rejecting_the_mutation: []`. The same harness, same fixture, same module, mutating instead a claim the readers do read (`93,709 -> 94,758 B` to `history omitted`) reddens `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` with `failures_plus_errors: 2`, so the run is reading and executing, not idling. The reader surface is the reason: `fixture_provenance_defects` (`tests/test_skill_behaviour.py:2770`) is the only consumer of `current_remeasure`, and it asks four questions — one 40-hex SHA that resolves, the installed-skill count, that no ceiling moved since that commit, and that the same SHA appears in the narrative — never reading a figure inside it; `delivery_remeasurement_rationale_defects` (line 288) checks the narrative only against `DELIVERY_REMEASUREMENT_HISTORY`, a hand-written constant that stops at the B1/B2 record (`122,184 -> 123,375 B`) and touches no byte on disk. The derivation is already built and unused for this: `tools/context_budget_rerecord.Measurement.paths` carries per-skill per-file byte counts and `measure_commit` reproduces them at any commit — the entry's own "to" figures are exact, `git cat-file -s 9a05b21:references/review-lifecycle.md` is 40,864 and `9a05b21:impl-guide/SKILL.md` is 47,994. Round 18 shipped the inverted arithmetic through the entire block; only a human verification saw it, and the correction landed as the direct commit `e766534`, which leaves the class open because the next entry is written the same way. Forward discrimination holds by construction: the reading loads the module with `loadTestsFromModule`, not a named subset, so a reader added by the repair is inside the run automatically, while the pre-repair tree returns `0` again (measured twice). Repair shape: give the newest `current_remeasure` entry the live half its neighbours have — a reader that parses its `path +N B (from -> to)` claims and re-derives each against the real bytes at the provenance commit and its fixture predecessor, and a writer that emits those claims from `Measurement.paths` instead of from prose.

#### Reading at guide time

`python3 -c "import sys,io,functools,unittest;sys.path.insert(0,'.');import tests.test_skill_behaviour as B;orig=B.load_fixture;pairs=[('+401 B (40,463 -> 40,864)','+0 B (40,864 -> 40,864)'),('+13 B (47,981 -> 47,994)','+401 B (47,981 -> 48,382)')];text=orig('context-budget.json')['current_remeasure'];applied=sum(text.count(o) for o,n in pairs);B.load_fixture=lambda name,_o=orig,_p=pairs:(lambda b:b.update(current_remeasure=functools.reduce(lambda t,q:t.replace(q[0],q[1]),_p,b['current_remeasure'])) or b)(_o(name)) if name=='context-budget.json' else orig(name);res=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(B));print({'mutation':'round-18 component arithmetic inverted: review-lifecycle 401 to 0, impl-guide 13 to 401','substitutions_applied':applied,'tests_run':res.testsRun,'tests_rejecting_the_mutation':sorted({str(t).split(' ')[0] for t,_ in res.failures+res.errors}),'failures_plus_errors':len(res.failures)+len(res.errors)})"` — run from the repository root.

Value at emission: ``{'mutation': 'round-18 component arithmetic inverted: review-lifecycle 401 to 0, impl-guide 13 to 401', 'substitutions_applied': 2, 'tests_run': 267, 'tests_rejecting_the_mutation': [], 'failures_plus_errors': 0}``

Proxy and control: proxy: the two round-18 component claims are located by the exact literal substrings `+401 B (40,463 -> 40,864)` and `+13 B (47,981 -> 47,994)`, each occurring exactly once in `current_remeasure` (the printed `substitutions_applied: 2` is that occurrence count, so a silently missed anchor cannot read as a clean pass); the verdict itself is exact and structural — the real `unittest` result of every test the live module defines, discovered by `loadTestsFromModule` rather than by a name list written into the command; negative control → ``{'mutation': 'retained delivery transition 93,709 to 94,758 B removed', 'substitutions_applied': 1, 'tests_run': 267, 'tests_rejecting_the_mutation': ['test_delivery_remeasurement_delta_matches_structured_component_arithmetic'], 'failures_plus_errors': 2}``

#### What to do

Every file the steps touch is named below with its disposition — **change**, **cite only**, or **must not touch**.

1. `tools/context_budget_rerecord.py` — **change**. Add `component_claims(entry: str) -> dict[str, tuple[int, int]]`: take the newest entry of `current_remeasure` by splitting on the field's own separator, built as `chr(124) * 2` rather than typed, and parse every claim of the shape `path +N B (from -> to)` into its path, its `from` and its `to`. Add `narrative_component_defects(root: Path, budget: dict) -> list[str]`, which resolves the single 40-character SHA that `fixture_provenance_defects` already extracts from `measured_at_commit`, calls the existing `measure_commit(root, commit).paths` at that commit and at the commit that last touched `FIXTURE` before it, and emits one defect per claim whose `from`, `to` or implied delta disagrees with the measured bytes — plus one defect per mandatory-path file whose measured delta is non-zero and that the entry names nowhere. That second half is the one that catches "calls unchanged the file that contributed all of it"; a reader that only checks the claims present would have passed the round-18 entry's omission of `references/review-lifecycle.md`.

2. `tools/context_budget_rerecord.py` — **change**, same file, placement is load-bearing. Call `narrative_component_defects` from `check()` beside `policy_defects`, and **not** from `policy_defects` itself: `updated_budget` runs `policy_defects` over a proposed budget whose narrative has not been regenerated yet, and every sandbox in `tests/test_context_budget_rerecord.py` grows a real file, so hooking it into `policy_defects` refuses every `apply`.

3. `tools/context_budget_rerecord.py` — **change**, same file. In `apply()`, after `updated_budget` returns, regenerate the newest `current_remeasure` entry's component clause from the per-file deltas that function already accumulates out of `before.paths` and `live.paths` into `record["component_deltas"]`, and add the regenerated narrative to the `FIXTURE` bytes written. The arithmetic is then emitted from a measurement and never typed, which is the writer half of the same defect.

4. `tests/test_skill_behaviour.py` — **change**. Add `current_remeasure_component_defects(budget: dict) -> list[str]` as the test-owned reader the module's other fixture readers already look like, delegating the byte derivation to `tools.context_budget_rerecord`. Add one `unittest` test asserting it returns `[]` on the live fixture, and one mutation control that applies exactly the inversion this finding measures — `+401 B (40,463 -> 40,864)` to `+0 B (40,864 -> 40,864)` and `+13 B (47,981 -> 47,994)` to `+401 B (47,981 -> 48,382)` — and asserts the reader does not return `[]`. The live fixture already carries the corrected round-18 entry at `e766534`, so the new reader must pass on it without any figure being edited.

5. `tests/test_context_budget_rerecord.py` — **change only if steps 2 and 3 redden it**. Re-run it after those steps; if a sandbox refuses, give that sandbox a conforming `current_remeasure` entry rather than weakening the reader, and keep every `self.grow` count derived from the live tree.

6. `tests/test_lightweight_contract.py` — **cite only, do not edit**. Its `literal_skill_growth_defects` flags a hand-tuned `self.grow` literal, which is the trap step 5 must avoid.

7. `tests/fixtures/skill-behaviour/context-budget.json` — **change only through `python3 tools/context_budget_rerecord.py apply`**, never by hand; hand-editing the field is the exact behaviour this finding exists to end.

8. `CLAUDE.md` — **must not touch** in this repair. `render_ledger` in `tools/context_budget_rerecord.py` writes its "Current state" family figures, and no family maximum or ceiling moves here.

9. Committed artifacts under `docs/audits/` and `docs/impl-guides/` — **must not touch**. They are immutable, and the round-18 narrative is already corrected in the tree, so this repair adds the reader and changes no recorded figure.

10. Verify by re-running this finding's own `Read how` from the repository root: it must print a non-empty `tests_rejecting_the_mutation` naming the new test and a non-zero `failures_plus_errors`. Then run the published gate block, including `python3 tools/concurrent_test_run.py` and `python3 tools/context_budget_rerecord.py check`.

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

### IMPL-5: Card of R18-IV-01: It is the same subject as this round's `OP-01` seen from the verifier's side: an Evidence cell truncated befor

**Source:** docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-01
**Severity/Priority:** ⚠️ med.
**Workstream:** B — test_skill_behaviour.py, context_budget_rerecord.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3258 tests in 252.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5fe8f55ffebc45617991009cd7888f1eb9e5277`

#### Context

**Emitted by round 18's verification and carded here without exception.** It is the same subject as this round's `OP-01` seen from the verifier's side: an Evidence cell truncated before its closing brace is invisible to both readers that police such cells. Carded separately so the row itself leaves the open set on its own reading.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output; change bytes only where the row's repair requires it and never outside this card's `#### Scope`.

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

### IMPL-6: Card of R18-IV-02: The round-18 provenance entry stated maxima its own fixture contradicted and inverted the cause. The condition

**Source:** docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-02
**Severity/Priority:** ⚠️ med.
**Workstream:** B — test_skill_behaviour.py, context_budget_rerecord.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3258 tests in 252.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5fe8f55ffebc45617991009cd7888f1eb9e5277`

#### Context

**Emitted by round 18's verification and carded here without exception.** The round-18 provenance entry stated maxima its own fixture contradicted and inverted the cause. The condition was corrected at integration; removing a condition is not closing a finding, so this card re-measures the row against the current tree.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-02' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output; change bytes only where the row's repair requires it and never outside this card's `#### Scope`.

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

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: SKILL.md, impl-guide-areas-01-09.md, review-lifecycle.md and 7 more** — IMPL-1, IMPL-2, IMPL-3 — files: `impl-guide/SKILL.md`, `references/impl-guide-areas-01-09.md`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_report_content_contract.py`, `tests/test_round_close.py`, `tests/test_runtime_execution_contract.py`, `tools/round_close.py`, `tools/skill_payload_budget.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: test_skill_behaviour.py, context_budget_rerecord.py** — IMPL-4, IMPL-5, IMPL-6 — files: `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 18's, retain this round's generated inputs under `docs/cycle-state/evidence/round-19/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 6 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-0614-round-19-package.md`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`, `docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md`
- Scope: `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-01`, `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-02`, `docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01`, `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-03`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-01`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-02`
- State: `planned`
- Evidence: `7e6b90390d0d89ffb0ea60d4df13743c90a87821`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md`
