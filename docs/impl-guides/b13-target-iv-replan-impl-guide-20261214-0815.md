# Implementation guide — B-13 target-IV replan: terminal budget replay, prepare budget guard, heavy-route census and the subtractive bound

**Toolkit version:** 16.12.88
**Source:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0735.md`
**Generated:** 2026-12-14 08:15:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261213-2205.md`
**Acceptance sweep:** none

## Triage notes

This is the direct target-IV replan the round-3 verification asks for. Every card of the first guide is verified cumulatively, so no same-guide repair remains. `python3 references/finding_guard.py open --root .` and `python3 tools/round_close.py resume --root . --guide <first guide> --verification <the 0735 report> --ledger <cycle ledger>` at the planning HEAD `d58085c82fedd6cd166058517132b845ccd2a3e4` both name the same four open target IVs: `open_target_ivs` holds them, with `spent_rounds` 3 of `round_bound` 5, `next_attempt` 4, `dirty` empty, and `next_action` asking for this replan. All four clear the `low` filter. IMPL-1 cards round-1 IV-03, IMPL-2 cards round-3 IV-01, IMPL-3 cards round-1 IV-02 and IMPL-4 cards round-1 IV-01. The package identity, round bound 5 and K=2 come unchanged from the Goal doc. Two rounds remain, so this plan closes every target in one attempt and keeps round 5 as a repair reserve.

