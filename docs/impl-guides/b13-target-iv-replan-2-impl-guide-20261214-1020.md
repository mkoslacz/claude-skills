# Implementation guide — B-13 target-IV replan 2: budget approvals at every chain replay and the heavy-route census's wrapper flags

**Toolkit version:** 16.12.88
**Source:** `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md`
**Generated:** 2026-12-14 10:20:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261213-2205.md`
**Acceptance sweep:** none

## Triage notes

This is the direct target-IV replan the round-4 verification asks for. `python3 tools/round_close.py resume --root . --guide docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815.md --verification docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md --ledger <cycle ledger>` at the planning HEAD `78b3196710de1f301d28bdc36bf30402e1614c4e` reads `open_target_ivs` = that report's `#IV-01` and `#IV-02`, `spent_rounds` 4 of `round_bound` 5, `next_attempt` 5, `dirty` empty, `budget_amendments` empty, and asks for this replan. Both IVs clear the `low` filter. IMPL-1 cards IV-01 and IMPL-2 cards IV-02. Round 5 is the last round of the bound: no repair round follows, so each card closes its whole IV in one attempt.

- **Step 1.6 proposal, not confirmed.** IV-02 declares `Reach: synthetic` (trigger: a guidance line that places `--lock-class heavy` after the ` -- ` separator), so it would be proposed `rejected` with that trigger as `Revisit when`. No operator confirmed it, so no `## Finding decisions` row is written and it is carded, as a target-IV replan requires. IV-01 declares `Reach: reachable`.
- **Convergence (Step 1.7): attempted count 0, gate not fired.** Subject: committed budget approvals reach every chain replay.
  - B-12 round 1: `docs/impl-guides/b12-impl-guide-20261213-1012.md#IMPL-3` (`--budget-amendment` on `resume` and `observe`) recorded `partial` in `…-verify-report-20261213-1211.md`, attempted, count 1.
  - B-12 round 2: the same card recorded `verified` in `…-verify-report-20261213-1453.md`, closing B-12 `#OP-03`. Converged, count cleared to 0.
  - B-13 round 1: the first guide's `#IMPL-1` (`--budget-amendment` on `repair-preflight`) recorded `verified` in `…-verify-report-20261214-0311.md`, closing `#OP-01`. Converged. That report emitted round-1 IV-03 (terminal owner).
  - B-13 round 4: `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815.md#IMPL-1` (terminal owner) recorded `verified` in `…-verify-report-20261214-0945.md`, closing round-1 IV-03. Converged. That report emitted IV-01 (four more replays).
  - Since the last convergence no cycle attempted the subject without closing it, so neither arm fires. The subject has nonetheless grown one sibling after each of the last three converged cycles. IMPL-1 therefore closes the class itself: it threads the approvals into every replay entry point and pins the class with a census whose sweep is wider than IV-01's.
- **Paperwork gate (Step 1.8): 0 paperwork cycles.** Rounds 1–4 each changed tools and tests.
- **Overlap with open findings outside this cycle.** None. `docs/audits/pragmatic-review-report-v167.md#CR-12` and `docs/audits/code-review-report-v13.md#CR-11` stay open in their own reports, as the round-4 verification recorded.
- **No corpus-sweep obligation.** Neither card scopes a lifecycle document. IMPL-1 edits the guide-role gate reader `tests/test_runtime_execution_contract.py` and names it on its `**Gate reader:**` row.
- **No operator gate or decision.** Both cards are `standard` (`high-tier-discipline`): each names its change, its files and a deterministic test per DoD bullet, and neither repeats a `failed` or `partial` card.
- **Byte measurement (planning dry run).** Orchestration Python (`tools/**/*.py` + `references/**/*.py`) reads 4,363,724 B at the planning HEAD; the B-08 bound is below 4,364,861 B, leaving 1,137 B. IMPL-1 steps 1–6 were applied to a scratch copy of `tools/` and `references/` and formatted with `ruff format`. The copy measured +2,132 B: `tools/round_close.py` +585, `tools/wave_driver.py` +636, `tools/round_evidence.py` +438, `tools/codex_wave.py` +331, `tools/inner_redispatch.py` +142 after folding the identical exact-request check of `admit` and `reserved_at`. The `launch-outcome` parser's import was not yet counted. IMPL-1 therefore carries an offset step (step 9). The five modules it touches hold about 158 KB of comments and docstrings.
- **Baseline.** The round-4 independent verification's fresh full run at `6d283044292625596d32db881f31dc3f924d122b` read 7,355 tests across 194 modules: exit 0, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`. Between it and the planning HEAD only lifecycle records changed (`git diff --stat 6d283044 78b31967`: the verification report, the ledger row and snapshot, and the stage table). The seconds only size the run.

