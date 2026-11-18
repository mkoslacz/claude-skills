# Pragmatic Review — v92

## Review moment
- **Date:** 2026-11-18 06:29:52
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 99eddbdd688826bb9fbe63692c9849f48d44b8f4 — release: 16.12.17 — collect no longer counts an adopted path against its writer
- **Scope:** one consumer report under the standing G-162 route, from the Flutter NOP parity orchestrator on 16.12.17.
  - **Case:** guide `docs/impl-guides/operator-findings-20261117-1700-nop-account-management-impl-guide-20261117-1700.md` of `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102`, cycle `review-cycle-delivery-20261117-1700`, round 5, run `ac5-w1`. The round's only attempted card is `IMPL-11`, which belongs to wave 4's "Agent 6 — Workstream F: integration and live check (integration owner — the orchestrator itself)". The consumer's register D-05 forbids a launched agent for it. After the reservation `d6b02c15`, the orchestrator committed its evidence as `1225a641`. `close-round 4 ac5-w1 --final …` failed at `precommit-agent-6` with `cannot read native evidence`, and `--skip precommit-agent-6=…` was refused with `SKIP_STEP_UNKNOWN`.
  - **Code read:** `tools/wave_driver.py` `close_round`, `_close_round_step_rows`, `local_writers`, `close`, `no_writer_commit`, `launch_verify` and `target_gate_arguments`; `tools/round_evidence.py` `_capture_unadmitted`, `_unadmitted_writer_act`, `generate_round` and `collection_card_coverage`; `tools/report_preflight.py` `receiptless_cards`; `tools/inner_redispatch.py`'s `abandons` validation; `tools/report_kit.py` `generate`; `tools/tier_honouring.py` `read_plan`; `references/inline-repair.md`; `docs/specs/unadmitted-writer-recovery-20261103-1140.md`.
  - **Consumer, read only:** the `ac5-w1` run directory (`launch-input.json`, `close-round/steps.json`, `close-round/handover.md`, `close-round-4-run-1.json`, `02-precommit-agent-6.err`); the guide's IMPL-11 card and execution plan; register rows D-05, D-33 and D-34; the four earlier implementation and verification reports of this guide; round 4's `ac4-w1/close-round/handover.md`; `docs/audits/operator-decisions-20261103-1733-unadmitted-writer-recovery.md`; read-only `git log`/`git show` of `74d5faae`, `d6b02c15` and `1225a641`.
  - **Where readings ran:** every toolkit reading ran on `git clone --shared` clones under the run's scratch directory. Nothing was written to the toolkit checkout or to the consumer.
  - **Not repeated** from v49 to v91.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.17

## Summary

The consumer's round can close on 16.12.17 as installed, but not through `close-round`. The installed route has
four parts:

1. the operator approves an unadmitted-writer act naming `IMPL-11` and `1225a641` (the 16.12.0 route, which this
   consumer already used for UW-01 to UW-13);
2. `round_evidence.py capture --unadmitted`, with the round base `74d5faae` as `--expected-base`;
3. `wave_driver.py close 4 ac5-w1 --writer 1225a641… --capture <that capture>` with three recorded skips;
4. a hand-run `round_evidence.py gate-run`, then `report-kit` and `launch-verify`.

On a consumer-shaped fixture with a committed verification as round base, this reaches `launch-verify status: ok`.
Every other candidate is refused (`test.log` §4). Two more facts hold for the installed route. The once-per-card rule
of the route refuses a second act for the same card (`UNADMITTED_WRITER_REPEAT`). The orphaned-reservation relaunch
admits only `planned` dispatches.

`close-round` itself cannot close the run, even when the caller hands it that capture with its existing `--capture`
flag. The reason is in `close_round`: it builds Agent 6's `precommit`/`stage`/`commit`/`capture` steps from the
launch input alone, so they run first and fail for want of a native record. CR-01 drops the writer steps of an agent
the caller has already captured. That is 3 added lines in `tools/wave_driver.py`, and it fits the inline bound. With
it, the handover's own `close-round --final` command plus `--writer`, `--capture` and `--skip honouring=…` closes
with the official gate and readings.

