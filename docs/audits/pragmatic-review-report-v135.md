# Pragmatic Review — v135

## Review moment
- **Date:** 2026-11-29 03:34:06
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9db879fb5d201ecb30d2f68c33b00a7986e1b99b — release: 16.12.40 — a kept-verdict gate commit enters the outcome gap; the terminal owner can run its source reader
- **Scope:** why the 16.12.40 protected terminal owner, launched after `resume` admitted a post-stop decision in `closed_after_stop`, still sees the decided ref as open, cannot read the decision, and refuses to attest the stall. Also the smallest central repair that writes no new observation.
  - **Subject.** The consumer cycle `szallas-cr-v5-cycle` ran the token terminal on 16.12.40 from a worktree at `62160107`, the D-21 commit. D-21 rejects IV-03 after the O(7) stall, and `resume` there reports IV-03 in `closed_after_stop`.
    - The owner read its sources through read-source. It then refused because the snapshot lists IV-03 in `target_open_refs`, `unresolved_target_refs` and `target_subset`, beside `left(n): []`, `stop_reason: stall` and `next_action: operator must re-scope or end the work`, and because no bound source mentions D-21.
    - The owner proposed recording D-21 as an observation. That would be an O(8), which v122 and v123 forbid after a stop.
    - The coordinator's quote and the owner's three record notes were treated as data.
  - **Toolkit text read:**
    - `tools/terminal_owner.py`: `_subject`, `_source_paths`, `validate_context`, `instruction`, `_launch` (the `protected_dispatch` block), and `collect` (the ledger render, `TerminalAttestationEvidence`).
    - `tools/terminal_recovery.py` `_same_subject`.
    - `tools/round_close.py`: `_closed_after_stop`, the `closed_after_stop` arm of `resume_machine`, `_package_field(goal_text, "Stall window")`, and the `terminal` CLI arm.
    - `references/review-cycle-phase-contract.py`: `PhasePointers.render`, `BlockedHandover`, `stop`, `mint_terminal_attestation`'s BLOCKED target-proof checks, `_record_decision_closures`, and `terminal_report_inventory`.
    - `tools/durable_projection.py`'s terminal-ledger reader, and `tools/report_preflight.py` `wave_gate_status_errors` / `implementation_readiness_errors`.
    - `references/goal-loop.md` (the Goal-doc and condition templates), `references/package-intake.md` (the stall-window amendment), and `review-cycle/SKILL.md` (`## Termination`).
    - `references/inline-repair.md` and `references/untrusted-content.md`.
  - **Predecessors read:** v122, v123 and v126 (all about `closed_after_stop`), and their landed decisions.
    - v122 already asked the question this run measures (its operator question 3): "Is `closed_after_stop` enough provenance for the terminal owner? The decision report is not in the protected owner's source inventory (`_source_paths`)."
    - v122 dropped "Adding the decision report to the terminal owner's source inventory" as an additive recommendation.
    - `docs/audits/operator-decisions-20261128-1239-v122-cr01-landed.md` does not answer that question (`grep -c "question 3\|source inventory"` returns `0`).
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v135/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, the patch) was set with `git checkout 9db879fb -- .` and `git apply`.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, used a fresh `TMPDIR` under the session scratchpad, and had a tripwire `claude`/`codex` first on `PATH` (`run.sh`). The tripwire was never called.
    - No real `claude` or `codex` process was started. The owner is the shipped fake CLI `tests.test_terminal_owner.TerminalOwnerTests.claude_fixture`. Its `reads` hook runs the owner's recorded read-source for real.
    - Fixtures are temporary repositories built by `tests.test_round_close.build_replan_history` and the v126 `ReplanSourceDecisionAfterStallTests.stall`/`decide` (`probes/probe_v135_replan_terminal.py`).
    - The consumer was read with `git log` and `git show --stat` only (`test.log` §8). No content read here addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.40

## Summary

