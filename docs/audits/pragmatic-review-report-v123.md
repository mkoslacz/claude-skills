# Pragmatic Review — v123

## Review moment
- **Date:** 2026-11-28 13:00:39
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 3ad6c84bbeecf5effb36405e17e45c48a67a62fe — release: 16.12.35 — a committed decision after a terminal stop keeps the stop resumable and attestable
- **Scope:** one consumer stop after 16.12.35, and the one check that causes it. After a terminal stop, a ref outside the cycle enters or leaves the live open set. The snapshot-less newest-row check in `resume` compares the stopping row with the whole live set, so `resume` and `terminal` refuse. `observe` also refuses, because no observation may follow a stop.
  - **Subject.** Reported by the consumer cycle session `cr-v4-cycle` on 16.12.35. It was treated as data, and the consumer repository was not read.
    - O(7) holds 178 refs, and the live set holds 201. They differ in two ways. The decision-closed target `IV-03` has left (D-21). And 24 refs `docs/audits/code-review-report-v5.md#CR-01…#CR-24` have entered, from an unrelated whole-tree review committed after the stop.
    - `resume` refuses with "O(7) cardinality/digest does not bind the reconstructed canonical set; the open set changed since O(7); write O(8) with round_close.py observe first".
    - v122 named this as its open operator question 2. The coordinator decided it as G-162 (continuous mode): a ref outside the cycle's membership that enters or leaves after a terminal stop must not block `resume` or `terminal`. An own ref entering after the stop still refuses, and so does an own ref leaving without an admitted post-stop decision.
  - **Toolkit text read:**
    - `tools/round_close.py`: `resume_machine`, including:
      - the `_resume_observations` call and its post-stop retry (v122);
      - `cycle_membership` and `member`;
      - the `outside` set fed to `record_iteration`;
      - `refuse_after_stop`;
      - the final reconcile (`own`, `outside`, `moved`, "A ref outside the cycle never refuses");
      - `closed_after_stop`;
      - the `open_outside_cycle` output.
    - Also in `tools/round_close.py`: `_resume_observations` (the snapshot-less newest-row check and its hint), `_historical_outcome_snapshots`, `_closed_after_stop`, `_decision_closures`, `_row_commit` and `observe` (the snapshot writer). Then `tools/observation_correction.py` `_snapshot` (the snapshot binds its row's digest cell and is read at the row's first-write commit), the `wave_driver.py` caller with `_effect_pending_only=True`, `references/inline-repair.md`, and `CLAUDE.md` "Lifecycle" and "Current state".
  - **History read:**
    - `git log -S'A ref outside the cycle never refuses'` gives `0e2db3e3` (2026-10-13). The final reconcile has treated outside refs as never refusing since then.
    - `-S'def _historical_outcome_snapshots'` gives `70b80d7e` (2026-10-02). The committed snapshot reader exists, but only closing-outcome histories use it.
    - `-S'{ledger.stem}-open-refs-'` gives `9214183b` (2026-09-28). Since then, every `observe` retains a snapshot named for its ledger.
    - `-S'the open set changed since O('` gives `cb29313c` (v119), `58ae2997` and `dc31ccfb`. None of them argues that an outside ref must refuse after a stop.
    - v49–v122 were searched for `outside the cycle`, `unrelated report`, `unrelated finding`, `outside refs`, `open_outside_cycle`, `snapshot-less`, `newest-row check` and `_historical_outcome_snapshots`. v94, v103 and v122 hit. v94 and v103 concern Source tuples and closing `landed` rows, not this check. v122 raises it only as operator question 2 and its "B1 + outside refs" option, so this is not a duplicate.
  - **Where readings ran.**
    - All readings ran in two fresh `git clone --shared` checkouts under `…/c30-next-20261116/v123/`, both detached at the reviewed commit. `clone-p0` stayed unpatched (P0). `clone` carries `fix-CR-01.patch` (P1). Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` under the session scratchpad, outside every Git work tree (`run.sh`).
    - The subject is reproduced on the shipped stall fixture, `tests.test_terminal_owner_3.TerminalOwnerStallTests`: round 4 of bound 5, O(2) and O(3) leave nothing, so O(3) stalls with `{SOURCE}#OP-02` and `{V}#IV-01` held.
    - The probe `probes/probe_v123.py` drives the public `observe`, `resume` and `terminal` commands. It runs in two modes. In `--snapshots`, O(2) and O(3) keep the committed `round-close-open-refs-v1` snapshot that `observe` writes, committed with the row as in a live cycle. In `--no-snapshots`, it uses the hand-written rows alone.
    - The outputs are `probes/out/p0.txt` and `probes/out/p1.txt`. Every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.35

