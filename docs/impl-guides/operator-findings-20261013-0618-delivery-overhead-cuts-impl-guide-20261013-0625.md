# Implementation guide — cut the delivery overhead the toolkit defect cycle measured

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md`
**Generated:** 2026-10-13T06:25:00
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

A standalone delivery outside any Review Cycle: Mateusz approved all eight overhead cuts on 2026-10-13 and asked for one source report, one guide in two waves, native Claude writers and one protected verification. Every finding clears the `low` filter and becomes one card, numbered after its finding; none is proposed as `rejected`, `discharged` or `landed`. No subject was carded before (attempted cycles: 0; paperwork cycles: 0). Every card is `standard`: no earlier attempt failed, and each card conditions, composes or rewires an existing mechanism rather than rewriting an architecture.

Waves follow the approved plan with one move. Wave 1 carries IMPL-4 and IMPL-7, whose commands close wave 2 and launch the verifier, and IMPL-3, whose reuse the final verification reads. It also carries IMPL-1, which the plan listed in wave 2: `tests/test_wave_driver.py`, where the source report places IMPL-4's and IMPL-7's tests, imports `tools/round_close.py`, which IMPL-1 changes, so relation 1 puts IMPL-1 in Agent 1. In wave 2, IMPL-5 and IMPL-8 share Agent 3 because both change `references/implementation-report-authorship.md`; IMPL-5 stays inside `tools/implementation_authorship.py`, since wave 1 owns `tools/round_close.py`.

Context budget: `start-impl`'s invocation has 73 B of room under the 1.10 headroom floor and `conversion-review`'s 63 B, and `review-cycle/SKILL.md` and `start-impl/SKILL.md` sit 33 B and 51 B under the 48,000 B target, so no card grows `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `review-cycle/SKILL.md` or `references/review-lifecycle.md`; the integration writer re-records the context figures and `CLAUDE.md` once, at the final integration.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01` | `round_close.py resume` and `terminal` → `resume_machine`; IMPL-1, Agent 3 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-02` | every writer brief's transported worker protocol; IMPL-2, Agent 4 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-03` | `lifecycle_gate_dispatch.py --then-commit` and `round_evidence.py gate-reuse`, read by draft preflight and the verifier; IMPL-3, Agent 2 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` | `wave_driver.py close-round` and `launch-verify`, run by the orchestrator; IMPL-4, Agent 1 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05` | `round_close.py report-author` → `implementation_authorship.record_author`; IMPL-5, Agent 3 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-06` | the closing outcome report and the report reader gate; IMPL-6, Agent 5 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07` | `wave_driver.py close` and `close-round`; IMPL-7, Agent 1 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-08` | `wave_driver.py prepare` → `workflow_codex.stages` and `render_workflow`; IMPL-8, Agent 3 | OP-08 reading | Orchestrator integrator |

## Cards

### IMPL-1: A Review Cycle ends at a clean chain and achieved closing outcomes; the terminal reconciles only the cycle's own refs

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Round close commands and cycle end
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_goal_loop_contract.py`
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_close_outcome_resume` 64.9 s, `tests.test_goal_loop_contract` 68.3 s.

#### Context

