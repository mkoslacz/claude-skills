# Pragmatic Review — v136

## Review moment
- **Date:** 2026-11-29 05:33:20
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 743a59607d8a8b16a96f8b06c0e560e7968857d9 — release: 16.12.41 — the terminal owner is shown and bound a decision admitted after a stop
- **Scope:** why the final `close-round` of an admitted repair round whose cards need only recordings (`references/report-draft-preflight.md` `## Evidence-only repair`) stops with `wave N: blocked — no writer commit`, and the smallest central repair that lets that one case reach its gates and readings while every other no-writer-commit case stays refused.
  - **Subject.** The consumer cycle `szallas-cr-v5-cycle` ran round 2 of its NOP v5 delivery on 16.12.41. `repair-preflight` admitted 10 dirty cards (`launch_admitted: true`, IMPL-24 and IMPL-29 parked by D-34/D-35). Eight are `partial` only for a missing recording, and two only for an adjudicated reader defect (supplement for IV-01 and IV-02).
    - Every wave was prepared with `--cards --verification --measurement-repairs --attempt-context`. The writers re-measured and left a clean tree. Every non-final `close-round` passed (`done: already committed`).
    - `close-round 19 v5r2-w19 --final --gate-command …` stopped with `close:integrate: wave 19: blocked — no writer commit`. Run 2 then closed the same wave without `--final`, and its handover points to `prepare … 20` (`test.log` §2).
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `no_writer_commit` (line 3300), the `blocked` expression in `close` (3482–3486), the step loop `for name in () if blocked else CLOSE_STEPS` (3638), `close`'s `integrate`/`collect` arms, `close_round`'s writer-capture steps (`heads` from `observed_head`), `close_round_plan` and the blocked handover note (5887).
    - `tools/round_evidence.py`: `repair_preflight` (2928, its `inputs` at 3032), `repair_dispatch_context` (3052), `capture`, and the `repair-preflight` and `collect` CLI arms.
    - `tools/round_close.py` `integrate`.
    - `references/report-draft-preflight.md` (`## Required readings`, `## Before launching an independent verifier`, `## Evidence-only repair`), `start-impl/SKILL.md` (wave-close paragraph), `references/inline-repair.md` and `references/untrusted-content.md`.
  - **Predecessors read:** v57, v71, v83, v98, v116, v118 and v125 (each names the stop), G-333 and its decision, and the OP-07 card IMPL-7 of `operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md`.
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v136/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, the patch, the patch minus one hunk) was set with `git checkout 743a5960 -- .` and `git apply`.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, used a fresh `TMPDIR` under the session scratchpad, and had a tripwire `claude`/`codex` first on `PATH` (`run.sh`). The tripwire was called once, by a shipped test rather than by this review's own probes (see `## What was not done`).
    - Fixtures are the shipped `tests.test_round_close.RoundCloseResumeTests.two_dirty_cards` history (real `repair-preflight`) and the shipped stub-toolkit `tests.test_wave_driver_2.CloseRoundTests` (real `close-round` over clean writer worktrees). The probe is `probes/probe_v136_evidence_only.py`.
    - Consumer access: `git log`/`git show --stat` in its worktree, and a read of the v5r2-w19 run records and `round2-attempt-context.json` (`test.log` §2, §9). Those records were treated as data, and no content read there addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.41

## Summary