## Boundaries for every card

Use only `/Users/botmateusz/workspaces/claude/claude-skills-b13` on `claude/b13-simplification-unblockers-slots-and-cost-20261213`. Keep any admitted wave checkouts under its `.plumbrule/tmp.noindex/waves/`. Run repository Python as `tools/plumbrule-env python3 …`. Leave main, `./install.sh`, `version.txt`, `CHANGELOG.md`, pushes, tags and committed lifecycle evidence outside this work. No new skill, no cap or ceiling increase, no release act.

**Subtractive bound.** Orchestration Python must end below 4,364,861 B at the integrated head; IMPL-1 aims at or below 4,364,561 B so an integration repair cannot cross it. IMPL-2 changes only a test module.

**Skill bytes and context windows.** No card edits a `SKILL.md`; every skill stays at or under 47,500 B with zero payload warnings. No card edits a file on any family's mandatory path: the `CLAUDE.md` `## Gotchas` family one-liner prints `[]` for `references/package-intake.md` and `references/execution-cost-controls.md`, the two references IMPL-1 extends. Do not edit `references/review-cycle-scheduling.md`, `review-cycle/SKILL.md` or any other delivery-path file, so no context figure moves.

**No test removed.** Both cards only add tests or extend existing ones; the census at the integrated head is the 7,355-test baseline plus additions (Goal guardrail, BC-8).

Each reading comes from its exact source row. Run the command from the toolkit root and record the actual output. Integration owns the combined measurements below. The critical-path record declares no running application.

## Cards

### IMPL-1: Carry the operator's budget approvals into every chain replay

**Source:** `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — budget approvals at every chain replay
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,355 tests across 194 modules, `python3 tools/concurrent_test_run.py`, measured at `6d283044292625596d32db881f31dc3f924d122b` in 435.3 s. Modules: unmeasured.

#### Context

`observe`, `resume`, `repair-preflight` and the terminal owner replay a cycle under its committed budget approvals (`references/package-intake.md`). Every other chain replay still calls the phase oracle with none. The round-4 verification measured the consequence on round 4's raised-bound fixture: `_oracle_dispatch_reading` and the effect-pending replay of `launch-outcome` refuse `verification needs a Delivery round within its recorded bound and the current package bound` where the terminal owner, given the approval, reaches `success`.

The replays the planner found at the planning HEAD:
- `tools/round_close.py:6184` — `prospective_replan_errors`, run by the guide-role staged gate.
- `tools/round_evidence.py:3495` — `_oracle_dispatch_reading`, run by `prepare`, `round_evidence.py declare`/`plan-admission` and both `codex_wave` passes.
- `tools/round_evidence.py:3544` — `oracle_attempt_errors`' `repair_preflight` call, run by the final `close-round`. IV-01's sweep cannot see it, because it calls `repair_preflight`, not `resume_machine`.
- `tools/inner_redispatch.py:1610` — a target-IV replan's first-dispatch admission.
- `tools/wave_driver.py:9175` — the effect-pending replay of `launch-outcome --outcome-accounting`.
- `round_close.chain_closing_evidence`, which three of these call first, reads the chain at the Goal's raw `Round bound` field and returns no evidence when that read refuses, so an amended effect chain reaches its replay without its closing outcomes.

Each entry point already has an input channel the approvals can travel in: a CLI argument list, the execution-budget request both wave CLIs read, or the launch input `prepare` records for its close. The staged gate has no caller that can hand it anything. It is a test reader, so it reads the package's committed approvals itself, through `resume`'s own `_budget_amendment` reader.

#### Reading at guide time

`docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md#IV-01` — Read how: `python3 -c "import ast,pathlib as P;[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py'))+sorted(P.Path('references').glob('*.py')) for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.Call) and getattr(n.func,'attr',getattr(n.func,'id',''))=='resume_machine' and 'budget_amendments' not in {k.arg for k in n.keywords}]"` — from the toolkit root; proxy: `resume_machine` calls in `tools/*.py` and `references/*.py` whose keyword names lack `budget_amendments`; negative control: `tools/terminal_owner.py` `_subject`'s call, which passes `budget_amendments=amendments` → not printed

