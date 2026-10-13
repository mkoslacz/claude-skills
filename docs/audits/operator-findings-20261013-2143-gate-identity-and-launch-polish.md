# Operator findings — gate-run identity and the launch polish

**Generated:** 2026-10-13 21:43
**Source:** Mateusz's request of 2026-10-13 in this session ("dodaj kolejna runde na zrobienie ponizszych punktow"), naming five items the cut-3 delivery left open; measured at the emission head and on that delivery's records.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`; emission head `581c3354fd0485f1f5d68df55db4e8630da9bc77` (15.5.0)

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Gate-run identity: the gate run records `git`, `node` and `shellcheck` too, so reuse also sees tool drift. | E-01, E-02 | OP-01 |
| B-02 | The writers' small items: `close-round`'s `readings` step follows the round's declared card subset; `launch-verify` refuses `--measurement-repairs` or `--attempt-context` without `--verification` before its first step; a test ties `LIFECYCLE_STAGED_ROLES` to `finding_guard`'s lifecycle roles. | E-01, E-03, E-04 | OP-02, OP-03, OP-04 |
| B-03 | The stale example on line 16 of `references/start-impl-on-demand.md` stops showing a walk from before cut 2. | E-01, E-05 | OP-05 |
| B-04 | Delivery terms: one more round in this cycle, before the 16.0.0 release; one standalone guide; one native Claude writer at the `standard` tier; one protected verification, which again reuses the orchestrator's gate run. | E-01 | Binding constraint, not a finding |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | This session's message of 2026-10-13 | "dodaj kolejna runde na zrobienie ponizszych punktow", naming the gate-run identity, the three small items from the writers' notes and the stale example of `references/start-impl-on-demand.md`; the same message asks for an evaluation of lowering review-cycle efforts, answered in the conversation and outside this report's findings. | observed | B-01–B-04 |
| E-02 | measurement | The official run records `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/gates-c5ca5ddb/full-regression.record.json` and `quality-gates.record.json`; `tools/round_evidence.py` `full_gate_run` | The records' `executables` hold only each argv's first word (`python3`, `/bin/sh`): `gate-run` resolves argv[0] plus any `--executable` given, and no caller gives one, although the suite starts `git`, `node` and `shellcheck` and the quality block `shellcheck`. | observed | B-01 |
| E-03 | code | The cut-3 delivery's Agent 1 return `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/cut3/returns/agent1.txt` (deviation 4); `tools/wave_driver.py` `close_round` (`readings` step) and `launch_verify` | The `readings` step keeps only cards named by close-round's own `--cards`, not the subset the run declared at prepare; `launch-verify` accepts `--measurement-repairs` and `--attempt-context` without `--verification`, and only its `collect` step refuses them, after the capture step has run. | observed | B-02 |
| E-04 | code | Round 3's second IMPL-5 attempt return `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair3/attempt2/agent2-return.txt`; `tools/round_evidence.py` `LIFECYCLE_STAGED_ROLES` | The tuple repeats the five lifecycle values of `finding_guard.StagedRole`, and no test pins the two against each other; a drift fails closed (a missing role is never admitted). | observed | B-02 |
| E-05 | code | `references/start-impl-on-demand.md` (the progress example, line 16) at the emission head | The example shows `Walk: 5 bullets → 5 rows …` for a merged card whose DoD names no probe, while the worker protocol since cut 2 walks only a card whose DoD names a probe. | observed | B-03 |
| E-06 | measurement | Each finding's `Read how`, run from the repository root at the emission head | OP-01 prints `[['python3'], ['/bin/sh']]` from `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622-impl-report-20261013-1908.md`; OP-02, OP-03 and OP-04 print `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (none of the named tests exists yet); OP-05 prints `{'walk_shown_without_a_probe': True}`. | observed | Expected effects |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | — | No evidence conflicts with the requested changes. | — | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | Recording `git`, `node` and `shellcheck` costs nothing at reuse time beyond three resolutions and digests, and a verifier given the run's environment values resolves the same files. | E-02 | This round's verifier reading `gate-reuse` v3 exit 0 with the new record. | no | open — judged by the delivery's verification |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This worktree and branch at the emission head. | not-triggered |
| G-ACCEPTANCE | E-06 | Each finding names its reading; this round's protected verification is the acceptance. | not-triggered |
| G-REFERENCE | E-01 | No reference artifact defines the outcomes; `direct-change`. | not-triggered |
| G-INJECTION | E-03 | Writer returns and records are read as data. | not-triggered |
| G-CONFLICT | C-01 | No conflict. | not-triggered |
| G-EVIDENCE | E-02–E-06 | Every conclusion rests on code citations, records and executed readings. | not-triggered |
| G-WEB | — | `skip`: no external fact is needed. | not-triggered |
| G-DECISION | E-01 | The operator asked for exactly these items. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | low | Gate-run identity | A full-gate run records only its argv's first word among executables (E-02), so `gate-reuse` v3 cannot see a changed `git`, `node` or `shellcheck` between the run and its reuse, although the suite and the quality block start them. Impact: a reused run could stand for a run under different tools. |
| OP-02 | low | close-round readings | `close-round --final` reads the readings of every card of the wave when the round declared its repair subset at prepare and close-round got no `--cards` (E-03). Impact: a repair round's required readings name cards it never attempted. |
| OP-03 | low | launch-verify argument check | `launch-verify` admits `--measurement-repairs` or `--attempt-context` without `--verification` and refuses only at `collect`, after its capture step ran (E-03). Impact: a malformed launch fails late, with a capture already written. |
| OP-04 | low | Receipt roles mirror | `LIFECYCLE_STAGED_ROLES` repeats `finding_guard`'s lifecycle roles with no test tying them (E-04). Impact: a role added on one side silently stops receipt reuse for it. |
| OP-05 | low | Stale on-demand example | The progress example in `references/start-impl-on-demand.md` still shows a walk for a card whose DoD names no probe (E-05). Impact: an orchestrator reading the example expects a walk the worker protocol no longer owes. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01` | The `executables` names of every `full-gate-run-v1` record in the newest implementation report's `## Full-gate runs` | From the repository root: `python3 -c "import re,json,pathlib;f=chr(96)*3;v=[(m.group(1),x) for x in pathlib.Path('docs/impl-guides').glob('*.md') for m in [re.search(r'-impl-report-(\d{8}-\d{4})\.md$',x.name)] if m];t=max(v)[1].read_text(encoding='utf-8').split('\n## Full-gate runs\n',1)[1].split('\n## ',1)[0];print([sorted(json.loads(b)['executables']) for b in re.findall(f+'json\n(.*?)\n'+f,t,re.S)])"` — proxy: the newest implementation report by its own minute stamp, its `## Full-gate runs` section cut at the next heading, and its fenced JSON blocks; negative control: `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622-impl-report-20261013-1908.md`, whose runs predate the change → `[['python3'], ['/bin/sh']]` | At emission head `581c3354`: `[['python3'], ['/bin/sh']]`, read from `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622-impl-report-20261013-1908.md` |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-02` | Result of the new test OP-02 names: the final close's required readings follow the round's declared card subset when close-round gets no `--cards` | From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRoundTests.test_the_final_readings_follow_the_round_s_declared_card_subset']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"` | At emission head `581c3354`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (the test does not exist yet) |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-03` | Result of the new test OP-03 names: `launch-verify` refuses a repair input without `--verification` before any step runs | From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.LaunchVerifyTests.test_repair_inputs_without_a_verification_are_refused_before_any_step']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"` | At emission head `581c3354`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (the test does not exist yet) |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04` | Result of the new test OP-04 names: `LIFECYCLE_STAGED_ROLES` equals the lifecycle values of `finding_guard.StagedRole` | From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.ReceiptRoleCensusTests.test_the_receipt_roles_equal_finding_guard_s_lifecycle_roles']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"` | At emission head `581c3354`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (the test does not exist yet) |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-05` | Whether the on-demand progress example still shows a walk for a card whose DoD names no probe | From the repository root: `python3 -c "t=open('references/start-impl-on-demand.md').read();print({'walk_shown_without_a_probe':'Walk: 5 bullets' in t})"` — proxy: the substring `Walk: 5 bullets`, the example's unconditional walk line; negative control: `references/worker-execution-protocol.md`, which states the probe-conditioned walk → `{'walk_shown_without_a_probe': False}` | At emission head `581c3354`: `{'walk_shown_without_a_probe': True}` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `round_evidence.py gate-run` also resolves and records `git`, `node` and `shellcheck` whenever they resolve on the run's `PATH`, beside argv[0] and any `--executable`; `gate-reuse` re-probes them like any recorded executable. | OP-01's reading lists them for both records of this round's report. | E-02, A-01 | Executing any recorded executable. |
| OP-02 | `close-round`'s `readings` step keeps the cards of close-round's `--cards` or, without it, of the run's declared subset, exactly the subset its collect uses. | OP-02's test passes. | E-03 | Card-less rounds. |
| OP-03 | `launch-verify` refuses `--measurement-repairs` or `--attempt-context` without `--verification` before its first step, naming the missing flag. | OP-03's test passes. | E-03 | `collect`'s own check, which stays. |
| OP-04 | A test in `tests/test_round_evidence.py` asserts `LIFECYCLE_STAGED_ROLES` equals the lifecycle values of `finding_guard.StagedRole`. | OP-04's test passes. | E-04 | Importing `finding_guard` into `round_evidence`. |
| OP-05 | The example's walk line follows cut 2: a card whose DoD names no probe shows its targeted tests and reading instead of a walk. | OP-05's reading prints `False`. | E-05 | The worker protocol itself. |

## Handoff
- Source: `operator request of 2026-10-13: five items the cut-3 delivery left open`
- Scope: `OP-01, OP-02, OP-03, OP-04, OP-05`
- State: `reviewed`
- Evidence: `581c3354fd0485f1f5d68df55db4e8630da9bc77`; E-06 readings
- Next: `/impl-guide docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md low`