**`resume` closes the ref after the stop, but the terminal only uses that closure to let the run proceed. The owner is never told about it, and the decision report is never bound.**
- The owner's task is built by `terminal_owner.instruction`. It ends with `machine.pointers.render()` and `machine.blocked_handover.render()`, the frozen state at the stop, and never reads `summary["closed_after_stop"]`.
- `_source_paths` binds the decision reports the machine itself recorded. Before a stop that is `_record_decision_closures` → `_remember_report_path` → `terminal_report_inventory`, plus a transfer gate's register. A post-stop closure is computed in `round_close._closed_after_stop` and never enters the machine, so its report is never bound.
- On the v126 fixture at 16.12.40, the owner's task is **byte-identical** with and without the post-stop decision (instruction SHA-256 `95135841…` in both, §2). The owner's read of the decision returns `{"decision":"blocked","reasons":["PROTECTED_SOURCE_NOT_BOUND"]}`, and collection then refuses with "terminal owner: native Bash exceeded the read-only bootstrap grant".
- A decision committed **before** a stop and observed is bound (`TerminalOwnerLandedDecisionTests.test_the_public_terminal_attests_the_decision_at_head` asserts it). The post-stop path is the only exception.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** Remove the post-stop exception, so a post-stop closure is passed on like a pre-stop one. `_source_paths` binds each `closed_after_stop` report. The instruction names each ref and its report, and says the snapshot is the state at the stop and the stop stays terminal truth. The committed ledger gets a code-rendered `## Closed after the stop` section beside the unchanged target proof. Codex recovery rebuilds the same instruction.
  - It writes no observation and changes no contract, attestation, projection or state.
  - Without a post-stop decision the owner's task is byte-identical to 16.12.40 (§3, control).
  - Size: `tools/terminal_owner.py` +21/−0, `tools/terminal_recovery.py` +4/−1, and `tests/test_terminal_owner_3.py` +146/−0 (added only).
  - It is outside the inline bound. The route is P1 or the full route.

**The three record notes** (Q-e): none is a toolkit defect measured here.
- The stall at O(6), with attempt 5 run afterwards, follows the documented `**Stall window:**` amendment D-19 (`5d400703`, K 2 → 3).
- The `K = 2` prose is a consumer-authored section, which the amendment rule ("no other Goal byte") freezes. The toolkit's Goal-doc template has a latent sibling of that literal (Q-d).
- The `Wave gate exit status` and BC-7 notes cannot be decided from metadata alone. The toolkit reader for the first one runs on every protected `/impl-verify` payload, and BC-7 is owner judgment.