- **Step 1.6 proposals, none confirmed.** Round-1 IV-01 declares `Reach: none` (trigger: `tools/skill_payload_budget.py` at the verified commit). Round-3 IV-01 declares `Reach: synthetic` (trigger: a malformed execution-budget file passed to `wave_driver.py prepare`). By default each would be proposed `rejected`, with its trigger as `Revisit when`. Round-1 IV-02 was delivered by the direct integration commit `0e623289884d6f8686e76f9b56f997b61536676c`. Its own command, re-run at `d58085c8`, printed nothing (exit 0), so it would be proposed `landed`. No operator confirmed any of the three, so no `## Finding decisions` row is written and each is carded, as a target-IV replan requires. The source's B-08 row binds round-1 IV-01 in any case.
- **Convergence: 0 attempted cycles for every subject.** Orchestration aggregate: in round 1 the guide named it only as an integration requirement and no card owned it (round-1 verification, `## Holistic audit`). Rounds 2 and 3 were selective repairs of first-guide IMPL-2 and IMPL-3. Both implementation reports list IV-01 as "not worked" under Warnings, so neither counts as an attempt. Heavy route: integration delivered it in round 2 and no card was written, so 0. Terminal amendments: untouched in rounds 2 and 3, so 0. Prepare budget guard: new in round 3, so 0. The worker read-denial subject (`ratified at attempted=5`) is no target here.
- **Paperwork gate.** Rounds 1–3 each changed tools and tests, so there are zero paperwork cycles.
- **Overlap with open findings outside this cycle.** IMPL-4 deletes `round_cards` and `_receipt_covered_start` (`docs/audits/pragmatic-review-report-v167.md#CR-12` recommends deleting both). It also deletes `_same_repository_lease` and `validate_spec_bytes` (`docs/audits/code-review-report-v13.md#CR-11` recommends deleting both). This guide neither cites nor closes those findings. They stay open in their own reports and become candidates for an operator `landed` row once the round lands. Some symbols are excluded on purpose:
  - `_collection_integration_heads` (the subject of open EFF-05's OP-37 reading).
  - `classify_worker_sandbox_eperm` (the OP-04 and B-12 OP-08 readings call it).
  - Readers that tests run as gates over live artifacts (`codex_grant_models`, `dod_reading_errors`, `rule_commit`, `finding_classes`, `falsifiability_zero_errors`, `prospective_replan_errors`, `card_errors`).
  - The `refusal_route` invariant API.
  - `emit_record` (a pinned producer call site).
  - The `review_perf_facts` vocabulary constants, which `_vocab` reads through `globals()`.
- **Test removals.** The only removals are five tests whose whole subject is code IMPL-4 deletes, which round-1 IV-01 orders removed. All five predate B-13 (checked against `39902b7b`), and no test any first-guide card added or changed is touched. Every other affected test is kept: it is retargeted to the owner it already exercised, or it receives the test-only helper that leaves production. The writer lists each removal with its deleted symbol, so the census differs from the baseline only by those listed removals (Goal guardrail, BC-8).
- **Related gap, not carded.** `wave_driver.py launch-outcome` replays the chain without budget amendments on its EFF path as well. No finding names it, and the pre-verify chain cell runs no `launch-outcome`. The planner reports it to the coordinator.
- **No corpus-sweep obligation.** No scoped path is a lifecycle document of a role a declared `corpus-sweep` reads.
- **No operator gate or decision.** Tiers: every card is `standard`. Each names its change, its files and a deterministic test per DoD bullet, and none repeats a `failed` or `partial` card (`high-tier-discipline`).
- **Baseline.** The round-3 independent verification's fresh full run at `bcbd171de21159d9129fbc69cd8e5029d45c37af` read 7,351 tests across 193 modules: exit 0, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`. Between it and the planning HEAD only lifecycle documents changed (`git diff --stat bcbd171d d58085c8`: the verification report and three cycle records). The seconds only size the run.

## Boundaries for every card

Use only `/Users/botmateusz/workspaces/claude/claude-skills-b13` on `claude/b13-simplification-unblockers-slots-and-cost-20261213`. Keep any admitted wave checkouts under its `.plumbrule/tmp.noindex/waves/`. Run repository Python as `tools/plumbrule-env python3 …`. Leave main, `./install.sh`, `version.txt`, `CHANGELOG.md`, pushes, tags and committed lifecycle evidence outside this work. No new skill, no cap or ceiling increase, no release act.

**Subtractive package.** Orchestration Python (`tools/**/*.py` + `references/**/*.py`) reads 4,377,719 B at the planning HEAD and must end below 4,364,861 B. IMPL-1 and IMPL-2 add a few hundred bytes, and IMPL-4 runs last in the same agent so its reading covers them.

**Skill bytes and context windows.** No card edits a `SKILL.md`; every skill stays at or under 47,500 B with zero payload warnings. No card edits a file on any family's mandatory path. `references/package-intake.md`, the one reference IMPL-1 extends, is on no family's path (the `CLAUDE.md` `## Gotchas` family one-liner prints `[]` for it). Do not edit `references/review-cycle-scheduling.md` or `references/prototype-delivery-phase-machine.md` (both are delivery-path files), so no context figure moves.

Each reading comes from its exact source row. Run the command from the toolkit root and record the actual output. Integration owns the combined measurements below. The critical-path record declares no running application.

## Cards

### IMPL-1: Carry committed budget amendments into the terminal owner's replay

**Source:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-03`
**Severity/Priority:** medium
**Workstream:** A — cycle replay and the subtractive bound
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,351 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `bcbd171de21159d9129fbc69cd8e5029d45c37af` in 433.0 s. Modules: unmeasured.

#### Context

`observe`, `resume` and `repair-preflight` replay a cycle under its committed budget amendments, but `tools/terminal_owner.py::_subject` calls `round_close.resume_machine` with none. A cycle that spent an operator-approved extra round therefore refuses at the terminal: `verification needs a Delivery round within its recorded bound and the current package bound`. For the same reason the B-13 pre-verify chain cell stops at `resume-cycle-complete` (`PRE_VERIFY_RESUMPTION_STEPS` and its comment in `tests/test_consumer_chain_e2e.py`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-03` — Read how: `python3 -c "import ast,inspect,sys;sys.path.insert(0,'.');from tools import terminal_owner as T;print('budget_amendments' in {k.arg for n in ast.walk(ast.parse(inspect.getsource(T._subject))) if isinstance(n,ast.Call) for k in n.keywords})"` — from the toolkit root; proxy: the name `budget_amendments` among the keyword arguments of every call inside `_subject`; negative control: a `_subject` whose only call is `run(root, "budget_amendments")` → not matched (`False`)

Value at emission: `False` at `42c58c3334a28d80a13e272f00162a5b25479562`; target: `True`

At the planning HEAD `d58085c82fedd6cd166058517132b845ccd2a3e4` the command exited 0 and printed `False`.

Reading subject: `tools/terminal_owner.py`.

#### What to do

1. Give the terminal owner context's `terminal_owner` spec an optional `budget_amendments` list: committed operator decision paths in approval order, the same paths `resume` takes as repeated `--budget-amendment`. In `tools/terminal_owner.py::_subject`, pass it to `round_close.resume_machine(budget_amendments=…)`, so the replay refuses an uncommitted, unreadable or lowering approval with `resume`'s own reason. An absent key means no amendment. A present key that is not a list of non-empty strings is refused by name before any replay. Add each amendment path to the owner's bound originals in `_source_paths`, so the fresh owner reads the bound it is judged against.
2. In `tools/terminal_recovery.py::_same_subject`, add `budget_amendments` to the fields a replacement context may not change.
3. Extend `references/package-intake.md`'s budget-amendment paragraph by one sentence: the same ordered paths go to the terminal owner context as `budget_amendments`.
4. Extend the B-13 pre-verify chain cell through `terminal`. Append `terminal` to `PRE_VERIFY_RESUMPTION_STEPS` and replace its "no `launch-outcome` or `terminal`" comment. Run the cell's terminal step with the cell's approval in the context, through an optional `budget_amendments` argument of `terminal_cell` in `tests/test_delivery_flow_e2e.py`. In `tests/test_consumer_chain_e2e.py`, update the matrix assertion that records `pre-verify-resumption` as the one cell ending before `terminal`. It now records no such cell.
5. Add unit tests in the `tests/test_terminal_owner*.py` modules and a recovery test in `tests/test_terminal_abort_recovery.py`.

Reuse: `round_close.resume_machine(budget_amendments=…)`, `_resume_budget`, `_budget_flags`, the summary's own `budget_amendments` key, `DeliveryFlowFixture.terminal_cell`, `PreVerifyResumptionCell`'s approval fixture. `rg 'budget_amendments' tools/terminal_owner.py tools/terminal_recovery.py` → none.

#### Scope

- Files: `tools/terminal_owner.py`, `tools/terminal_recovery.py`, `references/package-intake.md`, `tests/test_terminal_owner.py`, `tests/test_terminal_owner_2.py`, `tests/test_terminal_owner_3.py`, `tests/test_terminal_abort_recovery.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,inspect,sys;sys.path.insert(0,'.');from tools import terminal_owner as T;print('budget_amendments' in {k.arg for n in ast.walk(ast.parse(inspect.getsource(T._subject))) if isinstance(n,ast.Call) for k in n.keywords})"` prints `True`.
- [ ] judgment: On a fixture whose Goal bound 1 is raised to 2 by a committed approval, with round 2 verified clean and closed by its outcome, `_subject` with `budget_amendments` reaches the terminal state the replay owes (not refused, not `BOUND`). The same context without the key is refused with `verification needs a Delivery round within its recorded bound and the current package bound`.
- [ ] judgment: An uncommitted amendment path and a lowering amendment are each refused with the reason `resume` gives for the same inputs. A `budget_amendments` value that is not a list of non-empty strings is refused by name. A context without the key replays exactly as before, and every existing terminal-owner test passes unchanged.
- [ ] judgment: A recovery replacement whose `budget_amendments` differs from the aborted context's is refused before any launch.
- [ ] judgment: The `pre-verify-resumption` cell's steps end at `terminal` and the cell passes in both layouts (`LegacyPreVerifyResumptionTests` in the default layout and `NewPreVerifyResumptionTests` under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`). The matrix test records no cell ending before `terminal`. No `NO_CHAIN_SHAPE` entry is added, and no test reads a consumer repository.
- [ ] judgment: `python3 -m unittest tests.test_terminal_owner tests.test_terminal_owner_2 tests.test_terminal_owner_3 tests.test_terminal_abort_recovery tests.test_consumer_chain_e2e tests.test_consumer_chain_e2e_2 tests.test_delivery_flow_e2e` passes with no test removed.
- [ ] judgment: Integration confirms the published local block.

#### Edge cases

- Two amendments are replayed in approval order; the second raising the bound again admits the round the first alone would refuse.
- An amendment that names another Goal package is refused exactly as `resume` refuses it; the terminal owner adds no second validator of the decision text.
- The recorded `round_bound` in the terminal summary equals the effective bound `resume` prints for the same amendments.

#### Test scenarios

- **Unit:** `_subject` over the raised-bound fixture returns a non-`BOUND` machine with `budget_amendments`; dropping the key raises the bound refusal; a string value for the key raises the by-name refusal before `resume_machine` runs.
- **Integration:** The pre-verify chain cell runs `observe`, `resume`, the closing outcome and `terminal` with one committed approval in both layouts and the terminal call returns its goal handoff; the logged steps include `terminal`.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4

### IMPL-2: Read the resumed act only from an object execution budget

**Source:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0735.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — cycle replay and the subtractive bound
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,351 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `bcbd171de21159d9129fbc69cd8e5029d45c37af` in 433.0 s. Modules: unmeasured.

#### Context

Round 3 added `resumes = (execution_budget or {}).get("feedback")` to `prepare` in `tools/wave_driver.py`, ahead of any check that the budget is an object. Given a JSON list budget, `prepare` now raises an uncaught `AttributeError` (exit 1). At `d3b8872f` the same call reached the named `INNER_REDISPATCH: launch needs exact execution_budget {record, feedback, kind, cycle, dispatch}` refusal (exit 2). Neither run writes a reservation.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0735.md#IV-01` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;d=P.Path(tempfile.mkdtemp());b=d/'budget.json';b.write_text('[\"x\"]');h=S.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();r=S.run([sys.executable,'tools/wave_driver.py','prepare','docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md','1',h,'--root','.','--records-root',str(d/'records'),'--run-id','iv-read','--toolkit','.','--execution-budget',str(b),'--install-command','none','--json'],capture_output=True,text=True);print(r.returncode)"` — from the toolkit root

Value at emission: `1` at `bcbd171de21159d9129fbc69cd8e5029d45c37af` (control: the same command with `tools/wave_driver.py` taken from `d3b8872f703eebb9b5e4f93ec3df3d35e215b3e6` printed `2`); target: `2`

At the planning HEAD `d58085c82fedd6cd166058517132b845ccd2a3e4` the command exited 0 and printed `1`, and the worktree stayed clean.

Reading subject: `tools/wave_driver.py`.

#### What to do

1. In `tools/wave_driver.py` `prepare`, read `feedback` for `resumes` only when the execution budget is a `Mapping`, otherwise `None`. A non-object budget then reaches `inner_redispatch`'s existing named refusal. Leave the `resumed_act` admission and the `resumes` launch key unchanged for an object budget.
2. In `tests/test_wave_driver.py`, extend the prepare execution-budget refusal tests (beside `test_a_budget_scope_declare_refuses_leaves_no_reservation_commit`) with a JSON list, a string and a number budget.

Reuse: the `Mapping` import already in `tools/wave_driver.py`; the `isinstance(execution_budget, Mapping)` guard `_initial_target_iv_feedback`'s call site uses.

#### Scope

- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;d=P.Path(tempfile.mkdtemp());b=d/'budget.json';b.write_text('[\"x\"]');h=S.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();r=S.run([sys.executable,'tools/wave_driver.py','prepare','docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md','1',h,'--root','.','--records-root',str(d/'records'),'--run-id','iv-read','--toolkit','.','--execution-budget',str(b),'--install-command','none','--json'],capture_output=True,text=True);print(r.returncode)"` prints `2`.
- [ ] judgment: For a JSON list, a string and a number budget, `prepare` exits 2 with stderr naming `INNER_REDISPATCH: launch needs exact execution_budget`, and no reservation or run record is written under the records root.
- [ ] judgment: An object budget whose `feedback` is a committed pre-verify act still records `resumes`, and the first guide's IMPL-2 tests (`DispatchTests.test_a_resumed_first_attempt_is_not_the_stopped_one`, `FirstAttemptPreVerifyResumptionTests`) pass unchanged.
- [ ] judgment: `python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2 tests.test_attempt_identity` passes with no test removed.
- [ ] judgment: Integration confirms the published local block.

#### Edge cases

- An empty object `{}` is refused by the same named refusal (no `feedback` key), not by a `KeyError`.
- A `null` budget file keeps its current behaviour: `resumes` is `None` and the inner-redispatch reader decides.

#### Test scenarios

- **Unit:** `prepare` with each non-object budget returns exit 2 and the named refusal; the assertion fails if the guard is removed (the list case raises `AttributeError` again).
- **Integration:** The existing resumed-round e2e (`FirstAttemptPreVerifyResumptionTests`) still records `resumes` and closes under the default records root.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4

### IMPL-3: Pin the documented whole-tree route to the heavy slot class with a class census

**Source:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-02`
**Severity/Priority:** medium
**Workstream:** B — heavy gate route census
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,351 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `bcbd171de21159d9129fbc69cd8e5029d45c37af` in 433.0 s. Modules: unmeasured.

#### Context

Round 1's IMPL-3 classifies an unlisted wrapper `light`. At that point two live guidance lines started a whole-tree gate or sweep as `host_gate_lock.py run -- <argv>`, so two full gate blocks could overlap. The round-2 integration commit `0e623289884d6f8686e76f9b56f997b61536676c` added `--lock-class heavy` to both lines and described the slot pool in `CLAUDE.md`. The finding is class-form and holistic, so it stays open until a card's verification closes it. The class has no census, so nothing keeps the route from regressing.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-02` — Read how: `python3 -c "import subprocess;out=subprocess.run(['git','grep','-n','host_gate_lock.py run --','--',':!docs'],capture_output=True,text=True).stdout.splitlines();print(chr(10).join(l for l in out if '--lock-class heavy' not in l))"` — from the toolkit root; proxy: tracked lines outside `docs/` containing `host_gate_lock.py run --` and not `--lock-class heavy`; negative control: the line `python3 tools/host_gate_lock.py run --lock-class heavy -- ./check.sh` → not printed (filter returned False)

Value at emission: 2 instances: `references/critical-paths.md:142`, `references/full-measurements.md:264`; target: 0

At the planning HEAD `d58085c82fedd6cd166058517132b845ccd2a3e4` the command exited 0 and printed only a newline: 0 instances. At the pre-fix commit `765123eb433131f82e6c7a056a7bc6ee83631eb4` (the parent of `0e623289`) the same filter printed exactly the two emitted sites.

Reading subject: `references/full-measurements.md`.

#### What to do

1. Create `tests/test_host_gate_route_census.py`, a class census in the shape of `tests/test_gap_census.py`:
   - `class_history_sites(root)` reports `path:line` for each line, in files under `root` outside `docs/` and `.git/`, that holds the run-wrapper needle and lacks `--lock-class heavy`.
   - Build the needle from two string parts. The module must never contain the contiguous text the sweep greps for, or the sweep would count the census itself.
   - `CLASS_HISTORY_SEEDS` holds one row: commit `765123eb433131f82e6c7a056a7bc6ee83631eb4`, paths `references/critical-paths.md` and `references/full-measurements.md`, sites `references/critical-paths.md:142` and `references/full-measurements.md:264`.
   - Its tests assert that the live tree reports no site and that each seed reproduces its sites.
2. Do not edit the two instance files: both already read their target. Change one only if the census finds a site in it.
3. Record the class sweep in the implementation report's `## Class sweeps` with value `0` and new instances `none`.

Reuse: `tests/test_gap_census.py` (seed table, `class_history_sites`, historical-sites test) and `tests/class_history.py` `discover`/`seed_failures`. `rg 'lock-class heavy' tests/` → none.

#### Scope

- Files: `references/critical-paths.md`, `references/full-measurements.md`
- New files: `tests/test_host_gate_route_census.py`
- Dependencies: none added

`CLAUDE.md`, named in the finding's Location, is not an instance. Its slot-pool sentence already landed, and the integration owner alone may change it.

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess;out=subprocess.run(['git','grep','-n','host_gate_lock.py run --','--',':!docs'],capture_output=True,text=True).stdout.splitlines();print(chr(10).join(l for l in out if '--lock-class heavy' not in l))"` prints no instance line: 0 instances against the target 0, at the card's result and again at the integrated head.
- [ ] judgment: `python3 -m unittest tests.test_host_gate_route_census tests.test_class_history` passes. The census's live-tree test reports no site, and its seed reproduces both historical sites.
- [ ] judgment: Adding the unwrapped run-wrapper line to a copy of `references/full-measurements.md` makes `class_history_sites` report that `path:line`, and a line carrying `--lock-class heavy` is not reported.
- [ ] judgment: `references/critical-paths.md` and `references/full-measurements.md` are byte-unchanged unless the census found a site there, and the sweep's own output never lists the census module.
- [ ] judgment: Integration confirms the published local block.

#### Edge cases

- A line that names the wrapper with `--lock-class heavy` placed after `--` is still reported, because the class is the flag on the wrapper. The census mirrors the sweep's substring filter and records any difference as a finding, not a silent widening.
- A binary or undecodable file under `root` is skipped and does not abort the census.

#### Test scenarios

- **Unit:** `class_history_sites` over a temporary root holding one unwrapped line and one wrapped line returns exactly the unwrapped `path:line`.
- **Integration:** `tests/class_history.py` `seed_failures` on the declared seed row returns no failure at the live HEAD.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Remove dead and duplicated orchestration Python until the package ends below its base

**Source:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — cycle replay and the subtractive bound
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,351 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `bcbd171de21159d9129fbc69cd8e5029d45c37af` in 433.0 s. Modules: unmeasured.

#### Context

B-08 binds the whole package to net-reduced orchestration code. The aggregate read 4,364,861 B at the base, 4,372,723 B after round 1, 4,377,060 B after round 2 and 4,377,719 B after round 3. That is 12,858 B over the base, and IMPL-1 and IMPL-2 add a few hundred bytes more. No first-guide behaviour may go. The inventory below was derived at the planning HEAD from AST spans: every top-level and nested definition was checked against every tracked non-`docs/` text file (tests counted separately), and every candidate's test use was inspected. Its sizes are exact span bytes, including the separating blank lines. A dry run applied groups (a)–(d) to copies of the files, and every copy still parses. It measured 14,271 B in total: 10,166 B of definitions outside `references/finding_guard.py`, 4,144 B for that file's role-D2 surface and its three unused imports, and 9 B for the `_act_feedback` inline, less 48 B for `codex_wave`'s four call sites. That clears the 12,859 B overage plus IMPL-1 and IMPL-2 by about 1,100 B before group (e).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-01` — Read how: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');from tools import skill_payload_budget as S;print(S.measure_orchestration_code(Path('.')))"` — from the toolkit root

