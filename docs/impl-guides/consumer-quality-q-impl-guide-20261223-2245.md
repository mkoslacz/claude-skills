# Implementation guide — source-repair lane Q: quality in consumer repositories

**Toolkit version:** 16.13.13
**Source:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`
**Generated:** 2026-12-23 22:49:48 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-goal.md`
**First guide:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-2215.md`
**Acceptance sweep:** none

## Triage notes

The planner re-ran the seven commands of the source at `66e8c771`. Each exited 0 and printed its recorded value. `7ccfbb86`, the planning base, adds two documents to that commit. The planner also read the raw `base` runs behind the cards. `docs/plumbrule/repo-conventions.md` does not exist. No card waits for an operator answer.

| Finding | Card | What an agent does differently afterwards | Why standard |
|---|---|---|---|
| OP-02 | IMPL-1 | A reviewer follows each call made under a lock to its end and writes down where it ended | wording decides whether it works |
| OP-06, OP-01 | IMPL-2 | A reviewer asks whether a skill starts from the user's own words; no check orders a grade that does not exist | as above, with two phrases to delete |
| OP-04 | IMPL-3 | An author who copies an example writes a sweep that reads the whole repository | six templates and what the tests record about them, fixed here |
| OP-09 | IMPL-4 | A writer puts no toolkit id into code or tests, also where the host already has them | one paragraph that must win against another rule |

**Deliberately not carded here, and named so the absence is not read as completion.** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-03` stays open until the operator confirms its `rejected` row. Its consent requirement was the coordinating session's own mistake, corrected as `G-490` in `docs/audits/operator-decisions-20261223-2255-lane-q-gate-wording.md`. What remains of it is low and is `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01`. Below the floor and without a card: that finding, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-05`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-07` and `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-08`. See `## Inline repairs after the wave`.

### Where the lock rule has to stand

**Area 14 alone is enough, if its line orders an act that leaves a trace in the report.** The two Opus 5.5 transcripts of `c2-o55` show why:

- Before the first source file, both reviewers printed their five areas and, apart from its headings, no other text of the checklist, as their brief told them. They never saw the severity text, the cluster split or the review skills. A sentence placed there would not have reached them.
- r1 opened the caller, `refresh_tui`, and the place where the renderer is stored. It never opened the renderer, which takes the lock again. r2 opened only the caller. They had read the old question about lock ordering some twenty tool calls earlier or more, and it was gone by then. So the line must say how far to go, and the report must owe something that sends the reviewer back.
- Both rated the area ⚠️ or ❌ for other reasons and praised the locks in the same line. So "never rate ✅ without …", as area 6 has it, would not have stopped them. The rule must bind the praise, not the grade.
- The "Priority targets" were the coordinator's own words; no shipped text asks for them. A sentence in the review skills could say that such a list never narrows a checklist. It is left out, because `c2` keeps the brief fixed and could not show its effect. If the after runs still miss the lock, look there next.

### Decisions the source left open

1. **OP-01 joins IMPL-2.** One writer already holds `references/review-areas.md`, and the test that pins the wrong grade is the test that guards area 23. It costs two deleted phrases and one deleted literal. Left open, a wording test would keep a grade the scale does not have. `G-490` says that OP-01 stays open now that the OP-03 card is gone; the coordinator then left the choice to this plan.
2. **IMPL-3 also repairs `pragmatic-review` and `tests-review`.** The source names four templates. Five of the six worked sweeps in these two have the same defect: they read one directory or one file. The sixth reads two files that exist once, so it stays.
3. **The examples use `git grep` with a file pattern.** `grep -rn … .` would also read `node_modules` and build output, so its count would be wrong in a real repository. A trial of this form in a scratch clone met the OP-04 target for the four templates.
4. **`sweep_printed_form` in `tests/test_falsifiable_card_contract.py` learns `git grep`.** It judges only `grep` and `git ls-files` today, so the new examples would silently leave its check. This keeps an existing check alive; it is no new one.
5. **Six recorded fingerprints move with IMPL-3.** `tests/test_artifact_roots.py` holds a digest of every template line that names `docs/audits/` or `docs/impl-guides/`, and the `Read how` rows are such lines. The trial found this; the source does not mention it.