Prevention at plan admission is not owed. The only signal is free label text. 17 of the consumer's 56 guides carry
one orchestrator-labelled agent line, and the two sampled kinds were launched writers.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `close_round`, the lines after `declared = _launch_declaration(run_dir, wave)`. `_close_round_step_rows` gives every `local_writers` agent (an agent with a provisioned worktree) the four writer steps, even when `inputs.captures`, which `close_round` already hands to `close` as `captures=(*inputs.captures, *captures)`, holds that agent's capture. Test home: `tests/test_delivery_flow_e2e.py` `DeliveryFlowE2ETests` | **A consumer round held with no `close-round` path, and a second capture mechanism that never runs first.** **Consumer:** NOP run `ac5-w1` stopped at `precommit-agent-6`, `round evidence blocked: cannot read native evidence: …/ac5-w1/records/agent1-workstream-F.jsonl` (`02-precommit-agent-6.err`). `--skip precommit-agent-6` is refused, and its handover says only "Repair precommit-agent-6 …, then rerun this invocation". **Fixture, 16.12.17:** the same invocation plus `--writer <evidence> --capture <recovered capture> --skip honouring=…` still fails at `precommit-agent-2` (`test.log` §4, probe e on `installed`). **Workaround:** run `wave_driver.py close` by hand with `context`, `commit` and `honouring` skipped, then `round_evidence.py gate-run` on a clean clone, then compose `launch-verify` without a handover (`recovery.md` steps 3, 4 and 6, measured as probe f). **Frequency:** 1 of the consumer's 141 `close-round` run records fails this way; `grep -l 'cannot read native evidence' */close-round-*-run-*.json` gives `ac5-w1` only | **Nothing that works today.** A caller-supplied capture for a provisioned agent cannot close on 16.12.17, because that agent's own writer steps run first and must succeed. The change applies only when `--capture` names a plan agent. Without `--capture`, the plan is unchanged. `close` still reloads the full launch input from disk, so `reclaim` removes the never-launched worktree (`1 worktree(s) … reclaimed` in probes d and f). Readers passing with `fix.patch`: the seven `CloseRoundTests` and `DelegatedAndSiblingCloseTests` readers of `close_round_plan`/`close-round`; the e2e unadmitted, repair-round, sibling-run and adopted-path tests; `ruff` and `mypy` (`test.log` §3). The unadmitted act's own guards (operator row, round base, Scope, once per card) are untouched, because they run in `capture --unadmitted` before `close-round` sees the file | **None for running a writer step over a supplied capture.** The four writer steps came with `close-round` itself (`4a80224b`, "close rounds by command") and assume every provisioned agent was launched. `--capture` reached `close-round` through the shared `CloseInputs`, and nothing documents or tests it there: `grep -rn "close-round" tests/*.py` shows no `--capture`. The unadmitted route (`a3f5eb3a`, 2026-11-03) was measured and tested through `round_evidence.py collect`, never through `close-round`. Its spec item 11 says only "counted by `collect` as that card's receipt". Searched `git log -S` for the writer-step tuple and `local_writers`, and grepped `docs/audits` for `cannot read native evidence`: v22 CR-08 is a sibling run's missing retain, and v71 CR-01 is an orchestrator-owned card whose agent was launched. Neither covers an agent that is never launched | **Drop the writer steps of an agent the caller already captured.** In `close_round`, before `_validate_sibling_runs`, read the `agent` of each `--capture` file and remove those agents from `declared["agents"]`. `_close_round_step_rows` and `close_round_plan` then plan no writer step for them. `fix.patch`: `tools/wave_driver.py` +3/−0 and `tests/test_delivery_flow_e2e.py` +67, adding lines only, with `test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round`. In that test, a prepared but never-launched Agent 1 has an orchestrator commit, an approved act and an unadmitted capture, and one `close-round --final --writer … --capture … --skip honouring=…` must close with steps `retain, close, clone, target-gate, readings` and the recovered receipt as the only card receipt |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v92.md#CR-01` | unittest's result line for the regression test. The test drives the real `wave_driver.py prepare`, `round_evidence.py capture --unadmitted` and `wave_driver.py close-round --final` over a fixture where the prepared Agent 1 is never launched and the orchestrator committed its card. It asserts with `assertEqual` the close status, the ordered step names and the card receipts | `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round` from the repository root. The observable is unittest's own result line, an exact structural reading | At `99eddbdd`: `FAILED (errors=1)`, because the test is absent. With only `fix.patch`'s test hunk applied: `FAILED (failures=1)`, `supplied_capture/close-round-final: expected exit 0, got 1`, and the run's `failed_step` is `precommit-agent-1`, detail `round evidence blocked: cannot read native evidence: …/supplied-run/records/agent1-workstream-A.jsonl`. With all of `fix.patch`: `OK` (`test.log` §1 to §3) |

