# Implementation guide — give the verifier's full-gate reuse its production effect

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`
**Generated:** 2026-10-13 16:22
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz's correction of cut 3 (`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`, from his `D1-A`): the verifier's full-gate reuse must land with its production effect before 16.0.0, soundly. This one guide also carries the two cards the overhead cuts' second verification `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121-verify-report-20261013-1411.md` left `partial`, so the delivery needs one verification. `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` was attempted three times (`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-4`, `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121.md#IMPL-2` and round 3's two uncommitted attempts) and `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01` twice (`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121.md#IMPL-5` and round 3), so IMPL-1 and IMPL-3 run at `high`. IMPL-3 is also architectural: it decides which gates the report roles run. OP-02 is new and splits by file between IMPL-2 and IMPL-4, each running at its agent's `high` and paying that uplift; OP-03 is prose at `standard`. Nothing is proposed as `rejected`, `discharged` or `landed`.

Context budget: only IMPL-5 grows mandatory-path files (`impl-verify/SKILL.md` and `references/protected-delivery-evidence.md`, 1,892 B of room under the 1.10 floor); no card changes `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `references/review-lifecycle.md` or `references/runtime-execution.md`. The integration writer re-records the context figures and updates `CLAUDE.md` once, at the final integration. Agent 2's test modules read `impl-verify/SKILL.md` only through the dispatcher-instruction sentences IMPL-5 must keep byte-identical, and no test module imports another agent's file at module scope.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` | `wave_driver.py close-round --final` and `launch-verify`, run by the orchestrator; IMPL-1, Agent 1 | OP-04 reading, IMPL-1's named tests and the second verification's handover reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02` | `round_evidence.py gate-run` and `gate-reuse`, `wave_driver.py launch-verify`, the protected verifier; IMPL-2 (Agent 1) and IMPL-4 (Agent 2) | OP-02 reading, and this delivery's verifier reading `gate-reuse` v3 exit 0 | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-01` | `lifecycle_gate_dispatch.py --execute --then-commit` and `round_evidence.py gate-reuse`; IMPL-3, Agent 2 | OP-01 reading and the second verification's reproduction | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01` | `lifecycle_gate_dispatch.py --execute --then-commit` and `round_evidence.py gate-reuse`; IMPL-3, Agent 2 | IV-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-03` | `impl-verify`, run by the protected verifier; IMPL-5, Agent 3 | OP-03 reading on this delivery's own verification | Orchestrator integrator |

## Cards

### IMPL-1: The final handover and `launch-verify` carry every input the final close's collect receives

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04`
**Severity/Priority:** high
**Workstream:** A — Verifier launch inputs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5125 tests in 1641.3s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `15a554066b71abe806bc221bae467f38099781d3` (log SHA-256 `5106be194cf91db08fcff13dce96eb74ef46e3d88c5ea08b36ed75dcc86a7390`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 162.5 s (above the foreground bound: background it, then block once).

#### Context

OP-04's card was verified `partial` twice: `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-4` by `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md` (`launch-verify` stopped at `collect` for a round with declared integration repairs) and `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121.md#IMPL-2` by `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121-verify-report-20261013-1411.md` (its `### IMPL-2` counterexample: the handover `close-round --final` writes names a `launch-verify` command without the round's declared repairs, so a fresh session running it reaches the same refusal). Round 3's two attempts at `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121.md#IMPL-2` were never committed. The second, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair3/attempt2/agent1-impl2.patch` (SHA-256 `8feb32b5cdc59a4849eb94f541142679500c9d393a33f628c61c5d144527d862`), adds a shared `collect_flags` that gives the final handover's `launch-verify` command and `launch-verify`'s own collect `--cards`, every `--closed-by` (a new `launch-verify` option), close-round's extra `--capture` inputs and the integration pairs, with three new tests. Its return, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair3/attempt2/agent1-return.txt`, reports that a repair round's collect also receives the launch input's `--verification`, `--measurement-repairs` and `--attempt-context`, which `launch-verify` cannot take. This card repeats a `partial` card, so it runs at `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRoundTests.test_close_round_runs_its_steps_in_order_and_stops_at_the_first_failure','tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_writes_every_launch_input_and_the_dispatch_call']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