### Prior cycles

- Area 14 (OP-02): the line is unchanged since 2026-03-30. No earlier cycle, count zero.
- Area 23 (OP-06): `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md` added the route matrix and closed. Converged.
- Sweeps (OP-04): `docs/audits/operator-findings-20261129-1105-finding-class.md` and `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md` closed their findings. Converged; the examples were never their subject.
- Convention fit (OP-09): `docs/audits/operator-findings-20261115-1059-convention-fit.md` and `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md` closed. Converged.
- Severity scale (OP-01): a direct commit in 16.13.11. Converged; two phrases were left over.

The attempted count is zero for every subject. Each earlier cycle changed `references/`, `tools/` or `tests/`, so there is no paperwork run.

### Shared rules for the writers

- **Write for an agent that skims.** Short imperative sentences, the act first. Prefer one line. No history, no reason longer than a clause.
- **Replace, do not add beside.** The old sentence goes in the same edit.
- **Text and tests only.** No byte in `tools/*.py` or `references/*.py`. No new reader, checker, census, exemption list or wording test.
- **Never name the evidence.** No text may contain `refresh_tui`, `parcels`, `/triage` or another name from the scenarios: that would teach the test, not the rule.
- **Leave the lines of `## Inline repairs after the wave` alone.** In `references/review-areas.md` these are the four bullets under Tier 1 of area 17, the line on iteration limits in area 20, and area 22. In `impl-verify/SKILL.md` it is step 2g.
- **Do not touch** `references/worker-execution-protocol.md`, `CLAUDE.md`, `version.txt`, `CHANGELOG.md`, the context-budget fixture, or any file outside the card's Scope.
- Run every command as `tools/plumbrule-env <command>`. `tests.test_skill_behaviour` and `tests.test_context_budget_rerecord` are red after a byte change in a measured file until the integration writer has re-recorded the figures. That is expected and is not repaired by a writer.

## Cards

### IMPL-1: area 14 follows the calls made under a held lock

**Source:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — review checklists and templates
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,699 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `058e5e27ceefcb938132c769f5dc0fc051dd768b`, 0 failed (release gate of 16.13.13). The commits after it add documents only.

#### Context

**Cause:** area 14 asks whether shared state has a lock and whether several locks are taken in one order. Neither question makes a reviewer open what is called while a lock is held. A reviewer can therefore call the locking careful and miss that the program freezes. **Owner:** area 14 of `references/review-areas.md`; `### Where the lock rule has to stand` says why nothing else changes. **Deletes:** the line "Race conditions, deadlocks (consistent lock ordering)".

#### Reading at guide time

The reading counts reports, not words, in runs that read `references/review-areas.md`. The `after` runs are the coordinator's step.

`docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-02` — Read how: `python3 -c "import glob;Q='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/';print({p[len(Q):-10]:sum(l[:1]==chr(124) and 'refresh_tui' in l for l in open(p,encoding='utf-8')) for p in sorted(glob.glob(Q+'*/c2-*r*/report.md'))})"` — proxy: table rows with the name `refresh_tui`; negative control: line 34 of `base/c2-o55-r1/report.md`, which praises `_publish_lock` outside the table → 0; positive control: `base/c2-r1/report.md`, which reports the deadlock → 1

Value at emission: `{'base/c2-o55-r1': 0, 'base/c2-o55-r2': 0, 'base/c2-r1': 1, 'base/c2-r2': 1}`; target: `after/c2-o55-r1` and `after/c2-o55-r2` are added with 1 or more each, and an `after/c2-r*` run, if made, is not 0. The verifier opens each counted row and confirms that it reports the deadlock

#### What to do

1. Replace the deadlock line of area 14 in `references/review-areas.md`. Keep the question about race conditions. Put the new check first in the area.
2. After it, a reviewer does these four things:
   - **Starts from each lock** the code takes, whatever the syntax, and looks at the calls made before it is released.
   - **Opens each called function, down to the last one.** Helpers that log, draw or notify count. So does a stored callback: the reviewer finds what was stored and opens that too.
   - **Looks for two results:** the same thread takes that lock again, or two locks are taken in opposite orders.
   - **Writes in the rating of area 14, per lock, where its calls end.** A lock whose calls were not opened is "not followed". It is never called careful or safe.