Value at emission: 4 instances: `tools/inner_redispatch.py:1610`, `tools/round_close.py:6184`, `tools/round_evidence.py:3495`, `tools/wave_driver.py:9175`; target: 0

At the planning HEAD `78b3196710de1f301d28bdc36bf30402e1614c4e` the command exited 0 and printed exactly those four lines.

Reading subject: `tools/round_close.py`, `tools/round_evidence.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`.

#### What to do

1. **One context-free replay in `tools/round_close.py`.**
   - `chain_closing_evidence` takes `budget_amendments` (default empty). It reads the Goal text and the bound through `_resume_budget(root, package, budget_amendments)` instead of the raw `Round bound` field.
   - Add `replay_chain(root, *, guide, verification, ledger, budget_amendments=())`. It is `chain_closing_evidence` followed by `resume_machine` with that evidence and the same approvals, and it returns `resume_machine`'s result.
   - `prospective_replan_errors` takes `budget_amendments` (default empty) and replays through `replay_chain`.
   - Reword `add_budget_amendment_argument`'s docstring so it names no closed list of commands.
2. **`tools/round_evidence.py`.**
   - `_oracle_dispatch_reading` takes the approvals and replays through `round_close.replay_chain`.
   - `repair_dispatch_context` takes `budget_amendments` (default empty) and hands it to `_oracle_dispatch_reading` in its no-context branch. With an attempt context, the context's own recorded `budget_amendments` keep governing, as now.
   - `oracle_attempt_errors` takes `budget_amendments` and passes it to `repair_preflight`.
   - `declare` takes `budget_amendments` and passes it to its `repair_dispatch_context` call.
   - The `declare` and `plan-admission` subcommands declare `--budget-amendment` through `add_budget_amendment_argument` and pass `args.budget_amendment` to those calls.
3. **The execution-budget request, `tools/inner_redispatch.py`.**
   - The request admits one optional field, `budget_amendments`: the committed approval paths in approval order. Admit it in `admit`'s and `reserved_at`'s exact-field check (fold their identical block into one helper) and in the prepared-calls check (`REQUEST_FIELDS | {"abandons"}`).
   - Add one reader, `budget_amendments(request) -> list[str]`. It returns `[]` for a non-object request or an absent field. It refuses any other value than a list of non-empty strings with `INNER_REDISPATCH: budget_amendments must be a list of non-empty strings`, before any replay or reservation write.
   - The target-IV replan's first-pass admission replays through `round_close.replay_chain` with `budget_amendments(request)`.
4. **`tools/wave_driver.py` `prepare` and `close-round`.**
   - Read `approvals = inner_redispatch.budget_amendments(execution_budget)` once, after `_initial_target_iv_feedback` and before the first `round_evidence.repair_dispatch_context` call, and pass it there.
   - Append one `--budget-amendment <path>` pair per approval to the `round_evidence.py declare` subprocess's arguments.
   - Record `"budget_amendments": approvals` in the launch input when non-empty, beside `resumes`.
   - `close-round --final` passes that recorded list (absent: empty) to `round_evidence.oracle_attempt_errors`.
5. **`tools/wave_driver.py` `launch-outcome`.**
   - Its parser declares `--budget-amendment` through `round_close.add_budget_amendment_argument`, and `OutcomeLaunchInputs` gains `budget_amendments: tuple[str, ...] = ()`.
   - `main` maps the argument.
   - `_validate_outcome_observation` takes the approvals and passes them to its effect-pending `round_close.resume_machine` call.