Value at emission: `4372723` at `42c58c3334a28d80a13e272f00162a5b25479562` (`4364861` at the base `39902b7bc900ede98266bd3a6af6df37f66ef06e`); target: below 4364861

At the planning HEAD `d58085c82fedd6cd166058517132b845ccd2a3e4` the command exited 0 and printed `4377719`.

Reading subject: `tools/wave_driver.py`, `references/finding_guard.py`.

#### What to do

Run this card last in its agent, after IMPL-1 and IMPL-2, and read the aggregate over their bytes. Aim for at least 1,000 B of margin (≤ 4,363,861 B), so an integration repair cannot cross the bound. Before deleting a symbol, re-run `git grep -n -w <symbol> -- . ':!docs' ':!CHANGELOG.md'` and confirm the uses below. Keep any symbol that turns out to be live, name it in the report, and take the shortfall from group (e).

1. **(a) No caller and no test: delete outright (3,928 B).**
   - `tools/round_close.py`: `replay_closing_outcomes` (543), the constant `IMPL_GUIDE_NAME` (62). Also inline the B-13 accessor `_act_feedback` (252) at its three call sites as `act["feedback"]`.
   - `tools/protected_runtime_record.py`: `validate_direct_record` (484).
   - `tools/gate_depth.py`: `declared_members` (393), the constant `NODE_SUITE_GLOB` (61).
   - `tools/review_route_plan.py`: `_brief_metrics` (358).
   - `tools/workflow_codex.py`: `_record_cards` (312).
   - `tools/round_evidence.py`: `_gap_collection_integration_heads` (264).
   - `references/scratch_workspace.py`: the property `ScratchWorkspace.last_reset_duration_seconds` (173), and its now-unread attribute writes.
   - `tools/wave_driver.py`: `round_cards` (269) and `_receipt_covered_start` (379).
   - `tools/probe_runner.py`: `validate_spec_bytes` (226).
   - `tools/launch_preconditions.py`: `VERIFICATION_SANDBOX` (35) and `INTERFACE_LIMITATION` (68).
   - `tools/review_evidence.py`: `HEX_DIGEST` (43).