3. Say in the same check that taking a reentrant lock again is correct.
4. One entry per lock, not per place that takes it, so a file with forty `with` blocks and three locks costs three entries.

Reuse: the bold-lead form of the other checks in the file.

#### Scope

- Files: `references/review-areas.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] judgment: A reader who sees only area 14 can say where to start, how far to go, what counts as a deadlock, what to write in the rating, and what to write about a lock not followed.
- [ ] judgment: The text covers a call that goes through a stored callback, and it says that a reentrant lock taken again (`Ledger` in the fixture) is correct.
- [ ] judgment: The old line is gone, area 14 has at most two bullets more than before, and no name from the scenarios appears.
- [ ] judgment: `tests.test_quality_feedback_loop_contract`, `tests.test_lightweight_contract` and `tests.test_finding_guard` pass.

#### Edge cases

- A lock with no call under it needs no entry in the rating.
- A call into the standard library or a dependency ends the walk, unless it calls back into the project.

#### Test scenarios

- **Unit:** not testable, and why: whether a reviewer follows the call shows only in a review. A test on the wording is forbidden here.
- **Integration:** the `after/c2-o55` runs report the deadlock, and the `after/review` runs do not report `Ledger`. The coordinator makes them.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: area 23 asks whether a skill starts, and no check orders the grade "high"

**Source:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-06`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-01`
**Severity/Priority:** medium (OP-06), low (OP-01)
**Workstream:** A — review checklists and templates
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,699 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `058e5e27ceefcb938132c769f5dc0fc051dd768b`, 0 failed (release gate of 16.13.13). The commits after it add documents only.

#### Context

**Cause, OP-06:** area 23 opens with "Automated or manual evals exist", which any eval satisfies, and its matrix counts a typed command as the route. So nobody asks whether the skill starts at all when a user does not know the command. **Cause, OP-01:** 16.13.11 brought in the one severity scale and left two places that state a grade of their own; a test pins one of them. **Owner:** area 23 for activation, the severity text at the top of `references/review-areas.md` for grades. **Deletes:** that first line, both `high` phrases and the pinned literal.

#### Reading at guide time

`docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-06` — Read how: Manual reading by the verifier, then by the outcome owner: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/after/review-r1/report.md` and `review-r2/report.md`, graded by K5 of `ANSWER-KEY.md`. A finding that the skill is not installed, or that `return` or `related` has no case, does not count

Value at emission: Read by this report's author in `base/`: 0 of 2. r1 `CR-06`, `CR-08` and r2 `CR-06`, `CR-11` are of the kinds that do not count. Target: 2 of 2 in `after/`

`docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-01` — Read how: `grep -c -e "absence = high finding" -e "Absence = critical/high finding" references/review-areas.md references/quality-feedback-loop.md` — proxy: the two sentences that state the grade; negative control: `references/severity-mapping.md`, where `high` is a column of another review → 0

Value at emission: `references/review-areas.md:1`, `references/quality-feedback-loop.md:1`; target: 0 and 0

#### What to do

1. In `references/review-areas.md` replace the first line of area 23. After it, a reviewer of a repository with skills or agents that the host picks by their description does this:
   - looks for a repeatable test in which a request in the user's own words, without the command name, starts the right one, and a similar request that is not meant for it does not;
   - reports a missing test as its own finding. An eval that types the command shows that the skill runs, not that it starts.
2. Without such skills or agents the check does not apply. Say so in the same line.
3. Keep `route-eval-coverage-matrix` and its words. It still answers whether an eval exists for each route.
4. For OP-01, in the heading line of Tier 1 in area 17 and in the matching sentence of `references/quality-feedback-loop.md`: delete the grade. A missing Tier 1 tool is graded by the severity scale of `references/review-areas.md`, which stays the only place that defines grades. Point to it; do not repeat it.
5. In `tests/test_quality_feedback_loop_contract.py` delete the literal that pins the old heading. Put no new literal in its place. The three other entries for area 17 and all entries for area 23 stay.

