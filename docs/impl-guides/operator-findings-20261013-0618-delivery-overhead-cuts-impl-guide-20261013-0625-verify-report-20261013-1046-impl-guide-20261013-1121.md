# Implementation guide — repair the overhead cuts' partial cards and their verification's findings

**Toolkit version:** 15.5.0
**Source:** `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md`
**Generated:** 2026-10-13T11:21:00
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

The repair round of the standalone delivery-overhead cuts, which Mateusz asked to run without a further question when the verification downgraded cards, folding in the verification's own findings ("zrób w naprawie te IV od razu skoro ich niewiele"). `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md` verified five cards and left `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-1`, `#IMPL-4` and `#IMPL-5` `partial`, and emitted `IV-01` (medium), `IV-02` and `IV-03` (low). The three partial subjects were attempted once (attempted cycles: 1; paperwork cycles: 0), so IMPL-1, IMPL-2 and IMPL-3 repeat them at `high`, citing their still-open source findings; the three IV subjects are new (attempted cycles: 0) and take `standard`. Nothing is proposed as `rejected`, `discharged` or `landed`. IMPL-4 joins Agent A because `tests/test_wave_driver.py` is shared with IMPL-2, and pays that agent's `high` uplift; splitting it would cost a second wave.

Context budget: `references/goal-loop.md` is on `review-cycle`'s mandatory path (about 50 KB of room); no card changes `start-impl/SKILL.md`, `review-cycle/SKILL.md` or `references/review-lifecycle.md`. The integration writer re-records the context figures and `CLAUDE.md` once, at the final integration.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01` | `round_close.py resume` and `terminal` → `resume_machine`; the goal evaluator template; IMPL-1, Agent 1 | OP-01 reading and IMPL-1's named tests | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` | `wave_driver.py launch-verify`, run by the orchestrator; IMPL-2, Agent 1 | OP-04 reading, IMPL-2's named tests and this round's live verifier launch | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05` | `round_close.py report-author` and `report` → `implementation_authorship`; IMPL-3, Agent 1 | OP-05 reading and IMPL-3's named tests | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-02` | `delegated_routing.stage_due` and `wave_driver.retain_workflow_records`; IMPL-4, Agent 1 | IV-02 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01` | `lifecycle_gate_dispatch.py --then-commit` and `round_evidence.py gate-reuse`; IMPL-5, Agent 2 | IV-01 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-03` | the outcome-recovery reference read by recovery owners; IMPL-6, Agent 2 | IV-03 reading | Orchestrator integrator |

## Cards

### IMPL-1: Resume reconciles only the cycle's own refs in both directions, and the goal condition reads what resume prints

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Cycle end, verifier launch and report authorship repairs
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_goal_loop_contract.py`
**Test baseline:** `Ran 5111 tests in 1633.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d4086a1b2fdd405abca7547ce9dbf99a89c1c878` (log SHA-256 `6ad28b7ff14e995f7b1c2e648cc041a380e1bd6ae8c06f45590bff426495fa45`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_close_outcome_resume` 71.7 s, `tests.test_goal_loop_contract` 63.6 s.

#### Context

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-1` was verified `partial` by `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md` (its `### IMPL-1` per-card section, "Measured counterexamples"): `resume_machine` in `tools/round_close.py` filters only refs the machine has not accounted for, while `machine.pointers.global_open_set` keeps every ref the ledger observed, so an unrelated backlog ref open at the cycle's last observation that closes afterwards still makes resume refuse `resume/outcome: replay does not reconcile the current canonical open set`, and such a ref, while still open, is never listed in `open_outside_cycle`. In this repository 62 refs are open, so closing any outside one blocks every cycle observed while it was open. The Polish goal condition template in `references/goal-loop.md` asks the evaluator to exact-match `cycle_complete: true`, while `round_close.py resume` prints compact canonical JSON (the `cycle_complete` key followed directly by `true`), and it still has the protected owner mint the attestation at SUCCESS or BLOCKED without the operator-request condition. The verifier's reproduction is `probe_impl1_reverse.py` under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/verify/verifier/` (read-only evidence). This card repeats a `partial` card, so it runs at `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close_outcome_resume.CycleScopedReconcileTests.test_an_open_finding_outside_the_cycle_does_not_block_resume','tests.test_round_close_outcome_resume.CycleScopedReconcileTests.test_achieved_closing_outcomes_end_the_cycle_without_a_terminal']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/round_close.py`, make the open-set reconcile compare the canonical open set and the machine's observed global open set each restricted to the refs `cycle_membership` attributes to this cycle, in both directions: an outside ref that closed after the last observation never refuses, and an outside ref still open is listed in `open_outside_cycle`; a missing or extra ref inside the cycle still refuses exactly as today.
2. In `references/goal-loop.md`, make the goal condition template name completion in the form `round_close.py resume` actually prints (its canonical JSON `cycle_complete` key with value `true`), and make the protected owner's attestation depend on the operator's request, as the English contract says. Keep `tests/test_goal_loop_contract.py` in step.
3. Add to `tests/test_round_close_outcome_resume.py` (class `CycleScopedReconcileTests`) the tests `test_a_backlog_ref_closed_after_the_last_observation_does_not_block_resume` and `test_an_observed_backlog_ref_still_open_is_listed_outside_the_cycle`, built on the verifier's counterexample, and a direct unit test of `cycle_membership`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading still prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `tests.test_round_close_outcome_resume.CycleScopedReconcileTests.test_a_backlog_ref_closed_after_the_last_observation_does_not_block_resume` and `…test_an_observed_backlog_ref_still_open_is_listed_outside_the_cycle` pass, and each fails against the code at the guide's base.
- [ ] The goal condition template names the printed completion form and conditions the attestation on the operator's request.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An in-cycle ref missing from the canonical open set still refuses.
- An outside ref observed open and still open is reported, never refused.