`resume_machine` in `tools/round_close.py` refuses with `resume/outcome: replay does not reconcile the current canonical open set` whenever `finding_guard.py open` returns a ref outside the phase machine's own accounting (lines 5265–5267), and once outcomes drain its `next_action` reads `closing outcomes consumed; independent terminal assessment remains required` (line 5375); `tools/terminal_owner.py` reaches the same check through `resume_machine`. `render_progress` already derives the cycle's own refs with its local `in_cycle` predicate (lines 6520–6535): a ref whose report is one of the guide's source rows, or an `IV-`/`EFF-` ref whose report names this cycle as `Parent cycle`. The phase oracle already states that unrelated legacy refs "are reported, not adopted and not a success condition" (`## Terminal states` of `references/prototype-delivery-phase-machine.md`), while its `## Frozen v1 terminal attestation` makes the terminal ledger owed after `success`. `review-cycle/SKILL.md` ties `floor met` to the phase machine and carries a terminal-driver paragraph that repeats the phase machine's `### Public terminal-owner driver`; `references/goal-loop.md` lets the goal evaluator accept only the terminal marker. Measured: two open findings of an unrelated standalone repair (54 open against the cycle's 52) blocked a cycle whose 19 cards were verified and whose closing outcomes measured all effects achieved.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close_outcome_resume.CycleScopedReconcileTests.test_an_open_finding_outside_the_cycle_does_not_block_resume','tests.test_round_close_outcome_resume.CycleScopedReconcileTests.test_achieved_closing_outcomes_end_the_cycle_without_a_terminal']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/round_close.py`, move the `in_cycle` predicate out of `render_progress` into one shared helper both use, and make `resume_machine` reconcile only the cycle's own refs: the open-set comparison restricts both the canonical open set and the machine's accounting to refs that helper attributes to this cycle. An open ref outside the cycle is reported in the resume output, never refused; a missing or extra ref inside the cycle still refuses exactly as today.
2. After the last closing outcome — every original root accounted for, no EFF queued — make `resume_machine` report the cycle complete: `next_action` names completion and owes no terminal. `round_close.py terminal` stays available on operator request and reaches the same cycle-scoped reconcile.
3. In `review-cycle/SKILL.md`, state that the cycle ends at a clean verification chain plus achieved closing outcomes and that the protected terminal is an optional attestation run only when the operator asks for one; replace the terminal-driver paragraph with a one-line pointer to the phase machine's driver section, so the file ends smaller than at the wave base.
4. In `references/prototype-delivery-phase-machine.md`, make `## Frozen v1 terminal attestation` and the not-read-recovery sentence ("an empty queue still needs independent terminal assessment") describe an operator-requested ledger, not an owed one.
5. In `references/goal-loop.md`, let a goal run's evaluator accept the cycle's completion as `round_close.py resume` reports it; the terminal marker stays valid when an attestation was requested. Keep `tests/test_goal_loop_contract.py` in step.
6. Add the two tests OP-01 names to `tests/test_round_close_outcome_resume.py` (class `CycleScopedReconcileTests`).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] Over a finished cycle — clean chain, closing outcomes achieved — `resume` exits 0 and owes no terminal while an open finding outside the cycle exists; a missing ref inside the cycle's lineage still refuses.
- [ ] `review-cycle/SKILL.md` ends smaller than at the wave base and names the terminal as optional and operator-requested.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An `IV-`/`EFF-` ref whose report names this cycle as `Parent cycle` is the cycle's own; an IV emitted by another guide's verification is not.
- A requested terminal reconciles the same cycle-scoped set, so an unrelated open finding cannot block it either.

#### Test scenarios
- **Unit:** the shared helper attributes source-row refs and `Parent cycle` IV/EFF refs to the cycle and nothing else; `render_progress` output is unchanged.
- **Integration:** `resume` over a synthetic finished cycle with one unrelated open source finding exits 0 and reports completion; removing one in-cycle measurement still refuses.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-5, IMPL-8

### IMPL-2: A writer walks only a card whose Definition of Done names a probe

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-02`
**Severity/Priority:** high
**Workstream:** D — Writer card procedure
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_falsifiable_card_contract` 17.8 s.

#### Context