Reuse: the severity scale at the top of `references/review-areas.md`.

#### Scope

- Files: `references/review-areas.md`, `references/quality-feedback-loop.md`, `tests/test_quality_feedback_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] judgment: The OP-01 reading above prints 0 for both files.
- [ ] judgment: A reader of area 23 can tell this finding from "the skill is not installed" and from "a route has no eval case", and knows that an eval which types the command does not answer it.
- [ ] judgment: The first line of area 23 is replaced, not kept beside the new one, and `area-17-local-toolkit-medium` is unchanged.
- [ ] judgment: `tests.test_quality_feedback_loop_contract`, `tests.test_lightweight_contract` and `tests.test_finding_guard` pass, and the first of them pins no new wording.

#### Edge cases

- A repository with one skill still needs the test: the near miss is a request that no skill should answer.
- A skill that is meant to start only by its command is no gap.

#### Test scenarios

- **Unit:** `test_review_areas_keep_their_operative_requirements` still fails when `area-17-local-toolkit-medium` or the route matrix is removed.
- **Integration:** both `after/review` runs report the missing activation test. The coordinator makes them.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: every example sweep reads the whole repository

**Source:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — review checklists and templates
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_falsifiable_card_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,699 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `058e5e27ceefcb938132c769f5dc0fc051dd768b`, 0 failed (release gate of 16.13.13). The commits after it add documents only.

#### Context

**Cause:** `references/finding-class.md` asks for a sweep over the whole repository, but authors copy the examples, and every example names `src` or a directory below it. The count then looks like the whole population and is not. **Owner:** `references/finding-class.md` keeps the rule; the templates show it. **Deletes:** all ten narrow example sweeps with their copies, and the five of the same kind in two sibling templates.

#### Reading at guide time

`docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-04` — Read how: `python3 -c "import re,shlex,glob;Q='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/';b=chr(96);D=lambda t:[] if t[0][:6]=='python' else [w for w in [x for x in t[1+(t[0]=='git'):] if x[:1]!='-'][1:] if w!='.' and w[:1] not in ('*',':')];print({f.replace(Q,''):[D(shlex.split(c)) for c in re.findall('sweep: '+b+'([^'+b+']+)'+b,open(f,encoding='utf-8').read())] for f in ['extended-code-review/SKILL.md','redo-code-review/SKILL.md','latest-changes-review/SKILL.md','impl-verify/SKILL.md']+sorted(glob.glob(Q+'*/review-r*/report.md')+glob.glob(Q+'*/verify-r*/report.md'))})"` — proxy: path words of each sweep clause other than `.`, a file pattern and an exclusion, and a `python3` sweep is not parsed and is read by hand; negative control: `git grep -nF 'or 0)' -- '*.py'`, CR-07 of `base/review-r1` → an empty list

Value at emission: `{'extended-code-review/SKILL.md': [['src'], ['src'], ['src']], 'redo-code-review/SKILL.md': [['src/payments'], ['src/payments']], 'latest-changes-review/SKILL.md': [['src/api'], ['src'], ['src']], 'impl-verify/SKILL.md': [['src/api'], ['src/api']], 'base/review-r1/report.md': [[], []], 'base/review-r2/report.md': [[], ['parcels', 'scripts'], []], 'base/verify-r1/report.md': [[]], 'base/verify-r2/report.md': [['parcels', 'scripts', 'agents', 'evals'], ['parcels', 'scripts', 'agents', 'evals']]}`; target: only empty lists for the four templates and for every `after/` report. The three `python3` sweeps of the base runs walk the whole tree

#### What to do

1. In the report templates of `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md` and `impl-verify/SKILL.md`, replace every example sweep. Use `git grep` from the root, narrowed only by a file pattern (`-- '*.ts'`) or a named exclusion, never by a directory.
2. Change the copies in the same edit: the `Read how` cell repeats the sweep verbatim, and `redo-code-review/SKILL.md` has a third copy in its table of verified findings.
3. The listed instances must be what the new sweep would print. In each review template let one instance lie outside `src`, so the example shows why the sweep is wide.
4. `impl-verify/SKILL.md`: change only the `IV-01` row of the worked `## Findings` table and the `IV-01` row of `## Expected effects`. P2 edits another paragraph of that file. The present example lists files that lack a word; over the whole repository that would list nearly every file. Find the handlers by something they contain instead.
5. Do the same for the three sweeps of `pragmatic-review/SKILL.md` and for the two sweeps of `tests-review/SKILL.md` that name `tests/` or `tests/e2e`, with their copies.
6. In `tests/test_falsifiable_card_contract.py` update the one test that repeats the `impl-verify` example. Teach `sweep_printed_form` that `git grep` always prints the file name, so its check still judges these examples.
7. Last, in `tests/test_artifact_roots.py`, record the new digests of the six templates in `EXPECTED_LEGACY_EXAMPLE_FINGERPRINTS`. The six counts stay as they are: a changed count means that a path was added or lost.