#### Test scenarios
- **Unit:** `cycle_membership` attributes source rows and `Parent cycle` IV/EFF refs to the cycle and nothing else.
- **Integration:** the verifier's fixture — an outside ref open at O(0) and O(1) and closed afterwards — resumes with exit 0 and reports completion.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: `launch-verify` carries the round's declared integration repairs, each collection's own flag and the launch's host facts

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04`
**Severity/Priority:** high
**Workstream:** A — Cycle end, verifier launch and report authorship repairs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5111 tests in 1633.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d4086a1b2fdd405abca7547ce9dbf99a89c1c878` (log SHA-256 `6ad28b7ff14e995f7b1c2e648cc041a380e1bd6ae8c06f45590bff426495fa45`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 156.8 s.

#### Context

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-4` was verified `partial` by `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md`: re-run on this round's own inputs, `wave_driver.py launch-verify` stopped at `collect` with `writer 'orchestrator:integration-final' changed outside guide ownership`, because `launch_verify`'s parser and `collect_argv` carry no `--integration-path`/`--integration-repair` (the `close` and `close-round` parsers do). Its `admitted-state` step and its envelope's probe command pass several collections after one `--collected`, which `round_evidence.py admitted-state` (a repeatable flag) refuses as unrecognized arguments. Its envelope carries no `host_facts`, `invocation_mode` or `tier_declarations`, which the hand-built launches gave the verifier. The orchestrator therefore finished this delivery's launch with `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/verify/build_launch.py` (read-only evidence: the exact steps and envelope that were admitted). This card repeats a `partial` card, so it runs at `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRoundTests.test_close_round_runs_its_steps_in_order_and_stops_at_the_first_failure','tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_writes_every_launch_input_and_the_dispatch_call']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/wave_driver.py`, give `launch-verify` repeatable `--integration-path` and `--integration-repair` options and hand them to its `collect` step unchanged, as `close` does.
2. Pass each collection with its own `--collected` flag in the `admitted-state` step and in the envelope's probe command.
3. Accept an optional `--host-facts <json file>` whose object becomes the envelope's `host_facts`, and record `invocation_mode` and `tier_declarations` (the `tier-resolution.json` of each run whose collection is passed, or explicit flags).
4. Add to `tests/test_wave_driver.py` (class `LaunchVerifyTests`) the tests `test_launch_verify_hands_declared_integration_repairs_to_collect` and `test_launch_verify_passes_each_collection_with_its_own_flag`, plus one asserting the host facts reach the envelope.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading still prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_hands_declared_integration_repairs_to_collect` and `…test_launch_verify_passes_each_collection_with_its_own_flag` pass, and each fails against the code at the guide's base.
- [ ] The orchestrator launches this repair round's protected verifier through `launch-verify` with every step exiting 0.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `--integration-repair` without its matching `--integration-path` is refused before any step runs.
- A launch without `--host-facts` still writes a valid envelope.

#### Test scenarios
- **Unit:** the collect and admitted-state argv lists for two collections and two declared repairs.
- **Integration:** `launch-verify` with stubbed step commands writes an envelope carrying the host facts, invocation mode and tier declarations.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: One standard-tier author signs a one- or two-card report without a downgrade, with no separate drafter

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — Cycle end, verifier launch and report authorship repairs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5111 tests in 1633.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d4086a1b2fdd405abca7547ce9dbf99a89c1c878` (log SHA-256 `6ad28b7ff14e995f7b1c2e648cc041a380e1bd6ae8c06f45590bff426495fa45`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_implementation_authorship` 24.8 s.

#### Context

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-5` was verified `partial` by `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md`: the class lowers the signer floor to `standard/default`, but one standard author signing a one-card all-implemented report alone is refused `REPORT_DRAFTER_REQUIRED: no recorded evidence-only drafter` (`errors` and `sign` in `tools/implementation_authorship.py`), and the same launch recorded as drafter and signer is refused `REPORT_AUTHORSHIP_AUTHORITY`. `round_close.py report-author` records a signer before reading its draft's embedded authorship, and `report` publishes through `errors`. The source asks for one author, on Sonnet or rendered mechanically from facts, behind the staged readers. The verifier's reproduction is `probe_impl5_one_author.py` under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/verify/verifier/` (read-only evidence). This card repeats a `partial` card, so it runs at `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.SingleAuthorReportTests.test_a_small_report_without_a_downgrade_admits_one_standard_author','tests.test_implementation_authorship.SingleAuthorReportTests.test_a_downgraded_or_three_card_report_keeps_the_promoted_signer']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/implementation_authorship.py`, admit for the single-author class an authorship record holding a standard-tier signer and no drafter: `errors` and `sign` read the class from the report's own card outcomes, accept the signer alone for it, and keep `REPORT_DRAFTER_REQUIRED` for every other report.
2. In `tools/round_close.py`, let `report-author --role signer` sign a single-author-class draft that embeds no drafter record, and let `report` publish it.
3. In `references/implementation-report-authorship.md`, state that the class has one author.
4. Add to `tests/test_implementation_authorship.py` (class `SingleAuthorReportTests`) the tests `test_one_standard_author_signs_a_small_report_without_a_drafter` and `test_a_signer_without_a_drafter_is_refused_outside_the_class`.

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/implementation_authorship.py`, `tools/round_close.py`, `references/implementation-report-authorship.md`, `tests/test_implementation_authorship.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading still prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `tests.test_implementation_authorship.SingleAuthorReportTests.test_one_standard_author_signs_a_small_report_without_a_drafter` and `…test_a_signer_without_a_drafter_is_refused_outside_the_class` pass, and the first fails against the code at the guide's base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A two-card report with one `blocked` card keeps the drafter and the promoted signer.
- A single-author record whose signer is below `standard/default` is refused.

#### Test scenarios
- **Unit:** `errors` over a signer-only record for a clean one-card report and for a three-card report.
- **Integration:** `report-author --role signer` over a draft without a drafter record, then `report`, publishes a one-card report.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: Each JavaScript line terminator the fix-stage gate honours is pinned by a test of the Python reader

**Source:** `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-02`
**Severity/Priority:** low
**Workstream:** A — Cycle end, verifier launch and report authorship repairs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5111 tests in 1633.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d4086a1b2fdd405abca7547ce9dbf99a89c1c878` (log SHA-256 `6ad28b7ff14e995f7b1c2e648cc041a380e1bd6ae8c06f45590bff426495fa45`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_tier_honouring` 3.5 s, `tests.test_wave_driver` 156.8 s.

#### Context

The two tests pinning "the pipeline reads lines as JavaScript does" use a CRLF-ended `REMEASUREMENT=FAIL`, but `_remeasurement_failed` in `tools/delegated_routing.py` reads the saved return with `Path.read_text`, which already translates CR and CRLF to LF, so the case cannot tell its `_JS_LINE_TERMINATOR` split from a plain LF split: regressed to an LF split, the 111 tests of the three reader modules stay green. On a return separated by U+2028 the shipped function answers True, as the generated `/^REMEASUREMENT=FAIL$/m` gate does. This card joins Agent A because `tests/test_wave_driver.py` is shared with IMPL-2, and pays that agent's `high` uplift.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-02` — `python3 -c 'import sys, unittest; sys.path.insert(0, "."); import tools.delegated_routing as dr; from tools.workflow_codex import REMEASUREMENT_FAILED as M; o = dr._remeasurement_failed; dr._remeasurement_failed = lambda saved: o(saved) is not None and saved.is_file() and M in saved.read_text(encoding="utf-8").split("\n"); r = unittest.TextTestRunner(stream=open("/dev/null", "w"), verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(["tests.test_delegated_routing", "tests.test_tier_honouring", "tests.test_wave_driver.NativeRecordRetentionTests"])); print({"run": r.testsRun, "failures": len(r.failures), "errors": len(r.errors)})'` (run from the repository root)

Value at emission: {'run': 111, 'failures': 0, 'errors': 0}

#### What to do

1. Add to `tests/test_tier_honouring.py` cases that save an integrator return whose marker line is separated by U+2028 and by U+2029 and assert that `stage_due` owes the fix stage.
2. Add to `tests/test_wave_driver.py` the matching retain cases: the fix transcript is expected after such a return.

#### Scope
- Files: `tests/test_tier_honouring.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-02's reading prints at least one failure at the round's result commit: the LF-split regression reddens the new tests.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A CRLF-ended marker keeps passing.

#### Test scenarios
- **Unit:** `stage_due` over saved returns separated by U+2028 and by U+2029.
- **Integration:** retain expects the fix transcript after such a return.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: A gate receipt carries every staged reader whose whole-tree sweep reads its lifecycle path

**Source:** `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01`
**Severity/Priority:** medium
**Workstream:** B — Receipt soundness and the recovery contract
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 5111 tests in 1633.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d4086a1b2fdd405abca7547ce9dbf99a89c1c878` (log SHA-256 `6ad28b7ff14e995f7b1c2e648cc041a380e1bd6ae8c06f45590bff426495fa45`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_evidence` 137.4 s, `tests.test_lifecycle_gate_dispatch` 44.6 s, `tests.test_finding_guard` 224.5 s (above the foreground bound: background it, then block once).

#### Context

The source's assumption A-02 does not hold: an implementation-report commit with a 234 B basename and the receipt the dispatcher writes for the `implementation` role reads `reusable: true`, while the whole-tree reader `test_no_tracked_path_component_exceeds_the_write_path_ceiling` (a corpus sweep in `tests.test_lightweight_contract`) reports that path over the 229 B write ceiling. Only `markdown-lightweight-reader` runs that module, and `_ROLE_GATES` in `references/finding_guard.py` selects it only for the `ambiguous`, `documentation`, `retained-evidence` and `unknown` roles. `_receipt_covers` and `staged_gate_receipted_paths` in `tools/round_evidence.py` admit a receipted path whose gates cover its role.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01` — `python3 -c 'import importlib.util as iu, shutil, subprocess as sp, sys, tempfile, pathlib as pl; sys.path.insert(0, "."); from tools import round_evidence as ev; from tests.test_lightweight_contract import over_ceiling_components as oc; spec = iu.spec_from_file_location("fgv", "references/finding_guard.py"); fg = iu.module_from_spec(spec); sys.modules["fgv"] = fg; spec.loader.exec_module(fg); d = tempfile.mkdtemp(); g = lambda *a: sp.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip(); g("init", "-q"); g("config", "user.email", "v@example.invalid"); g("config", "user.name", "v"); pl.Path(d, "README.md").write_text("b\n"); g("add", "-A"); g("commit", "-qm", "b"); m = g("rev-parse", "HEAD"); path = "docs/impl-guides/" + "x" * 205 + "-impl-report-20261013-1200.md"; f = pl.Path(d, path); f.parent.mkdir(parents=True); f.write_text("# r\n"); g("add", "-A"); gates = [x.value for x in fg._gates_for_path_role(path, fg.StagedRole("implementation"))]; g("commit", "-qm", "r", "--trailer", ev.STAGED_GATE_RECEIPT_TRAILER + ": " + ev.staged_gate_receipt(gates, [(path, "A", g("rev-parse", ":" + path), "implementation")])); print({"reusable": ev.full_gate_reuse(pl.Path(d), m)["reusable"], "ceiling_breach": bool(oc([path], set())), "lightweight_reader_in_receipt": any(x == "markdown-lightweight-reader" for x in gates)}); shutil.rmtree(d)'` (run from the repository root)

Value at emission: {'reusable': True, 'ceiling_breach': True, 'lightweight_reader_in_receipt': False}

#### What to do

1. In `references/finding_guard.py`, add `markdown-lightweight-reader` to the gates of every lifecycle role (`source`, `guide-goal-plan`, `implementation`, `verification`, `outcome-decision-merge`), so the dispatcher runs it over the staged subject and its receipt records it.
2. In `tools/round_evidence.py`, keep `_receipt_covers` admitting a path only when the receipt's gates include every gate its role now selects, so an older receipt without the lightweight reader keeps its paths as gate inputs.
3. Check every other `markdown-*` reader whose corpus sweep reads a lifecycle path class its roles do not run; add each one found to those roles and name it in your return.
4. Add the long-name counterexample as tests: in `tests/test_lifecycle_gate_dispatch.py`, the dispatcher refuses a staged implementation report whose basename exceeds the write ceiling; in `tests/test_round_evidence.py`, `gate-reuse` keeps a path whose receipt lacks the lightweight reader a gate input; update the role-to-gate expectations in `tests/test_finding_guard.py`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it.

#### Scope
- Files: `references/finding_guard.py`, `tools/round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_round_evidence.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading prints `'lightweight_reader_in_receipt': True` at the round's result commit.
- [ ] The dispatcher refuses to commit a staged lifecycle report whose basename exceeds the write ceiling, and `gate-reuse` keeps a path whose receipt lacks a gate its role selects as a gate input.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A receipt written before this change keeps its paths as gate inputs.
- A lifecycle commit within the ceiling still commits and stays reusable.

#### Test scenarios
- **Unit:** the role-to-gate map includes the lightweight reader for every lifecycle role.
- **Integration:** a temporary repository commits a long-named report through the dispatcher and is refused; a receipt without the lightweight reader is not reusable.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: The outcome-recovery reference ends a drained cycle without an owed terminal

**Source:** `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-03`
**Severity/Priority:** low
**Workstream:** B — Receipt soundness and the recovery contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5111 tests in 1633.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d4086a1b2fdd405abca7547ce9dbf99a89c1c878` (log SHA-256 `6ad28b7ff14e995f7b1c2e648cc041a380e1bd6ae8c06f45590bff426495fa45`); the tree at the guide's base differs from it only under `docs/`. Modules: none (prose only; the reading is the check).

#### Context

Since `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-1` a Review Cycle ends at a clean verification chain plus achieved closing outcomes and the protected terminal runs only on operator request, as `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md` and `references/goal-loop.md` now say. `references/outcome-measurement-recovery.md` still says "Draining the effect queue is evidence for a fresh independent terminal assessment, never a terminal SUCCESS verdict. Pass the same ordered outcome and accounting inputs to the protected terminal owner, which still assesses the original Goal criteria"; no test reads that sentence.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-03` — `python3 -c 'import pathlib as p; t=" ".join(p.Path("references/outcome-measurement-recovery.md").read_text().split()); print({"owed_terminal_after_drained_queue": "Draining the effect queue is evidence for a fresh independent terminal assessment" in t, "terminal_owner_still_assesses": "Pass the same ordered outcome and accounting inputs to the protected terminal owner" in t})'` (run from the repository root) — proxy: substring presence of the two stale sentences in whitespace-normalised text; negative control: the path replaced by `references/prototype-delivery-phase-machine.md` → {'owed_terminal_after_drained_queue': False, 'terminal_owner_still_assesses': False}

Value at emission: {'owed_terminal_after_drained_queue': True, 'terminal_owner_still_assesses': True}

#### What to do

1. In `references/outcome-measurement-recovery.md`, reword that paragraph so a queue drained by not-read recovery ends the cycle at its achieved closing outcomes and the terminal assessment runs only on the operator's request, matching the phase machine's recovery sentence.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it.

#### Scope
- Files: `references/outcome-measurement-recovery.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-03's reading prints `{'owed_terminal_after_drained_queue': False, 'terminal_owner_still_assesses': False}` at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The recovery admission, proof and cost rules in the same reference stay unchanged.

#### Test scenarios
- **Unit:** none; the reading is the check.
- **Integration:** none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Cycle end, verifier launch and report authorship repairs** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tools/implementation_authorship.py`, `references/implementation-report-authorship.md`, `tests/test_implementation_authorship.py`, `tests/test_tier_honouring.py` — complexity: XL — reasoning: high
- **Agent 2 — Workstream B: Receipt soundness and the recovery contract** — IMPL-5, IMPL-6 — files: `references/finding_guard.py`, `tools/round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_round_evidence.py`, `tests/test_finding_guard.py`, `references/outcome-measurement-recovery.md` — complexity: M — reasoning: standard
- Mixed bundle: Agent 1 resolves to `high`; IMPL-4 pays the uplift. Splitting it into a later standard agent would cost one more guide-execution-wave boundary, because `tests/test_wave_driver.py` is owned by IMPL-2.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 6 | XL | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md`
- Scope: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05`, `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-02`, `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-01`, `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046.md#IV-03`
- State: `planned`
- Evidence: `df8eb09baf8c8dbad06ff094dfd97e0c9cac61d5`; each reading re-run at that commit reproduces its value at emission or, for a repeated card, its current target
- Next: `/start-impl docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625-verify-report-20261013-1046-impl-guide-20261013-1121.md`