Step 9 of `## HOW TO IMPLEMENT A CARD` in `references/worker-execution-protocol.md` ("Walk every point of both card lists, and measure the walk", line 298) binds every edge and scenario bullet of every card; every writer brief transports that protocol verbatim. The report template's `## Card walk` block in `start-impl/SKILL.md` (lines 562–576) repeats its mechanics, and `MandatoryCardWalkTests` in `tests/test_falsifiable_card_contract.py` requires the step to stay unconditional. The sibling rule is already conditional: "Each probe-naming DoD bullet owns one `## Probe results` row or a stated no-probe reason." A `## Card walk` table with its header and no rows is already a valid report section. Measured: 27% of writer minutes fell after the last product edit; the protected verifier runs 6–9 probes and falsifiability samples of its own.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_falsifiable_card_contract.ProbeConditionedWalkTests.test_the_walk_step_binds_only_a_card_whose_dod_names_a_probe','tests.test_falsifiable_card_contract.ProbeConditionedWalkTests.test_a_card_without_a_probe_owes_targeted_tests_and_its_reading']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `references/worker-execution-protocol.md`, condition step 9 on a Definition-of-Done bullet that names a probe (the word test `## Probe results` already uses): such a card walks its bullets as today; any other card runs its targeted tests, its own reading and the test modules its change reaches, leaves the `## Card walk` table empty, and leaves mutation and falsifiability measurement to the verifier. The file must end no larger than at the wave base.
2. In the report template's `## Card walk` block of `start-impl/SKILL.md`, say that rows exist only for a probe-naming card and that an empty table is the default; shorten the block where it restates the protocol's vocabulary, so the file ends smaller than at the wave base. Keep the table header byte-identical.
3. In `tests/test_falsifiable_card_contract.py`, replace `MandatoryCardWalkTests`' unconditional premise with the two tests OP-02 names (class `ProbeConditionedWalkTests`); a probe-naming card still owes its walk.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] The card procedure binds a walk only to a card whose DoD names a probe, and a probe-naming card still owes one walk row per bullet.
- [ ] `references/worker-execution-protocol.md` and `start-impl/SKILL.md` each end no larger than at the wave base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A DoD that names a probe only inside backticks (a module or sweep name) does not bind a walk, matching the `## Probe results` rule.
- A card with zero edge and scenario bullets keeps its empty table.

#### Test scenarios
- **Unit:** the protocol's step 9 carries the probe condition, and removing it makes the first new test fail.
- **Integration:** the report template's `## Card walk` header still matches the mandated columns the report readers derive from it.

#### Dependencies
- Blocked by: IMPL-4, IMPL-7
- Blocks: nothing

### IMPL-3: The verifier reuses the orchestrator's full gate across lifecycle commits the staged role gate made

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — Verifier full-gate reuse
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_evidence` 140.2 s, `tests.test_lifecycle_gate_dispatch` 47.6 s.

#### Context

`_full_gate_tree_reuse` in `tools/round_evidence.py` (lines 252–257) treats every changed path under `LIFECYCLE_ROOTS` (`docs/audits/`, `docs/impl-guides/`, `docs/plumbrule/`, `docs/cycle-state/`) as a gate input unless a committed `.plumbrule/full-gate-boundary.json` declares it unread, and this repository commits none because its whole-tree gate reads its lifecycle corpus. `tools/lifecycle_gate_dispatch.py --execute --then-commit` commits a lifecycle artifact only after every gate its staged plan selects exits 0, re-deriving the plan right before the commit, but the commit carries no record of that. The planner's role-to-gate map is `_ROLE_GATES` in `references/finding_guard.py`. Reading at HEAD: `gate-reuse --measured 506aaed2 --head 68a42145` exits 1, `"reusable": false`, for one decision-register row. Measured: 9 of 9 verifier reruns were green and identical to the orchestrator's run, about 30 min each.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-03` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.FullGateReuseTests.test_a_staged_role_gate_commit_keeps_its_lifecycle_paths_out_of_the_gate_inputs','tests.test_round_evidence.FullGateReuseTests.test_a_lifecycle_commit_without_a_staged_role_gate_receipt_stays_a_gate_input']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/lifecycle_gate_dispatch.py`, make `--execute --then-commit` append a receipt trailer to the commit message after every planned gate exits 0: a schema name, the ordered gate IDs it ran, and a SHA-256 over the canonical (path, change, blob, role) evidence of exactly the paths it commits. `--commit-index` runs no gate and writes no receipt.
2. In `tools/round_evidence.py`, let `_full_gate_tree_reuse` keep a changed lifecycle path out of the gate inputs only when every commit after the measured commit that touches it changes nothing outside `LIFECYCLE_ROOTS` and carries a receipt whose digest equals the one re-derived from that commit's own diff and blobs and whose gates include every gate each path's role selects. Any other case keeps today's reason; the boundary file keeps its meaning.
3. In `references/protected-delivery-evidence.md` `## Full-gate evidence`, state the receipt admission in at most 500 added bytes.
4. Add the two tests OP-03 names to `tests/test_round_evidence.py` (`FullGateReuseTests`), and a test in `tests/test_lifecycle_gate_dispatch.py` that a `--then-commit` commit carries the receipt while a `--commit-index` commit does not.

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`, `tools/round_evidence.py`, `references/protected-delivery-evidence.md`, `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `gate-reuse` over a measured commit whose only successor is a dispatcher-committed lifecycle report reads `"reusable": true`; a hand commit touching `docs/audits/`, a commit mixing a lifecycle path with code, and a receipt whose digest differs from the commit's own diff each keep the path a gate input.
- [ ] `references/protected-delivery-evidence.md` grows by at most 500 bytes.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A receipt naming fewer or other paths than its commit changes admits nothing.
- A merge commit or a commit without a parent in the range admits nothing.