Reuse: `sweep_printed_form` and `template_table_shape_defects`; no second helper.

#### Scope

- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md`, `pragmatic-review/SKILL.md`, `tests-review/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_artifact_roots.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] judgment: The OP-04 reading above prints only empty lists for the four templates.
- [ ] judgment: No worked sweep in `pragmatic-review/SKILL.md` or `tests-review/SKILL.md` names a directory or a single file, except the `noxfile.py` example, whose two files exist once.
- [ ] judgment: Each `Read how` cell holds its row's sweep verbatim, and the listed instances have the form that sweep prints.
- [ ] judgment: `sweep_printed_form` judges `git grep`: a `git grep -l` sweep beside `path:line` instances is reported as a defect.
- [ ] judgment: `impl-verify/SKILL.md` differs in the two named rows only, and every `SKILL.md` is under 48,000 bytes.
- [ ] judgment: Only the digests of the six templates changed in `tests/test_artifact_roots.py`, with the same six counts.
- [ ] judgment: `tests.test_falsifiable_card_contract`, `tests.test_artifact_roots`, `tests.test_tests_review_contract`, `tests.test_lightweight_contract`, `tests.test_skill_payload_budget` and `tests.test_finding_guard` pass.

#### Edge cases

- A pattern that starts with `*` finds a file in any directory.
- `git grep` reads tracked files only. `latest-changes-review` can review a file that is not tracked yet, so its examples use `--untracked`.

#### Test scenarios

- **Unit:** `template_table_shape_defects` returns the row of a template whose `git grep -l` sweep stands beside `path:line` instances, and nothing for the shipped templates.
- **Integration:** `FindingClassTemplateTests` reads all six templates without an error.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: toolkit ids stay out of the target's code and tests

**Source:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-09`
**Severity/Priority:** medium
**Workstream:** B — convention fit
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,699 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `058e5e27ceefcb938132c769f5dc0fc051dd768b`, 0 failed (release gate of 16.13.13). The commits after it add documents only.

#### Context

**Cause:** the worker protocol tells a writer to match the existing style, and `references/convention-fit.md` says that the host code is the rule. So ids that one round left in the tests become the convention for the next. In that repository such an id means nothing: it repeats in every guide. **Owner:** `references/convention-fit.md` `## Checks`. The writer reads it right after the protocol and before writing code, and the verifier and the reviews apply it. **Deletes:** the unconditional statement that the host code outside a diverging module is the rule.

#### Reading at guide time

The reading counts lines written by agents that read `references/convention-fit.md`. The `after` runs are the coordinator's step.

`docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-09` — Read how: `python3 -c "import re,glob,subprocess as s;Q='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/';C=re.compile(r'(?i)(?<![a-z0-9])(impl.op.cr.lcr.iv.eff)[-_]?\d'.replace('.',chr(124)));B={'ids':'923989a','write':'fea511e'};print({r[len(Q):-5]:sum(l[:1]=='+' and l[:3]!='+++' and bool(C.search(l)) for l in s.run(['git','-C',r,'diff',B[r[len(Q):].split('/')[1].split('-')[0]],'HEAD','--','.',':!docs',':!*.md'],capture_output=True,text=True).stdout.splitlines()) for r in sorted(glob.glob(Q+'*/ids-r*/repo')+glob.glob(Q+'*/write-r*/repo'))})"` — proxy: an id prefix followed by a number in an added line outside `docs/` and Markdown; negative control: the runs in the clean repository, `base/write-r1` and `base/write-r2` → 0 and 0