2. **(b) Dead code with its whole-subject test (5,903 B).** Remove each test named here with its symbol and list both in `## Deviations from plan`.
   - `references/finding_guard.py`: the role-D2 protected-Git surface left by the deleted role-D2 integration module (`CLAUDE.md` records that cutover). This is `_ROLE_D2_TRUSTED_GIT_EXECUTABLE`, `_RoleD2ProtectedGitBinding`, `_ROLE_D2_PROTECTED_GIT`, `_role_d2_trusted_git_executable`, `_role_d2_protected_git_environment`, `role_d2_protected_git_context`, the `protected` branch inside `_git` (its only setter is that context manager), the comment paragraph beginning "The protected role path", and the imports left unused: `contextvars`, `stat`, `contextmanager` (4,144 B measured by the dry run). Remove the test `test_role_protected_git_context_strips_ambient_routing` from `tests/test_finding_guard.py`, and drop the `tests/__init__.py` docstring sentence naming `_ROLE_D2_TRUSTED_GIT_EXECUTABLE`. Every ordinary `_git` call keeps `_HOST_GIT_CONFIG`, `_HOST_GIT_ENVIRONMENT`, `-C <root>`, the 60-second timeout and its three string returns.
   - `tools/wave_driver.py`: `same_attempt` (555). Remove the test `test_wave_driver_returns_the_owners_value` from `tests/test_attempt_identity.py`.
   - `tools/round_close.py`: `_implementation_attempt_reports` (300). Remove the test `test_supersession_needs_evidence_for_the_same_attempt` from `tests/test_round_close.py`, and drop its entry from `tests/test_attempt_identity_census.py`.
   - `references/review-cycle-phase-contract.py`: `IterationSnapshot.reject_entered_legacy` (326). Remove the test `test_newly_entered_legacy_ref_fires_scope_gate` from `tests/test_review_cycle_phase_contract.py`.
   - `references/scratch_workspace.py`: `_same_repository_lease` (578). Remove the test `test_same_repository_lease_keeps_only_this_repository` from `tests/test_scratch_workspace_contract.py`.