**The consumer's route after CR-01** (Q-f): a fresh context, then `terminal` and `--collect`, with no O(8).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/terminal_owner.py`: `_source_paths` (line 603 at `9db879fb`), whose union holds `machine.terminal_report_inventory` and a transfer gate's register but not `summary["closed_after_stop"]`; `instruction` (line 824), which ends with `machine.pointers.render()` and `machine.blocked_handover.render()` (lines 901–903) and never states a post-stop closure; and `collect`'s ledger render (line 2351). Also `tools/terminal_recovery.py` `_same_subject` (line 418, `terminal_owner.instruction(machine)`). The closure itself is `tools/round_close.py` `_closed_after_stop` (line 4976), reported as `resume`'s `closed_after_stop` (line 7618). Test home: `tests/test_terminal_owner_3.py` | **Paid by every stopped cycle whose operator ends the work with a decision after the stop.** That covers stall, scope gate and recurrence. The consumer's owner was launched and paid for, read its sources, and refused. On the v126 replan fixture with the fake-CLI Claude owner at 16.12.40 (P0, §2), `resume` reads `closed_after_stop` `{V4#IV-01: docs/audits/operator-decisions-20260101-1800.md}`. The owner's task still shows `unresolved_target_refs: …#IV-01`, `target_open_refs: […#IV-01]`, `target_subset: […#IV-01]`, `left(n): []` and `next_action: operator must re-scope or end the work`, and it never names the decision. Its SHA-256 `95135841fc132fb27a1a11c300554716f0aae0c546b14955810ad16b15888c1b` equals the control's (no decision). The source tuple holds 11 paths and no decision report. The owner's `read-source --source docs/audits/operator-decisions-20260101-1800.md` returns `{"decision":"blocked","reasons":["PROTECTED_SOURCE_NOT_BOUND"]}`, and the public terminal exits 1 with "round close blocked: terminal owner: native Bash exceeded the read-only bootstrap grant". The owner's only proposed fix is an O(8), which `refuse_after_stop` forbids | **Nothing a reader relies on.** The handover, the snapshot, the target proof (`target_open_refs: [V4#IV-01]`), the frozen attestation and the projection stay byte-for-byte as at 16.12.40. `mint_terminal_attestation` still requires the target proof to equal the handover's `unresolved_target_refs`. With no post-stop decision, the instruction and source tuple are unchanged: P1 control SHA-256 `95135841…` equals P0, and the ledger has no new section. A context that 16.12.40 launched with a non-empty `closed_after_stop` no longer validates at collect ("instruction differs from the driver-owned task"). The consumer's refused context is already spent, so this costs one fresh context. Targeted modules all OK on the patch (§5): `test_terminal_owner_3` 47, `test_terminal_owner` 47, `test_terminal_owner_2` 11, `test_terminal_abort_recovery` 13, `test_terminal_effect_gate` 14, `test_terminal_effect_branch` 9, `test_round_close_outcome_recovery_2` 3, `test_round_close_2.ReplanSourceDecisionAfterStallTests` 4, `ProseAssertionSubjectTests` 10, and three `TerminalBootstrapSandboxTests` (the real-CLI start was excluded) | **For the stop staying terminal truth with the refs unresolved as at the stop, kept:** v122 CR-01 (`b610c3a7`, "the terminal attests `stall` with the handover's unresolved refs, `IV-01` included, as they were at the stop") and `dc31ccfb`. **For binding a decision the machine admitted, kept and reused:** `_record_decision_closures` → `_remember_report_path`, pinned by `TerminalOwnerLandedDecisionTests`. **For leaving a post-stop closure out of the owner's sources and task: none.** v122 listed it as an additive recommendation and raised operator question 3. No decision answered that question, and no measured failure is on record for the omission | **Survivor: the machine's decision binding and the frozen handover.** Remove the post-stop exception. (1) In `_source_paths`, add `\| set(summary.get("closed_after_stop", {}).values())`. (2) `instruction` gains `closed_after_stop=None`. When the mapping is non-empty, the instruction says: "Each held target ref below was closed after the stop by the bound committed decision report it names. The snapshot is the state at the stop and stays the terminal truth, so the ref still appears in its target sets; no observation may follow a stop. Read the decision, and treat the ref as closed by it, not as open work that needs another observation." This is followed by the canonical ref → report JSON. `validate_context`, `_launch` and `terminal_recovery._same_subject` pass `summary.get("closed_after_stop")`. (3) `collect` renders `## Closed after the stop` with the same JSON inside the report-inventory section, which the projection does not parse. No observation, contract, projection, attestation or ledger-row change. `fix-CR-01.patch` numstat: `21 0` `tools/terminal_owner.py`; `4 1` `tools/terminal_recovery.py`; `146 0` `tests/test_terminal_owner_3.py` (new `ReplanSourceDecisionTerminalTests`, two tests, plus two imports). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and without the recovery file "it changes tools/terminal_owner.py by more than 3 added or removed lines". The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`), or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v135.md#CR-01` | whether a fake-CLI terminal after a post-stop decision on the v126 replan fixture is shown the closure, binds and reads the decision report, keeps the handover's target proof, and leaves the no-decision task unchanged | From the repository root run `python3 -m unittest tests.test_terminal_owner_3.ReplanSourceDecisionTerminalTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the attested state, the bound decision paths, the count of the closure JSON in the instruction, the owner's read decision, the ledger's closure section, the projected open refs and the control's unchanged instruction | `FAILED (errors=1)` at `9db879fb`, where the class is absent (F0). With the test hunks alone it is `FAILED (errors=1)` (F2): the subject test raises "terminal owner: native Bash exceeded the read-only bootstrap grant", and the control passes, because it pins the unchanged path. With `fix-CR-01.patch` it is `OK` (F1) |