6. **`tools/codex_wave.py`.**
   - `_repair_wave_guide` takes the execution budget and passes `inner_redispatch.budget_amendments(...)` of it to `repair_dispatch_context`. `prepare_wave` and `execute_wave` supply their `execution_budget`; `close_wave` and `close_integration` keep `recheck_readers=False` and pass nothing.
   - `prepare_wave`'s `round_evidence.declare` call passes the same approvals.
7. **The staged gate.** In `tests/test_runtime_execution_contract.py`, add `committed_budget_approvals(root, guide) -> list[str]` and make `test_every_staged_replan_guide_passes_resumes_own_admission` pass its result to `prospective_replan_errors`:
   - the candidates are the tracked files under the approval paths `_budget_amendment` admits (`docs/audits/operator-decisions-*.md`, `docs/cycle-state/*decisions*.md`, in either artifact layout);
   - each candidate is read with `round_close._budget_amendment` against the staged guide's package (`_resume_package_tuple`) at bound 0 and the minimum stall window, and one the reader refuses is skipped;
   - the kept candidates are returned ordered by their returned bound.
8. **Docs and census.**
   - `references/package-intake.md`: extend the sentence after "terminal owner context as `budget_amendments`" so that the same ordered paths go to `wave_driver.py launch-outcome`, `round_evidence.py declare` and `plan-admission` as `--budget-amendment`, and to each wave CLI's `--execution-budget` request as `budget_amendments`.
   - `references/execution-cost-controls.md`: document the optional `budget_amendments` request field beside `abandons`.
   - Create `tests/test_budget_replay_census.py` in the shape of `tests/test_host_gate_route_census.py`:
     - `class_history_sites(root)` reads `path:line` of every call in `tools/*.py` and `references/*.py` under `root` whose callee name (`func.attr` or `func.id`) is `resume_machine`, `replay_chain` or `repair_preflight` and whose keywords lack `budget_amendments`.
     - `CLASS_HISTORY_SEEDS` holds one row: commit `6d283044292625596d32db881f31dc3f924d122b`, paths `tools/inner_redispatch.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, sites `tools/inner_redispatch.py:1610`, `tools/round_close.py:6184`, `tools/round_evidence.py:3495`, `tools/round_evidence.py:3544`, `tools/wave_driver.py:9175`.
     - Its tests assert that the live tree reports no site and that the seed reproduces its five sites.
   - Update `tests/test_refusal_route_census.py` (per-function refusal counts) and, only if their own tests require it, `tests/refusal_routes_inner_redispatch.py`, `tests/refusal_routes_round_close.py` and `tests/test_attempt_identity_census.py`, for the functions this card adds or changes.
9. **Offset, last.** After steps 1–8, read the aggregate. Remove at least the measured excess over 4,364,561 B (the planning dry run implies about 1,360 B) from restating comments and docstrings in the five tool modules this card changes. Keep every "why" the code cannot say. Keep every comment or docstring a test pins, `__doc__` text an argparse description reads, and any code a reading or test reads. Run each touched module's tests after its compaction. Record a per-file table (file, bytes removed, what kind) and the final aggregate in the implementation report.

Reuse: `round_close._resume_budget`, `_budget_amendment`, `add_budget_amendment_argument`, `chain_closing_evidence`, `_resume_package_tuple`; `tests/test_host_gate_route_census.py` and `tests/class_history.py` for the census; the raised-bound fixture of `TerminalOwnerBudgetAmendmentTests` (`tests/test_terminal_owner_2.py`: `base.CleanClosingFixture`, `record`, `approve`, `round_tests.budget_decision`); `ReplanAdmissionFixture` and `RecardReplanCell` in `tests/test_replan_admission_e2e.py`; `DeliveryFlowFixture.launch_outcome` and `terminal_cell(..., budget_amendments=…)` in `tests/test_delivery_flow_e2e.py`. `rg 'def replay_chain|def budget_amendments' tools/` → none.

#### Scope

- Files: `tools/round_close.py`, `tools/round_evidence.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `references/package-intake.md`, `references/execution-cost-controls.md`, `tests/test_runtime_execution_contract.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_2.py`, `tests/test_round_evidence.py`, `tests/test_inner_redispatch.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_codex_wave.py`, `tests/test_replan_admission_e2e.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_terminal_owner_2.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_inner_redispatch.py`, `tests/refusal_routes_round_close.py`, `tests/test_attempt_identity_census.py`
- New files: `tests/test_budget_replay_census.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib as P;[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py'))+sorted(P.Path('references').glob('*.py')) for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.Call) and getattr(n.func,'attr',getattr(n.func,'id',''))=='resume_machine' and 'budget_amendments' not in {k.arg for k in n.keywords}]"` prints no line (0 instances against the target 0), at the card's result and again at the integrated head.
- [ ] reading: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');from tools import skill_payload_budget as S;print(S.measure_orchestration_code(Path('.')))"` prints an integer at or below `4364561` at the card's result. The integration owner reads it below `4364861` at the integrated head.
- [ ] judgment: `python3 -m unittest tests.test_budget_replay_census tests.test_class_history` passes. The census reports no site on the live tree, its seed reproduces exactly the five seeded sites, and a copy of `tools/round_evidence.py` with one `repair_preflight(root, guide, verification, ledger, None, [])` call appended makes it report that `path:line`.
- [ ] judgment: On round 4's raised-bound fixture (the `TerminalOwnerBudgetAmendmentTests` setup: Goal bound 1, a clean verification recording `1 of 2`, committed closing outcomes, one committed approval at `docs/audits/operator-decisions-budget.md` raising the bound to 2), `round_close.replay_chain` with the approval returns phase `verify clean`, `round_bound` 2 and `spent_rounds` 1. These are the values `chain_closing_evidence` followed by `resume_machine` with the same approval returned at the planning HEAD. Without the approval it raises the bound refusal. A lowering approval (`New round bound` 1) raises `budget amendment '<path>': New round bound must be an integer greater than 1`; a foreign-package and an uncommitted approval each raise exactly the message `resume_machine` raises for it.
- [ ] judgment: On the same fixture, `round_evidence._oracle_dispatch_reading` with the approval and an empty card set returns without raising. Without the approval it raises `RoundEvidenceError` whose text begins with `ORACLE_DISPATCH_REFUSAL` and contains the bound refusal (measured at the planning HEAD). The effect-pending replay `_validate_outcome_observation` makes, `resume_machine(..., outcomes=[], outcome_accounting=<None or an empty outcome-entering-ref-accounting-v1 object>, _effect_pending_only=True)`, raises the bound refusal without the approval and returns phase `verify clean` with `round_bound` 2 with it (both measured at the planning HEAD by calling `resume_machine` directly).
- [ ] judgment: With the downstream replay patched, each threaded entry hands it exactly the ordered approvals its input names. The entries are: `repair_dispatch_context` with no context; `declare`; the `declare` and `plan-admission` CLIs (two paths in order); `oracle_attempt_errors`; `prepare`'s in-process call and its `round_evidence.py declare` argv (one `--budget-amendment` pair per path, in order); `prepare`'s launch input; `close-round --final`'s `oracle_attempt_errors` call; `launch-outcome --budget-amendment` through `_validate_outcome_observation`; `codex_wave.prepare_wave` and `execute_wave`; and `inner_redispatch.admit`'s first-pass replay. A run with no approvals hands each an empty sequence.
- [ ] judgment: An execution budget whose `budget_amendments` is a string, `[""]`, `[1]` or an object makes `prepare` exit 2 with stderr naming `INNER_REDISPATCH: budget_amendments must be a list of non-empty strings`, with no replay call and no run or reservation written. A request with any other unknown field is still refused with `INNER_REDISPATCH: launch needs exact execution_budget`. `NativeWriterWorktreeProvisioningTests.test_a_non_object_execution_budget_is_refused_by_name_and_reserves_nothing` passes unchanged.
- [ ] judgment: An amended variant of the re-card replan cell in `tests/test_replan_admission_e2e.py` passes in both layouts (legacy and new). It lowers the Goal and plan bound below the dirty verification's recorded bound and commits one approval. With the approval:
  - `resume --budget-amendment` refuses with the same re-card oracle refusal as the unamended cell;
  - `committed_budget_approvals` returns exactly `[approval]` for the staged replan guide, and `prospective_replan_errors(..., budget_amendments=[approval])` returns that re-card refusal;
  - `prepare` with the field in its execution budget exits 2 with `ORACLE_DISPATCH_REFUSAL` followed by that re-card refusal, and writes no run.

  Without the approval, `resume`, `prospective_replan_errors` and `prepare` refuse with the bound refusal instead.