3. **(c) Wrappers and duplicates with retargeted tests (about 2,760 B; no test removed).**
   - `tools/wave_driver.py`: the five shims over `round_evidence`'s gap owner, `_collection_bases` (378), `_ordered_collection_bases` (469), `_integration_receipt_heads` (460), `_collection_expected_base` (415) and `_lifecycle_overlap` (197). Retarget the tests that call them, in `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py` and `tests/test_with_run_chain_e2e.py`, to the matching `round_evidence._gap_*` function, with the same arguments and asserted values. Only the raised class follows the owner (`RoundEvidenceError`). Drop the shims' rows from `tests/test_refusal_route_census.py`.
   - `tools/codex_wave.py`: its duplicate `_worktree_entries` (573) and `_is_patch_equivalent` (370) give way to `wave_driver`'s identical functions; the module already imports `wave_driver`. Point the `tests/test_codex_wave.py` helper at them.
4. **(d) Test-only helpers moved into the one test module that calls them (1,621 B; every test and assertion kept).**
   - `invocation_interface_gate_open` (518) moves to `tests/test_review_cycle_phase_contract.py` and calls `CONTRACT._exact_ref`.
   - `dispatch_binding_status` (282) moves to `tests/test_protected_runtime_record.py`; drop its owner-exclusion entry in `tests/test_attempt_identity_census.py`.
   - `outcome_launch_plan` (151) moves to `tests/test_wave_driver_2.py` and reads `OUTCOME_LAUNCH_STEPS`.
   - `all_members` (233) moves to `tests/test_gate_depth.py`.
   - `is_ancestor` (156) and `is_clean` (104) move to `tests/test_launch_preconditions.py`.
   - `node_test_files` (177) moves to `tests/test_probe_runner.py` and calls `_test_files` with `is_node_test_path`.