## Questions answered

1. **Recovery now, with 16.12.17 as installed: yes, outside `close-round`.** Measured on the fixture (`test.log` §4).
   The fixture has a round-1 writer wave, a committed verification as round base, and then a repair round whose only
   card is the never-launched agent's.
   - **(a) The unadmitted route works.**
     - `capture --unadmitted` succeeds with `--expected-base` set to the verification's adding commit. With the
       reservation base it is refused: `UNADMITTED_WRITER_RANGE: --expected-base differs from the derived round base`.
     - The recovered receipt then admits through either direct `collect` (probe c) or `wave_driver.py close
       --writer <evidence> --capture <capture>` with `context`, `commit` and `honouring` skipped (probes d and f).
     - `report-kit --run-dir <run> --collection <run>/collect.json` succeeds, and `launch-verify --collection
       <run>/collect.json --cards IMPL-2` gives `status: ok`. Without the recovered receipt it is refused:
       `missing card receipts: IMPL-2`.
     - A second act for the same card is refused: `UNADMITTED_WRITER_REPEAT`.
     - For the consumer, every precondition was read from its committed bytes. `74d5faae` adds the newest
       verification. `1225a641`'s first parent is `d6b02c15`, and it changes only
       `docs/qa/nop-account-management-live-check.md`, which `card_scope_paths` reads as IMPL-11's whole Scope.
       `read_plan` gives `Agent 6`, wave 4, `('IMPL-11',)`. No report of this guide carries an `unadmitted-writer`
       line yet.
   - **(b) The orphaned-reservation relaunch is not applicable.** `inner_redispatch` admits `abandons` only on a
     `planned` request, and `ac5-w1` is a `repair` reservation with a run directory. A relaunch would also launch the
     agent D-05 forbids. Not run, because no precondition holds.
   - **(c) A close without the native run is refused.**
     - `--skip precommit-agent-*` gives `SKIP_STEP_UNKNOWN`.
     - Each listed skip (`integrate`, `collect`, `commit`, `honouring`) still fails at `precommit-agent-2`.
     - `close --writer <evidence>` without a capture gives `captures do not cover the card subset exactly once`.
     - An integration-only collection that carries the evidence as an `--integration-path` collects, but
       `launch-verify` refuses `missing card receipts: IMPL-2` (probes a and b).
     - Round 1's shape worked only because IMPL-11 was `blocked` there. `receiptless_cards` exempts only `skipped`,
       and an uncollected `failed` or `blocked`.
   - **(d) Riding with a writer wave, as in round 2: there is none.** Round 5 attempts no writer card.

   `recovery.md` gives the exact sequence and what happens to each `ac5-w1` record. Nothing generated is edited, the
   never-launched worktree `F` is reclaimed by `close`, and the reservation stays as round 5's one repair dispatch.
2. **The defect.** The route exists but is not reachable through the command the toolkit hands the consumer. CR-01
   is the one change.
   - **What it fixes:** it turns `close-round`'s existing `--capture` into the way to close an agent the caller has
     already captured. The handover command then closes with the official `--final` gate and readings, and writes the
     handover's `launch-verify` command (probe e on `clone`).
   - **Options weighed:**
     - (i) `prepare` refusing to provision a writer whose line names the orchestrator: there is no typed input, see
       question 3.
     - (ii) `close-round` accepting the commit through the existing unadmitted capture: this is CR-01.
     - (iii) A refusal message that names the route: an addition. On its own, the consumer would still close by hand.
       It is dropped, see below.
   - **Price:** 3 added lines in one function, plus one e2e test of about 6 s.
   - **What it does not change:** the once-per-card rule. If round 5 does not verify IMPL-11, no route on either
     version admits a second act, and the operator re-scopes.