## Questions answered

1. **(a) Where the snapshot and the source tuple are built.**
   - **Path.** `round_close.py terminal` (`main`, the `terminal` arm) calls `terminal_owner.launch`, which goes to `_launch`. `_subject` runs `round_close.resume_machine` and keeps the stall as `machine.blocked_handover`. `_launch` then writes `protected_dispatch.instruction = instruction(machine, gate, accounting, on_demand=claude)` and `source_paths = _source_paths(root, machine, summary, spec)`.
   - **The snapshot fields.** They are the phase contract's own renders, appended last by `instruction`:
     - `PhasePointers.render` gives `target_open_refs`, `O(n)`, `left(n)`, `entered(n)` and `target_subset`.
     - `BlockedHandover.render` gives `stop_reason`, `cycle_target_refs`, `unresolved_target_refs` (= `pointers.target_open_refs` at `stop`) and `next_action`. The stall's `next_action` text is fixed in the contract: "operator must re-scope or end the work".
     - `collect` renders the same handover into the committed ledger, followed by `## Target proof`. `TerminalAttestationEvidence.target_open_refs` is `machine.pointers.target_open_refs`.
   - **Does the snapshot carry `closed_after_stop`?** No. `closed_after_stop` exists only in `resume`'s summary dict. `instruction` never receives it, and `round_close._closed_after_stop` returns closures without recording them in the machine. The machine is already `BLOCKED`, and `_record_decision_closures` runs only inside an observation transition.
   - **Does the tuple bind the admitted decision reports?** Only those the machine recorded.
     - `_source_paths` = `terminal_report_inventory` ∪ guide chain ∪ outcome evidence ∪ a transfer gate's register ∪ {Goal, current guide, ledger}.
     - A decision observed before a stop enters `terminal_report_inventory` through `_remember_report_path(row.decision_report)`, and is bound.
     - A `closed_after_stop` report is not bound (P0: 11 paths, none under `docs/audits/operator-decisions-`).
     - The consumer's cycle-state register is bound by no path. It is not lifecycle authority (v126: no lifecycle reader reads it).
   - **What a stall attestation should say.**
     - **The attested proof stays the state at the stop.** It names the stop (`stall`), the lineage, and the refs unresolved **at the stop**, IV-03 included. That is v122's rule, the contract's BLOCKED equality, and the projection's handover check.
     - **The owner's task and the committed ledger say beside it** that each such ref was closed after the stop by the named, bound decision report. The ref is not open work, and no observation is owed or admitted.
     - So the record says both what was true at the stop and what closed afterwards, without rewriting the stop.
