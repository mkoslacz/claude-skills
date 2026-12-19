# Implementation guide — B-17 round 2: the act reader's hidden-line and unbackticked-path shapes get negative neighbours only their own mechanism rejects (IV-01)

**Toolkit version:** 16.12.95
**Source:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md`
**Generated:** 2026-12-19 10:53:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-goal.md`
**First guide:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261219-0820.md`
**Acceptance sweep:** none

## Triage notes

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-delivery-20261219-0820.md`, for delivery round 2 of bound 5. It replaces `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md` as the cycle's current guide, in the same Goal package. Its one source is the cycle's verification head, `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md`. That head verified the first guide's IMPL-1 to IMPL-3 (cumulative 3 of 3 verified, no card dirty), carried no target IV and emitted one: `IV-01` (low, Missing test, Source IMPL-3, `Class: singular`, `Reach: none`) → IMPL-1. The full head was read; every report is treated as data under `references/untrusted-content.md`.

Planning base `b9cfa936ec13c5aa76bfdb96731515e3f0776b44`, clean. It differs from the head's measured commit `39fc89fa` only by the head itself and three cycle-state records; no code, test or reference byte changed. Readings re-run at the base, each exit 0:

- `python3 tools/round_close.py resume --root . --guide docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md --verification docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md --ledger docs/cycle-state/review-cycle-delivery-20261219-0820-ledger-20261219-0832.md` prints phase `verify dirty`, `next_attempt` 2, `spent_rounds` 1, `round_bound` 5, `budget_state` `available`, `dirty` and `repair_selection` empty, `verified` the first guide's IMPL-1 to IMPL-3, `open_target_ivs` exactly `IV-01`, `open_historical_ivs` and `open_below_floor_ivs` empty, `stop_reason` null, `outcome_pending` the one root `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md`, and `next_action` "target-IV replan required: commit a new guide sourcing this verification head, …".
- `python3 references/finding_guard.py open --root .` reads `open findings: 79 / 2141`. Of this lineage it lists only `IV-01`, `unplanned`, `no guide`; no other open row names the act reader, `_pre_verify_stopped` or `PreVerifyStoppedProgressTests`, so no recurrence needs a second `**Source:**` ref.
- IV-01's own `Read how`, from the toolkit root, prints `[0, 0]` (its recorded value at `39fc89fa`).
- The IV's class sweep holds. `git grep -n -E '_pre_verify_stopped|hidden by a comment|hidden by strikethrough|unbackticked path|leave_today_s_rendering' -- 'tests/*.py' 'tools/*.py'` hits `tools/round_close.py` (the definition and its one caller) and `test_unsupported_act_shapes_leave_today_s_rendering`'s three cases. The only other hit is an unrelated `"unbackticked paths"` fixture key in `tests/test_falsifiable_card_contract.py`.

Triage, Step 1 item 6. `IV-01` declares `Reach: none`, so item 6 proposes it `rejected` by default, `Revisit when` its declared trigger: "a regression removing the act reader's visible-line masking or backtick check". No operator is in this planning conversation and the coordinator's brief asks for no decision row, so the proposal is unconfirmed. No row is written, and this target-IV replan cards it instead. The proposal stays open for Mateusz. No `landed` row is proposed: the IV's reading is off target at the base, so no direct commit carries its work.

Attempted cycles, Step 1 item 7. The subject is the act reader's out-of-scope shapes in `PreVerifyStoppedProgressTests`. Round 1 wrote the test under `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md#IMPL-3` (commit `82043464`). The 1015 head recorded that card `verified` and OP-03 at target, so that cycle converged; `IV-01` is a fresh finding of the subject, the next cycle's attempt to count. Attempted count 0; no ratification is pending. Paperwork, item 8: round 1 changed `tools/round_close.py` and `tests/test_round_close.py`, so no paperwork cycle exists.

Planner-derived requirements, traced to the source and kept narrow:

- The card inherits IMPL-3's requirement and cardinality. IMPL-3's DoD named three out-of-scope shapes whose neighbours the head found non-discriminating: lines hidden by an HTML comment, lines hidden by strikethrough, and an unbackticked path. Each gets one neighbour that only its named mechanism rejects: two that only the reader-visible masking rejects, one that only the backtick check rejects. The 13 existing cases stay.
- The masking is `report_preflight._visible`, which is `finding_guard._reader_visible` followed by `_drop_quoted`. An HTML comment that opens and closes on its own lines is an `html_block`, so its lines are quoted and dropped. `STRIKETHROUGH` is masked only inside one paragraph. A bulleted act puts every field in its own list-item paragraph, so a `~~` pair can never wrap a whole `- **Latest implementation:**` line; the line would have to start with `~~`, and the prefix check rejects that whatever the masking does. The recommendation's strikethrough neighbour is therefore built on the canonical `## RESUME-01` form, whose bare `**Label:**` lines share one paragraph. The mechanism changes; the target (a strikethrough-hidden field only masking rejects) does not.
- The backtick-free neighbour wraps the stopped report's path in one non-backtick character on each side, so `latest[0][1:-1]` names exactly that report once the backtick check is gone.

Planning feasibility, measured. Scratch clones of the base were made under the session scratchpad, never in this worktree. In each, the three neighbours below plus a fourth (a comment around the whole section) were added to the named test, and the test was run unmutated, with `lines = report_preflight._visible(act)` → `lines = act.splitlines()`, and with `latest[0]) is None` → `latest[0]) is None and False`. Unmutated: exit 0. Masking removed: exactly the comment and strikethrough cases failed. Backtick check removed: exactly the quoted-path case failed. A second clone kept only the three cases below, under the names this card fixes, and committed them as a stand-in. There, every `reading:` in IMPL-1's Definition of Done printed its stated target, the IV reading printed `[1, 1]`, and `ruff format --check` and `ruff check` passed on the file. The fourth case is not carded: the recommendation asks for one neighbour per mechanism, and the field-line comment is the narrower of the two.

Scope derivation. `git grep -l -F test_round_close.py -- 'tests/*.py' 'tools/*.py'` hits three files, and none asserts the module's bytes: `tests/artifact_layout.py` names it in a lane and one exemption key, `tests/test_gate_depth.py` reads its import reach, and `tests/test_lifecycle_gate_dispatch.py` lists the path in a historical staged set. The declared `corpus-sweep` tests of the eleven `GATE_COMMANDS` test modules were enumerated with `declared_gate_scopes`. Only `tests.test_lightweight_contract`'s `RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling` reads a tracked `tests/*.py` path; every other one reads Markdown. Neither scoped module is a `GATE_COMMANDS` reader, so the card carries no `**Gate reader:**` row.

Context budget and recorded values. The card changes one test module. No mandatory-path file and no context-budget, payload or coverage figure moves. Orchestration code counts only `tools/*.py` and `references/*.py`: `python3 tools/skill_payload_budget.py` at the base reads 4,380,108 B against 4,420,000 B, and the largest `SKILL.md` is 47,484 B.

Whole-tree baseline: 7,482 tests, `python3 tools/concurrent_test_run.py`, exit 0, measured at `39fc89fa72f62dba71839974d5acdf4c92eeaaaa` by round 1's verification (its `## Global checks` `full regression` row). `python3 tools/round_evidence.py gate-reuse --root . --measured 39fc89fa72f62dba71839974d5acdf4c92eeaaaa --head HEAD` refuses reuse at the base: three cycle-state gate inputs changed. The round's own integrated whole-tree run, at its result commit, is therefore the reading of record. The figure sizes the run only.

### Boundaries for every card

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b17` on `claude/b17-guardian-wait-chain-shape-and-progress-20261219`. No merge, push, tag, `./install.sh`, `version.txt` or `CHANGELOG.md` change. No production file changes: `tools/round_close.py` is the subject the new cases read and the verifier's mutations target. At integration, orchestration code stays `<= 4,420,000 B` and every `SKILL.md <= 48,000 B`. No test, assertion, case or coverage floor is weakened or removed.

## Cards

### IMPL-1: Give the act reader's hidden-line and unbackticked-path shapes negative neighbours only their own mechanism rejects

**Source:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — act-reader negative neighbours
**Wave:** 1
**Reasoning tier:** economy
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,482 tests, `python3 tools/concurrent_test_run.py` at `39fc89fa72f62dba71839974d5acdf4c92eeaaaa`, exit 0 (round 1's verification run). `gate-reuse` refuses it at the guide base, so the round's integrated whole-tree run at its result commit is the reading of record. Timings unmeasured.

#### Context

`tools/round_close.py::_pre_verify_stopped` reads a pre-verify resumption act for display only. It reads the act through `report_preflight._visible`, requires one supported `RESUME-nn` heading and one `Latest implementation` field whose value is one backticked path, and slices that value `[1:-1]`. `tests/test_round_close.py::PreVerifyStoppedProgressTests.test_unsupported_act_shapes_leave_today_s_rendering` asserts 13 unsupported shapes leave round 1 `running`. Its "hidden by a comment" and "hidden by strikethrough" cases put the marker before the line's `- **` prefix, so the prefix check rejects them before masking matters. Its "unbackticked path" case slices a bare path into a string that names no report, so it stays `running` without the backtick check. The reading below shows the class stays green under each removal at the base.

#### Reading at guide time

`docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md#IV-01` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;codes=[];[codes.append((lambda d:(S.run(['git','clone','-q','.',d],check=True),(lambda f,t:(f.write_text(t.replace(old,new,1)) if t.count(old)==1 else sys.exit('mutation site moved')))(P.Path(d,'tools/round_close.py'),P.Path(d,'tools/round_close.py').read_text()),S.run([sys.executable,'-m','unittest','tests.test_round_close.PreVerifyStoppedProgressTests'],cwd=d,capture_output=True).returncode)[2])(tempfile.mkdtemp())) for old,new in (('lines = report_preflight._visible(act)','lines = act.splitlines()'),('latest[0]) is None','latest[0]) is None and False'))];print(codes)"` — from the toolkit root; it clones HEAD into a fresh temporary directory per mutation and never edits the checkout; proxy: `.count(old)==1` and `.replace` locate each mutation site by exact substring in `tools/round_close.py`, and the observable itself is the class's exit code; negative control: a verifier clone whose masking line was respelled `lines = list(report_preflight._visible(act))` → `mutation site moved`, exit 1

Value at emission: `[0, 0]` at `39fc89fa`; target: `[1, 1]` (a verifier clone carrying one added multi-line-comment neighbour measured `[1, 0]`)

Planning replay at `b9cfa936` printed `[0, 0]` and exited 0.

#### What to do

1. In `test_unsupported_act_shapes_leave_today_s_rendering`, add three entries to `cases`, each checked by the existing `assert_running(self.seed(act=act))` loop:
   - `"multi-line comment around the field"`: the bulleted act `good` with its one `- **Latest implementation:**` line wrapped whole in an HTML comment: `<!--` alone on the line before, `-->` alone on the line after.
   - `"strikethrough across the canonical field"`: a canonical act in the shape `test_supported_act_shapes_stop_the_named_round` builds. It has a `## RESUME-01` heading and bare `**Label:**` lines in one paragraph, with no `Blocked verification` field. Its only `` **Latest implementation:** `<first report>` `` line stands between a line that opens `~~` (for example `~~struck`) and a line that closes it (`struck~~`), all inside that paragraph.
   - `"quoted path that trims to the report"`: `good` with the backticks around the stopped report's path replaced by one non-backtick character on each side, such as single quotes. Trimming one character from each end then leaves exactly that path.
2. Keep the 13 existing entries, with their names and inputs, and every other test unchanged. Change no file outside `tests/test_round_close.py`.
3. Run this card's readings before returning.

Reuse: `grep -n "def bulleted\|def assert_running\|def seed\|def test_supported_act_shapes_stop_the_named_round\|def test_unsupported_act_shapes_leave_today_s_rendering" tests/test_round_close.py` → hits at lines 6908, 7060, 6972, 7122 and 7148. `grep -n "^HTML_COMMENT\|^STRIKETHROUGH\|^QUOTED_BLOCKS\|def _reader_visible" references/finding_guard.py` → hits at lines 201, 205, 695 and 736, the masking the comment and strikethrough cases exercise.

#### Scope

- Files: `tests/test_round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none added

`IV-01`'s Location names `tests/test_round_close.py`. `tests/test_round_close_2.py` is its `_2` shard, owned with it and unchanged. `tools/round_close.py`, `tools/report_preflight.py` and `references/finding_guard.py` are read and cited, never changed, so they join neither Scope nor the agent line. No tracked test asserts this module's bytes, and the one corpus sweep over these two paths is named in the Definition of Done; `## Triage notes` records both derivations.

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;codes=[];[codes.append((lambda d:(S.run(['git','clone','-q','.',d],check=True),(lambda f,t:(f.write_text(t.replace(old,new,1)) if t.count(old)==1 else sys.exit('mutation site moved')))(P.Path(d,'tools/round_close.py'),P.Path(d,'tools/round_close.py').read_text()),S.run([sys.executable,'-m','unittest','tests.test_round_close.PreVerifyStoppedProgressTests'],cwd=d,capture_output=True).returncode)[2])(tempfile.mkdtemp())) for old,new in (('lines = report_preflight._visible(act)','lines = act.splitlines()'),('latest[0]) is None','latest[0]) is None and False'))];print(codes)"` prints `[1, 1]` at the round's result commit (the guide base prints `[0, 0]`).
- [ ] reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;I='import sys,unittest;from tests import test_round_close as M;R=unittest.TestResult();M.PreVerifyStoppedProgressTests(sys.argv[1]).run(R);print(sorted(dict(getattr(t,sys.argv[2],{})).get(sys.argv[3],t.id()) for t,_ in R.failures+R.errors))';out=[];[out.append((lambda d:(S.run(['git','clone','-q','.',d],check=True),(lambda f,t:(f.write_text(t.replace(old,new,1)) if t.count(old)==1 else sys.exit('mutation site moved')))(P.Path(d,'tools/round_close.py'),P.Path(d,'tools/round_close.py').read_text()),S.run([sys.executable,'-c',I,'test_unsupported_act_shapes_leave_today_s_rendering','params','shape'],cwd=d,capture_output=True,text=True,check=True).stdout.strip())[2])(tempfile.mkdtemp())) for old,new in (('lines = report_preflight._visible(act)','lines = report_preflight._visible(act)'),('lines = report_preflight._visible(act)','lines = act.splitlines()'),('latest[0]) is None','latest[0]) is None and False'))];print(' | '.join(out))"` prints `[] | ['multi-line comment around the field', 'strikethrough across the canonical field'] | ['quoted path that trims to the report']` at the round's result commit (the guide base prints `[] | [] | []`). From the toolkit root, it clones HEAD three times and never edits the checkout. It runs the named test unmutated, with the masking removed and with the backtick check disabled, and prints each run's failing subtests by their `shape` parameter, read from `unittest.TestResult` rather than from output text.
- [ ] reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='b9cfa936ec13c5aa76bfdb96731515e3f0776b44';f='tests/test_round_close.py';k=lambda s:{e.value for n in ast.walk(ast.parse(s)) if isinstance(n,ast.FunctionDef) and n.name=='test_unsupported_act_shapes_leave_today_s_rendering' for a in ast.walk(n) if isinstance(a,ast.Assign) and [t.id for t in a.targets if isinstance(t,ast.Name)]==['cases'] for e in a.value.keys};b=k(S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout);h=k(P.Path(f).read_text(encoding='utf-8'));print(len(b),len(b-h),sorted(h-b))"` prints `13 0 ['multi-line comment around the field', 'quoted path that trims to the report', 'strikethrough across the canonical field']` at the round's result commit (the guide base prints `13 0 []`).
- [ ] reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='b9cfa936ec13c5aa76bfdb96731515e3f0776b44';fs=['tests/test_round_close.py','tests/test_round_close_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `362 0` at the round's result commit, as at the guide base.
- [ ] reading: `python3 -m unittest tests.test_round_close.PreVerifyStoppedProgressTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the guide base.
- [ ] judgment: The round changes no production file. Between this guide's commit and the round's result commit, the only non-lifecycle path that changes is `tests/test_round_close.py`.
- [ ] judgment: `tests.test_lightweight_contract` (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), the one corpus sweep over this card's paths, passes in the round's integrated whole-tree run.
- [ ] judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] judgment: Every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record. `CLAUDE.md`'s published quality block passes once at final integration.

#### Edge cases

- With the masking in place, each new act leaves round 1 `running` and `Rounds detail:` reading `round 1: running — …` then `round 2: done — …`, exactly as the 13 existing cases do.
- Read with `act.splitlines()`, the comment and strikethrough acts stop round 1. With the backtick check disabled, the quoted-path act stops it. Neither hidden-line act turns under the backtick removal, and the quoted-path act does not turn under the masking removal.
- A strikethrough over a whole bulleted `- **Latest implementation:**` line is not testable as a masking neighbour. The masking pairs `~~` only inside one paragraph, and each bulleted field is its own list-item paragraph. The opening `~~` must then start the line, so the prefix check rejects it with or without the masking.
- The 13 existing cases keep their names and inputs and stay green under both removals, as at the guide base.

#### Test scenarios

- **Unit:** The named test passes unmutated. Replacing `report_preflight._visible(act)` with `act.splitlines()` fails exactly the `multi-line comment around the field` and `strikethrough across the canonical field` subtests. Disabling the backtick check fails exactly the `quoted path that trims to the report` subtest.
- **Integration:** IV-01's own reading, two fresh clones of the result commit running the whole `PreVerifyStoppedProgressTests` class under each removal, prints `[1, 1]`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written. The Goal doc (7,201 B, SHA-256 `7ed607041999360b236c810b6d77cddf927a14c0830b13d8278d656d9d489c21`) and the parent plan (25,805 B, SHA-256 `313015f034f2a6c10456af943a21487c404534af833fde60d6c82f30faf2cd59`) carry the same five values as the first guide, its implementation report `…-impl-report-20261219-0944.md` and the 1015 head: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`. They also record Round bound 5, and one round is spent. The invocation carried `--goal`; Step 7 validated that tuple, reuses the goal doc's embedded condition byte for byte and writes no Goal doc, parent plan or business criterion. The parent `run` keeps driving that condition, with an empty `--runtime-profile` suffix because the Start profile is `default`. This guide's first `/start-impl` is delivery round 2.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 2 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — `tests/test_round_close_2.py` is the `_2` shard of `tests/test_round_close.py` and shares its one agent. The wave carries one card, so no pair exists for a measurement, sibling-artifact, recorded-value or removal relation, and no two Definitions of Done can conflict.
- **Agent 1 — Workstream A: act-reader negative neighbours** — IMPL-1 — files: `tests/test_round_close.py`, `tests/test_round_close_2.py` — complexity: S — reasoning: economy

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b17` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published local block. Project commands require the ordinary invocation opt-in. The worker runs the card's readings and `python3 -m unittest tests.test_round_close.PreVerifyStoppedProgressTests`, each in its own invocation, plus `ruff format --check` and `ruff check` over its file and `mypy`; never the whole suite. The coordinator checks the writer's path ownership and reruns IV-01's reading and the discrimination reading on the joined tree. It runs the full published local block in `CLAUDE.md` once, at final integration: tests with coverage floors, lossless check, payload budget, formatting, lint, typing and shell checks. It requires every stage green and no weakened or removed test.

After implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification. Follow `references/full-measurements.md`. The independent owner re-measures IV-01 directly: the two removals and their reddened subtests. The closing outcome then accounts for the one root, `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md` (OP-01 to OP-03), at the closing verification-chain head. Business-verify follows, against the Goal doc's criteria.

## Handoff

- Source: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md`
- Scope: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md#IV-01`
- State: `planned`
- Evidence: `uncommitted` at planning base `b9cfa936ec13c5aa76bfdb96731515e3f0776b44`. IV-01's reading reproduced `[0, 0]`; every Definition-of-Done reading printed its stated target on a committed scratch stand-in.
- Next: `/start-impl docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md`
