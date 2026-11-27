# Pragmatic Review — v117

## Review moment
- **Date:** 2026-11-27 10:17:15
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 858ea979d9f37d162a8d59876b3da239dad6bd16 — docs: G-334..G-337 — continue the unattended Codex round trip; v116 CR-02/CR-03 repaired inline and landed; CR-01 proposed
- **Scope:** one consumer stop. A below-floor `IV-nn` was promoted to target work by an observation's target subset. The next verifier, which nobody told about the promotion, carried none of them. After that no observation, correction or resume of that cycle could be written.
  - **Subject.** The consumer is `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102` at `173ec304`, cycle `review-cycle-delivery-20261126-0845`, floor `medium`, toolkit 16.12.28.
    - Round 1's verification `docs/impl-guides/code-review-report-v4-impl-guide-20261126-0845-verify-report-20261127-0040.md` emitted `IV-01`..`IV-03`, all `💡 low`.
    - O(2) (`fce44a5b`) named them in its target subset beside `CR-02`/`CR-03`.
    - Round 2's verification `…-verify-report-20261127-0936.md` verified `IMPL-35` (35/35) and carried nothing, because the IVs are "below the package floor `medium` … so nothing is carried".
  - **Toolkit text read:**
    - `references/review-cycle-phase-contract.py`: `record_iteration` (5530–5700), `_accept_verification`'s carry rule (6690–6830), `_below_floor_iv_refs`, `validate_observation_targets`, `_require_next_snapshot` and `accept_target_iv_guide`;
    - `tools/round_close.py`: `observe`, `_validate_observation_targets`, `_resume_observations`, `resume_machine`'s replay loop, `_decision_closures`, `_guide_links` and `_attempt_report`;
    - `tools/observation_correction.py` (whole), and `tools/wave_driver.py` `launch_verify` (whole);
    - `references/prototype-delivery-phase-machine.md` (the target-IV paragraph and `### Observation metadata correction`), `impl-verify/SKILL.md` (INPUT, dirty-route boundary, `## Carried target IVs`), `impl-guide/SKILL.md` step 5, `review-cycle/SKILL.md` `full` step 3, `references/package-intake.md`, `references/continuous-mode.md` (replay and resume) and `docs/diagnostics/20261001-2255-observation-ledger-repair.md`.
  - **History read:**
    - `git log -S'promotes it to target'` gives `85a68e89` (v86 IMPL-1's repair cycle).
    - The v86 guide's IMPL-1 step 3 planned the opposite: "A target subset that names a held below-floor IV refuses by name". `bcc430db` implemented that refusal.
    - `docs/audits/operator-decisions-20261115-1818-below-floor-iv-promotion.md#G-250` replaced the refusal with promotion. Its stated cause is the frozen Asystent replay, where a committed observation had targeted `…verify-report-20260924-1115.md#IV-24` (low, under `medium`). Its scope is "the 16.12.14 second package's IMPL-1 only", and its operator column reads "coordinator under G-242 and G-162; for Mateusz's review".
    - G-242 itself asks only that a low IV "stays open and visible and does not block the floor terminator".
    - v49–v116 were searched for `promot` together with `below-floor`/`below the floor`. v86 is the only prior subject, and no row covers promotion by a new observation.
  - **Where readings ran.**
    - All readings ran in `…/c30-next-20261116/v117/clone`, a fresh `git clone --shared` detached at the reviewed commit, with `env.sh` sourced and `PLUMBRULE_HOST_GATE_LOCK` set to the private lock. Every command and its output is in `test.log` beside this report.
    - The consumer was read only, through `git log`, `git show` and its `docs/` lifecycle Markdown. No toolkit command ran against it.
    - The consumer's shape was reproduced on the `tests.test_round_close.RoundCloseResumeTests` fixture (floor `medium`) by `probes/test_v117_probe.py`. That file was copied into the clone's `tests/` for each run and removed after. In this reproduction, round 4 verifies IMPL-1, leaves IMPL-2 partial and emits a `💡 low` IV-01 naming the verified IMPL-1. O(1) names `{OP-02, IV-01}`, and round 5 repairs IMPL-2 without carrying anything.
    - Each patch was applied, measured and reverted. The clone holds only this report at the gate.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**A capability with no consumer stopped a finished cycle.** Since `85a68e89`, a *new* observation that names a below-floor IV in `--target-subset` silently makes it target work (E8). Nothing downstream knows this:
- `wave_driver.py launch-verify` hands the verifier no ledger (0 occurrences of `ledger` in `launch_verify`), so the verifier derives target IVs from the floor and carries none.
- `/impl-guide … medium` cards nothing below the floor, so a replan could not card a promoted low IV either.

**The result is a dead end.** The committed O(2) promotes, the committed `…-0936` cannot be replayed (E1), and every route the toolkit offers at 16.12.28 refuses (E2, E3, E5, E6, E7b). Promotion on *replay* has a measured reason to stay: without it the Asystent round-18 replay fails (M1). So the honest subtraction is narrower.

**Two changes, both priced.**
- **CR-01 removes promotion from new rows.** `observe` refuses a target subset naming a held below-floor IV, which is v86's planned rule restored for prospective rows only (+14/−3 in one function, a byte-neutral reference sentence, and a 101-line add-only test).
- **CR-02 recovers the one committed row.** `observe --demote` writes the next observation together with one ordinary `Observation metadata correction` block. That block removes the IVs from the target lineage from the row that first named them, validated through the same oracle (+68/−6, and a 186-line add-only test).
- **No change to `launch-verify`.** Under CR-01 its floor-derived carry is exactly the oracle's.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ⚠️ med. | `references/review-cycle-phase-contract.py` `record_iteration`: "A target subset that names a held below-floor IV promotes it to target work from this observation on", reached for a **new** row through `tools/round_close.py` `observe` → `_validate_observation_targets` → `resume_machine`'s replay loop | **The cost is being paid now.** The consumer's O(2) promoted three low IVs by orchestrator error, and `observe` accepted it silently. The fixture shows the same thing: a prospective O(1) naming the low IV exits 0, and `resume` then reports `verify dirty`, `open_target_ivs [IV-01]` (E8). Nothing that acts on target work learns of the promotion. `launch_verify` takes no ledger (L1), so the verifier derives target IVs from the floor and carries nothing (consumer `…-0936` line 207, "so nothing is carried"). `impl-guide/SKILL.md` step 5 says "create cards only above the threshold", so the package-floor replan cannot card a low IV, and `accept_target_iv_guide` refuses "any other uncarded IV". The only exits are an operator decision committed *before* the next verification (E6b) or the recovery in CR-02. On the consumer: round 2 is verified 35/35 and the closing outcome of 11 findings is blocked behind it | **Nothing a reader relies on.** Promotion of **committed** rows stays, because the check sits on the prospective row only. Without it, `tests.test_asystent_round18_flow` fails two tests ("a direct-only target-IV replan requires its IVs to be the only remaining target-open refs") (M1). With the patch, those tests, `BelowFloorIvTests` (including `test_an_observation_naming_a_below_floor_iv_promotes_it_to_target_work`), `tests.test_round_close_2`, `tests.test_observation_correction` and `CycleScopedReconcileTests` pass: 153 tests, OK (T1). An idempotent re-run of an already-committed row is unaffected, because `resume_machine` nulls `_prospective_observation` for it | **For replay: G-250**, measured on the frozen Asystent history, and kept (`## Priced and kept`). **For a new row: none.** The v86 guide planned a refusal (step 3, test 6(iv)), and G-242 asks only that a low IV "stays open and visible and does not block the floor terminator". G-250 records the replay conflict, not a need to promote from a new row. Its scope is "IMPL-1 only", "for Mateusz's review" | **Refuse promotion by a new row.** In `resume_machine`'s replay loop, the prospective row raises `observe: a target subset cannot name an IV held below the package severity floor (medium): <refs>` when `snapshot.target_subset & machine.below_floor_ivs` is non-empty. The existing `row_anchor` test becomes one named boolean (`tools/round_close.py` +14/−3). `references/prototype-delivery-phase-machine.md` changes its two-line rule byte-neutrally (159 B → 159 B, delivery mandatory path, so no recorded figure moves: T1 `ContextCostTests` OK). `tests/test_round_close_2.py` gains `BelowFloorTargetSubsetTests` (+101/−0), with an `assertEqual` on the exit, the whole stderr line and the unchanged ledger bytes, plus an exit-0 control. (`fix-CR-01.patch`.) **No `--promote-below-floor` flag:** it would only let an operator build the state no actor can discharge (above). **Inline fit: no.** R-bound: "it changes more than one file plus one added-only test file", and it reverses part of a coordinator decision (G-250), which is an operator call. It lands as a card |
| CR-02 | 6 | ⚠️ med. | `tools/observation_correction.py` `derive`: `if row[6] not in {"**empty**", "none", "—"}: _fail("only a completely omitted target subset can be restored")`, together with `correct`'s validation through `resume_machine` against the **live** open set | **Paid now, by the one consumer whose committed row already promoted.** Two answers to "is `IV-01` target work" coexist. The committed O(2) says yes, and the verifier's floor reading says no. Only the first is replayable, and nothing reconciles them. `correct-observation` refuses a non-empty subset (E5). A standalone demotion would deadlock even if admitted. It validates against the live set, so it needs O(3) first ("the open set changed since O(1); write O(2) … first"). Fed the newest snapshot instead, it needs O(3)'s round ("linked completed attempts do not cover ledger baseline + 1 through current cost"). O(3) needs the demotion first (E1) (prototype readings, Q1 (a)) | **Nothing.** The restore case keeps every check it has: `tests.test_observation_correction` passes whole with the patch (T2). A demotion can remove only `IV` refs its row *newly* named (E5d: demoting `OP-02` refuses). It suppresses no redundant row, and the demoted refs cannot stay in the new row's `--target-subset` (E5d). The oracle's retention rule (`validate_observation_targets`, "must retain every still-open target ref") still refuses dropping a real target IV or a still-open target CR, because the corrected history replays through the same `record_iteration` and `_accept_verification`. Original rows and snapshots keep their bytes (E5d: "original rows kept: True") | None for the restore-only condition beyond its own case. `26943a53` built it for "a completely omitted subset in an unchanged open set" (the 2026-10-01 diagnostic). No record weighs a promoted subset, which did not exist until `85a68e89` | **Admit the inverse correction where it can be validated, in the next observation.** `round_close.py observe --demote <IV ref> … --demote-reason <text>` derives one `Observation metadata correction` record. Its `iteration` is the first row naming the refs, and it carries `"demoted"` and `target_subset` = that row's subset minus the demoted refs. The command validates that record and the new row through `resume_machine(_prospective_observation=…, _prospective_correction=…)`, then appends both. `project` removes the demoted refs from that row's subset on, and every later `resume` re-derives the record from Git (`tools/observation_correction.py` +24/−6, `tools/round_close.py` +44/−0). `tests/test_observation_correction.py` gains `BelowFloorDemotionTests` (+186/−0): the consumer shape reaches `verify clean` with the IV in `open_below_floor_ivs` and the spent rounds unchanged, and demoting a CR refuses. (`fix-CR-02.patch`.) This is a code path. It is admitted only because the brief asks for the route and no subtraction recovers committed history (M1). **Inline fit: no** (R-bound as CR-01, and a lifecycle-recovery route is an operator decision). It lands as a card, after or with CR-01 |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v117.md#CR-01` | whether `observe` refuses a new target subset naming an IV held below the package floor | From the repository root run `python3 -m unittest tests.test_round_close_2.BelowFloorTargetSubsetTests.test_observe_refuses_a_target_subset_naming_a_below_floor_iv`. This is an exact structural reading: unittest's own result line over an `assertEqual` on the exit status, the whole stderr line and the ledger bytes | `FAILED (errors=1)` at `858ea979`, where the test is absent (F0). With the test alone it is `FAILED (failures=1)`, `(1, ['round close blocked: observe: a targ…'], …) != (0, [], …)` (F2). With `fix-CR-01.patch` it is `OK` (F1). |
| `docs/audits/pragmatic-review-report-v117.md#CR-02` | whether a promoted below-floor IV that no verifier carried can leave the target lineage with the next observation | From the repository root run `python3 -m unittest tests.test_observation_correction.BelowFloorDemotionTests.test_observe_demotes_a_promoted_below_floor_iv_no_verifier_carried`. This is an exact structural reading: unittest's own result line over an `assertEqual` on the correction record, `resume`'s phase, IV sets and spent rounds | `FAILED (errors=1)` at `858ea979`, where the test is absent (F0). With the test alone it is `FAILED (errors=1)`, because argparse refuses `--demote` (F2). With `fix-CR-02.patch` it is `OK` (F1). |

## Questions answered

1. **Recovery: at 16.12.28 no route resumes this ledger. At 16.12.29 with CR-02, one `observe` call does, and it spends nothing.**

   | Route | 16.12.28 | 16.12.29 (CR-02, with or without CR-01) | Evidence left | Round / budget | Does resume replay it |
   |---|---|---|---|---|---|
   | (a) demote correction | **refused.** `correct-observation --iter 2` stops at "only a completely omitted target subset can be restored" (E5). Admitting it inside `correct-observation` alone deadlocks, because its validation needs O(3) and O(3) needs it (prototype: "write O(2) … first"; with the newest snapshot, "linked completed attempts do not cover ledger baseline + 1 through current cost") | **works** as `observe --iter 3 … --demote` (E5d): exit 0, then `resume` gives `verify clean`, `open_target_ivs []`, `open_below_floor_ivs [IV-01]`, spent 5. That is exactly the state the control without the mistake reaches (E4) | O(3)'s row and snapshot, plus one appended `## Observation metadata correction` JSON block. The block binds the original commit `fce44a5b`, the ledger, row and snapshot SHA-256 values, the demoted refs and the reason. O(2) and its snapshot keep their bytes | no round spent: 2 of 5 stays. Nothing is refunded, and no verdict changes | yes. `project` re-derives the record from Git on every `resume` (E5d: a second `resume` reads the same state) |
   | (b) operator decision row for IV-01..03, plus a fresh round-2 verification over the same report | **refused.** A decision committed now closes nothing at `…-0936`: "its decision … was not committed by `<V5 commit>`, the commit that first wrote it" (E6, `_decision_closures`). A second verification of `…-impl-report-20261127-0859.md` is refused by the reader ("carried target IV must retain an original ref from the exact predecessor") and by resume ("implementation guide or feedback differs from verification") (E7b). `impl-verify` INPUT also makes reusing the same implementation report "an operator gate" that "produces `blocked`" | unchanged (refused) | n/a | n/a | n/a. It would have worked only with the decision committed *before* `…-0936` (E6b: `verify clean`). That decision also closes the IVs globally (`open_below_floor_ivs []`), which is a product decision nobody took |
   | (c) a fresh verification that carries them | **refused.** `…-0936` is committed, so a carrying successor over the same report is (b)'s E7b. Had `…-0936` carried them (E7), the cycle would be `verify dirty` with "target-IV replan required" | unchanged | n/a | at least 1 of the 3 remaining rounds, and the replan at floor `medium` cards no low IV (`impl-guide` step 5). It would end in (b) or a floor change anyway | n/a |
   | (d1) remove replay promotion from the oracle | n/a | would fix this ledger with no consumer command | none | none | it breaks the Asystent replay (M1). **Refused** |
   | (d2) stay BLOCKED, or start a successor package | the committed terminal ledger `review-cycle-delivery-20261126-0845-ledger-20261127-0135.md` (`a255bfef`, at `b9170f1b`) predates round 2. A fresh terminal attestation reads `resume`, which refuses (E3 shape). `ledger-init --cost-predecessor` "refuses … any record once delivery reports exist" (`references/package-intake.md`) | as 16.12.28 | the existing BLOCKED ledger only | the closing outcome of `CR-01`..`CR-11` never runs in-cycle | n/a |

   **Recommended consumer route (after CR-02 is released; CR-01 is recommended in the same release).** In the consumer checkout at `173ec304`, clean and committed, run once:

   ```bash
   T=<toolkit checkout at the release carrying CR-02>
   C=/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102
   L=$C/docs/cycle-state/review-cycle-delivery-20261126-0845-ledger-20261126-1013.md
   G=docs/impl-guides/code-review-report-v4-impl-guide-20261126-0845.md
   V1=docs/impl-guides/code-review-report-v4-impl-guide-20261126-0845-verify-report-20261127-0040.md
   V2=docs/impl-guides/code-review-report-v4-impl-guide-20261126-0845-verify-report-20261127-0936.md
   python3 $T/tools/round_close.py observe --root $C --ledger $L --guide $G \
     --iter 3 --delivery-round 2 --phase verify --round-cost 1 --progress-render \
     --gate none --terminator none \
     --previous $C/docs/cycle-state/evidence/round-1/review-cycle-delivery-20261126-0845-ledger-20261126-1013-open-refs-2.json \
     --demote "$V1#IV-01" --demote "$V1#IV-02" --demote "$V1#IV-03" \
     --demote-reason "O(2) (fce44a5b) named three low IVs under the medium floor by orchestrator error; the round-2 verifier carried none"
   ```

   - **No `--target-subset`.** `CR-02` and `CR-03` left the open set at `…-0936`, and the IVs are demoted, so the required set is empty (as in E5d).
   - **`--round-cost`** is the cycle's own per-round cell. O(2) recorded `1`, and `observe` does not derive it.
   - **Then:**
     1. Stage exactly the ledger and the new `docs/cycle-state/evidence/round-2/review-cycle-delivery-20261126-0845-ledger-20261126-1013-open-refs-3.json`.
     2. Commit them through `python3 $T/tools/lifecycle_gate_dispatch.py --root $C --path <ledger> --path <snapshot> --execute --then-commit --message-file <msg>`, the route O(2) took (its `Gate-Receipt`).
     3. Run `python3 $T/tools/round_close.py resume --root $C --guide $G --verification $V2 --ledger $L`. The fixture predicts `verify clean`, the three IVs in `open_below_floor_ivs`, and the closing outcome via `wave_driver.py launch-outcome` as `next_action`.
   - **What stays the same.** The IVs stay open and visible as global legacy, exactly what G-242 and the round-2 verifier say. This route is predicted from the fixture and has not been run on the consumer: the brief keeps it read-only.
2. **Defects.**
   - **(i) Silent promotion by `observe` → CR-01, a refusal with no flag.** A `--promote-below-floor` flag (option i-b, +1 argument and +1 condition) keeps a door open that leads nowhere. A promoted low IV needs a replan card, and the package-floor planner never writes one. So the confirmed state would still end in an operator decision row. The refusal makes the orchestrator's error impossible rather than confirmable. An operator who wants low IVs worked lowers the floor for a new package or answers them by decision row, and both routes exist today.
   - **(ii) `launch-verify` hands the verifier no target IVs → no change** (dropped below).
     - Under CR-01 every target IV of a new chain is derivable from the verification reports alone: at or above the floor, or naming a downgraded card. That is what the verifier already reads.
     - Only committed history can still hold a promoted IV, and CR-02 recovers it.
     - The additive alternative is a `--ledger` input, a `resume` call before dispatch and a payload field. It changes every `launch-verify` payload's bytes and digest, so every retained `payload_sha256` comparison moves, to inform a verifier about a state CR-01 forbids.
   - **Pinning tests.** CR-01: `BelowFloorTargetSubsetTests`, plus the unchanged `BelowFloorIvTests` promotion test and `tests.test_asystent_round18_flow`, which keep replay promotion pinned. CR-02: `BelowFloorDemotionTests` (two tests), plus `tests.test_observation_correction` whole for the restore case.

## Readings

- **C1 (consumer, read-only):**
  - The ledger's O(2) row (Iter 2, round 1, `verify`) has the target subset `CR-02`, `CR-03`, `…-0040.md#IV-01`, `#IV-02` and `#IV-03`. It holds no `Observation metadata correction` block (`grep -c` → `0`).
  - `fce44a5b` touched exactly the ledger, the stage table and `docs/cycle-state/evidence/round-1/…-open-refs-2.json`.
  - `…-0040` lines 956–958 hold the three `💡 low` rows. Line 978 reads "**Open target IVs:** IV-01, IV-02, IV-03 (all low)", and line 981 reads "the three low IVs are below the filter and stay open in this report".
  - `…-0936` line 207 reads "No earlier target IV is open: … so nothing is carried", and line 224 reads "**Open target IVs:** none". It records `Delivery round: 2 of 5`.
  - The Goal's `**Round bound:** 5`. The commit `a255bfef` is the BLOCKED terminal ledger written at `b9170f1b`, before round 2.
- **L1:** `sed -n 6467,7160p tools/wave_driver.py | grep -c -i ledger` → `0`. `LaunchVerifyInputs` has no IV or ledger field. The verifier's instruction is `/impl-verify {guide} {report}`.
- **E1–E8 (P0, the reviewed commit):**
  - E1: `observe` O(2) with `--target-subset IV-01` gives "a repair verification must carry every target IV open on entry … missing [IV-01]", the consumer's second refusal.
  - E2: with `OP-02` added, it gives "outside the set: ['docs/audits/source.md#OP-02']", the consumer's first refusal.
  - E3: `resume` at V5 gives "O(1) cardinality/digest does not bind … write O(2) with round_close.py observe first", the consumer's resume refusal.
  - E4: the control (O(1) without the IV) gives `observe` exit 0, then `verify clean`, `open_below_floor_ivs [IV-01]`, spent 5.
  - E5: `correct-observation --iter 1` gives "only a completely omitted target subset can be restored".
  - E6: a decision row committed after V5 gives "omits held target IV … but its decision … was not committed by …, the commit that first wrote it".
  - E6b: the same row committed before V5 gives `verify clean`, `open_below_floor_ivs []`.
  - E7: had V5 carried the IV, the result is `verify dirty`, "target-IV replan required".
  - E7b: a V6 over the same I5 with previous head V5 gives the reader error "carried target IV must retain an original ref from the exact predecessor", and resume's "implementation guide or feedback differs from verification".
  - E8: a prospective O(1) naming the low IV gives exit 0, then `verify dirty`, `open_target_ivs [IV-01]`.
- **E5d, E8′ (both patches, `V117_DEMOTE=1`):**
  - E5d: `--demote OP-02` gives "a demotion removes only IVs this observation newly named as targets". `--target-subset IV-01 --demote IV-01` gives "a demoted IV cannot stay in --target-subset". `--demote IV-01` gives exit 0, "original rows kept: True", and 1 correction block. `resume` (twice) gives `verify clean`, `open_target_ivs []`, `open_below_floor_ivs [IV-01]`, spent 5.
  - E8′: the prospective O(1) is refused with CR-01's message. E1–E7b are unchanged.
- **M1:** with `promoted = frozenset()` in `record_iteration`, `tests.test_asystent_round18_flow` and `BelowFloorIvTests` give `FAILED (failures=3)` (both Asystent tests: "a direct-only target-IV replan requires its IVs to be the only remaining target-open refs"). Unmutated, the same targets give `Ran 10 tests`, OK.
- **T1:** with `fix-CR-01.patch`, `tests.test_round_close_2`, `tests.test_observation_correction`, `tests.test_asystent_round18_flow`, `BelowFloorIvTests` and `CycleScopedReconcileTests` give 153 tests, OK. `ContextCostTests`, `PerFileClaimInContextBudgetTests`, `tests.test_version_consistency` and `ProseAssertionSubjectTests` give 91 tests, OK. `mypy tools/round_close.py` is clean.
- **T2:** with `fix-CR-02.patch` alone, `tests.test_observation_correction`, `tests.test_round_close_2`, `tests.test_asystent_round18_flow` and `CycleScopedReconcileTests` give 146 tests, OK.
- **T3:** with both patches, `tests.test_observation_correction`, `BelowFloorTargetSubsetTests`, `LandedTargetIVResumeTests`, `BelowFloorIvTests`, `ContextCostTests` and `tests.test_version_consistency` give 137 tests, OK. `ruff format --check` and `ruff check` are clean, and `mypy` on both tools is clean.
- **F0/F2/F1:** see `## Expected effects`. Each line is in `test.log`.
- **Prototype (Q1 (a)):** `correct-observation --demote` validated through `resume_machine` gives "O(1) cardinality/digest does not bind … write O(2) … first". Fed the newest retained snapshot, it gives "linked completed attempts do not cover ledger baseline + 1 through current cost". The prototype was reverted, and CR-02 is the replacement.
- **R-bound:** `inline_repair_bound` gives "it changes more than one file plus one added-only test file" for both patches. The numstats are `2 2` `references/prototype-delivery-phase-machine.md`, `101 0` `tests/test_round_close_2.py` and `14 3` `tools/round_close.py`; and `186 0` `tests/test_observation_correction.py`, `24 6` `tools/observation_correction.py` and `44 0` `tools/round_close.py`.
- **Patches:**
  - `fix-CR-01.patch` `71943a054d1573cb852169d4bdf46bab28709057e68c9fe93d2c8eb208e4bcc0`.
  - `fix-CR-02.patch` `028b2a3808665dc8b6c6b790b88ae826a4845f2b9cfb923b22e5dc6141d1f98e`.
  - Each passes `git apply --check` at the reviewed commit, and they apply together (T3).

## Open operator questions

1. **CR-01 narrows G-250 to committed history.** New rows refuse, and replayed rows still promote. Accept it as the 16.12.14 IMPL-1 rule G-250 left "for Mateusz's review"?
2. **CR-02 adds one recovery route.** Release it, so that the consumer cycle reaches its closing outcome with no round spent? The alternative is to leave that cycle at its BLOCKED terminal ledger.
3. **Is a decision row the consumer's answer instead?** Only if IV-01..03 should close rather than stay open as legacy. It no longer recovers `…-0936` by itself (E6) and would need CR-02 anyway.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| G-250 promotion of a **committed** row | 7 lines in `record_iteration` (5576–5579, 5638–5642) | Recorded measured failure: the Asystent round-18 replay refuses without it (M1, G-250's Context) | `85a68e89`; M1 |
| `_accept_verification`'s "a repair verification must carry every target IV open on entry" | one refusal, the one the consumer hit | It is what stops a repair round from silently dropping a mandated replan ("the mirror image of the loss the replan-ordering refusal closes"). CR-02 corrects the input it read, not the rule | phase contract 6740–6760 |
| `_decision_closures`' anchor (a decision must hold its bytes at the omitting artifact's first write) | the E6 refusal | "A later decision therefore never rewrites the history before it." E6b shows the route works when the decision comes first | `tools/round_close.py` `_decision_closures` docstring |
| `correct-observation`'s restore-only checks (unchanged open set, no deltas, nonempty prior subset) | 6 lines | Kept unchanged for the restore case. CR-02 bypasses them only for a demotion, whose own checks replace them | `docs/diagnostics/20261001-2255-observation-ledger-repair.md` |

## Additive recommendations found and dropped

- **`launch-verify` reads the ledger and hands the verifier its open target IVs (defect ii).** Dropped as additive. CR-01 makes the verifier's floor reading complete for every new chain (Q2).
- **A `--promote-below-floor` confirmation flag on `observe`.** Dropped. It is additive, and it confirms a state the package-floor planner cannot discharge (Q2).
- **Wording, for the `impl-verify` and `review-cycle` lenses.** `…-0040` wrote "**Open target IVs:** IV-01, IV-02, IV-03 (all low)" in its Recommendation while stating that they stay below the filter. `review-cycle/SKILL.md` `full` step 3 says "Record those IVs in `O(n)`". Both plausibly led the orchestrator to name them. That belongs to the lens owning report wording. It is noted for routing, and is not a row here.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `858ea979d9f37d162a8d59876b3da239dad6bd16`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v117.md`