The reading has printed `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` since the overhead cuts' first round; this card's named tests carry the counterexample.

#### What to do

1. Verify the SHA-256 of `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair3/attempt2/agent1-impl2.patch`, apply it with `git apply` in your worktree and keep its tests.
2. Give `launch-verify` the remaining inputs the final close's collect receives for a repair round — `--verification`, `--measurement-repairs` and `--attempt-context` — and hand each to its collect exactly as `close` does; the final handover names each one the round has, shell-quoted, and none it lacks.
3. Add `CloseRoundTests.test_the_final_handover_of_a_repair_round_hands_launch_verify_its_verification_inputs` to `tests/test_wave_driver.py`: for a repair round whose launch input carries a verification and a measurement-repair supplement, the printed final handover command, run on the stub toolkit, gives collect the arguments the final close's own collect received (the admitted head and the integration capture excepted, as the second attempt's test does).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `tests.test_wave_driver.CloseRoundTests.test_the_final_handover_of_a_repair_subset_hands_launch_verify_every_collect_input`, `tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_hands_closed_by_declarations_to_collect` and `tests.test_wave_driver.CloseRoundTests.test_the_final_handover_of_a_repair_round_hands_launch_verify_its_verification_inputs` pass, and each fails against the code at the guide's base.
- [ ] The second verification's reading `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair/verify/launch/verifier/handover_repairs_check.py`, given the result commit's tree, prints equal collect and handover flag lists in both of its cases.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A round with none of these inputs prints the same `launch-verify` command as at the guide's base.
- A value carrying a space or an apostrophe survives the printed command.

#### Test scenarios
- **Unit:** `collect_flags` emits each input in `close`'s order.
- **Integration:** the printed final handover command, parsed with `shlex` and run on the stub toolkit, passes `collect` for a repair round.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: `launch-verify` hands the verifier the recorded gate environment