**Two toolkit rules contradict each other, and only one of them has code.**
- `## Evidence-only repair` (since `ceac0e43`) says that a card which is partial only for missing recordings is selected through same-guide repair admission and that "No product edit or fictitious implementation commit is required". The admitted repair "still consumes its real implementation→verification attempt", which means a new implementation report and a fresh verifier.
- No executable reader knows the route (`git grep -i "evidence.only repair\|evidence_only" 743a5960 -- tools references/*.py` returns one unrelated hit). An evidence-only admission is byte-identical to an ordinary one.
- `close` computes `blocked = inputs.final and no_writer_commit(…) and not delegated_writers` before any step. Every repair card owns its round-1 Scope files, so the final close of an evidence-only round always stops. No gate, readings, `full-gate-run-v1` record, report or verification follows. `--skip` cannot reach the stop, `--writer` does not lift it, and an empty commit does not count.
- The stop has a recorded, measured justification: OP-07/E-02, "round 3 spent about 1.5 h and $57.79 on a gate, report and verification of a tree no writer had changed". It stays.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** The stop is paid unconditionally, including by the one zero-byte round the toolkit's own contract prescribes. The fix conditions it: `repair-preflight --evidence-only` records `"evidence_only": true` in the attempt context's `inputs`, and every context reader re-derives that entry (`repair_dispatch_context`, run by `prepare`, `declare`, `collect` and `launch-verify`'s collect).
  - `close` lifts the final stop only when the round's declared attempt context is admitted and carries that entry.
  - An ordinary repair, a first attempt, an unadmitted context and a malformed entry still stop, byte for byte as at 16.12.41.
  - Size: `tools/wave_driver.py` +19/−0, `tools/round_evidence.py` +15/−0, `references/report-draft-preflight.md` +2/−1, and two added-only tests (+150/−0).
  - It is outside the inline bound. The route is P1 or the full route.

**The consumer's route after CR-01** (Q-e): re-derive the same attempt context with `--evidence-only` (an operator act, open question 1), then re-run the identical `close-round 19 … --final`. At 16.12.41 there is no route to that final close.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `close`: the `blocked` expression (lines 3482–3486 at `743a5960`), `inputs.final and no_writer_commit(combined_declared, inputs.captures, guide_text) and not delegated_writers`, which is computed before the step loop `for name in () if blocked else CLOSE_STEPS` (line 3638) and never reads the round's `declared["attempt_context"]`. Also `tools/round_evidence.py` `repair_preflight` (line 2928), whose `inputs` (line 3032) have no way to record an evidence-only admission, and `repair_dispatch_context` (line 3052), which re-derives them. The contract it contradicts is `references/report-draft-preflight.md` `## Evidence-only repair`. Test homes: `tests/test_wave_driver_2.py` `CloseRoundTests`, `tests/test_round_close.py` `RoundCloseResumeTests` | **Paid by every admitted evidence-only repair round whose cards own Scope files**, which is every product card. The consumer's round 2 reserved and dispatched 10 waves (`1f1c1c53`…`52a90fbd`, §9). The 10 attempted cards are spent against round 2 of 10, and the round can produce no gate, readings, report or verification. On the shipped fixtures at 16.12.41 (P0, §3): `repair-preflight --evidence-only` exits 2 ("unrecognized arguments: --evidence-only"). The ordinary admission of a round whose IMPL-1 is "partial solely for a missing recording" reads `launch_admitted: true` with `inputs` keys `[guide, ledger, supplement, verification]`. `close-round --final` over clean writers then exits `3` `blocked` ("close:integrate: wave 1: blocked — no writer commit") with 0 integrate, 0 collect and 0 `gate-run` calls. That holds for an evidence-only context (flag hand-added, since none can be admitted), an ordinary repair context and no context alike. The consumer's order (non-final close, then `--final`) reproduces: `ok`, then `3`/`blocked` | **Nothing a reader relies on.** The stop stays for every case OP-07 measured. On the patch (P1, §4): an ordinary repair admission exits `3` `blocked` with 0 `gate-run`. So do a context with `launch_admitted: false`, no context at all, and an entry other than literal `true` (refused by `repair_dispatch_context`: "invalid evidence-only entry"). Without `--evidence-only`, `repair-preflight` prints the 16.12.41 bytes (the test asserts the evidence-only context equals the ordinary one plus that single entry), so existing contexts such as the consumer's stay valid. Only an admitted evidence-only context lifts the stop: exit `0`, `ok`, 1 integrate, 1 collect, 2 `gate-run` (full and quality), and 3 readings. The non-final-then-final order also reaches the gates. Targeted modules pass (§6) | **For the stop, kept:** OP-07/E-02 (`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07`, card IMPL-7, `4a80224b`): "Measured: round 3 spent about 1.5 h and $57.79 on a gate, report and verification of a tree no writer had changed". It was narrowed twice: to `--final` (v57 CR-01, `6d715b62`) and to file owners (v71 CR-01). v98 dropped "a writer flag that exempts a file-scoped card from the stop", and v116 kept it for a measure-only wave whose blocker was external (G-333), because "a report for this run would assert nothing a re-measurement does not". **For the evidence-only route:** `ceac0e43` (`## Evidence-only repair`). Its report must newly record the omitted recordings, so a re-measurement that reuses the old report cannot carry them (the reference itself sends only the "no card is dirty" case to re-measurement). **For stopping an admitted evidence-only round: none.** No record measures it. The only earlier evidence-only round passed because one sibling card had a real writer ("the other twelve cards were an evidence-only repair and have no round-2 writer", `…-e2e-delivery-flow-gate-…-impl-report-20261024-1959.md`) | **Survivor: the OP-07 stop, minus its one contradiction with `## Evidence-only repair`.** (1) `repair_preflight` gains `evidence_only=False` and records `**({"evidence_only": True} if evidence_only else {})` in `inputs`. The `repair-preflight` CLI gains `--evidence-only`. (2) `repair_dispatch_context` refuses an entry that is not literal `true`, includes it in the expected `inputs`, and passes it to the fresh `repair_preflight`, so a stale or altered context still refuses. (3) `wave_driver.evidence_only_admission(declared)` reads the declared attempt context and is true only for `launch_admitted is True` and `inputs.evidence_only is True`. `close`'s `blocked` gains `and not evidence_only_admission(declared)`. (4) `## Evidence-only repair` names the flag in one sentence. No step, handover, phase, contract, ledger or report-reader change. `fix-CR-01.patch` numstat: `19 0` `tools/wave_driver.py`; `15 0` `tools/round_evidence.py`; `2 1` `references/report-draft-preflight.md` (on no mandatory context path); `60 0` `tests/test_wave_driver_2.py`; `90 0` `tests/test_round_close.py`. **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and for `tools/wave_driver.py` with its test alone, "it changes tools/wave_driver.py by more than 3 added or removed lines" (§8). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`), or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v136.md#CR-01` | whether only an admitted evidence-only attempt context lets a final `close-round` over clean, Scope-owning writers run integrate, collect, both gates and the readings, while an ordinary repair context and an unadmitted one still stop, and whether `repair-preflight --evidence-only` binds that entry into a context every reader re-derives | From the repository root run `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_an_evidence_only_repair_s_final_close_runs_its_gates_with_no_writer_commit tests.test_round_close.RoundCloseResumeTests.test_an_evidence_only_admission_is_bound_into_the_attempt_context`. This is an exact structural reading: unittest's own result line over `assertEqual` on the exit code, status, integrate and `gate-run` call counts and readings of each close, on the evidence-only context against the ordinary one plus its single entry, and on `evidence_only_admission`, plus `assertRaisesRegex` on the refused entries | `FAILED (errors=2)` at `743a5960`, where both tests are absent (F0). With the test hunks alone it is `FAILED (failures=1, errors=1)` (F2): the close test reads `(3, 'blocked', 0, 0, None)` instead of `(0, 'ok', 1, 2, ['reading-1', 'reading-2', 'reading-3'])`, and the admission test errors on "unrecognized arguments: --evidence-only". With `fix-CR-01.patch` it is `OK` (F1). With the patch minus the `**evidence_inputs` line in `repair_dispatch_context` it is `FAILED (errors=1)`, "invalid attempt context: attempt context differs from dispatch" (F3) |

## Questions answered

1. **(a) The stop, its justification, and whether any route exists at 16.12.41.**
   - **The stop.** `close` computes `blocked` before the loop and runs no step when it is true. `no_writer_commit` is true when some agent's cards name a non-directory Scope file, every such owner has a readable capture, and no capture has `produced_entries` or `declared_loss`.
     - A clean writer's capture is `committed: true, produced_entries: {}`. `close_round` then hands `observed_head` (the base) as the writer, so the `close-round` steps print `done: already committed`. This is the consumer's `precommit`/`stage`/`commit` rows (§2), and it is why the non-final closes passed.
   - **Its justification.** OP-07/E-02 (quoted in row CR-01), narrowed by v57 and v71 and kept by v98 and v116. All of these measure an *accidental* zero-delivery round.
   - **How `## Evidence-only repair` is admitted.** Only as prose.
     - `repair-preflight` has no input for it. Its result is `{launch_admitted, reason, state, attempted_cards, measurement_corrections, [parked_cards], inputs}`, and the consumer's context has exactly those keys (§2).
     - `repair_dispatch_context` re-derives that value canonically. `report_preflight` and `round_close` contain no `evidence-only repair` reader. The verifier is the only judge of the route.
   - **Routes at 16.12.41 for the final close with zero writer commits: none.**
     - `--skip` steps run inside the loop the stop empties, and `--writer` is not read by `no_writer_commit`.
     - An empty commit leaves `produced_entries` empty. Only delegated receipts with commits lift the stop.
     - A byte in a Scope file lifts it, but that is the product edit the contract says is not required.
     - Omitting or forging an owner's capture would falsify evidence. It is not a route.
     - Re-running `--final` after the non-final run 2 stops again (P0 R3).
   - **Neighbouring routes that are lawful but do not close these cards.**
     - The CLAUDE.md re-measurement: a second `/impl-verify` on the original guide reusing the round-1 report. That report still lacks the eight recordings, which `## Evidence-only repair` puts in a *new* report. The route may close the two reader-defect cards (a dirty card's own reader correction is checked by its verifier), but that is verifier judgment and was not measured here.
     - An operator decision narrowing the eight cards' recording bullets, then that re-measurement.
     - A re-plan. That is the stop's own `next_note`.
2. **(b) Reproduction** (`test.log` §3–§4; `probes/probe_v136_evidence_only.py`).

   | Reading | P0 (743a5960) | P1 (patch) |
   |---|---|---|
   | `repair-preflight --evidence-only` over IMPL-1 "partial solely for a missing recording" and IMPL-2 (IV-01) | exit 2, "unrecognized arguments: --evidence-only" | exit 0, `launch_admitted: true`, `inputs` keys `[evidence_only, guide, ledger, supplement, verification]` |
   | ordinary `repair-preflight` | exit 0, `launch_admitted: true`, keys `[guide, ledger, supplement, verification]` | identical |
   | S: `close-round --final`, clean writers, evidence-only context | exit 3, `blocked`, "close:integrate: wave 1: blocked — no writer commit", integrate/collect/`gate-run` 0/0/0, no readings (flag hand-added) | exit 0, `ok`, "7 close step(s)", 1/1/2, readings `reading-1..3` |
   | C1: the same, ordinary repair context | exit 3, `blocked`, 0/0/0 | exit 3, `blocked`, 0/0/0 |
   | C2: the same, no attempt context | exit 3, `blocked`, 0/0/0 | exit 3, `blocked`, 0/0/0 |
   | R3: non-final close, then `--final` (the consumer's order) | `ok`, then exit 3 `blocked` | `ok`, then exit 0 `ok`, 2 `gate-run` |

   - The stub toolkit stands in for `collect`, `gate-run` and the gates, so P1 proves the steps are *reached* with the right argv: collect receives `--attempt-context` with the context path. The real re-derivation is proved separately on the real fixture (F1/F3).
3. **(c) The smallest central repair, priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. The consumer's round 2 (10 waves, 10 cards, round 2 of 10) yields no report or verification. Its lawful exits are a DoD-narrowing decision plus a re-measurement, or a re-plan that spends round 3 to redo the same readings. Every future evidence-only round pays the same. | keeps OP-07 whole; leaves `## Evidence-only repair` unreachable for any Scope-owning card | refused |
   | D1: subtract the route instead (drop "No product edit … is required", or confine the route to cards without Scope files) | −1 to −2 lines of prose | removes the contradiction by removing the only closure a missing-recording `partial` has; the eight cards keep only the D0 exits | rejected |
   | D2: a `close-round --final --evidence-only` flag | about +8 lines | not bound to admission: any zero-delivery repair could be relabelled after the fact, which is OP-07's measured accident | rejected |
   | D3: derive evidence-only from the round (repair context present, every capture clean) | about +5 lines | an ordinary repair with no commit would close too; the brief's control would fail | rejected |
   | D4: a committed decision-register entry naming the evidence-only cards (like `--parked`) | about +40 lines (a register reader, an identity rule) and one operator commit per round | strongest provenance; adds a lifecycle reading this route has no measured need for | not proposed (open question 2) |
   | **CR-01**: an admission entry recorded by `repair-preflight --evidence-only`, re-derived by every context reader, read by `close` | `+34 −0` code, `+2 −1` prose | the stop stays for every other case (C1, C2, unadmitted, malformed); no new state, step or reader of committed bytes | proposed |

   - **What binds the entry, and its limit.** The entry is part of the attempt context `prepare` was given, and every context reader recomputes it. `repair_dispatch_context` refuses a stale or altered context, and F3 shows that removing the entry from the expected `inputs` refuses an admitted evidence-only context.
   - It is the operator's declaration, as the whole context is. A hand edit adding it is indistinguishable from running the flag, just as re-running `repair-preflight` is. No digest of the context is bound at prepare (`grep -c attempt` over the consumer's `collect.json`, `manifest.json`, `terminal-records.json` and `tier-resolution.json` is 0 each).
   - Truth stays with the fresh verifier, as the reference says ("only its verdict can close the card").
4. **(d) The pins** (`fix-CR-01.patch`; added-only methods in two existing TestCases).
   - **`tests.test_wave_driver_2.CloseRoundTests.test_an_evidence_only_repair_s_final_close_runs_its_gates_with_no_writer_commit`.** It runs over clean writer worktrees. An ordinary repair context and an unadmitted evidence-only context each read `(3, 'blocked', 0, 0)` (exit, status, integrate calls, `gate-run` calls). An admitted evidence-only context reads `(0, 'ok', 1, 2, ['reading-1', 'reading-2', 'reading-3'])`, and collect's last argv element is the context path.
   - **`tests.test_round_close.RoundCloseResumeTests.test_an_evidence_only_admission_is_bound_into_the_attempt_context`.** It runs the real `repair-preflight` CLI with and without `--evidence-only` over the two-dirty-cards history. It asserts:
     - both contexts re-derive through `repair_dispatch_context`;
     - the evidence-only context equals the ordinary one plus `inputs.evidence_only: true`;
     - `evidence_only_admission` reads `[False, True]`;
     - an entry of `false` or `"yes"` is refused ("invalid evidence-only entry") and does not lift the stop.
   - The existing `NoWriterCommitTests` (5) and `test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` pass unchanged (§6).
5. **(e) The consumer's route.**
   - **Now (16.12.41):** none to the final close (Q-a). The lawful exits are the two D0 routes. Run 2's non-final close of wave 19 is not one: its handover's `prepare … 20` cannot produce a verification, and this review could not read the guide to see whether a wave 20 holds any selected card.
   - **After CR-01** (`<tk>` = the release carrying it). Every command runs in the consumer worktree at `52a90fbd` or a later commit with only lifecycle changes.
     1. Keep the current context: `cp round2-attempt-context.json round2-attempt-context.pre-evidence-only.json`.
     2. Re-derive it with the same inputs plus the flag, write it to a temporary file, and check that the only difference is `inputs.evidence_only: true`:

        ```text
        python3 <tk>/tools/round_evidence.py repair-preflight --root . --guide docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400.md --verification docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400-verify-report-20261129-0427.md --ledger docs/cycle-state/review-cycle-delivery-20261128-1400-ledger-20261128-1602.md --supplement docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400-measurement-repairs-20261129-0438.md --cards IMPL-02,IMPL-03,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-10,IMPL-11,IMPL-17,IMPL-26 --parked docs/cycle-state/review-cycle-delivery-20261128-1400-decisions-20261128-1400.md#D-34 --parked docs/cycle-state/review-cycle-delivery-20261128-1400-decisions-20261128-1400.md#D-35 --evidence-only
        ```

        Then move it over `round2-attempt-context.json`. Every wave's `launch-input.json` names that path. This declaration is made after dispatch (open question 1).
     3. Re-run the identical final close: `python3 <tk>/tools/wave_driver.py close-round 19 v5r2-w19 --root . --records-root …/cr-v5-1128/wave-driver --workflow-dir … --final --gate-command '…'`, with run 1's argv (§2). Its precondition is that no run was prepared after `v5r2-w19`; otherwise integrate refuses `WAVE_DRIVER_RERUN`.
     4. Write the round-2 implementation report as `## Evidence-only repair` requires: the exact previous report and verification refs; each omitted recording with its command, output and measurement commit (the close's `required-readings.json`); product diff `none` as Git proves it; and the `target-gate.record.json` `full-gate-run-v1` record. Commit it, then run the handover's `launch-verify`, adding every earlier wave's `collect.json` as `--collection` as the handover names.
     - No phase, ledger or Goal edit. The round stays round 2.

## Readings

- **Static:** `test.log` §1. **Consumer records:** §2 (data). **P0/P1:** §3–§4.
- **F0/F2/F1/F3:** §5; see `## Expected effects`.
- **Targeted tests** (§6, on the patch; one process and a fresh `TMPDIR` per selection), all OK:
  - `tests.test_wave_driver_2` 110 (680 s; see the tripwire note), `tests.test_round_close` 183 and `tests.test_wave_driver` 180;
  - `tests.test_round_evidence` 231, `tests.test_round_close_2` 130 and `tests.test_wave_driver_routes` 17;
  - `tests.test_round_close_effect_branch` 23, `tests.test_global_gate_resumption` 18 and `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.
- **Lint** (§7, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §8. **Consumer metadata:** §9. **Patch application:** §10. **Staged gate:** §11.

## What was not done

- **No real `close-round` gate ran.** The stub toolkit stands in for `collect`, `gate-run`, the quality block and `worker_terminal_record.py`, so P1 shows the steps are reached with the right inputs, not that the consumer's Flutter gate passes.
- **`launch-verify`, before-verifier readiness and a protected verifier were not run** on an evidence-only round. The no-op receipts they need are the ones every non-final wave already collects (§2: `collector_status: no-op` for IMPL-26). No `claude` or `codex` process was started.
- **The Codex close path (`tools/codex_wave.py close --final`)** has its own close and was not changed or measured. The consumer uses the Claude `wave_driver.py` path.
- **The consumer's guide, verification report and implementation report were not read**, as the brief requires. So "partial only for a missing recording" is the coordinator's account, and whether a wave 20 holds a selected card is unknown.
- **The whole-tree runner** was not run, as the brief requires.
- **A host-state leak, noticed while pricing and left to the `tests-review` lens** (no `CR-nn` here).
  - `close_round`'s `readings` step calls `claude_models.require_launch_margin(claude_models.capture())`, which reads the host's `~/.claude/cache/model-catalog`. Inside its 600 s margin it calls `claude_models.refresh()`, which sleeps until the cache expires and then runs `claude -p --model … --max-turns 1`.
  - So the stub-toolkit `CloseRoundTests` can start a real headless model call. Here it did: the tripwire logged `claude called -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.`, and `tests.test_wave_driver_2` took 680 s against 81 s twenty minutes earlier (`test.log` §6, Tripwire).
  - It is outside this finding's root cause and outside a subtraction lens.

## Open operator questions

1. **May the consumer's round 2 take the evidence-only entry after dispatch** (Q-e step 2)? The writers were briefed and returned as an evidence-only round, but the context they were prepared with does not say so. The alternative is a fresh evidence-only round 3, which spends another round and 10 waves to produce the same readings.
2. **Is the attempt-context entry enough provenance, or should an evidence-only admission require a committed decision-register entry** (D4, like `--parked`)? Nothing measured asks for D4.
3. **Should CR-01 ship as a 16.12.41 hotfix through P1 under a G-64 admission, or through the full route?** It is outside the inline bound.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `no_writer_commit` and the final-wave stop for every case except an admitted evidence-only round | one stop per accidental zero-byte final wave | recorded measured failure OP-07/E-02 (about 1.5 h, $57.79), narrowed by v57 and v71 and kept by v98 and v116; CR-01 leaves it byte-identical for C1, C2, unadmitted and malformed contexts | `4a80224b`, `6d715b62`; P1 C1/C2 |
| `repair_dispatch_context`'s canonical re-derivation | one `resume_machine` replay per prepare, declare and collect | it is what makes the new entry bound rather than a loose flag (F3) | §5 F3 |
| The blocked handover note "re-plan the wave with the operator" | it does not name the evidence-only route | changing it moves a pinned exact-text test and the start-impl sentence (47,549 B, 24,570 B headroom); the reference sentence CR-01 adds is the route's one home | `test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` |

## Additive recommendations found and dropped

- **A report-preflight reader for the `evidence-only repair` record** (previous refs, omitted recording, product diff `none`). It would be a new check. The fresh verifier owns that judgment.
- **A digest of the attempt context bound at `prepare`.** It would be new state, with no measured hand edit to justify it (open question 2 covers provenance).
- **A next-wave pointer that skips waves holding no selected card.** It is unmeasured here, because the guide was not read.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `743a59607d8a8b16a96f8b06c0e560e7968857d9`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v136.md`