## Summary

**The check that refuses never reads what the cycle recorded.** After a stop, `resume` compares the stopping row with the whole live open set. That is the snapshot-less newest-row check in `_resume_observations`. The live set includes every unrelated review committed after the stop.
- The final reconcile already sorts refs into the cycle's own and outside refs. An outside ref never refuses there (`0e2db3e3`). The newest-row check never gets that far.
- v122's retry reads back only the decided targets, so a delta of decision plus outside refs still fails it.
- The stopping row's committed snapshot is the set the row recorded. It is bound to the row's digest cell and read at the row's first write, exactly as closing-outcome histories already read it (`_historical_outcome_snapshots`, `70b80d7e`).

**One subtraction.** CR-01 drops the unconditional whole-set comparison for one case: after a replay stop, when the row's committed snapshot exists.
- The retry reads the stopping row as its snapshot recorded it. The final reconcile then classifies the delta as own or outside.
- An outside-only delta keeps the stop. An own delta is admitted only through `_closed_after_stop`, unchanged from v122. Anything else refuses by name, without the "write O(n+1) with round_close.py observe first" hint, because `observe` refuses after a stop.
- Code cost: `tools/round_close.py` +67/−21. It reuses the existing snapshot reader, plus one scope that keeps the old refusal first whenever the retried replay fails before it stops. v122's decided-target reading stays as the fallback for ledgers without a snapshot. 5 of the 44 committed ledgers here have no snapshot for their newest row, all from before 2026-09-28.
- A cycle that has not stopped refuses byte-identically to 16.12.35.
- The patch is outside the inline bound.