3. **Prevention: no check.** Plan admission and `prepare` read the agent line as a launch unit, and nothing types an
   owner.
   - **The only signal is label text.** 17 of the consumer's 56 guides carry one agent line whose label names the
     orchestrator: 13 read "the orchestrator's live-check agent", 3 "the orchestrator, not a delegated writer" and 1
     "the orchestrator itself". Two samples were launched writers, each with a writer head in its report:
     `…-nop-home-favourites-reservations-impl-guide-20261115-2135.md` IMPL-08 is a "live-check agent" line, and
     `…-nop-per-fold-95-impl-guide-20261106-2350.md` IMPL-09 is a "not a delegated writer" line, run by Agent 9. So a
     label check would refuse launched writers.
   - **The operator act types the case.** It names the card and the commits, and `capture --unadmitted` checks them
     against Git. With CR-01, `close-round` takes that capture, so nothing is left for plan admission to prevent.
4. **Inline fit.** See `## Inline fit`.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The unadmitted route's once-per-card-per-guide refusal (`UNADMITTED_WRITER_REPEAT`) | A second round for an orchestrator-owned card has no route on either version | Operator decision: P3 of the 2026-11-03 spec, accepted with "P1-P4 tak", is a measured, deliberate discouragement of the route | `docs/specs/unadmitted-writer-recovery-20261103-1140.md` items 7 and 13; `test.log` §4 probe d |
| Only a committed operator row starts the route | One operator question per round | Spec item 2: "An agent cannot start it by itself". The orchestrator's own D-05 row lives in a cycle-state register without a `Commits` column | spec item 2; `_unadmitted_writer_act` |
| `close-round`'s closed `--skip` list (no `precommit-*`) | One refusal | `CLOSE_STEPS`' comment says a typo in `--skip` must not manufacture a new optional step or silently omit a mandatory one. CR-01 removes the steps by a supplied input, not by a skip | `tools/wave_driver.py` `CLOSE_STEPS` |
| `integration writer … cannot supply card receipts` | An orchestrator commit is never a card receipt by itself | Git replaces a missing admission only under an operator act, never as the orchestrator's claim (spec item 3). Kept by CR-01 | `288cd96e`; `collection_card_coverage` |
| `receiptless_cards` exempting only `skipped`, uncollected `failed` and uncollected `blocked` | An `implemented` orchestrator card needs a receipt | It is what made rounds 1 to 4 verify IMPL-11 as `blocked` with no receipt, and why that does not carry over to an `implemented` card | `tools/report_preflight.py` |

## Additive recommendations found and dropped

- `close-round`'s writer-step failure naming the unadmitted route and `--capture` when an agent's record file does not
  exist. Today the detail is `cannot read native evidence: <record>` and the handover says "Repair … then rerun". This
  is a message addition, and CR-01's `CHANGELOG` line plus `recovery.md` carry the route.
- A `prepare` or plan-admission check over "orchestrator" in agent labels (question 3): it would refuse launched writers (13 of the 17 such lines are "the orchestrator's live-check agent").
- An `impl-guide` sentence on planning a card that no agent may run.

## Inline fit

CR-01 fits the bound of `references/inline-repair.md`:

- It is one commit changing one file its row names (`tools/wave_driver.py`, +3/−0), within 3 added and 3 removed
  lines, plus one test file that only adds lines (`tests/test_delivery_flow_e2e.py`, +67).
- Its `Read how` is a backticked command.
- The file is neither a lifecycle artifact nor a dependency manifest.
- The targeted gate reaches the staged module through the test modules that import `tools.wave_driver`, so the
  "staged Python file no test reaches" refusal does not fire.
- It becomes a subject once admitted under G-64.
- **Placement:** not during a toolkit wave's prepare-to-close window or a protected owner's run.

The consumer's own act commit is not an inline repair. It is an ordinary `--commit-index` lifecycle commit
(`recovery.md` step 1).

## Open operator questions

None for the toolkit. Admission is the standing G-162/G-64 route. The consumer's operator must approve the UW-01 act
for IMPL-11 before `recovery.md` step 1. That is a question for the consumer's own cycle, worded in `recovery.md`
step 0.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `99eddbdd688826bb9fbe63692c9849f48d44b8f4`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v92.md`