#### Test scenarios
- **Unit:** the receipt digest is stable for the same evidence and changes with any path, blob or gate.
- **Integration:** in a temporary repository, a dispatcher-shaped commit of one lifecycle report after the measured commit is reusable; the same bytes committed without the receipt are not.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6, IMPL-8

### IMPL-4: Two commands close a round and launch its verifier, and each round starts from a handover file

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04`
**Severity/Priority:** high
**Workstream:** A — Round close commands
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 142.6 s.

#### Context

`wave_driver.py close` already runs `CLOSE_STEPS` — integrate, re-test, reclaim, context, install, commit, collect, gate, honouring, prepare-next — but around it the orchestrator still runs by hand: `wave_driver.py retain`; per writer worktree a pre-commit capture, the dispatcher's `--commit-index` commit and a capture (round_evidence `capture`); and, at the round's last wave, the official gate (round_evidence `gate-run` of `python3 tools/concurrent_test_run.py` and the quality block in a clean `git clone --shared` checkout) and each card's reading. No command assembles the verifier launch: round_evidence `capture` (owner `orchestrator:integration-final`, base = the last wave's integration base) and `collect` against the report HEAD, round_evidence `admitted-state --collected …` (merged collection) and `--probe`, the before-verifier readiness JSON (`admitted_head`, `collection`, `required_readings`), `tools/launch_preconditions.py`, `tools/protected_runtime_record.py --preflight` over the launch inventory, the launch-context JSON, `tools/context_packet.py protected-payload` and the dispatch-calls JSON exist only as orchestrator scripts. Worked examples, read-only: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-defect-cycle-20261009/records.noindex/terminal-repair-w1/` (retain, captures, writer commit, integrate passes, collect, wave gate, honouring) and `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-defect-cycle-20261009/verify-tr1/` (`build_context.py`, readiness, launch context, probe, preflight, payload, binding, dispatch calls). Measured: 5.2 h of glue on the critical path and about $345 of orchestrator cost, 81% cache reads of one session's growing context.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRoundTests.test_close_round_runs_its_steps_in_order_and_stops_at_the_first_failure','tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_writes_every_launch_input_and_the_dispatch_call']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. Add `close-round` to `tools/wave_driver.py`: retain the run's transcripts, take each writer worktree's pre-commit capture, commit its bytes in that worktree through the dispatcher's `--commit-index` with a generated message, capture it again, then run the existing `close` steps over those writer commits; with `--final`, also run the official whole-tree gate and quality block through round_evidence `gate-run` in a clean shared clone of the integrated head under the host gate lock, then each card's guide reading at that head into a required-readings JSON. Stop at the first non-zero step and name it; write every step's argv, exit status and output under `<run>/close-round/`; finish by writing `<run>/close-round/handover.md` naming the guide, wave, base, integrated head, every step result and the exact next command (the next wave's `prepare`, or `launch-verify`) for a fresh orchestrator session.
2. Add `launch-verify` to `tools/wave_driver.py`: from the guide, the report HEAD, the round's collections, a run nonce and the verifier's model and effort, run the integration-final capture, collect, merged collection, readiness, launch preconditions, admitted-state probe, inventory preflight, launch context, protected payload and dispatch calls in that order, stopping at the first non-zero step and naming it, and print the Workflow `agent()` arguments to launch with. The dispatch call carries no `agent` key, names the model by its family alias with an explicit effort, and its envelope's resolved model is the canonical ID.
3. In `start-impl/SKILL.md`, name `close-round` and `launch-verify` where the wave launch section names `close`, and the fresh orchestrator session per round started from that handover file; the file must end no larger than at the wave base.
4. Add the two tests OP-04 names to `tests/test_wave_driver.py`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] `close-round` over a synthetic run stops at its first failing step, names it, and writes `handover.md` naming the next command; `launch-verify` over a synthetic round writes the readiness, launch context, payload, binding and dispatch-calls files and prints the launch arguments.
- [ ] `start-impl/SKILL.md` ends no larger than at the wave base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `close-round` without `--final` runs no official gate and no readings.
- A dispatch call carrying an `agent` key, an inherited effort, or a canonical model ID in place of the alias is refused before it is written.

