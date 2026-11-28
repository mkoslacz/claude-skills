# Pragmatic Review — v126

## Review moment
- **Date:** 2026-11-28 19:07:01
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 0b3dd2ea9c3ef6fa6840d1a10604d6231bb644b1 — release: 16.12.36 — clean PR export, conventions up front, post-stop and multi-row outcome repairs
- **Scope:** why `round_close.py resume` refuses a decision committed after a terminal stall stop when the cycle runs a target-IV replan, and whether a decision row appended to a register created before the stop is the cause.
  - **Subject.** The consumer session `szallas-cr-v5-cycle` reported it on 16.12.36. It was treated as data.
    - `resume … --ledger docs/cycle-state/review-cycle-direct-change-20261127-1640-ledger-20261127-1644.md` exits 1 with "resume: this cycle's open set moved after the terminal stall stop at O(7): docs/impl-guides/operator-findings-20261127-1332-design-token-migration-impl-guide-20261127-1640-verify-report-20261127-2136.md#IV-03; only a held target ref closed by a decision first written after O(7) may leave, and no observation may follow a stop".
    - The current guide is `…-impl-guide-20261127-1640-verify-report-20261127-2136-impl-guide-20261127-2143.md`. That name is a direct-only target-IV replan whose Source is the verification that emitted `IV-03`.
    - The coordinator's hypothesis was that `_closed_after_stop` and `_decision_closures` anchor "first written after the stop" to the decision file's first commit instead of the row's first commit. Under that reading, the cycle-state decision register (first written in `cddc2513`, before O(7)) could never qualify.
  - **Consumer metadata read** (the brief's exception; no file content was read):
    - `git log --follow` on the register lists 13 commits, from `cddc2513` to `62160107`. On the ledger it lists 18 commits, with O(7) at `0b94fd9c` (2026-11-28 08:46:35).
    - `git show --stat 62160107` ("reject the design-token migration IV-03 by operator decision (D-21, "D1-A")") lists two paths. It **adds** `docs/audits/operator-decisions-20261128-1150-token-iv03-rejected.md` (24 lines). It appends one line to `docs/cycle-state/…-decisions-20261127-1640.md`.
    - `git show --stat 0b94fd9c` lists the ledger line and `…-open-refs-7.json`. So O(7) keeps its committed snapshot.
  - **Toolkit text read:**
    - `tools/round_close.py`: `_closed_after_stop`, `_decision_closures`, `_decisions_by_identity`, `_history`, `_first_write`, `_adding_commit`, `_row_commit`, `_require_committed_lifecycle_corpus`, `_late_reading_scope`, and in `resume_machine` the post-stop retry, `replay_observations`, the target-IV replan branch and the final reconcile.
    - `references/review-cycle-phase-contract.py`: `TargetIVDecisionClosure`, `accept_target_iv_guide` (it sets `open_target_ivs = {}` and records the guide's Sources as `target_findings`), `record_iteration`, `_check_decision_closures` and `validate_observation_targets`.
    - `references/finding_guard.py`: `ARTIFACT_ROOTS`, `DECISION_ROOTS`, the `## Finding decisions` parser, `analyze` (planned-work conflict and abandoned planning) and the immutability check.
    - `references/review-lifecycle.md` `## Finding decisions`, `references/continuous-mode.md` `## Durable run state`, `add-to-cycle/SKILL.md`, `review-cycle/SKILL.md`, `references/inline-repair.md`, and `CLAUDE.md` "Lifecycle".
  - **History read:**
    - `git log -S'held = frozenset(machine.open_target_ivs) | effect_pending_refs(machine)'` gives `b610c3a7` (v122 CR-01).
    - `-S'def test_a_decided_target_that_is_no_held_iv_still_refuses'` gives the same commit.
    - `-S'Decision and failure rows may be written mid-wave'` gives `fda533f5` (2026-10-09).
    - v49–v125 were searched for `target_open_refs`, `open_target_ivs`, `decided target`, `target finding`, `row's first`, `first written after`, `decision register`, `appended row` and `append-only`.
      - v122 and v123 hit on the post-stop rule. Both kept a decided target that is not an `open_target_ivs` entry refused. That was the shipped fixture's `OP-02`, under the v122 brief's rule. Neither measured a target-IV replan.
      - The other hits (v50–v120) concern other readers. v125 is not committed.
      - So this is not a duplicate.
  - **Where readings ran.**
    - Two fresh `git clone --shared` checkouts under `…/c30-next-20261116/v126/`, both detached at the reviewed commit. `clone-f0` stays pristine (P0). `clone` carries `fix-CR-01.patch` (P1).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` under the session scratchpad (`run.sh`).
    - The fixtures are the shipped `tests.test_round_close.build_replan_history` and `tests.test_terminal_owner_3.TerminalOwnerStallTests`. Both are temporary Git repositories, and no test reads another repository.
    - The probe is `probes/probe_v126.py`, and every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.36

## Summary

**The hypothesis is refuted. The refused ref is a replan's Source IV, and the post-stop reading does not count it as held.**
- The consumer's decision is a **new** `docs/audits/operator-decisions-…` file first written in `62160107`, after O(7). So its file first-write and row first-write are the same commit. Q1 reproduces the exact refusal with a new decision file.
- The cycle-state register line in the same commit is read by no lifecycle reader:
  - `finding_guard.ARTIFACT_ROOTS` covers only `docs/audits/` and `docs/impl-guides/`;
  - `## Finding decisions` closes nothing outside `docs/audits/`.
- The real cause is in `_closed_after_stop` (v122). It admits only `open_target_ivs ∪ effect_pending_refs`. `accept_target_iv_guide` empties `open_target_ivs` and moves the replan's Source IVs into the guide's target refs, so IV-03 is "no held target ref". At the stall the fixture reads `open_target_ivs: []`.

**Before a stop, nothing is wrong.** An observation releases a decided target ref as an ordinary `left(n)`, because `validate_observation_targets` retains only prior targets still open (Q1, `replan-pre-terminal`). Only the post-stop path, which cannot observe, has the defect.

**One subtraction.** CR-01 drops the exclusion for one class of ref: an IV in the stopping O(n)'s target refs (`pointers.target_open_refs`) is held as well.
- Every other part of the rule is unchanged, and so is every other refusal. A decided OP target, an entering ref, a decision first written before the stop, a row appended to a pre-stop report, a shallow clone, a move with an edit and a hidden entry still refuse.
- Size: +2/−0 in `tools/round_close.py` (one docstring line, one code line), plus one TestCase of four tests added to `tests/test_round_close_2.py`.
- `inline_repair_bound` returns `None`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `_closed_after_stop`: `held = frozenset(machine.open_target_ivs) \| effect_pending_refs(machine)` leaves out an IV the stopping O(n) targets. After a direct-only target-IV replan, its Source IVs sit only there, because `accept_target_iv_guide` resets `open_target_ivs`. Test home: `tests/test_round_close_2.py` | **Paid now by the consumer cycle, and by every replan that stalls and then ends its Source IV by decision.** On the shipped replan fixture (P0, `replan-fresh`), round 6 is on the replan guide with IMPL-4 (Source `V4#IV-01`) partial, and O(6)/O(7) leave nothing. That stalls the cycle: `resume` exits 0 with `blocked`/`stall`, `open_target_ivs: []`. A new `docs/audits/operator-decisions-20260101-1800-iv-rejected.md` rejecting `V4#IV-01` is then committed, beside a one-line cycle-state register append, as in `62160107`. `finding_guard open` then lists nothing, and `resume` exits 1 with "resume: this cycle's open set moved after the terminal stall stop at O(7): docs/impl-guides/first-guide-verify-report-20260101-1100.md#IV-01; only a held target ref closed by a decision first written after O(7) may leave, and no observation may follow a stop". That is the consumer's text with the fixture's ref. `observe` refuses after a stop (v122), so nothing can record the decision. The same masking turns the named anchor refusal into this generic one, for a decision written before the stop and for a row appended to a pre-stop report | **Nothing a reader relies on.** Only an `#IV-` ref of the stopping row's target subset joins `held`. It still leaves only through `_decision_closures`: a reader-admitted decision, a corpus identical to HEAD, a non-shallow history, and a report first written strictly after `_row_commit` of the stopping O(n). These refuse exactly as at 16.12.36 (P1): a decided OP target (`test_a_decided_target_that_is_no_held_iv_still_refuses`, `test_an_own_ref_leaving_beside_an_unrelated_review_still_refuses`), an entering own ref, and a cycle that has not stopped. A decision written before the stop and a row appended to a report first written before the stop now refuse **by name**, where 16.12.36 masked them with the generic line. The shallow, moved-with-an-edit and skip-worktree/assume-unchanged pins (`LandedTargetIVResumeTests`, `DischargedCardResumeTests`) pass unchanged | **For a held target ref leaving only through a decision first written after the stop, kept and reused:** `b610c3a7` (v122 CR-01) and `8d48353a`. **For refusing a decided OP target after a stop, kept:** v122's brief rule, pinned by the two tests named here. **For leaving out a replan's Source IV: none.** v122 and v123 measured only the unreplanned stall fixture, where every target IV is in `open_target_ivs` | **Survivor: `_decision_closures` with its first-write anchor.** In `_closed_after_stop`, add `held \|= {ref for ref in machine.pointers.target_open_refs if "#IV-" in ref}` and one docstring line. No contract, message, ledger, guard or state change. `fix-CR-01.patch` numstat: `2 0` `tools/round_close.py`; `148 0` `tests/test_round_close_2.py` (new `ReplanSourceDecisionAfterStallTests`, four tests). **Inline fit: yes by the bound.** `inline_repair_bound` returns `None` for the patch and for the code file alone (one file within 3 lines, one added-only test file). As for v116 and v120, a toolkit `CR-nn` still needs the G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`) before the inline route applies. Otherwise the route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v126.md#CR-01` | whether, after a stall on a target-IV replan, a decision first written after the stop that rejects the replan's Source IV leaves `resume` reading `blocked`/`stall`/`next_attempt` null with that IV in `closed_after_stop`, while a decision written before the stop, a row appended to a report written before the stop, and a new decision beside that append refuse by name | From the repository root run `python3 -m unittest tests.test_round_close_2.ReplanSourceDecisionAfterStallTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the resume JSON tuple and the exact exit status, stdout and stderr | `FAILED (errors=4)` at `0b3dd2ea`, where the class is absent (F0). With the test hunk alone it is `FAILED (failures=4)`. The positive gets the generic "this cycle's open set moved after the terminal stall stop at O(7)" refusal, and each of the three negatives gets that same text in place of the named anchor refusal (F2). With `fix-CR-01.patch` it is `OK` (F1) |

## Questions answered

1. **(a) Reproduction** (`probes/probe_v126.py`; P0 output in `probes/out/p0.txt`, P1 in `probes/out/p1.txt`).
   - **The fixture.** `build_replan_history(bound=8)` uses the canonical replan name `first-guide-verify-report-20260101-1300-impl-guide-20260101-1400.md`. O(6) and O(7) of round 6 hold `{V4#IV-01}` and leave nothing, and each keeps its committed snapshot, as `0b94fd9c` does. A cycle-state register `docs/cycle-state/fixture-cycle-decisions-20260101-0900.md` with row `D-01` is committed before everything else.
   - **`replan-control`:** `resume` exits 0 with `{"closed_after_stop": {}, "next_attempt": null, "open_set_cardinality": 1, "open_target_ivs": [], "phase": "blocked", "stop_reason": "stall"}`.
   - **`replan-fresh`, the consumer's real shape:** a new `docs/audits/operator-decisions-20260101-1800-iv-rejected.md` (rejected) plus a `D-21` line appended to the register, in one commit. `open refs: []`. At P0, `resume` exits 1 with the generic line quoted in CR-01. `replan-fresh-only` (no register line) gives the same text, so the register has no part in it.
   - **The brief's shape on the canonical reader.** In `replan-register-audits`, a `rejected` row for `V4#IV-01` is appended (with its Handoff Scope ref) to `docs/audits/operator-decisions-20260101-1330.md`, which was first written before the stop.
     - `finding_guard.py check --base <pre-append>` exits 1 with "ERROR: docs/audits/operator-decisions-20260101-1330.md: committed lifecycle artifact is immutable; write a new file".
     - At P0, `resume` gives the same generic line.
     - At P1, it gives "resume: the open set after the terminal stall stop omits held target ref docs/impl-guides/first-guide-verify-report-20260101-1100.md#IV-01, but its decision (docs/audits/operator-decisions-20260101-1330.md) was not first written after <stop>, the commit that first wrote O(7), which still holds it".
   - **The brief's shape on the cycle-state register.** In `replan-register-state`, the rejection row is appended only to the register. `open refs` still lists `V4#IV-01`, and `resume` exits 0 with the unchanged stall at P0 and at P1. The register closes nothing.
   - **The unreplanned controls (v122/v123's fixture):**
     - `plain-fresh`: a new decision file closes the held `IV-01`. It exits 0 with `closed_after_stop` `{IV-01: docs/audits/operator-decisions-20260101-1300.md}` at P0 and at P1.
     - `plain-register`: the row is appended to a pre-stop report with one earlier row (a rejected unrelated `CR-01`). Already at P0 this gives the named anchor refusal, and the guard reports the same immutability error. That is the only fixture where the hypothesis's mechanism applies. There it refuses an edit of a committed artifact, which is what it should do.
   - **`replan-pre-terminal`:** the same decision before any stop, and O(6) records `V4#IV-01` in `left`. `resume` exits 0 with `phase: verify dirty`, `next_attempt: 7`. The ordinary path has no defect.
2. **(b) Who owns appending, and which readers admit it.**
   - **The cycle-state decision register** is owned by `references/continuous-mode.md` `## Durable run state`. It says "Decision and failure rows may be written mid-wave, but `round_close.py integrate` admits those register changes only when committed bytes are preserved and complete table rows are appended directly after the last table line". `review-cycle/SKILL.md` (line 354) and `add-to-cycle/SKILL.md` (line 90) point to it. `references/review-lifecycle.md` does not cover this register.
   - **A finding decision** is owned by `references/review-lifecycle.md` `## Finding decisions`: "Rows live under exactly this heading in a `docs/audits/` report; the checker refuses the section elsewhere". The immutability rule ("write a new file") applies to every committed lifecycle artifact.
   - **The readers.**
     - `finding_guard` never reads `docs/cycle-state/` (`ARTIFACT_ROOTS`). A `## Finding decisions` section outside `docs/audits/` "closes nothing".
     - Its base-free `open`/`analyze` does read a row appended to a `docs/audits/` report. `check --base` refuses that change as an immutable rewrite (Q1).
     - The live set dropped IV-03 because of the new `docs/audits/` file in `62160107`, not because of the register line.
   - **So the brief's first candidate repair is an addition with no reader.** It would bind "first written" to the row. The only appended rows the canonical reader sees are rows the guard refuses. Rows the guard admits are in a register that no reader parses.
3. **(c) The smallest central repair is CR-01.** It does not change the anchor.
   - **Why the target subset.** `_closed_after_stop` runs after the replay, so `machine.pointers.target_open_refs` is the stopping O(n)'s exact target subset. That is the set the stop hands over as unresolved. `validate_observation_targets` requires every prior target that is still open to stay in it. In the consumer, the open IV-03 is therefore in O(7)'s target subset, by the same rule that admitted O(7).
   - **Why only `#IV-` refs.**
     - `TargetIVDecisionClosure` admits `IV-` and `EFF-` identities only. Mutation M1 below drops the filter, and an OP target then raises "'docs/audits/source.md#OP-02' must name a IV- identity".
     - The decided-OP refusal is v122's pinned rule. CR-01 keeps it.
   - **The pre-terminal `TargetIVDecisionClosure` path does not share the defect.** An observation never needs a closure for a target ref. It needs one only for an `open_target_ivs` IV, which a replan already clears, and the replan branch has its own closure anchored on the guide's first write.
   - **Every existing refusal still holds.**
     - A row edited in place, or appended: the guard's immutability, and in `resume` the named anchor refusal.
     - A move with an edit: `_first_write`.
     - A shallow clone, and a hidden entry: `_decision_closures`.
     - A decision written before the stop: the anchor.
     - The targeted modules in `## Readings` pin these.
4. **(d) The pins** (`tests.test_round_close_2.ReplanSourceDecisionAfterStallTests`, all new).
   - **Positive.** `test_a_decision_after_the_stall_closes_the_replans_source_iv`: the stall reads `("blocked", "stall", None, [], {})`. After a new decision it reads `("blocked", "stall", None, [], {V4#IV-01: FRESH})`.
   - **Negative, a decision before the stop.** `test_a_decision_written_before_the_stall_refuses` names `FRESH` in the anchor refusal.
   - **Negative, an existing report edited after the stop.** `test_a_row_appended_to_a_report_written_before_the_stall_refuses`: a row is appended to the fixture's pre-stop landed decision report, and the refusal names that report.
   - **Negative, a post-stop decision together with an edit of an earlier report.** `test_a_new_decision_beside_an_edit_of_an_earlier_report_refuses`: the new decision plus the same append, and the refusal names the earlier report.
   - **Mutations** (`test.log` §4, each alone, then restored):
     - M1 drops the `#IV-` filter. It reddens both v122/v123 decided-OP pins.
     - M2 drops the added line. It reddens all four new tests.
5. **(e) The consumer's command after the fix.** Run the refused command again, unchanged, from the consumer worktree:

   ```text
   python3 <resolved-toolkit>/tools/round_close.py resume --root . \
     --guide docs/impl-guides/operator-findings-20261127-1332-design-token-migration-impl-guide-20261127-1640-verify-report-20261127-2136-impl-guide-20261127-2143.md \
     --verification <the same …-verify-report-20261128-0840.md path as the refused run> \
     --ledger docs/cycle-state/review-cycle-direct-change-20261127-1640-ledger-20261127-1644.md
   ```

   - **Expected:** exit 0 and `"phase": "blocked"`, `"stop_reason": "stall"` and `"next_attempt": null`. `"closed_after_stop"` should be `{"docs/impl-guides/operator-findings-20261127-1332-design-token-migration-impl-guide-20261127-1640-verify-report-20261127-2136.md#IV-03": "docs/audits/operator-decisions-20261128-1150-token-iv03-rejected.md"}`. `"next_action"` should read the STALL line.
   - **Not measured on the consumer.** This expectation rests on two things the metadata shows but does not prove. First, `62160107` must descend from `0b94fd9c`; both are on the worktree's history, with a 3 h gap. Second, `IV-03` must be in O(7)'s target cell (the retention rule above). If either is false, the anchor refusal names the decision report, or the generic line stays.
   - The terminal attests through the same `resume_machine`. It was not run on the replan fixture (see `## What was not done`).
6. **Every option, priced, including doing nothing.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing (16.12.36) | 0 lines. Every stalled target-IV replan whose operator ends the Source IV by decision is stuck: it cannot resume, observe or attest at its tip. The only exit is v122's worktree-and-cherry-pick terminal, at the pre-decision commit. Named anchor refusals stay masked as the generic line | keeps every refusal | refused |
   | **D1 = CR-01**: the stopping row's target IVs are held | +2/−0 code, +148/−0 test lines, 0 contract or message lines, 0 state | admits only an `#IV-` target ref closed by a post-stop decision under the unchanged anchor; unmasks the named refusals | proposed |
   | D2: anchor "first written" to the row's first commit (the brief's first candidate) | about +25 lines: blob walk per first-parent commit, row-byte and earlier-row checks, and tests | the subject is unchanged (its decision file is new, and the cause is `held`); rows it would admit are refused by the guard's immutability check or are not read at all | rejected: an addition with no reader |
   | D3: an explicit operator route (a post-stop decision observation) | v122's B2: a new transition after BLOCKED and a change to the frozen v1 attestation | records the decision in the ledger | rejected: v122 already priced and refused it |
   | D4: D1 for every target ref, OPs included | `_closed_after_stop` would need a second closure type, because `TargetIVDecisionClosure` refuses OP identities (M1). Two pins flip | widens v122's pinned rule beyond the subject | operator question 1 |

## Readings

- **P0/P1 probes** (`probes/out/p0.txt`, `probes/out/p1.txt`; `test.log` §5). With SHAs masked, P0 and P1 differ only in `replan-fresh` and `replan-fresh-only` (exit 1, generic → exit 0, `closed_after_stop`) and in `replan-register-audits` (generic → named anchor refusal). All other scenarios are byte-identical.
- **F0/F2/F1** (§1–§3): see `## Expected effects`.
- **Mutations M1/M2** (§4). After both, the clone's diff is again `2 0` / `148 0`.
- **Targeted tests, `fix-CR-01.patch`** (§6; one process and a fresh `TMPDIR` per module). These are the touched test module, the modules that replay stops, decisions, replans and observations through `resume_machine`, the terminal owner and the prose-assertion sweep. All 13 are OK, 561 tests in total:
  - `tests.test_round_close_2` 126 and `tests.test_round_close` 180;
  - `tests.test_terminal_owner_3` 43, `tests.test_terminal_owner` 47 and `tests.test_terminal_owner_2` 4;
  - `tests.test_resume_closures` 33 and `tests.test_observation_correction` 21;
  - `tests.test_round_close_effect_branch` 23 and `tests.test_round_close_outcome_resume` 51;
  - the three `tests.test_delivery_flow_e2e*`, with 17, 4 and 2 tests;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.

  The whole-tree runner was not run (brief).
- **Lint (patched clone, §7):** `ruff format --check .` ("330 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 54 source files"), all exit 0.
- **R-bound** (`probes/bound.py`, `probes/out/bound.txt`): `inline_repair_bound` over `[('148', '0', 'tests/test_round_close_2.py'), ('2', '0', 'tools/round_close.py')]` gives `None`, and `None` for the code file alone.
- **Patch:** `fix-CR-01.patch` passes `git apply --check` in `clone-f0` at the reviewed commit (§8).
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path (§9).

## What was not done

- **The public `terminal` on the replan fixture.** The fixture's owner transport is in `tests.test_terminal_owner_2.TerminalOwnerReplanTests`, which has no stall. The terminal replays through the same `resume_machine`, and `tests.test_terminal_owner_3` (every v122/v123 stall pin) passes under P1.
- **No consumer content was read, and no consumer command was run.** The ancestry of `62160107` over `0b94fd9c` and O(7)'s target cell are inferred (Q5).

## Open operator questions

1. **Should a decided OP target also leave after a stop (D4)?** Before a stop it leaves as an ordinary `left(n)`. v122 pinned it as refused after a stop, and CR-01 keeps that pin.
2. **Should CR-01 ship inline, under a G-64 admission, or through P1 or the full route?** It fits the numeric bound.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `_decision_closures`' file first-write anchor (`8d48353a`, `b610c3a7`) | one `git log --follow` per decision report | the canonical reader reads decisions only from `docs/audits/` reports, which are immutable once committed. So a report's first write is its rows' first write, and a later append is a rewrite the guard refuses | Q1 `replan-register-audits`, `plain-register` |
| The decided-OP refusal after a stop | one subset test | v122's pinned rule; M1 shows that admitting an OP needs a second closure type | Q3, operator question 1 |
| The generic "open set moved after the terminal stop" refusal | one message | after CR-01 it fires only for a delta no rule admits; the named anchor refusal now reaches its own cases | P1 |
| The cycle-state register's append rule (`fda533f5`) | `round_close.py integrate` row checks | it holds the run's deferred questions; no lifecycle reader treats its rows as finding decisions, and none needs to | Q2 |

## Additive recommendations found and dropped

- **Row-level first-write anchoring (D2).** That is an addition. See Q2 and Q6.
- **Teaching `finding_guard` to read `## Finding decisions` rows from cycle-state registers.** That would add a second decision store beside `docs/audits/`, which `CLAUDE.md` forbids without a measured failure.
- **A prose note in `continuous-mode.md` that a register D-row closes no finding.** That is documentation, and the guard's own refusal text already states it for `## Finding decisions`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `0b3dd2ea9c3ef6fa6840d1a10604d6231bb644b1`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v126.md`