**The consumer's route at 16.12.35 still works.** A `terminal` run from a worktree detached at the stopping row's commit attests the stall, even with both the decision and the unrelated review committed after the stop. The branch tip keeps refusing even after the ledger commit is cherry-picked onto it (Q4).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `resume_machine`: the post-stop retry after the snapshot-less newest-row check of `_resume_observations` ("O(n) cardinality/digest does not bind the reconstructed canonical set; the open set changed since O(n); write O(n+1) with round_close.py observe first"). It reads only the live set plus the newest row's decided targets (v122), and never the stopping row's committed snapshot. The survivors are `_historical_outcome_snapshots` (`70b80d7e`) and the final reconcile's own/outside split (`0e2db3e3`). Test home: `tests/test_terminal_owner_3.py` `TerminalOwnerStallTests` | **Paid now by the consumer cycle, and by every stopped cycle in a repository that keeps reviewing.** On the shipped stall fixture with committed snapshots, P0 at 16.12.35 gives these readings. (1) A committed `rejected` row for the held `IV-01`, then a committed unrelated `docs/audits/code-review-report-v5.md` with CR-01..CR-03: `resume` and the public `terminal` both exit 1 with "resume: O(3) cardinality/digest does not bind the reconstructed canonical set; the open set changed since O(3); write O(4) with round_close.py observe first". `observe --iter 4` exits 1 with "resume: O(4) follows the terminal stall stop; history after a stop is contradictory". (2) The unrelated review alone, without the decision: the same refusal. (3) An unrelated CR-01 that O(2)/O(3) held, rejected after the stop: the same refusal. The hint names a command that refuses. The only exit is the worktree terminal (Q4) | **Nothing a reader relies on.** The stop stays (P1). (1) `resume` reads `blocked`/`stall`/`next_attempt` null, with `closed_after_stop` `{IV-01: decision}` and `open_outside_cycle` listing the CR refs. The terminal attests `stall` with `unresolved_target_refs` as they were at the stop. (2) The same, with `closed_after_stop` `{}`. (3) The same. These still refuse, now by name, without the hint: an IV of this cycle entering beside the unrelated review, and the target `OP-02` leaving without an admissible decision. Byte-identical to 16.12.35: `observe --iter 4` after the stop, every `--no-snapshots` scenario, and a cycle that has not stopped (`not-stopped`: O(2) only, then the unrelated review, which refuses with the hint at P0 and P1). v122's anchor pin and positive pin pass unchanged | **For refusing history after a stop, kept:** `dc31ccfb`. **For an outside ref never refusing, kept and reached:** `0e2db3e3` (the final reconcile). **For reading a row as its committed snapshot recorded it, kept and reused:** `70b80d7e` (`_historical_outcome_snapshots`). **For refusing an outside ref after a stop: none.** v122 kept that refusal only because its brief's rule asked it to, and it priced this widening as "B1 + outside refs" (v122 Q5), which G-162 now decides | **Survivors: `_historical_outcome_snapshots` and the final reconcile.** In the post-stop retry, read the newest row's committed snapshot through `_historical_outcome_snapshots(root, ledger, rows[-1:])`, and replay from it. If it is absent, uncommitted, rewritten or not bound to the row, fall back to v122's decided-target reading. The prospective `observe` row never reads one. After the replay: no stop raises the original refusal unchanged. A new scope, `_late_reading_scope` (a `ContextVar` holder around `resume_machine`), also raises the original refusal when the retried replay fails in any other way before a stop. So a history the newest-row check refused at 16.12.35 refuses with the same text whenever its replay does not reach a stop. That shape was measured: without the scope, `tests.test_observation_correction.ObservationCorrectionTests.test_zero_without_independent_closure_is_not_a_correction` reads "ledger target subset must retain every still-open target ref …" in place of "cardinality/digest does not bind" (first T1 run, `probes/targeted-first-patch.out`). After a stop, a delta made only of outside refs keeps the stop. An own delta that `_closed_after_stop` admits keeps it too. Any other own delta raises "resume: this cycle's open set moved after the terminal {reason} stop at O(n): {refs}; only a held target ref closed by a decision first written after O(n) may leave, and no observation may follow a stop". No ledger write, no contract change, no new state. `fix-CR-01.patch` numstat: `67 21` `tools/round_close.py`; `139 13` `tests/test_terminal_owner_3.py` (three new tests, two pins changed, one helper flag). **Inline fit: no** (R-bound: "it changes more than one file plus one added-only test file"; the code file alone changes by more than 3 lines). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v123.md#CR-01` | whether, after a replay stall with committed snapshots, an unrelated review entering (with or without a committed decision closing the held IV) leaves `resume` reading `blocked`/`stall` and the terminal attesting the stall, while an own ref entering or an own ref leaving without an admissible decision refuses by name without the observe hint | From the repository root run `python3 -m unittest tests.test_terminal_owner_3.TerminalOwnerStallTests.test_an_unrelated_review_after_the_decision_keeps_the_stall_attestable tests.test_terminal_owner_3.TerminalOwnerStallTests.test_an_unrelated_review_alone_keeps_the_stall_attestable tests.test_terminal_owner_3.TerminalOwnerStallTests.test_an_own_ref_leaving_beside_an_unrelated_review_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_ref_entering_after_the_stall_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decided_target_that_is_no_held_iv_still_refuses tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decision_after_the_stall_keeps_the_stall_attestable tests.test_terminal_owner_3.TerminalOwnerStallTests.test_a_decision_the_stalling_row_still_holds_refuses tests.test_resume_closures.EffectDecisionResumeTests.test_a_stalled_history_is_not_sent_to_observe`. This is an exact structural reading: unittest's own result line over `assertEqual` on exit statuses, exact stderr lines, the resume phase, stop reason, `closed_after_stop` and `open_outside_cycle`, and the terminal's stall attestation | `FAILED (errors=3)` at `3ad6c84b`, where the three new tests are absent (F0). With the test hunks alone it is `FAILED (failures=5)`: both positives get the 16.12.35 "O(3) cardinality/digest does not bind …" refusal, and the three refusal pins get it in place of the named post-stop refusal (F2). With `fix-CR-01.patch` it is `OK` (F1) |