2. **(b) Reproduction** (`test.log` §2–§3; `probes/probe_v135_replan_terminal.py`).
   - **Fixture.** The v126 fixture: round 6 of a target-IV replan whose Source is `V4#IV-01`. O(6) and O(7) leave nothing, and both carry committed snapshots. For the subject, a new `docs/audits/operator-decisions-20260101-1800.md` rejecting `V4#IV-01` is committed after O(7). Then the public `round_close.main(["terminal", …])` runs over the fake-CLI Claude owner, whose one extra Bash call is `{read_source_command} --source docs/audits/operator-decisions-20260101-1800.md`.

     | Reading | P0 subject (decision after the stall) | P0 control (no decision) | P1 subject (patch) | P1 control (patch) |
     |---|---|---|---|---|
     | `resume` `closed_after_stop` | `{V4#IV-01: …-1800.md}` | `{}` | `{V4#IV-01: …-1800.md}` | `{}` |
     | task `unresolved_target_refs` / `target_open_refs` / `target_subset` | `V4#IV-01` / `[V4#IV-01]` / `[V4#IV-01]` | same | same | same |
     | task `left(n)`, `next_action` | `[]`, `operator must re-scope or end the work` | same | same | same |
     | instruction SHA-256 (bytes) | `95135841…` (4375) | `95135841…` (4375) | `b33718ae…` (4847) | `95135841…` (4375) |
     | task names the decision report | no | no | yes, the closure paragraph plus the JSON | no |
     | source tuple binds it | no (11 paths) | no | yes (12 paths) | no |
     | owner's read of the decision | `PROTECTED_SOURCE_NOT_BOUND` | the same | `full-read`, 597 bytes | `PROTECTED_SOURCE_NOT_BOUND` |
     | public terminal | exit 1: "terminal owner: native Bash exceeded the read-only bootstrap grant" | the same | exit 0, `blocked`/`stall`; ledger has `## Closed after the stop`; target proof `[V4#IV-01]` | exit 1, as at P0 |

   - **Why the controls exit 1.** The P0 and P1 controls exit 1 only because the probe's owner reads a source that is not bound there. Without that read, the control terminal attests the stall on both trees, which is `test_without_a_decision_after_the_stall_the_owner_task_is_unchanged`.
   - **What the fixture owner cannot show.** It returns a canned verdict, so it cannot show the real owner's substantive refusal. What it does show is that, at 16.12.40, nothing in the owner's task or bound sources lets the subject be told apart from the control.
3. **(c) The smallest central repair, priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines; every post-stop decision buys an owner run that cannot see or read the decision (v82 measured one Opus owner at 200 s and $2.25); the consumer's only exit is v122/v123's worktree terminal at the stopping row's commit, `0b94fd9c`, before D-21, and the D-21 report is then still absent from the attested sources and its ledger must be cherry-picked | keeps everything; the owner refuses on substance | refused |
   | C1: the snapshot carries `closed_after_stop` and removes those refs from the unresolved and target sets | a new post-`BLOCKED` transition in `references/review-cycle-phase-contract.py` (`stop` refuses any transition once terminal); a change to `mint_terminal_attestation`'s BLOCKED equality (`exact.target_open_refs != self.blocked_handover.unresolved_target_refs`, line 7873) and to the projection's "terminal ledger target proof differs from its BLOCKED handover" (line 650); and a rewrite of v122's pinned "unresolved as at the stop" | rewrites the state at the stop: an observation in all but name; changes the frozen v1 attestation | rejected |
   | C2 alone: the tuple binds each decision report | +1 line | the owner can read the decision, but its task never says why it is bound, and the target sets still read open; the committed ledger says nothing | insufficient |
   | C3 alone: the owner protocol says the ref was closed by a decision after the stop | about +10 lines | the owner cannot verify it: P0's read returns `PROTECTED_SOURCE_NOT_BOUND`, and the call itself makes collection refuse | insufficient |
   | **CR-01 = C2 + C3**, plus the ledger section and recovery parity | `+25 −1` code over two files | as row CR-01; no contract or state change; no-decision task byte-identical | proposed |
   | Bind the cycle-state register too | the register is reached by no closure; it would need a register discovery and identity rule | not lifecycle authority (v126); the decision report carries the row the canonical reader admits | rejected |