#### Test scenarios
- **Unit:** the ordered step lists of both commands, and the first-failure stop with the step named.
- **Integration:** `close-round` over a temporary repository and fake run directory writes its step outputs and handover file; `launch-verify` with stubbed step commands writes every launch input in order.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-6, IMPL-8

### IMPL-5: A one- or two-card report without a downgrade has one standard-tier author

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05`
**Severity/Priority:** medium
**Workstream:** C — Report authorship and delegated stages
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_implementation_authorship` 22.7 s.

#### Context

`_validate_author` in `tools/implementation_authorship.py` resolves the signer floor as `resolve_judgment_route(runtime, "standard", "promoted")` on both runtime branches (lines 362–368 and 401–418) — `claude-opus-5-5` at `xhigh` on Claude — and raises `REPORT_SIGNER_BELOW_FLOOR` below it, whatever the report holds; `card_outcomes` already reads a report's card outcomes, and the signer's decisions carry the exact card-outcome map. `references/implementation-report-authorship.md` states the floor. Measured: the drafter and signer cost 2.3 h and about $78 over the cycle; on small reports the signer found only format and transcription defects the staged readers also catch.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_implementation_authorship.SingleAuthorReportTests.test_a_small_report_without_a_downgrade_admits_one_standard_author','tests.test_implementation_authorship.SingleAuthorReportTests.test_a_downgraded_or_three_card_report_keeps_the_promoted_signer']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/implementation_authorship.py`, admit one author at the drafter's standard tier as both author and signer of a report whose attempted cards are one or two and whose outcomes are all `implemented`; derive that class from the signed report's own card-outcome map, never from a caller flag. A third card, or any `partial`, `failed` or `blocked` outcome, keeps `REPORT_SIGNER_BELOW_FLOOR` at `standard/promoted`. Keep the change inside this module: the round-close CLI takes its `report-route` and `report-author` role choices from `ROLES`, and wave 1 owns that CLI's module.
2. In `references/implementation-report-authorship.md`, state the class beside the signer floor.
3. Add the two tests OP-05 names to `tests/test_implementation_authorship.py` (class `SingleAuthorReportTests`).

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/implementation_authorship.py`, `references/implementation-report-authorship.md`, `tests/test_implementation_authorship.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A standard-tier signer record is admitted for a one- or two-card report whose outcomes are all `implemented`, and refused with `REPORT_SIGNER_BELOW_FLOOR` for a three-card report and for any `partial`, `failed` or `blocked` outcome.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A two-card report with one `implemented` and one `blocked` card keeps the promoted signer.
- The Codex runtime branch follows the same class rule.