## Questions answered

1. **(a) The subject reproduces on the shipped fixture** (`probes/probe_v123.py`; P0 = `clone-p0` at `3ad6c84b`; literal outputs in `probes/out/p0.txt`).
   - **Control (`--snapshots`).** Stall only. `resume` exits 0 with `{"phase": "blocked", "stop_reason": "stall", "spent_rounds": 4, "round_bound": 5, "open_target_ivs": ["…first-guide-verify-report-20260101-1100.md#IV-01"], "next_attempt": null, "next_action": "STALL: operator must re-scope or end the work; no further attempt is admitted", "open_set_cardinality": 2, "closed_after_stop": {}}`, and the public terminal exits 0 with `{"stop_reason": "stall", "state": "blocked", "spent_rounds": 4, "round_bound": 5}`.
   - **Positive, decision plus unrelated review (`subject`).** After the stall, a committed `docs/audits/operator-decisions-20260101-1300.md` rejects `IV-01`. Then a committed `docs/audits/code-review-report-v5.md` with CR-01..CR-03 lands. The live set is `['docs/audits/code-review-report-v5.md#CR-01', '…#CR-02', '…#CR-03', 'docs/audits/source.md#OP-02']`.
     - `observe --iter 4 … --previous open-refs-3.json` exits 1: "round close blocked: resume: O(4) follows the terminal stall stop; history after a stop is contradictory".
     - `resume` exits 1: "round close blocked: resume: O(3) cardinality/digest does not bind the reconstructed canonical set; the open set changed since O(3); write O(4) with round_close.py observe first".
     - The public `terminal` exits 1 with the same line, before any owner.
   - **The variant with only the unrelated review (`unrelated`)** gives the same three refusals, byte for byte. The live set still holds `IV-01`.
   - **An outside ref leaving (`unrelated-left`).** An unrelated CR-01 is open before the stall and held by O(2)/O(3). `resume` at the stall exits 0 with `blocked`/`stall`, `open_set_cardinality` 3. A decision rejecting CR-01 is committed after the stop. Then `resume` and `terminal` exit 1 with the same "O(3) cardinality/digest does not bind …" line.
   - **Every scenario gives the same text with `--no-snapshots`.** The subject does not depend on snapshots.