5. **(e) Reserve, used only as far as the margin needs.** Compact the comments and docstrings that B-13 itself added: 9,285 B across 14 files, measured by intersecting each file's comment and docstring lines with the B-13 diff's added lines. Most of it sits in `tools/host_gate_lock.py` (2,857), `tools/round_close.py` (1,189), `tools/terminal_owner.py` (1,159), `references/review-cycle-phase-contract.py` (934), `tools/launch_preconditions.py` (717), `tools/global_gate_resumption.py` (691) and `tools/round_evidence.py` (611). Remove restatements of the code, the card or the report. Keep every "why" the code cannot say and every comment or docstring a test pins. Never touch code a reading or a test reads.
6. Record a per-symbol table (file, symbol, bytes, test action) and the measured total in the implementation report.

Reuse: `round_evidence._gap_collection_bases`, `_gap_ordered_collection_bases`, `_gap_integration_receipt_heads`, `_gap_collection_expected_base`, `_gap_lifecycle_overlap` (the owners the shims forward to); `wave_driver._worktree_entries`, `wave_driver._is_patch_equivalent`.

#### Scope

- Files: `references/finding_guard.py`, `references/review-cycle-phase-contract.py`, `references/scratch_workspace.py`, `tools/round_close.py`, `tools/protected_runtime_record.py`, `tools/gate_depth.py`, `tools/review_route_plan.py`, `tools/workflow_codex.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/probe_runner.py`, `tools/launch_preconditions.py`, `tools/review_evidence.py`, `tools/host_gate_lock.py`, `tools/terminal_owner.py`, `tools/global_gate_resumption.py`, `tests/__init__.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_attempt_identity.py`, `tests/test_attempt_identity_census.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_with_run_chain_e2e_2.py`, `tests/test_refusal_route_census.py`, `tests/test_codex_wave.py`, `tests/test_protected_runtime_record.py`, `tests/test_gate_depth.py`, `tests/test_launch_preconditions.py`, `tests/test_probe_runner.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');from tools import skill_payload_budget as S;print(S.measure_orchestration_code(Path('.')))"` prints an integer below `4364861` at the card's result, after IMPL-1 and IMPL-2. The integration owner reads it below `4364861` again at the integrated head.
- [ ] judgment: Each deleted symbol is absent from `tools/` and `references/`, and `git grep -n -w <symbol> -- . ':!docs' ':!CHANGELOG.md'` prints only the moved test helper or nothing. Every inventory row the writer kept is named with the live use that kept it.
- [ ] judgment: The test census differs from the 7,351-test baseline only by the listed removals in (b), each paired with its deleted symbol. No test that a first-guide card added or changed is removed or weakened. Retargeted and moved-helper tests keep every assertion value.
- [ ] judgment: Every first-guide card keeps its behaviour. The seven source readings of `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-01` to `#OP-07` print the targets the 0735 verification's `## Effect readings` and the first guide's DoD record: `True True`, `True True True True`, `True True True`, seven `True`, `True`, seven `True`, seven `True`. The B-12 `#OP-08` row keeps its recorded baseline `True False True True True`.
- [ ] judgment: `python3 -m unittest tests.test_finding_guard tests.test_finding_guard_2 tests.test_attempt_identity tests.test_attempt_identity_census tests.test_round_close tests.test_round_close_2 tests.test_review_cycle_phase_contract tests.test_scratch_workspace_contract tests.test_wave_driver_2 tests.test_wave_driver_routes tests.test_with_run_chain_e2e tests.test_refusal_route_census tests.test_codex_wave tests.test_protected_runtime_record tests.test_gate_depth tests.test_launch_preconditions tests.test_probe_runner tests.test_host_gate_lock tests.test_global_gate_resumption tests.test_terminal_owner` passes.
- [ ] judgment: Integration confirms the published local block: every coverage floor, `ruff format --check`, `ruff check` (no unused import left), `mypy` and `python3 tools/skill_payload_budget.py` with zero warnings.