#### Test scenarios
- **Unit:** the class predicate over card-outcome maps of one, two and three cards with each outcome.
- **Integration:** `record_author` admits a standard-tier signer for a clean one-card draft and refuses it for a downgraded one.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-6: A closing outcome reuses the verification's reading of an effect whose covering scope did not change

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-06`
**Severity/Priority:** medium
**Workstream:** E — Closing reading reuse
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_report_content_contract` 414.9 s (above the foreground bound: background it, then block once).

#### Context

`outcome-review/SKILL.md` (lines 139–144) reuses at closing only a scoped outcome report's `achieved` evidence, when no file in its cards' declared scope changed since the commit that report names. A verification report records its reading of a card's expected effect only as prose in a `## Card verification` Evidence cell, so a closing outcome re-measures every effect the verification has just read. Closing replay (`_replay_outcome_group` in `tools/round_close.py`) requires one `## Measurements` row per target finding and reads only the row's class, so a reused reading recorded as an `achieved` row needs no replay change. Closing and verification reports pass the report reader gate (`tests.test_report_content_contract`, `tests.test_report_content_contract_2`). `references/review-lifecycle.md` sits on every family's mandatory path with 63 B of room and is not changed. Measured: three closing outcomes cost 1.6 h and $60 for 51 of 51 refs achieved, 0 EFF.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-06` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_report_content_contract.ClosingReadingReuseTests.test_a_reused_verification_reading_with_unchanged_scope_is_admitted','tests.test_report_content_contract.ClosingReadingReuseTests.test_a_reused_verification_reading_after_a_scope_change_is_refused']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `impl-verify/SKILL.md`, add to the report template an `## Effect readings` table — Finding, Read how, Value now, Measured commit — with one row per Source finding of a verified card whose expected-effect reading the verifier ran, in at most 600 added bytes.
2. In `outcome-review/SKILL.md`, beside the closing reuse rule: at closing, carry such a row as an `achieved` `## Measurements` row whose Value-now cell cites `reused: <verification report> at <commit>`, when its value is the effect's target, its Read how equals the source row's, and `git diff --name-only <commit> HEAD` touches no file in the declared scope of any card covering that finding; measure every other finding fresh. At most 600 added bytes.
3. In `tests/test_report_content_contract.py`, add a staged report reader refusing a closing outcome report's reused row whose named verification row is absent or differs, or whose covering cards' declared scope changed since that commit, with the two tests OP-06 names (class `ClosingReadingReuseTests`).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A changed gate reader must stay green over every committed artifact, because a reddened reader blocks every staged role that runs it. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-06's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] The reader admits a reused row whose verification reading matches and whose covering scope is unchanged since its commit, and refuses one after a change to a covering card's declared scope file or with no matching verification row.
- [ ] `impl-verify/SKILL.md` and `outcome-review/SKILL.md` each grow by at most 600 bytes.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A finding covered by two cards is reusable only while neither card's declared scope changed.
- A verification reading whose value is not the effect's target is never reused.

#### Test scenarios
- **Unit:** the reuse predicate over synthetic verification and outcome tables.
- **Integration:** in a temporary repository, a committed verification report plus a closing draft reusing its row passes the reader; a later commit to a covering card's scope file makes the same draft fail.