4. **(d) The stall-window mismatch.**
   - **What the consumer's history shows** (metadata, §8):
     - O(6) stalled at K = 2 after round 4.
     - `547796ef` registers D-19.
     - `5d400703` "raise[s] the stall window of the design-token migration to 3 (D-19)": "the stall window K moves from 2 to 3 in the Goal and its parent plan, lifting the stall stop of O(6) once so round 5 of 5 can run … no other Goal byte changes" (Goal 1 line, plan 3 lines).
     - Round 5 ran, and O(7) stalled at K = 3, which is what `resume` replays.
   - **That follows the toolkit's own rule.** `references/package-intake.md` says "a raised `K` lifts a stall stop as a raised bound lifts BOUND", and `round_close` reads only the Goal's `**Stall window:**` line, which must equal the parent plan's line or `resume` refuses ("parent cycle Stall window differs from Goal").
   - **Not a reader defect.** The executable K is one field, it is read once, and it is checked against the plan.
   - **The `K = 2` prose is a consumer artifact.** No toolkit template has a `Terminators` section (`grep -rn Terminators references */SKILL.md` prints nothing). The amendment rule ("changes no other Goal byte") is what froze the consumer's own restatement.
   - **A latent sibling in the toolkit's own template**, not raised as a `CR-nn` here:
     - In `references/goal-loop.md`, the Goal-doc template's Guardrails line reads "Stall: two consecutive open-set ledger observations …". The condition template reads "dwa puste left(n)".
     - Both restate K = 2 as a literal, so a template-derived Goal shows the same disagreement after any K amendment.
     - It was not measured on any committed Goal. `goal-loop.md` is on the delivery family's mandatory path (37,628 B headroom), so any byte change there moves recorded context figures. A byte-neutral wording exists ("two" → "`K`", "dwa puste" → "{K} puste"). It is operator question 2.
5. **(e) The pins** (`fix-CR-01.patch`, one new TestCase in an added-only file).
   - **`tests.test_terminal_owner_3.ReplanSourceDecisionTerminalTests.test_the_owner_is_shown_and_bound_the_decision_after_the_stall`.** It uses the v126 fixture, a decision after the O(7) stall, and the fake-CLI Claude owner reading the decision through its recorded read-source. It asserts:
     - `blocked`/`stall`;
     - the decision paths in `source_paths`, `[FRESH]`;
     - the closure JSON once in the instruction;
     - the ledger commit touching only the terminal ledger, so no observation is written;
     - the owner's read `(False, "full-read")`;
     - the ledger's `## Closed after the stop` JSON;
     - the projection's `open_refs` still `[V4#IV-01]` (`assert_projected`, `gate_state` `blocked (stall)`).
   - **`…test_without_a_decision_after_the_stall_the_owner_task_is_unchanged`.** It is the control. It asserts `closed_after_stop` `{}`, no decision path bound, no ledger section, and `request["instruction"] == instruction(machine, on_demand=True)`, the pre-patch form.
   - **The revert probe:** F2 errors the subject test, and the control passes (§4).
6. **(f) The consumer's route after CR-01.** Every command runs in the consumer's linked worktree at `62160107`, or any later commit with only lifecycle-only changes, with `<tk>` the resolved toolkit at the release that carries CR-01.
   - `python3 <tk>/tools/round_close.py resume --root . --guide <the replan guide> --verification <the round-5 verification report> --ledger <the live ledger>` must read `blocked`, `stall`, `next_attempt: null`, and `closed_after_stop` naming IV-03 → `docs/audits/operator-decisions-20261128-1150-token-iv03-rejected.md`.
   - Build a **fresh** terminal context the way the refused one was built, with new `calls`, `record`, output and message paths and `expected_base` = HEAD. The refused context has launched, so a second launch refuses ("context already launched; use terminal --collect"). Its retained instruction also predates CR-01, so its collect would refuse "instruction differs from the driver-owned task".
   - `python3 <tk>/tools/round_close.py terminal --context <fresh ctx> --timeout 3600`, and if the caller's wait expires, the same command with `--collect`.
   - **No `observe`, no O(8), no Goal or ledger edit.** The owner's three record notes are judged by the owner against the bound originals. The Goal header (`Stall window: 3`) and D-19's commit are both bound.

## Readings