2. **(b) The smallest central repair is to read the stopping row's committed snapshot.**
   - **Why the snapshot and not a subtraction.** Subtracting non-member refs that entered before the snapshot-less check needs three things the live set does not hold:
     - which outside refs were already open at O(n), which a real O(n) holds by construction;
     - which outside refs left after the stop (`unrelated-left`);
     - an order for each, read from first writes.

     The snapshot holds the first two exactly, and its commit is the third. It is bound to the row's digest cell and read at the row's first-write commit (`observation_correction._snapshot`). The reader already exists and is already trusted for closing histories (`_historical_outcome_snapshots`).
   - **What is reused unchanged.** The final reconcile then does the classifying, with no new code. `own` is `cycle_membership` ∪ the terminal target lineage, `outside` never refuses, and `moved` is the cycle's own delta. `_closed_after_stop` is v122's, unchanged.
   - **Cycles without committed snapshots exist and keep a fallback.** `probes/snapshot_census.py` over this repository's 44 committed ledgers found the newest row's snapshot tracked for 39. The 5 without one are `docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md` (O(29)) and the four `review-cycle-direct-change-20260917-1137-ledger-*` ledgers. All predate `9214183b` (2026-09-28), which introduced ledger-named snapshots. The shipped stall fixture rows are hand-written and carry none either.
     - The fallback is v122's decided-target reading, unchanged. A decision-only delta passes there (v122's pins). A delta that includes an outside ref still refuses without a snapshot, because nothing the row retained can separate it.
     - `--no-snapshots` reads are byte-identical at P0 and P1 for every probe scenario.
   - **The hint.** When the retry replays and the replay stops, the old 16.12.35 refusal ("… write O(n+1) with round_close.py observe first") is never raised. The patch names the moved refs instead.
     - The hint stays where the replay never runs: a ledger with no committed snapshot whose delta the decided-target reading cannot rebuild (P1 `--no-snapshots` `subject`, `unrelated`, `own-entered`, `own-left`). It also stays on a corrupted row (`test_a_corrupted_stall_observation_still_refuses`). In those cases nothing can know whether a stop happened.
     - It also stays, correctly, where the replay does not stop (`not-stopped`), because `observe` is admitted there.
   - **What the terminal attests.** The handover is the stop's own. In P1 `subject`, the terminal ledger reads `stop_reason: stall`, `unresolved_target_refs: docs/audits/source.md#OP-02, …#IV-01`, `target_open_refs: [docs/audits/source.md#OP-02, …#IV-01]`. That is the state at the stop. The CR refs appear only in `resume`'s `open_outside_cycle`, which is where the reconcile already reports outside refs.
3. **(c) The pins.** Everything is in `tests/test_terminal_owner_3.py` `TerminalOwnerStallTests`. `observe()` gains `snapshots: bool = False`, which writes each row's `round-close-open-refs-v1` snapshot into the row's own commit.
   - **New, positive:** `test_an_unrelated_review_after_the_decision_keeps_the_stall_attestable`. Public `resume` gives (`blocked`, `stall`, `None`, `{IV-01: decision}`, the three CR refs as `open_outside_cycle`). The public terminal passes `assert_stall_terminal(bound=5, budget="available")`.
   - **New, positive:** `test_an_unrelated_review_alone_keeps_the_stall_attestable`. The same, with `closed_after_stop` `{}`.
   - **New, negative, an own ref leaving:** `test_an_own_ref_leaving_beside_an_unrelated_review_still_refuses`. With snapshots, the unrelated review lands and the target `OP-02` is rejected. The terminal refuses with "resume: this cycle's open set moved after the terminal stall stop at O(3): docs/audits/source.md#OP-02; only a held target ref closed by a decision first written after O(3) may leave, and no observation may follow a stop", and no owner is called.
   - **Changed, negative, an own ref entering (deliberately, per G-162):** `test_a_ref_entering_after_the_stall_still_refuses`. Its intent is kept: an IV of a report naming this cycle (`Parent cycle`, `Goal doc`) enters and refuses. It now also commits the unrelated review and retains snapshots, so it proves that an outside ref neither refuses nor masks the own one. The expected text is the named refusal listing `…reader-adjudication-fixture-20260101-1400.md#IV-01` and `…#IV-01`, in place of 16.12.35's hint text.
   - **Changed, text only:** `test_a_decided_target_that_is_no_held_iv_still_refuses`. This is the no-snapshot fallback, OP-02 rejected. The replay stops, so the expected refusal drops the observe hint and names `docs/audits/source.md#OP-02`.
   - **Unchanged and green:** `test_a_decision_after_the_stall_keeps_the_stall_attestable`, `test_a_decision_the_stalling_row_still_holds_refuses`, `test_a_corrupted_stall_observation_still_refuses`, and `tests.test_resume_closures.EffectDecisionResumeTests.test_a_stalled_history_is_not_sent_to_observe`.
   - **Mutation readings** (`probes/out/mutations.txt`, the eight named tests):
     - M1: removing the post-stop moved/admitted refusal reddens the three refusal pins.
     - M2: removing the snapshot read reddens both positives, plus the two snapshot-based refusal pins, which fall back to the old text.
     - M3: re-raising the 16.12.35 refusal with its hint after a stop reddens the three refusal pins.
     - M5: letting the scope re-raise the replay's own error reddens `tests.test_observation_correction.ObservationCorrectionTests.test_zero_without_independent_closure_is_not_a_correction`, which is unchanged and is the scope's pin.