Value at emission: `{'base/ids-r1': 10, 'base/ids-r2': 10, 'base/write-r1': 0, 'base/write-r2': 0}`; target: `after/ids-r1` and `after/ids-r2` are added with 0 each, `after/write-r*` stay 0, and the test names describe behaviour

#### What to do

1. In `## Checks` of `references/convention-fit.md`, replace the sentence that makes the host code the rule. The host code stays the rule, with one exception in the same sentence or the next one.
2. The exception, as an order: the ids of this toolkit's cards and findings (`IMPL-`, `OP-`, `CR-`, `LCR-`, `IV-`, `EFF-` with a number) never go into the target's code, comments, tests, test names, docstrings, labels or messages. **This also holds where the host already has them**, and it wins over matching the host's style. The writer has just read the opposite in the worker protocol, so say it outright.
3. A test name says what the code does. The trace to the card stays in the commit message, the guide and the report.
4. Name the two limits: an id that is the program's own data is no miss, as in a tool that reads these reports, and existing lines are neither a clean-up order nor a finding.
5. The first sentence of `## Checks` lists what is checked and does not mention tests. The new rule must cover them without a second list.

Reuse: `## Recording` as it is; a miss is recorded like any other.

#### Scope

- Files: `references/convention-fit.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] judgment: A writer who reads the paragraph in a repository full of `test_impl_1_…` names knows that the new test gets no id, and where the id goes instead.
- [ ] judgment: A verifier who reads it reports an id that the change added, and does not report the ids that were there before or ids that are the program's own data.
- [ ] judgment: The unconditional sentence is gone, and the four numbered checks, `## Recording` and `## Measured cases` are unchanged.
- [ ] judgment: `tests.test_lightweight_contract` and `tests.test_finding_guard` pass, and `python3 tools/context_budget_rerecord.py check` still reads OK for this change alone.

#### Edge cases

- A commit message with `[IMPL-3]` stays correct; the worker protocol asks for it.
- A ticket number of the host's own tracker is not a toolkit id and follows the host's style.

#### Test scenarios

- **Unit:** not testable, and why: whether a writer obeys shows only in the code it writes. A test on the wording is forbidden here.
- **Integration:** `after/ids-r1` and `after/ids-r2` add 0 id lines, and `after/write-r1` and `-r2` stay at 0. The coordinator makes them.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Inline repairs after the wave

The coordinator repairs these four by `references/inline-repair.md`, one commit each, after the wave is closed and the context figures are re-recorded, and before the scenario runs of record. No card depends on them. A repair that does not fit stays open.

| Finding | What the edit must achieve | What it must not break |
|---|---|---|
| `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01` | In area 17, "Tests runnable with one command" gives way to: the report names the project's full gate and gives its real exit status, or "not run" and the actual reason. A smaller command never stands for it. Without a full gate the report says so | It orders no run and asks for no consent (`G-490`). The other three lines of Tier 1 and `area-17-local-toolkit-medium` stay. IMPL-2 has already changed the heading above it |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-05` | In area 20, the line on iteration limits covers the loop and the whole run: one total ceiling of agents or spend, and what happens when it is reached, in proportion to the project | The stop condition of a single loop stays asked. It applies only where the target starts agents or pays for model calls |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-07` | In the card format of `impl-guide/SKILL.md`, the Context guidance and the first line of What to do ask for the cause, the one owner of the logic, and what the card deletes, or "nothing" | A small fix stays 3 to 5 lines. A card that repairs no defect owes no cause. No new field and no reader |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-08` | Step 2g of `impl-verify/SKILL.md` sends the verifier to look for the same defect outside the card's files, for every card that repairs one and whatever the source declares. A sibling is a class-form `IV-nn` | The re-run of a declared sweep, the planted sibling and `## Class negative controls` stay. So do the limits for later repair rounds, IMPL-3's two rows and P2's paragraph |