**Source:** `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — Verifier launch inputs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5125 tests in 1641.3s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `15a554066b71abe806bc221bae467f38099781d3` (log SHA-256 `5106be194cf91db08fcff13dce96eb74ef46e3d88c5ea08b36ed75dcc86a7390`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 162.5 s (above the foreground bound: background it, then block once).

#### Context

The second protected verifier's `gate-reuse` v3 refused the orchestrator's run because its own process's `PATH` differs from the run's (E-03 of `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`), and the run record keeps each selector only as a digest. IMPL-4 makes `round_evidence.py gate-run` write `<log>.environment.json` beside the run's `--log`, schema `full-gate-environment-v1`: one JSON object with exactly `schema`, `measured` (the run's full measured commit) and `environment` (every selector name the run record lists, mapped to its value, or `null` when unset), and makes `gate-reuse --environment <file>` re-probe under those values. This card carries that file to the verifier; the file schema above is fixed by this guide, so the card needs nothing IMPL-4 writes. It runs at its agent's `high`, paying that agent's uplift, because `tools/wave_driver.py` is shared with IMPL-1.

#### Reading at guide time

`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.GateEnvironmentHandoverTests.test_gate_reuse_under_the_recorded_environment_admits_a_run_from_a_process_with_another_path','tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_records_the_gate_environment_in_the_envelope']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `089d39d9`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/wave_driver.py`, give `launch-verify` an optional `--gate-environment <file>`. Refuse, before any step, a file that is not such an object or whose `measured` differs from the commit the implementation report's `## Full-gate runs` records name. Copy it beside the launch outputs and record its path and SHA-256 in the envelope as `gate_environment`.
2. Add `LaunchVerifyTests.test_launch_verify_records_the_gate_environment_in_the_envelope` to `tests/test_wave_driver.py`, and a test that a file naming another measured commit is refused before any step.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit (one of its two tests is IMPL-4's).
- [ ] The orchestrator launches this delivery's protected verifier through `launch-verify --gate-environment` with every step exiting 0.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A launch without `--gate-environment` writes the envelope it writes at the guide's base.
- A file whose `measured` names another commit is refused before any step runs.

#### Test scenarios
- **Unit:** the envelope carries the copied file's path and SHA-256.
- **Integration:** `launch-verify` with stubbed tools and the option writes the dispatch call and the envelope.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: Every whole-tree reader of report paths runs in the report roles' staged gates, and this repository declares the report roles

**Source:** `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-01`, `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01`
**Severity/Priority:** high
**Workstream:** B — Sound receipts and the reuse environment
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_falsifiable_card_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_goal_loop_contract.py`, `tests/test_finding_guard.py`, `tests/test_gate_reader_scope_contract.py`
**Test baseline:** `Ran 5125 tests in 1641.3s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `15a554066b71abe806bc221bae467f38099781d3` (log SHA-256 `5106be194cf91db08fcff13dce96eb74ef46e3d88c5ea08b36ed75dcc86a7390`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_report_content_contract_2` 387.2 s, `tests.test_finding_guard` 245.5 s, `tests.test_round_evidence` 140.9 s, `tests.test_goal_loop_contract` 63.4 s, `tests.test_lifecycle_gate_dispatch` 49.0 s, `tests.test_worker_terminal_record` 23.3 s, `tests.test_falsifiable_card_contract` 21.8 s (background any module above the foreground bound, then block once).

#### Context

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121.md#IMPL-5` was verified `partial` by `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121-verify-report-20261013-1411.md` (`### IMPL-5`): guide and README commits carry receipts whose gates passed, `gate-reuse` reads them reusable, and a whole-tree test fails on each. Round 3's census (E-02 of `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`) then found whole-tree readers of implementation and verification reports outside the report roles' gates: the two guide sweeps in `tests/test_falsifiable_card_contract.py`, whose pattern also matches report names; the wave-gate field sweep in `tests/test_worker_terminal_record.py`, a module no gate runs; and the goal reader's sweep, which no report role runs. Round 3's second attempt, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair3/attempt2/agent2-impl5.patch` (SHA-256 `bb3d302a52a1151d166aa3c0f1693d6d51ce5b6bb241e9941eecfad2579f9404`, never committed), makes the receipt exclusion a gate-owner declaration — `receipt_roles` in a v2 `.plumbrule/full-gate-boundary.json` — and pins that this repository declares none. The operator's decision (B-01 and B-02 of `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`) requires the opposite end state: this repository declares the report roles once every whole-tree reader of report paths runs in their staged gates. This card repeats a `partial` card and composes the gates, so it runs at `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-01` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_lifecycle_gate_dispatch.ReportReaderCensusTests.test_a_staged_report_a_whole_tree_report_reader_rejects_is_refused','tests.test_round_evidence.ReceiptRoleCensusTests.test_a_planted_whole_tree_report_reader_outside_the_report_gates_reddens_the_pin']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `089d39d9`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01` — `python3 -c 'import importlib.util as iu, shutil, subprocess as sp, sys, tempfile, pathlib as pl; sys.path.insert(0, "."); from tools import round_evidence as ev; from tests.test_lightweight_contract import over_ceiling_components as oc; spec = iu.spec_from_file_location("fgv", "references/finding_guard.py"); fg = iu.module_from_spec(spec); sys.modules["fgv"] = fg; spec.loader.exec_module(fg); d = tempfile.mkdtemp(); g = lambda *a: sp.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip(); g("init", "-q"); g("config", "user.email", "v@example.invalid"); g("config", "user.name", "v"); pl.Path(d, "README.md").write_text("b\n"); g("add", "-A"); g("commit", "-qm", "b"); m = g("rev-parse", "HEAD"); path = "docs/impl-guides/" + "x" * 205 + "-impl-report-20261013-1200.md"; f = pl.Path(d, path); f.parent.mkdir(parents=True); f.write_text("# r\n"); g("add", "-A"); gates = [x.value for x in fg._gates_for_path_role(path, fg.StagedRole("implementation"))]; g("commit", "-qm", "r", "--trailer", ev.STAGED_GATE_RECEIPT_TRAILER + ": " + ev.staged_gate_receipt(gates, [(path, "A", g("rev-parse", ":" + path), "implementation")])); print({"reusable": ev.full_gate_reuse(pl.Path(d), m)["reusable"], "ceiling_breach": bool(oc([path], set())), "lightweight_reader_in_receipt": any(x == "markdown-lightweight-reader" for x in gates)}); shutil.rmtree(d)'` (run from the repository root)

Value at emission: {'reusable': True, 'ceiling_breach': True, 'lightweight_reader_in_receipt': False}

#### What to do

1. Verify the SHA-256 of `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair3/attempt2/agent2-impl5.patch`, apply it with `git apply` and keep its declaration mechanism and tests; replace its pin that this repository declares no receipt roles.
2. In `tests/test_falsifiable_card_contract.py`, make both `test_every_post_rule_guide_is_swept_and_clean` sweeps, and the `_paths_added_before` partition they use, read guide names only, never a report name; add a test that a report path is not swept.
3. Move the live wave-gate field sweep (`LiveWaveGateFieldTests.test_the_live_post_rule_reports_fit_their_per_report_ceiling`) into `tests/test_report_content_contract_2.py` as a `corpus-sweep` test narrowed to the staged subject, keeping its per-report ceiling; `tests/test_worker_terminal_record.py` keeps its fixture tests.
4. In `references/finding_guard.py` `_ROLE_GATES`, add the goal reader to the implementation and verification roles. In `tests/test_goal_loop_contract.py`, show that the goal sweep's narrowed verdict for a new report path equals its whole-tree verdict, or widen its staged read for a staged report path and record the added seconds.
5. Add `ReceiptRoleCensusTests` to `tests/test_round_evidence.py`: a census over every module `tools/concurrent_test_run.py` discovers that classifies each live read of report paths — a direct read, a glob or tracked-path pattern over `docs/impl-guides/` or another lifecycle root, a report-corpus helper, or a lifecycle reader handed the live repository root — as either running in a gate the report roles select, under a scope that runs staged with a narrowed verdict equal to the whole-tree one, or unable to change its verdict for a new path (a fixed committed path, a pre-rule corpus), with a named reason for each exemption. `test_a_planted_whole_tree_report_reader_outside_the_report_gates_reddens_the_pin` plants such a reader as its negative control.
6. Add `ReportReaderCensusTests.test_a_staged_report_a_whole_tree_report_reader_rejects_is_refused` to `tests/test_lifecycle_gate_dispatch.py`: in a scratch clone, a staged implementation report without its `Wave gate exit status` field is refused by the real gate commands the dispatcher selects for it, and nothing is committed.
7. Add `.plumbrule/full-gate-boundary.json` (v2) declaring `receipt_roles` `implementation` and `verification`, with a `reason` naming the census and its pin, and assert in `tests/test_round_evidence.py` that this repository's boundary declares exactly those roles.
8. Guide, documentation, source, decision and evidence paths stay gate inputs under any receipt.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`, `references/finding_guard.py`, `tests/test_finding_guard.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_worker_terminal_record.py`, `tests/test_report_content_contract_2.py`, `tests/test_goal_loop_contract.py`, `tests/test_gate_reader_scope_contract.py`, `tools/lifecycle_gate_dispatch.py`
- New files: `.plumbrule/full-gate-boundary.json`
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] IV-01's reading prints `'lightweight_reader_in_receipt': True` at the round's result commit.
- [ ] The second verification's reproduction `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/repair/verify/launch/verifier/cx_receipt_gap.py`, pointed at the result commit, reads `reusable: false` for its guide and README cases, and a report commit the dispatcher makes after the change reads reusable.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A receipt made before the goal reader joined the report roles admits nothing, because its gates lack a gate the role now selects.
- A deleted report path, a hand commit or a mixed commit admits nothing.

#### Test scenarios
- **Unit:** the census classifies each known reader and each exemption by name.
- **Integration:** the planted report through the real gate commands; `gate-reuse` across a receipted report commit under this repository's boundary.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: `gate-run` records the run's environment values, and `gate-reuse` re-probes under them

**Source:** `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — Sound receipts and the reuse environment
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5125 tests in 1641.3s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `15a554066b71abe806bc221bae467f38099781d3` (log SHA-256 `5106be194cf91db08fcff13dce96eb74ef46e3d88c5ea08b36ed75dcc86a7390`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_evidence` 140.9 s.

#### Context

The run record keeps each environment selector only as a digest, by design, and names `python3` as its only executable, so the second verifier's `gate-reuse` v3 refused the run on `PATH` alone (E-03 of `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`). IMPL-2 hands the verifier the file this card writes; the schema is fixed by this guide. It runs at its agent's `high`, paying that agent's uplift, because `tools/round_evidence.py` is shared with IMPL-3.

#### Reading at guide time

`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.GateEnvironmentHandoverTests.test_gate_reuse_under_the_recorded_environment_admits_a_run_from_a_process_with_another_path','tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_records_the_gate_environment_in_the_envelope']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `089d39d9`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. Make `round_evidence.py gate-run` also write `<log>.environment.json` beside the run's `--log`, schema `full-gate-environment-v1`: one JSON object with exactly `schema`, `measured` (the run's full measured commit) and `environment` (every selector name the run record lists, mapped to its value, or `null` when unset). Never write it inside the repository root, and write no value for a selector the record refuses as secret.
2. Give `gate-reuse` an `--environment <file>` option, valid only with `--implementation-report`. Refuse a file whose schema, `measured` or selector names differ from the reused record, or any value whose `sha256:` digest differs from the record's. Then re-probe executables, interpreters and selectors under exactly those values, so a process whose own `PATH` differs reads the recorded run. Without the file the behaviour is unchanged.
3. Add `GateEnvironmentHandoverTests.test_gate_reuse_under_the_recorded_environment_admits_a_run_from_a_process_with_another_path` to `tests/test_round_evidence.py`, and a test in which a changed executable under the same values still refuses.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit (one of its two tests is IMPL-2's).
- [ ] The orchestrator's gate run of this delivery writes the file, and this delivery's verifier's `gate-reuse` v3 with `--environment` exits 0.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A file with an extra or a missing selector is refused.
- A selector unset in the run stays unset in the re-probe.

#### Test scenarios
- **Unit:** the file's digests are checked against the record before any re-probe.
- **Integration:** `gate-run` writes the file, and `gate-reuse` with it admits the run from a process whose `PATH` differs.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: The verifier reuses an admitted run by default

**Source:** `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — Verifier reuse rule
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5125 tests in 1641.3s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `15a554066b71abe806bc221bae467f38099781d3` (log SHA-256 `5106be194cf91db08fcff13dce96eb74ef46e3d88c5ea08b36ed75dcc86a7390`); the tree at the guide's base differs from it only under `docs/`. Modules: none (prose only; the reading and this delivery's own verification are the check).

#### Context

`references/protected-delivery-evidence.md` `## Full-gate evidence` says "The verifier reuses the run only when … exits 0", so a verifier may run a gate again with reuse admitted and record no reason (E-04 of `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`); the first verifier did, for about 28 minutes. `impl-verify/SKILL.md` follows that reference. Both files are on the delivery family's mandatory path: an invocation reaching them has 1,892 B of room under the 1.10 floor (E-07).

#### Reading at guide time

`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-03` — From the repository root: `python3 -c "import re,sys,pathlib;sys.path.insert(0,'tools');import report_preflight as p;b=chr(124);v=[(m.group(1),x) for x in pathlib.Path('docs/impl-guides').glob('*.md') for m in [re.search(r'-verify-report-(\d{8}-\d{4})\.md$',x.name)] if m];s=max(v)[1].read_text(encoding='utf-8').split('\n## Global checks\n',1)[1].split('\n## ',1)[0];print({c[0]:bool(p.REUSED_FROM.search(c[2])) for c in ([x.strip() for x in l.strip().strip(b).split(b)] for l in s.splitlines()) if c[0] in ('full regression','quality gates')})"` — proxy: the newest verification report by its own minute stamp, its `## Global checks` section cut at the next heading, and `report_preflight.REUSED_FROM` (the reuse claim draft preflight checks) on the Evidence cells of its two full-gate rows; negative control: `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121-verify-report-20261013-1411.md`, whose verifier ran both gates itself → `{'full regression': False, 'quality gates': False}`

Value at emission: At emission head `089d39d9`: `{'full regression': False, 'quality gates': False}`, read from `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121-verify-report-20261013-1411.md`

Size of the two files this card grows: `python3 -c "import pathlib;print({p:len(pathlib.Path(p).read_bytes()) for p in ('impl-verify/SKILL.md','references/protected-delivery-evidence.md')})"` — at the guide's base `{'impl-verify/SKILL.md': 45337, 'references/protected-delivery-evidence.md': 5770}` (51,107 B together).

#### What to do

1. In `references/protected-delivery-evidence.md` `## Full-gate evidence`, state that the verifier reuses the run whenever `gate-reuse` v3 — with `--implementation-report`, `--gate`, `--command` and the launch's `--environment` file — exits 0: it records both full-gate rows as `reused from <R>` and runs a gate itself only for a reason it records in that row. State that a receipt keeps a lifecycle path out of the gate inputs only for a role the committed boundary lists in `receipt_roles` (a v2 boundary), and that `gate-run` writes the run's environment values beside its log.
2. In `impl-verify/SKILL.md`, make the same rule the verifier's instruction by pointing at that reference rather than copying it.
3. Keep both files within 1,800 B of growth together, and every sentence a test outside this card pins byte-identical.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `impl-verify/SKILL.md`, `references/protected-delivery-evidence.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading reads `{'full regression': True, 'quality gates': True}` once this delivery's own verification report is committed.
- [ ] The two files grow by at most 1,800 B together: the size reading's two values sum to at most 52,907.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A verifier whose `gate-reuse` v3 refuses still runs both gates and records the refusal reason.
- A project whose implementer owns the acceptance sweep keeps the existing rerun rule for it.

#### Test scenarios
- **Unit:** none; the reading is the check.
- **Integration:** this delivery's protected verification.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Verifier launch inputs** — IMPL-1, IMPL-2 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: Sound receipts and the reuse environment** — IMPL-3, IMPL-4 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`, `references/finding_guard.py`, `tests/test_finding_guard.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_worker_terminal_record.py`, `tests/test_report_content_contract_2.py`, `tests/test_goal_loop_contract.py`, `tests/test_gate_reader_scope_contract.py`, `tools/lifecycle_gate_dispatch.py`, `.plumbrule/full-gate-boundary.json` — complexity: XL — reasoning: high
- **Agent 3 — Workstream C: Verifier reuse rule** — IMPL-5 — files: `impl-verify/SKILL.md`, `references/protected-delivery-evidence.md` — complexity: S — reasoning: standard
- Mixed bundles: Agent 1 resolves to `high` and IMPL-2 pays the uplift, because `tools/wave_driver.py` is shared with IMPL-1; Agent 2 resolves to `high` and IMPL-4 pays the uplift, because `tools/round_evidence.py` is shared with IMPL-3. Splitting either would cost one more guide-execution-wave boundary.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 5 | XL | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`
- Scope: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04`, `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`, `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-01`, `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01`, `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-03`
- State: `planned`
- Evidence: `b30a5a8c7e7c407c59bd7a2b9880602f53830f52`; each reading re-run at that commit reproduces its value at emission or, for a repeated card, its current value
- Next: `/start-impl docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622.md`