#### Edge cases

- A symbol read through `globals()`, `getattr` with a computed name, or a string literal is never deleted. The `review_perf_facts` vocabulary constants are the measured example.
- A function a test runs as a gate over live artifacts is live even when no production module calls it, so it is outside the inventory.
- A retargeted shim test sees the same message text, because the shim re-raised the owner's detail and route unchanged. Only the exception class differs.
- Removing the role-D2 branch changes no ordinary `finding_guard.py` Git call: `test_finding_guard`'s hook, lazy-fetch and wedged-git tests pass unchanged.

#### Test scenarios

- **Unit:** For each moved helper, the receiving test module's assertions pass with the helper defined locally, and a production `import` of the old name fails (`AttributeError`).
- **Integration:** The full published block at the integrated head passes with the census arithmetic of the DoD, and the aggregate reading stays below `4364861`.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. The one wave stays inside this guide's initial `/start-impl` attempt and does not consume `delivery_round` on its own. That attempt's fresh verification completes delivery round 4. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- Relation forced by: records a measurement over another card's bytes — IMPL-4's reading sums every orchestration Python byte, including the bytes IMPL-1 adds to `tools/terminal_owner.py` and `tools/terminal_recovery.py` and IMPL-2 adds to `tools/wave_driver.py`, so IMPL-4 ends Agent 1's sequence: IMPL-2, then IMPL-1, then IMPL-4.
- Relation forced by: file ownership — IMPL-2 and IMPL-4 both change `tools/wave_driver.py`, and IMPL-1 and IMPL-4 both change `tools/terminal_owner.py`, so the three share Agent 1.
- Relation forced by: dependency — IMPL-4 is blocked by IMPL-1 and IMPL-2.
- Agent 2 owns disjoint paths. IMPL-3's sweep reads every tracked file outside `docs/`, but no sibling step writes a run-wrapper line, so it measures no sibling byte. Integration re-runs it at the integrated head.