- [ ] judgment: The `pre-verify-resumption` cell runs `launch-outcome` with `--budget-amendment` before its outcome publication, and `PRE_VERIFY_RESUMPTION_STEPS` equals `THROUGH_TERMINAL`. `LegacyPreVerifyResumptionTests` passes in the default layout and `NewPreVerifyResumptionTests` under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`. `ChainCensusTests` passes, no `NO_CHAIN_SHAPE` entry is added, and no test reads a consumer repository.
- [ ] judgment: Unamended behaviour is unchanged, and no test is removed. The seven first-guide readings of `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-01` to `#OP-07` print `True True`, `True True True True`, `True True True`, seven `True`, `True`, seven `True`, seven `True`. The B-12 `#OP-08` row prints `True False True True True`. Round 4's four readings keep their targets.
- [ ] judgment: `python3 -m unittest tests.test_budget_replay_census tests.test_round_close_effect_branch tests.test_round_close_2 tests.test_round_evidence tests.test_inner_redispatch tests.test_wave_driver tests.test_wave_driver_2 tests.test_codex_wave tests.test_replan_admission_e2e tests.test_consumer_chain_e2e tests.test_delivery_flow_e2e tests.test_terminal_owner_2 tests.test_refusal_route_census tests.test_attempt_identity_census tests.test_runtime_execution_contract tests.test_class_history` passes.
- [ ] judgment: Integration confirms the published local block: every coverage floor, `ruff format --check`, `ruff check`, `mypy` and `python3 tools/skill_payload_budget.py` with zero warnings.