#### Dependencies
- Blocked by: IMPL-3, IMPL-4, IMPL-7
- Blocks: nothing

### IMPL-7: A wave without a writer commit ends blocked before integration

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07`
**Severity/Priority:** medium
**Workstream:** A — Round close commands
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 142.6 s.

#### Context

`close` in `tools/wave_driver.py` defers its `integrate` step with `no --writer declared` when no writer commit exists, which fails the close as an undeclared omission rather than ending the wave; only the delegated Codex path stops on an empty delivery (`DELEGATED_NO_DELIVERY` in `_close_agent`). A measure-only card (`- Files: none`) legitimately commits nothing and keeps its capture. `start-impl/SKILL.md` lists `wave {N}: blocked — {exact reason}` as the only legal absence in the `**Wave gate exit status:**` field. Measured: round 3 spent about 1.5 h and $57.79 on a gate, report and verification of a tree no writer had changed.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.NoWriterCommitTests.test_a_wave_without_a_writer_commit_ends_blocked_before_integration','tests.test_wave_driver.NoWriterCommitTests.test_a_measure_only_card_does_not_block_its_wave']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/wave_driver.py`, make `close` and `close-round` end a wave whose writers produced no commit for any card that owns files as `wave N: blocked — no writer commit`, before integrate: run no later step, exit with a distinct non-zero status, and record that line in the step output. A measure-only card needs no commit.
2. In `start-impl/SKILL.md`, state that such a wave ends the round blocked with no gate, report or verification; the file must end no larger than at the wave base, together with IMPL-4's edit.
3. Add the two tests OP-07 names to `tests/test_wave_driver.py` (class `NoWriterCommitTests`).

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A wave whose file-owning writers committed nothing ends `blocked — no writer commit` before integrate, and a wave of one measure-only card still closes.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- One writer committed and another did not: the wave is not blocked by this rule; the existing per-writer checks apply.
- A writer declared lost keeps its existing bounded-shutdown handling.

#### Test scenarios
- **Unit:** the no-commit predicate over captures with and without produced entries and over measure-only cards.
- **Integration:** `close` over a fake run whose only writer committed nothing stops before integrate with the blocked line and runs no gate.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-6, IMPL-8

### IMPL-8: The delegated Codex pipeline has no reviewer, and its fix pass runs only after a failed re-measurement

**Source:** `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-08`
**Severity/Priority:** high
**Workstream:** C — Report authorship and delegated stages
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_workflow_codex` 177.6 s, `tests.test_wave_driver` 142.6 s, `tests.test_tier_honouring` 2.8 s, `tests.test_delegated_routing` 1.7 s.

#### Context

`STAGE_ROLES` in `tools/workflow_codex.py` is `("launcher", "integrator", "reviewer", "fix")` (line 43); `stages` (lines 528–655) gives integrator, reviewer and fix the higher of the task-class floor and the card's tier, so a standard card's three stages render `claude-opus-5-5` at `xhigh`, and `validate_stages` refuses anything else with `DELEGATED_WORKFLOW_STAGES: launcher, integrator, reviewer and one fix pass are required`. `stage_due` in `tools/delegated_routing.py` and `retain_workflow_records` in `tools/wave_driver.py` read the stage list generically. The delegated pipeline prose is `## Claude Workflow delegated pipeline` in `references/implementation-report-authorship.md`. The stages came from the operator's follow-up 4 of 2026-10-08 and were made canonical in `bd653ac6`; his 2026-10-13 decision supersedes it and applies D-01's routing — launcher on Haiku `low`, integrator and fix at the card's tier, every effort explicit. Measured: the wrapper cost 15.65 agent-hours and $600.43 around 4.31 h of Codex execution.

#### Reading at guide time

`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-08` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_workflow_codex.DelegatedStageTests.test_a_delegated_card_renders_no_reviewer_and_card_tier_integrator_and_fix','tests.test_workflow_codex.DelegatedStageTests.test_the_fix_stage_runs_only_after_a_failed_integrator_remeasurement']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `bd6e659e`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