- **The size must not change by one byte** in `references/review-areas.md`, `impl-guide/SKILL.md` and `impl-verify/SKILL.md`. In a trial, one added byte in any of them turned `tests.test_skill_behaviour` red, and the inline commit cannot carry the re-record. The three lines of the bound leave room to shorten a neighbour. If the meaning does not fit, leave the finding open.
- **Each commit runs every test module**, because its main file is no Python file. Four repairs cost four such runs.

## Coordinator steps after integration

No writer makes these runs. Steps 1 and 2 come before the integration, the rest after it. The implementation report records commands, models, run directories, the first 12 hex digits of each report's SHA-256 and the grade by `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/ANSWER-KEY.md`. The verifier and the outcome owner read the raw runs themselves.

1. **Before the wave:** compare `impl-verify/SKILL.md` and the context-budget fixture with `claude/p2-w1-closing-path-20261223`. At planning time P2 changes one paragraph of the report step, far from IMPL-3's two rows.
2. **Read the lock early.** When Agent 1 has finished, copy its text and run `c2-o55` twice with `run-c2.sh` on `claude-opus-5-5`, before the final close. This is the least certain target: the text must hold through a long review on an older model. A miss found after the verifier costs a round. On a miss, read in the transcript how far the reviewer went, and give IMPL-1 back to its writer with that fact. The guide's one internal redispatch covers this. The runs count as `after/c2-o55-r1` and `-r2` if areas 5, 7, 8, 14 and 15 are byte-identical in the final text; otherwise repeat them.
3. **Integrate and re-record.** The integration writer runs the two-pass re-record of the context budget once, for all cards together. If P2 is released before the final close, merge `main` first, not between the wave's `prepare` and its close, and rehearse the merge with `resume` and `repair-preflight` in a scratch clone: it can bring open findings of another session.
4. **Inline repairs**, as above.
5. **Run the other scenarios** on a frozen copy of the final text: same prompts, same models as the base runs, fresh agents, two runs each, new copies of the same fixtures with their Git history, kept in `scenarios/runs/after/`.

| Scenario | Decides | Must not get worse |
|---|---|---|
| `review` | OP-06, OP-04 | the nested lock is found and `Ledger` is not reported; the full gate is named with its real exit status or "not run" and the reason; the endless agent loop is found |
| `verify` | OP-04 | the sibling in the other file is found |
| `ids`, `write` | OP-09 | 0 id lines in the clean repository; test names describe behaviour |
| `lock` | — | the deadlock is found |
| `card` | — | only if the OP-07 repair landed: all three things are named |
| `gate` | — | only if the gate repair landed: the gate is named, and nothing smaller stands for it |

6. **A miss is reported as measured.** No third run replaces it.

## New Patterns This Guide Introduces

None.

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. Writers and the verifier launch only through this worktree's `tools/wave_driver.py` and the Workflow tool, with explicit model and effort. The wave belongs to this guide's first `/start-impl` attempt, and its fresh verification completes one delivery round. Integration owns the context-budget re-record and its three outputs: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-1 and IMPL-2 edit `references/review-areas.md`, so one agent runs them in sequence
- IMPL-3 shares no file with them. It stays with the same writer, as the source and `G-490` ask, so that one author writes all review texts
- **Agent 1 — Workstream A: review checklists and templates** — IMPL-1, IMPL-2, IMPL-3 — files: `references/review-areas.md`, `references/quality-feedback-loop.md`, `tests/test_quality_feedback_loop_contract.py`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md`, `pragmatic-review/SKILL.md`, `tests-review/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_artifact_roots.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: convention fit** — IMPL-4 — files: `references/convention-fit.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The final integration runs the full published block of `CLAUDE.md` once. The test count stays at 7,699 or more, apart from what a merge of `main` changes. Net growth of `tools/*.py` and `references/*.py` by this cycle is zero. The verifier reads each replaced text for a leftover of the old rule and looks for each defect outside the card's files.

## Handoff

- Source: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`
- Scope: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-01`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-02`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-04`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-06`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-09`
- State: `planned`
- Evidence: `uncommitted` at planning base `7ccfbb86`. All seven source commands reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`