#### Edge cases

- `budget_amendments` given to `repair_dispatch_context` together with an attempt context is not read: the context's own recorded list decides that branch, and the existing context-equality refusal still fires on a stale context.
- An empty approval list replays exactly as today: every existing test of `prospective_replan_errors`, `_oracle_dispatch_reading`, `oracle_attempt_errors`, `declare`, `prepare`, `admit` and `launch-outcome` passes unchanged.
- `chain_closing_evidence` under an approval `_resume_budget` refuses returns no evidence, and the replay that follows refuses with `resume`'s own reason. No second validator exists.
- The staged gate skips a committed decision file the reader refuses (another package, `Status` other than `approved`, a decision register with no single `Status` field). Two approvals naming the same new bound are both passed, so the replay refuses `must be an integer greater than`, as `resume` refuses the same pair.
- `launch-outcome` without `--outcome-accounting` replays nothing, so `--budget-amendment` there changes no refusal.
- Census supported shapes: `resume_machine(…)`, `round_close.resume_machine(…)`, `replay_chain(…)`, `round_close.replay_chain(…)`, `repair_preflight(…)` and `round_evidence.repair_preflight(…)` with or without the keyword. Out of scope: a call through an alias, `getattr` or `functools.partial`. A call whose approvals travel only inside `**kwargs` is reported (fail closed). Each listed shape has one reported and one not-reported case in the census tests.

#### Test scenarios

- **Unit:** For each threaded entry, a patched replay records the `budget_amendments` it received; deleting the keyword at that entry makes its test fail with the empty sequence. `budget_amendments(request)` returns `[]` for `None`, a list budget and an object without the field, returns the list for a valid field, and refuses each malformed value by name.
- **Integration:** The amended re-card replan cell runs `resume`, the gate's approval derivation with `prospective_replan_errors`, and `prepare` with and without the approval in both layouts; the refusal text shows which approvals each one replayed under. The `pre-verify-resumption` chain cell runs `launch-outcome` under its approval and reaches `terminal`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Read the heavy-route census from the wrapper's own flags

**Source:** `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md#IV-02`
**Severity/Priority:** low
**Workstream:** B — heavy gate route census
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,355 tests across 194 modules, `python3 tools/concurrent_test_run.py`, measured at `6d283044292625596d32db881f31dc3f924d122b` in 435.3 s. Modules: unmeasured.

#### Context