#### What to do

1. In `tools/workflow_codex.py`, set `STAGE_ROLES` to launcher, integrator and fix. Render the launcher on `claude-haiku-5-5` at `low`, and the integrator and fix stages at the card's own resolved tier pair — the model and effort a native writer of that card gets — with every effort explicit; the integrator applies the executor's bytes and re-runs each card's tests and reading; the fix stage runs only when that re-measurement fails. Update `validate_stages` and its refusal text to the three stages.
2. In `tools/delegated_routing.py`, keep `stage_due` consistent with the shorter tuple and the conditional fix stage.
3. In `references/implementation-report-authorship.md`, replace the review and unconditional fix pass with the integrator's re-measurement and a fix pass only on its failure, naming `impl-verify` as the one review.
4. Add the two tests OP-08 names to `tests/test_workflow_codex.py` (class `DelegatedStageTests`), and update the four-stage expectations in `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py` and `tests/test_tier_honouring.py`.

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration, so recorded-figure failures in `tests.test_skill_behaviour` caused only by byte changes are expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/delegated_routing.py`, `references/implementation-report-authorship.md`, `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A prepared delegated standard card renders exactly launcher (`claude-haiku-5-5`, `low`), integrator and a conditional fix stage at the card's tier pair, each with an explicit effort, and no reviewer.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An integrator whose re-measurement passes ends the pipeline without a fix stage, and `stage_due` owes none.
- A launcher return that ends the pipeline early keeps its existing handling.

#### Test scenarios
- **Unit:** the rendered stage tuple for a standard and a high card; `validate_stages` refuses a reviewer stage.
- **Integration:** a rendered Workflow script runs the fix stage only after a failing integrator re-measurement.

#### Dependencies
- Blocked by: IMPL-1, IMPL-3, IMPL-4, IMPL-7
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Round close commands and cycle end** — IMPL-1, IMPL-4, IMPL-7 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `start-impl/SKILL.md`, `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py` — complexity: XL — reasoning: standard
- **Agent 2 — Workstream B: Verifier full-gate reuse** — IMPL-3 — files: `tools/lifecycle_gate_dispatch.py`, `tools/round_evidence.py`, `references/protected-delivery-evidence.md`, `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: a card's test reads a file it does not own — `tests/test_implementation_authorship.py` and `tests/test_wave_driver.py` import `tools/round_close.py`, `tests/test_workflow_codex.py`, `tests/test_delegated_routing.py` and `tests/test_report_content_contract.py` import `tools/wave_driver.py` and `tools/round_evidence.py`, and `tests/test_report_content_contract.py` imports `tools/lifecycle_gate_dispatch.py`, all of which wave 1 rewrites
- Relation forced by: dependency — wave 2 closes and its verifier launches through IMPL-4's commands, and IMPL-2 rewrites `start-impl/SKILL.md` after IMPL-4 and IMPL-7 change it
- **Agent 3 — Workstream C: Report authorship and delegated stages** — IMPL-5, IMPL-8 — files: `tools/implementation_authorship.py`, `references/implementation-report-authorship.md`, `tests/test_implementation_authorship.py`, `tools/workflow_codex.py`, `tools/delegated_routing.py`, `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py` — complexity: L — reasoning: standard
- **Agent 4 — Workstream D: Writer card procedure** — IMPL-2 — files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: Closing reading reuse** — IMPL-6 — files: `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `tests/test_report_content_contract.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | XL | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 3 | 4 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`; the fresh verification reuses that run only where IMPL-3's receipt admission holds, and reruns it otherwise.

## Handoff
- Source: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md`
- Scope: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-01`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-02`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-03`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-05`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-06`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07`, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-08`
- State: `planned`
- Evidence: `7e78c107f77313faba40a9dd5273d1cca70169fc`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md`