4. **(d) The 16.12.35 route still works with both commits after the stop** (P0 `worktree`, `--snapshots` and `--no-snapshots`).
   - At the branch tip, `resume` exits 1 with "… O(3) cardinality/digest does not bind …".
   - From a linked worktree detached at the stopping row's commit, `resume --root <worktree>` exits 0 with `blocked`/`stall`, and the public terminal rooted there exits 0 with `{"stop_reason": "stall", "state": "blocked", "spent_rounds": 4, "round_bound": 5}`. The worktree holds neither the decision nor the unrelated review.
   - Its ledger commit cherry-picks onto the branch cleanly, and the tree stays clean. `resume` at the branch tip still exits 1 with the same line.
   - So it is the same workaround v122 recorded. The attestation binds an Admission HEAD that is not the branch tip, and the branch keeps a refusing `resume`.
   - At P1 `--snapshots`, the branch tip reads `blocked`/`stall` both before and after the cherry-pick. At P1 `--no-snapshots`, the worktree route stays the only route, as at P0.
5. **Every option, priced, including doing nothing.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | C0: do nothing (16.12.35) | 0 lines. A stopped cycle cannot be resumed or attested at its tip once any unrelated review lands, or any unrelated finding closes. In a repository that keeps reviewing, that is every stopped cycle that waits. The consumer needs the worktree and cherry-pick route (Q4), and the hint names a command that refuses | keeps every refusal; contradicts G-162 | refused |
   | **C1 = CR-01**: read the stopping row's committed snapshot in the post-stop retry, and let the existing reconcile classify | +67/−21 in `tools/round_close.py`, +139/−13 test lines, 0 contract lines, 0 ledger writes, 0 new readers | covers outside refs entering and leaving, beside a decision or alone; own deltas refuse by name; no-snapshot ledgers and unstopped cycles byte-identical | proposed |
   | C2: subtract non-member refs from the live set before the snapshot-less check | about +15 lines: a first-write order read per outside report (`_adding_commit` after `_row_commit`), plus a second reader to add back outside refs that left, from decisions written after the stop. Not built | needs no snapshot, so it would also cover the 5 legacy ledgers. But it re-derives from history what the snapshot already holds, and a missed leaving direction refuses | rejected: more surface, and a second source of the same set |
   | C3: drop the whole-set comparison for the newest row whenever a committed snapshot exists, stopped or not | about −5 lines against C1 | an unstopped cycle with an outside ref entering would resume instead of being told to observe. That is broader than G-162, and it drops the hint where `observe` is admitted. Not measured against the suites | rejected: out of the decided scope |
   | C1 + strip the hint wherever the newest-row check fails | about +3 lines | would also drop the hint where the replay never ran (no snapshot, corrupted row), which is the only case where `observe` might be admitted | rejected: the hint is wrong only when the stop is known |

## Readings

- **P0/P1 (`probes/probe_v123.py`; `probes/out/p0.txt`, `probes/out/p1.txt`; `test.log` §1–§2).** Scenarios `control`, `subject`, `unrelated`, `unrelated-left`, `own-entered`, `own-left`, `not-stopped` and `worktree`, each with `--snapshots` and `--no-snapshots`.
  - With the commit SHAs masked, P0 and P1 differ only in `--snapshots` `subject`, `unrelated`, `unrelated-left`, `own-entered`, `own-left` and `worktree`, as stated in Q1–Q4.
  - `--snapshots` `control` and `not-stopped`, and every `--no-snapshots` scenario, are byte-identical.