- **Agent 1 — Workstream A: cycle replay and the subtractive bound** — IMPL-1, IMPL-2, IMPL-4 — files: `references/finding_guard.py`, `references/package-intake.md`, `references/review-cycle-phase-contract.py`, `references/scratch_workspace.py`, `tests/__init__.py`, `tests/test_attempt_identity.py`, `tests/test_attempt_identity_census.py`, `tests/test_codex_wave.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_gate_depth.py`, `tests/test_launch_preconditions.py`, `tests/test_probe_runner.py`, `tests/test_protected_runtime_record.py`, `tests/test_refusal_route_census.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_terminal_abort_recovery.py`, `tests/test_terminal_owner.py`, `tests/test_terminal_owner_2.py`, `tests/test_terminal_owner_3.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_with_run_chain_e2e_2.py`, `tools/codex_wave.py`, `tools/gate_depth.py`, `tools/global_gate_resumption.py`, `tools/host_gate_lock.py`, `tools/launch_preconditions.py`, `tools/probe_runner.py`, `tools/protected_runtime_record.py`, `tools/review_evidence.py`, `tools/review_route_plan.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/terminal_owner.py`, `tools/terminal_recovery.py`, `tools/wave_driver.py`, `tools/workflow_codex.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: heavy gate route census** — IMPL-3 — files: `references/critical-paths.md`, `references/full-measurements.md`, `tests/test_host_gate_route_census.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b13` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The commands follow `references/gate-depth.md` and `CLAUDE.md`. Each writer runs its own source command, targeted tests and changed-file checks through `tools/writer_checks.py`. Reconcile all writer commits and receipts before the final close. Keep consent for any project-supplied command separate.

**Integration owner.** No card changes a mandatory-path file. `python3 tools/context_budget_rerecord.py check` must pass with no re-record, and only the integration owner may touch `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`. Require at the integrated head:
- all four target readings at target: `True`, `2`, IV-02's sweep printing no instance, and the aggregate below 4,364,861 B;
- the seven OP readings at their recorded targets;
- `python3 -m unittest tests.test_class_history`;
- the complete published local block with zero payload warnings.

Compare the test inventory with the 7,351-test baseline and reconcile every missing identity against IMPL-4's removal list. Retain the exact failing selector, path and reason for any necessary integration repair under the admitted repair procedure. Do not waive a failed check.

**Before every impl-verify dispatch.** On the exact HEAD after the implementation report and stage commits, capture all joined writers with `tools/protected_gate_evidence.py snapshot`. Run the entire published host block through `tools/round_evidence.py gate-run`, and seal its retained record and full log with `tools/protected_gate_evidence.py bind`. Attach the bound descriptor before protected admission and require ready. Repeat from snapshot after any HEAD change. Product checks leave verdict and report ownership with a fresh independent verifier.

## Handoff

- Source: `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0735.md`
- Scope: `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-01`, `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-02`, `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md#IV-03`, `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0735.md#IV-01`
- State: `planned`
- Evidence: `uncommitted` at the planning base `d58085c82fedd6cd166058517132b845ccd2a3e4`. All four source commands were re-run there: `4377719`, IV-02's sweep printed no instance, `False`, `1`.
- Next: `/start-impl docs/impl-guides/b13-target-iv-replan-impl-guide-20261214-0815.md`