`tests/test_host_gate_route_census.py::class_history_sites` reports a line that holds the run-wrapper needle and lacks the substring `--lock-class heavy`. A route whose `--lock-class heavy` follows the ` -- ` separator therefore passes the census. Yet the wrapper's `run` parser hands that flag to the gate argv, not to itself; the round-4 verification measured `host_gate_lock.classify_gate_command(['./gate.sh', '--lock-class', 'heavy'])` returning `light`. The census must read the wrapper's own flags as the wrapper's `run` parser does: its declared options (`--wait-seconds`, `--purpose`, `--lock-class`) up to the separator or the first other token.

#### Reading at guide time

`docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md#IV-02` — Read how: `python3 -c "import sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tests.test_host_gate_route_census import class_history_sites as S;d=P.Path(tempfile.mkdtemp());(d/'references').mkdir();(d/'references'/'route.md').write_text('python3 tools/host_gate_'+'lock.py run -- ./gate.sh --lock-class heavy'+chr(10));print(S(d))"` — from the toolkit root

Value at emission: `[]` at `6d283044292625596d32db881f31dc3f924d122b`; target: `['references/route.md:1']`

At the planning HEAD `78b3196710de1f301d28bdc36bf30402e1614c4e` the command exited 0 and printed `[]`.

Reading subject: `tests/test_host_gate_route_census.py`.

#### What to do

1. In `class_history_sites`, keep the run-wrapper needle (assembled at run time), `PRUNED` and the file walk. For each line holding the needle:
   - Take the whitespace-separated tokens after the first `host_gate_lock.py run`, each with surrounding backticks removed.
   - Walk them as the wrapper's `run` parser reads them. Each of `--wait-seconds`, `--purpose` and `--lock-class` consumes the next token as its value, or carries it after `=`. The walk stops at the `--` separator or at the first other token.
   - Report the line unless the walked `--lock-class` value is `heavy`.
2. Name the three options once in the module, with a comment that they mirror `runner.add_argument` in `tools/host_gate_lock.py` `main`.
3. Pin every supported shape below with one test case, beside the existing wrapped and unwrapped lines of `test_only_the_line_without_the_heavy_class_is_reported`, and keep the seed row and its two sites unchanged.

Reuse: the module's `RUN_WRAPPER`, `HEAVY_FLAG`, `PRUNED` and `CLASS_HISTORY_SEEDS`; `tests/class_history.py` `seed_failures`. `rg 'lock-class=' tests/test_host_gate_route_census.py` → none.

#### Scope

- Files: `tests/test_host_gate_route_census.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tests.test_host_gate_route_census import class_history_sites as S;d=P.Path(tempfile.mkdtemp());(d/'references').mkdir();(d/'references'/'route.md').write_text('python3 tools/host_gate_'+'lock.py run -- ./gate.sh --lock-class heavy'+chr(10));print(S(d))"` prints `['references/route.md:1']`.
- [ ] judgment: `python3 -m unittest tests.test_host_gate_route_census tests.test_class_history` passes. The live tree reports no site, and the seed at `765123eb433131f82e6c7a056a7bc6ee83631eb4` reproduces exactly `references/critical-paths.md:142` and `references/full-measurements.md:264`.
- [ ] judgment: Supported shapes, each a test case on a temporary root (the text after `host_gate_lock.py run`):
  - `--lock-class heavy -- ./x` is not reported.
  - `--lock-class=heavy -- ./x` is not reported.
  - `--wait-seconds 5 --lock-class heavy -- ./x` is not reported.
  - `--lock-class heavy --` followed by a closing backtick and prose (the shape of `references/critical-paths.md:142`) is not reported.
  - `--lock-class heavy ./x` (no separator) is not reported.
  - `-- ./x` is reported.
  - `-- ./x --lock-class heavy` is reported.
  - `--lock-class light -- ./x` is reported.
  - `--wait-seconds 5 ./x --lock-class heavy` is reported.

  Out of scope: an option value quoted with inner whitespace, which ends the walk early and is reported (fail closed); a route split across lines; a wrapper line without the needle, such as `run ./x` or `python3 -m` with any other spelling.
- [ ] judgment: The module still never contains the contiguous needle text, so IV-02's round-1 sweep (`git grep -n 'host_gate_lock.py run --' -- ':!docs'` filtered on `--lock-class heavy`) prints no instance at the card's result and at the integrated head.
- [ ] judgment: Integration confirms the published local block.