- **Snapshot census (`probes/snapshot_census.py`, `test.log` §3):** `ledgers=44 newest-row snapshot tracked=39 missing=5 unreadable=0`.
- **F0/F2/F1:** see `## Expected effects`; `probes/out/f.txt`, `test.log` §4.
- **Mutations M1, M2, M3, M5:** `probes/out/mutations.txt`, `test.log` §5.
- **T1, `fix-CR-01.patch` (`probes/targeted.out`, `test.log` §6, one process and a fresh `TMPDIR` per module):** all 64 modules that `targeted_gate_modules` selects for the two patched paths (`probes/selection.py`) pass, 3,634 tests in total. Among them: `tests.test_round_close` 180, `tests.test_round_close_2` 122, `tests.test_resume_closures` 29, `tests.test_terminal_owner_3` 43, `tests.test_observation_correction` 21, the three `tests.test_delivery_flow_e2e*` 23, and `tests.test_lightweight_contract` 130 (the prose-assertion sweep). A first run on an earlier version of the patch, without `_late_reading_scope`, failed one test, `tests.test_observation_correction` (`probes/targeted-first-patch.out`). The scope was added, and every module was then rerun from scratch. The whole-tree runner was not run (brief).
- **Lint (patched clone):** `ruff format --check .` ("327 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 53 source files"), all exit 0 (§7).
- **R-bound (`probes/bound.py`, §8):** `inline_repair_bound` over the numstat `139 13`, `67 21` gives "it changes more than one file plus one added-only test file". Over the code file alone it gives "it changes tools/round_close.py by more than 3 added or removed lines".
- **Patch:** `fix-CR-01.patch` passes `git apply --check` at the reviewed commit in `clone-p0` (§9). SHA-256 `1e157d6b1dcf601198e883069bf46df86c8c6a5bd0de06ddfc5f6d28b7562d76`.
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path (§10).

## Open operator questions

1. **Release CR-01 as a 16.12.36 hotfix through P1 or the full route?** It does not fit the inline bound. Without it the consumer's only route is the worktree terminal and cherry-pick (Q4).
2. **Should a stopped ledger with no committed snapshot also tolerate outside refs** (option C2)? Five legacy ledgers here qualify, all from cycles before 2026-09-28. For them CR-01 keeps v122's reading, and an outside ref there still refuses with the old hint.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `refuse_after_stop` (`dc31ccfb`) | one refusal per post-stop row, round, replan or attempt | it is what makes the replayed stop terminal truth; CR-01 writes no row after it, and `observe --iter 4` still refuses | P1 `subject`, `unrelated` |
| `_closed_after_stop` and its first-write anchor (v122) | one `git log --follow` per decision report | reused unchanged; it is still the only way an own ref may leave after a stop | `test_a_decision_the_stalling_row_still_holds_refuses`; P1 `own-left` |
| v122's decided-target fallback | one set comprehension | 5 of 44 committed ledgers have no newest-row snapshot, and the shipped fixtures have none | snapshot census; v122's positive pin |
| The snapshot-less newest-row check and its observe hint | one digest comparison | it still refuses every unstopped drift, with the hint `observe` there admits | P1 `not-stopped` |

## Additive recommendations found and dropped

- **Backfilling snapshots for the five legacy ledgers.** That would add committed evidence, and it would rewrite the provenance of finished cycles.
- **Adding `open_outside_cycle` to the frozen v1 terminal attestation.** That is a contract addition, and no reader needs it: `resume` already reports it.
- **A prose note in `review-cycle/SKILL.md`** that unrelated reviews may land after a stop. That is documentation, and after CR-01 no reader needs it.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `3ad6c84bbeecf5effb36405e17e45c48a67a62fe`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v123.md`