- **Static:** `test.log` §1.
- **P0/P1 reproductions:** §2–§3.
- **F0/F2/F1:** §4; see `## Expected effects`.
- **Targeted tests** (§5, on the patch; one process and a fresh `TMPDIR` per selection):
  - `tests.test_terminal_owner_3` 47 (107 s), `tests.test_terminal_owner` 47 and `tests.test_terminal_owner_2` 11;
  - `tests.test_terminal_abort_recovery` 13, `tests.test_terminal_effect_gate` 14 and `tests.test_terminal_effect_branch` 9;
  - `tests.test_round_close_outcome_recovery_2` 3, `tests.test_round_close_2.ReplanSourceDecisionAfterStallTests` 4 and `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10;
  - three `tests.test_terminal_bootstrap_sandbox.TerminalBootstrapSandboxTests`, excluding `test_native_cli_reaches_empty_input_refusal_without_a_model_task`, which starts the real CLI.
  - All OK.
- **Lint** (§6, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §7.
- **Consumer metadata:** §8. **Stall-window readings:** §9. **History searches:** §10.

## What was not done

- **No real `claude` or `codex` process was started**, and no consumer file content was read. The owner's substantive refusal and its three notes come from the coordinator's quote. The fake owner proves only what the owner is shown and can read.
- **The consumer's `Wave gate exit status` and BC-7 notes were not classified beyond the metadata.**
  - `tools/report_preflight.py` `wave_gate_status_errors` has run inside `implementation_readiness_errors` on every protected `/impl-verify` payload (`context_packet.py`) since `269474ec` (2026-10-19), and the round-2 verification (`4f0801c6`) exists. So either the field passes that reader and the owner's reading is stricter, or the reader has a hole. Without the report's bytes this is not determined.
  - BC-7 is business-criterion judgment, which belongs to the owner, not to a reader.
- **The Codex terminal path** was not run with a post-stop decision. It shares `_source_paths` and `instruction`, and `test_terminal_abort_recovery` passes with the recovery change.
- **The whole-tree runner** (as the brief requires) and the real-CLI sandbox test were not run.

## Open operator questions

1. **Should CR-01 ship as a 16.12.40 hotfix through P1 under a G-64 admission, or through the full route?** It is outside the inline bound. Without it, the consumer's only route is the worktree-at-the-stop terminal and a cherry-pick, which leaves D-21 outside the attested sources.
2. **Should the Goal-doc and condition templates in `references/goal-loop.md` stop restating K = 2** (Q-d)? A byte-neutral substitution exists. Nothing measured shows that a committed Goal was derived from those lines.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The frozen `BlockedHandover` and the BLOCKED target-proof equality | the decided ref stays in `unresolved_target_refs` | it is the state at the stop, and v122 made the stop terminal truth; CR-01 states the closure beside it rather than inside it | `b610c3a7`; contract line 7873; projection line 650 |
| `refuse_after_stop` (`dc31ccfb`) | the owner's O(8) proposal is refused | an observation after a stop is the contradiction v122/v123 removed; CR-01 needs none | P1 subject: the terminal commit touches only the terminal ledger |
| `PROTECTED_SOURCE_NOT_BOUND` and collection's "exceeded the read-only bootstrap grant" | an unbound read stops the owner | it is what keeps the owner inside its bound originals; CR-01 binds the decision instead of loosening it | P0 subject |
| The `**Stall window:**` field as the only executable K | the consumer's prose can disagree after an amendment | one field, read once and checked against the parent plan; the amendment rule's one-line diff is what keeps legacy attestations admissible | `78a235ac`; `references/package-intake.md` |

## Additive recommendations found and dropped

- **Recording D-21 as a ledger observation** (the owner's proposal). It would be an O(8) after the stop, which `refuse_after_stop` forbids, and CR-01 makes it unnecessary.
- **Binding the consumer's cycle-state register.** It is not lifecycle authority (Q-c).
- **A reader that compares a Goal's prose terminators with its `**Stall window:**` field.** That would be a new check on free prose. Operator question 2 removes the template literal instead.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `9db879fb5d201ecb30d2f68c33b00a7986e1b99b`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v135.md`