#### Edge cases

- A binary or undecodable file is still skipped without aborting the walk.
- A line holding the needle twice is read at its first occurrence. A second wrapper on the same line is out of scope and is reported only if the first is not heavy.

#### Test scenarios

- **Unit:** For each supported shape, `class_history_sites` over a temporary root holding only that line returns `[]` or `['references/route.md:1']` as listed; reverting to the substring filter makes the `-- ./x --lock-class heavy` case fail.
- **Integration:** `tests/class_history.py` `seed_failures` on the declared seed returns no failure at the live HEAD.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. The one wave stays inside this guide's initial `/start-impl` attempt and does not consume `delivery_round` on its own. That attempt's fresh verification completes delivery round 5, the last of the bound. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — none between the two agents. IMPL-1 owns five tool modules, two references and the tests listed in its Scope; IMPL-2 owns only `tests/test_host_gate_route_census.py`.
- IMPL-1's byte reading sums `tools/` and `references/` Python only, and IMPL-2 changes neither, so neither card records a measurement over the other's bytes. IMPL-2's live-tree test reads every tracked file outside `docs/`; no IMPL-1 step writes a run-wrapper line (`references/package-intake.md` and `references/execution-cost-controls.md` gain no route), so it measures no sibling byte. Integration re-runs it at the integrated head.
- `long-pole-first`: IMPL-1 is the larger workstream and starts in wave 1 beside IMPL-2.

- **Agent 1 — Workstream A: budget approvals at every chain replay** — IMPL-1 — files: `references/execution-cost-controls.md`, `references/package-intake.md`, `tests/refusal_routes_inner_redispatch.py`, `tests/refusal_routes_round_close.py`, `tests/test_attempt_identity_census.py`, `tests/test_budget_replay_census.py`, `tests/test_codex_wave.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_inner_redispatch.py`, `tests/test_refusal_route_census.py`, `tests/test_replan_admission_e2e.py`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_evidence.py`, `tests/test_runtime_execution_contract.py`, `tests/test_terminal_owner_2.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tools/codex_wave.py`, `tools/inner_redispatch.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: heavy gate route census** — IMPL-2 — files: `tests/test_host_gate_route_census.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b13` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The commands follow `references/gate-depth.md` and `CLAUDE.md`. Each writer runs its own source command, targeted tests and changed-file checks through `tools/writer_checks.py`. Reconcile all writer commits and receipts before the final close. Keep consent for any project-supplied command separate.

**Integration owner.** No card changes a mandatory-path file. `python3 tools/context_budget_rerecord.py check` must pass with no re-record, and only the integration owner may touch `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`. Require at the integrated head:
- IV-01's sweep printing no instance, IV-02's reading printing `['references/route.md:1']`, and the aggregate below 4,364,861 B;
- the seven OP readings at their recorded targets and round 4's four readings at theirs;
- `python3 -m unittest tests.test_class_history`;
- the complete published local block with zero payload warnings.

Compare the test inventory with the 7,355-test baseline: no identity may be missing. Retain the exact failing selector, path and reason for any necessary integration repair under the admitted repair procedure. Do not waive a failed check.

**Before every impl-verify dispatch.** On the exact HEAD after the implementation report and stage commits, capture all joined writers with `tools/protected_gate_evidence.py snapshot`. Run the entire published host block through `tools/round_evidence.py gate-run`, and seal its retained record and full log with `tools/protected_gate_evidence.py bind`. Attach the bound descriptor before protected admission and require ready. Repeat from snapshot after any HEAD change. Product checks leave verdict and report ownership with a fresh independent verifier.

## Handoff

- Source: `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md`
- Scope: `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md#IV-01`, `docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815-verify-report-20261214-0945.md#IV-02`
- State: `planned`
- Evidence: `uncommitted` at the planning base `78b3196710de1f301d28bdc36bf30402e1614c4e`. Both source commands were re-run there: IV-01's sweep printed its four emitted sites, IV-02's reading printed `[]`.
- Next: `/start-impl docs/impl-guides/b13-target-iv-replan-2-impl-guide-20261214-1020.md`
