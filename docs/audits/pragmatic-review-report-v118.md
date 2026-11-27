# Pragmatic Review — v118

## Review moment
- **Date:** 2026-11-27 11:51:35
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 0ea5105ef64a140159ff78da8ea6d07bde852a65 — docs: G-340..G-343 — v117 CR-01/CR-02 landed (P1); consumer low IVs stay legacy; resume re-measurement refusal to v118
- **Scope:** one toolkit stop. `resume` refuses the committed re-measurement verification of the 16.12.29 unattended-start cycle, which follows the route `CLAUDE.md` "Lifecycle" names.
  - **Subject.** Guide `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md`, ledger `docs/cycle-state/review-cycle-direct-change-20261126-1835-ledger-20261126-2049.md` (O(1) committed, round bound 5).
    - Round 1: implementation report `…-impl-report-20261126-2310.md` (Source: guide, `none`) and verification `…-verify-report-20261126-2335.md` (IMPL-1 verified, IMPL-2 and IMPL-3 partial, `IV-01`).
    - Run `c30-gu-r2-w1` (reservation `539c2936`) was measure-only, and `close-round` stopped at `wave 1: blocked — no writer commit` (kept by v116 Subject 3).
    - `docs/audits/operator-decisions-20261127-0903-gu-remeasurement.md#G-333` authorized a fresh `/impl-verify` on the round-1 implementation report. That verification is `…-verify-report-20261127-1033.md` (`40ebad40`): Source `[guide, …-impl-report-20261126-2310.md, …-verify-report-20261126-2335.md]`, `**Delivery round:** 1 of 5`, IMPL-1 and IMPL-2 verified, IMPL-3 partial, `IV-01` carried.
  - **Toolkit text read:**
    - `tools/round_close.py`: `_attempt_report`, `_guide_links`, `expected_previous_head`, `verification_measurement_errors`, `resume_machine` (the rounds check, `verification_by_round`, `inside_round`, `replay_observations` and the link loop) and `observe`;
    - `references/review-cycle-phase-contract.py`: `begin_implementation_attempt`, `accept_implementation`, `accept_verification` and `_accept_verification`;
    - `tools/report_preflight.py`: `chain_head_errors`, `remeasurement_declaration_errors` and the "a re-measurement pass reuses the committed implementation report" comment in `draft_errors`;
    - `tools/inner_redispatch.py` (`_effective_limit_as_of`, `replay_cycle_identities`) and `references/execution-cost-controls.md` (`## Internal dispatch cost`);
    - `impl-verify/SKILL.md` (the two-argument contract and `**Re-measurement uses the original guide.**`), `CLAUDE.md` "Lifecycle" and `references/inline-repair.md`.
  - **History read:**
    - `git log --diff-filter=A -- tools/round_close.py` gives `a25e9fc6` (2026-09-06). `git log -S'implementation guide or feedback differs from verification'` and `git log -S'def resume_machine'` both give `288cd96e` (2026-09-21).
    - `git log -S'Such a pass necessarily' -- CLAUDE.md` gives `f908d1c8` (2026-08-19), the commit of the `…-0805` re-measurement itself. The route was written down before `resume` existed.
    - `git log -S"re-measurement's own previous head"` gives `c2d4cb01` (2026-09-30): the implementation-side reader `expected_previous_head` learned the route nine days after `resume` and was never mirrored into `_attempt_report`.
    - A scan of every committed verification whose `**Source:**` is a three-member tuple (149 of them) finds two implementation reports verified twice: this cycle's `…-2310`, and `round-28-register-reader-impl-guide-20260909-1949-impl-report-20260909-2211.md` (`…-2303`, then `…-0028`, committed 2026-09-10, before `resume`). `…-1108-verify-report-20260804-1416.md` has no three-member Source, and `…-0805-verify-report-20260819-0241.md` records `**Goal doc:** none`, so neither is a Goal-package chain.
    - v49–v117 were searched for `feedback differs from verification`, `_attempt_report` and `reus…implementation report`. v117's E7b measured the same refusal on a consumer-shaped fixture (a V6 over the same I5 with previous head V5) and routed nothing from it. v94 read `_attempt_report` for another subject. No row covers this refusal.
  - **Where readings ran.**
    - All readings ran in `…/c30-next-20261116/v118/clone`, a fresh `git clone --shared` detached at the reviewed commit, with `env.sh` sourced, `PLUMBRULE_HOST_GATE_LOCK` set to the private lock and `TMUX`/`TMUX_PANE` unset. Every command and its output is in `test.log` and `probes/` beside this report.
    - `probes/subject.sh` runs `resume` and `observe` on the live subject inside the clone. Each `observe` was reverted at once (`git checkout` of the ledger, removal of the new snapshot). Nothing was committed.
    - The patch was applied, measured and reverted. The clone holds only this report at the gate.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**Two readers of one value disagree, and the narrower one stops the cycle.** The value is the previous verification-chain head an implementation report's Source must name.
- `expected_previous_head`, which `preflight`, publication and `chain_head_errors` apply, says a re-measurement's own previous head is the first verification of the attempt, "never the attempt's". For `…-2310` it returns `none`, which is what `…-2310` records.
- `_attempt_report`, which `resume` and `observe` apply, restates the rule as "the named report itself when its Source is `[guide, previous head]`", taking the previous head of the *verification* being replayed. For `…-1033` that is `…-2335`, so it refuses (P0).

**The documented route is not stale.** It predates `resume`, the implementation side was taught it on 2026-09-30, and the subject followed it exactly. Behind `_attempt_report` sit two more refusals of the same shape: the oracle accepts a verification only after a new implementation (`Phase.VERIFY`, "implementation evidence newer than the chain head"), and `resume` requires one delivery round per link. A re-measurement has neither.

**One change, priced.** CR-01 makes the narrow reader agree with the survivor, and lets `resume` replay a re-measurement as one more verification of the same attempt. It costs no round, admits no new attempt, and writes no new state (+89/−21 in `tools/round_close.py`, +15/−4 in the phase contract, and a 207-line add-only test). With it the subject reaches "write O(2) with round_close.py observe first" (P2), and `observe --iter 2` exits 0 (P3).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `_attempt_report` (`expected = [guide_id, canonical_ref(previous or "none")]`, called from `_guide_links` with the replayed verification's own previous head), `resume_machine` (`rounds == list(range(baseline + 1, …))` over every link, and the link loop's unconditional `begin_implementation_attempt` / `accept_implementation`), and `references/review-cycle-phase-contract.py` `_accept_verification` (`self.phase is not Phase.VERIFY`, `evidence.implementation_order <= self._last_verified_implementation_order`) | **Paid now by the subject cycle.** `resume` at `…-1033` exits 1 with "resume: implementation guide or feedback differs from verification" (P0). The round-1 head cannot stand in either: "supplied verification has a committed successor: …-1033" (P0b). So no `observe`, no repair preflight and no terminal read exists for this ledger at 16.12.28. v117 E7b shows the same refusal on a consumer-shaped fixture. The route is the one `CLAUDE.md` "Lifecycle" names for "a card that was `partial` for a reason a later round repaired", the one `impl-verify/SKILL.md` names ("A re-measurement names the same original guide"), and the one `expected_previous_head` already implements for the implementation side. Three readers say yes, and `resume` alone says no | **Nothing a reader relies on.** What stays refused is pinned. (a) A verification reusing an implementation report the chain moved past still gives the same message: the walk stops at the first earlier verification naming another report (T-moved; it also passes without the fix, F2). (b) A re-measurement must keep its implementation's `Delivery round` (T-round). (c) The oracle admits a re-measurement only from `VERIFY_DIRTY`, for the exact latest implementation report, at the order its chain head verified, under every other `_accept_verification` check: carry, downgrade, scope and global checks. (d) A forked chain is still refused where it was: `_refuse_verification_successor` (P0b) and `expected_previous_head`'s "more than one verification-chain head". Ordinary chains are unchanged: `after_remeasurement` is empty and `verification_by_round` holds the same reports when no round has two links. `tests.test_round_close_2`, `tests.test_round_close` and the phase-contract, Asystent, observation, closure, measurement-correction and outcome-resume modules pass with the patch (T1) | **None for the refusal.** `git log -S` on the message gives `288cd96e` ("Fix round-12 measurement repair, resume, identity and evidence admission"), whose subject is the same-attempt head correction and supplement successors that `_attempt_report`'s docstring lists. Nothing records a re-measurement as a shape to refuse. The opposite is recorded: `CLAUDE.md` "Lifecycle" ("both the `…-1108` and `…-0805` re-measurements did exactly that") and `c2d4cb01`'s `expected_previous_head` docstring | **Survivor: `expected_previous_head`'s rule.** Delete `_attempt_report`'s restatement: before comparing, walk the previous head back over earlier verifications that name the same report, with a cycle guard. Count a link that reuses its predecessor's implementation as no round. Replay it as a verification only, skipping `begin_implementation_attempt` and `accept_implementation`, which admit a new attempt. Replay each observation after the last re-measurement of its round that its first write follows. In the oracle, accept it from `VERIFY_DIRTY` at the chain head's order (`accept_verification(…, remeasurement=True)`). `fix-CR-01.patch` numstat: `15 4` phase contract, `207 0` `tests/test_round_close_2.py`, `89 21` `tools/round_close.py`. **Not inline-fit:** it changes three files beyond the 3/3-line bound (`inline_repair_bound` reading R-bound), and its subject is a toolkit CR, not an open `IV`/`EFF` of a running chain |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v118.md#CR-01` | whether `resume` replays a verification that re-measures the implementation report its previous head verified, spending no delivery round | From the repository root run `python3 -m unittest tests.test_round_close_2.RemeasurementResumeTests.test_resume_replays_a_remeasurement_without_spending_a_delivery_round`. This is an exact structural reading: unittest's own result line over an `assertEqual` on `resume`'s phase, verification head, chain rounds, spent rounds, verified cards, open target IVs and ledger iteration | `FAILED (errors=1)` at `0ea5105e`, where the test is absent (F0). With the test alone it is `FAILED (failures=2)`, with `RoundCloseError: resume: implementation guide or feedback differs from verification` (F2). With `fix-CR-01.patch` it is `OK` (F1). |

## Questions answered

1. **A toolkit defect. The documented route is correct, and `resume` was never taught it.**
   - **How the precedents were replayed: they were not.** Both of `CLAUDE.md`'s named precedents predate `resume` (`288cd96e`, 2026-09-21) and `round_close.py` itself (`a25e9fc6`, 2026-09-06):
     - `…-1108-verify-report-20260804-1416.md` (`53dc2fb1`, 2026-08-04) has no three-member Source and names its predecessor as "Previous verification of this guide";
     - `…-0805-verify-report-20260819-0241.md` (`f908d1c8`, 2026-08-19) records `**Goal doc:** none` ("the 0805 guide predates the Goal package").
     - The only Goal-package precedent, round 28's `…-0028` (2026-09-10), was also committed before `resume` existed. `resume` at either of its verifications stops earlier, at "parent cycle Round bound differs from Goal" (P1), so it never reached `_attempt_report`.
   - **So no re-measurement has ever been replayed.** This cycle is the first Goal-package re-measurement written after `resume`. `expected_previous_head` (`c2d4cb01`) and `draft_errors`' comment both model the route, so the rule `resume` restates is the stale side.
2. **The smallest change is CR-01, and its round accounting is no new round.**
   - **Reader.** `_attempt_report` walks the named verification's previous head back while the earlier verification's Source names the same implementation report, then compares as today. For `…-1033` the walk stops at `none`, which is `…-2310`'s Source. This is the rule the brief proposes; the walk reads only reports the chain already reads.
   - **What stays refused.** An unrelated reuse (the chain moved past the report) keeps its message (T-moved). So do a re-measurement that names another delivery round (T-round), a fork (`_refuse_verification_successor`, P0b), and any re-measurement outside `VERIFY_DIRTY`. Every carry, downgrade, scope and global-check rule still applies (oracle, unchanged).
   - **Rounds.** A re-measurement is the same attempt: `rounds` drops the repeated link, the oracle is never asked to begin an attempt for it, and `spent_rounds` stays at the implementation's round (fixture: `[4, 4]` chain rounds, `spent_rounds` 4). The subject stays at 1 of 5.
   - **The reservation `539c2936` is spent dispatch cost, not a delivery round.** Delivery rounds exist only as committed implementation → verification pairs, and `c30-gu-r2-w1` wrote no implementation report. Its row in `## Internal dispatch cost` (feedback `…-2335`, planned, cycle 0) stays spent ("Aborted reservations stay spent", `references/execution-cost-controls.md`). It binds no later attempt: limits are read per `(guide, feedback)` (`_effective_limit_as_of`, `replay_cycle_identities`), and the next head is `…-1033`.
   - **Observations.** `verification_by_round` keeps a round's *first* verification, so `_observation_inside_round` still places O(1) after `…-2335`. An observation of a round with re-measurements replays after the last one its row's first write follows, and an uncommitted one (`observe`'s prospective row) replays after the last. A ledger whose observations contradict that order fails closed on the open-set digest, never silently.
   - **Pinning tests** (`RemeasurementResumeTests`, add-only, in `tests/test_round_close_2.py`):
     - `test_resume_replays_a_remeasurement_without_spending_a_delivery_round`: before O(2), `resume` refuses with "write O(2)"; `observe --iter 2 --delivery-round 4` exits 0; after it, `resume` reads `verify dirty`, the re-measurement as head, rounds `[4, 4]`, spent 4, IMPL-1 and IMPL-2 verified, `IV-01` still target, iteration 2.
     - `test_a_remeasurement_keeps_its_implementations_delivery_round`: `observe` exits 1 with that one stderr line.
     - `test_reusing_an_implementation_the_chain_moved_past_still_refuses`: the pre-fix message is unchanged.
   - **Fixture.** `base.RoundCloseResumeTests` (round 4, IMPL-1 verified, IMPL-2 partial, `IV-01` medium on IMPL-2), with its IV row typed so the carry reader binds it and both open-set snapshots written.
   - **Weighed and rejected.** Calling `expected_previous_head` itself from `_attempt_report` would reuse the survivor literally. Its price is no reason to refuse it: 0.69 s per call on the live subject over 1,101 lifecycle paths, against 1.06 s for the patched `_attempt_report` (P4). It is rejected because it judges every verification of the guide, not the chain `resume` walks: its "more than one verification-chain head" refusal would then apply to every historical replay, a behaviour change nobody has measured on the Asystent or round-12 replays.
3. **CLAUDE.md is not stale, so no detour is needed.** For the record, without CR-01 no route exists for this cycle at 16.12.28:
   - A new verification after `…-2335` forks the chain: two tips, `…-1033` and it ("more than one verification-chain head").
   - A new verification after `…-1033` still walks through `…-1033`, so `resume` refuses there.
   - A measure-only implementation report for round 2 needs a verification after `…-1033`, which is the same refusal.
   - The only exit is a successor package, which loses this cycle's ledger and its closing outcome.
4. **Commands after CR-01 is released** (toolkit checkout = the cycle's own repository, clean and committed; `G`, `V1`, `V2`, `L` and `S` as in the Scope; `SNAP2=docs/cycle-state/evidence/round-1/review-cycle-direct-change-20261126-1835-ledger-20261126-2049-open-refs-2.json`):

   ```bash
   python3 tools/round_close.py resume --root . --guide $G --verification $V2 --ledger $L
   # expected: "write O(2) with round_close.py observe first" (P2)
   python3 tools/round_close.py observe --root . --ledger $L --guide $G \
     --iter 2 --delivery-round 1 --phase verify --round-cost 1 --progress-render \
     --gate none --terminator none \
     --previous docs/cycle-state/evidence/round-1/review-cycle-direct-change-20261126-1835-ledger-20261126-2049-open-refs-1.json \
     --target-subset "$S#OP-03" --target-subset "$V1#IV-01"
   # P3: exit 0; left OP-02; cardinality 63
   python3 tools/lifecycle_gate_dispatch.py --root . --path $L --path $SNAP2 --execute --then-commit --message-file <msg>
   python3 tools/round_close.py resume --root . --guide $G --verification $V2 --ledger $L
   ```

   - **Flags.** `--delivery-round 1`, because a re-measurement spends no round. `--round-cost 1`, the same round's cell as O(1) and as the v117 consumer's same-round O(2); `observe` does not derive it (P3b accepts `0` too). Both target refs are required: dropping `IV-01` refuses with "must retain every still-open target ref" (P3d).
   - **Expected last `resume`** (from the fixture; the subject was not committed): `verify dirty`, spent 1 of 5, `next_attempt` 2, `IV-01` target, IMPL-3 the dirty card.
   - **IMPL-3's next attempt is not a `/start-impl` round.** `…-1033` records IMPL-3's two unmet bullets as "records of the integration owner's acceptance, not product behaviour". They are point 5's `capture-pane` target strings and the attempt-1 Claude guardian's kill by exact name, and "closing them takes another acceptance attempt that records them, or an operator decision on those two bullets". A `/start-impl … IMPL-3 …-1033` with no file to change is `c30-gu-r2-w1` again: measure-only, stopped at "no writer commit", with a round spent for nothing.
   - **So the next step is one of two:**
     - (a) The integration owner runs live acceptance attempt 4 recording both. Then a second re-measurement, `/impl-verify $G docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-impl-report-20261126-2310.md` (previous head `…-1033`), which CR-01 replays at round 1. G-333 covered "that one re-measurement verification", so `impl-verify`'s operator gate fires again and needs its own decision row.
     - (b) An operator decision on the two bullets.
   - **Either way.** Once IMPL-3 is clean, `IV-01` takes its own route, a target-IV replan or a decision row (`…-1033` Recommendation).

## Readings

- **P0 (reviewed commit, live subject):** `resume … --verification …-1033.md` gives "round close blocked: resume: implementation guide or feedback differs from verification", exit 1. **P0b:** `--verification …-2335.md` gives "supplied verification has a committed successor: …-1033.md", exit 1.
- **P1 (round-28 precedent):** `resume` at `…-0028` and at `…-2303` both give "parent cycle Round bound differs from Goal".
- **P2 (patch, live subject):** `resume` gives "O(1) cardinality/digest does not bind the reconstructed canonical set; the open set changed since O(1); write O(2) with round_close.py observe first", exit 1.
- **P3 (patch, live subject, reverted):** the `observe` above gives exit 0. Its row is `| 2 | 1 | verify | 3b4c6be7… · 63 |`, left `OP-02`, target `OP-03` and `…-2335.md#IV-01`, and the progress line "wave 1 of 1, 2 of 3 cards independently verified". The entered refs `pragmatic-review-report-v112.md#CR-02`, `tests-review-report-v3.md#CR-03` and `#CR-04` are global movement since O(1). **P3b:** `--round-cost 0` also exits 0. **P3d:** without `IV-01` it gives "ledger target subset must retain every still-open target ref".
- **P4 (the rejected alternative, live subject, patch applied):** `expected_previous_head(guide, report=…-2310)` returns `None` in 0.69 s and reads 1,101 lifecycle paths. The patched `_attempt_report(…-2310, previous=…-2335)` returns in 1.06 s.
- **F0/F2/F1:** see `## Expected effects`. In F2 the moved-past test passes, because it pins a refusal the patch keeps.
- **T1 (patch):** 20 named modules, 1,120 tests, all OK (`probes/t1.log`): `tests.test_round_close_2` 118, `tests.test_round_close` 181, `tests.test_review_cycle_phase_contract` 274, `tests.test_asystent_round18_flow` 2, `tests.test_asystent_round18_flow_2` 1, `tests.test_asystent_round14_flow` 1, `tests.test_observation_correction` 21, `tests.test_global_gate_resumption` 12, `tests.test_measurement_corrections` 21, `tests.test_resume_closures` 27, `tests.test_report_preflight` 56, `tests.test_historical_reader_corrections` 9, `tests.test_round_close_outcome_resume` 51, `tests.test_observation_zero` 5, `tests.test_reader_dependencies` 10, `tests.test_goal_loop_contract` 38, `tests.test_launch_outcome_routes` 18, `tests.test_terminal_effect_branch` 9, `tests.test_terminal_owner_3` 36 and `tests.test_round_evidence` 230. The whole-tree runner was not run (brief).
- **R-bound:** `finding_guard.inline_repair_bound` over the patch's numstat gives "it changes more than one file plus one added-only test file".
- **Lint:** `ruff format --check` and `ruff check` are clean on the three files, and `python3 -m mypy` (project config) reports no issues in 53 source files.
- **Patch:** `fix-CR-01.patch` (see Handoff evidence). It passes `git apply --check` at the reviewed commit.

## Open operator questions

1. **Release CR-01** so that this cycle's committed `…-1033` replays and O(2) can be written? The alternative is a successor package (Q3).
2. **IMPL-3: (a) acceptance attempt 4 and a second re-measurement, or (b) a decision on its two record bullets?** A `/start-impl` repair of IMPL-3 would repeat the measure-only stop (Q4).

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `impl-verify/SKILL.md`: "Reusing the same implementation report, omitting the head, or substituting discovery is an operator gate and produces `blocked`" | one operator decision per re-measurement (G-333 for `…-1033`) | It is the only guard *before* commit. The draft reader `verification_measurement_errors` swallows `_attempt_report`'s refusal (`except (RoundCloseError, OSError, ValueError): return []`), so a verification reusing a report the chain moved past would be committed and then refused by `resume`, leaving a committed head nothing replays. Note that `CLAUDE.md`'s "the … 'operator gate' clause does not bite here" disagrees with the SKILL text; G-333 shows the gate was in fact asked | `tools/round_close.py` `verification_measurement_errors`; T-moved |
| `_refuse_verification_successor` | one tracked-file scan per `resume` | It is what refuses resuming from `…-2335` (P0b). That keeps a re-measurement chain single-headed from the replay side | P0b |
| `close-round`'s "no writer commit" stop for a measure-only wave | the spent `c30-gu-r2-w1` dispatch | v116 Subject 3 kept it. CR-01 makes the re-measurement route reachable, so a measure-only wave is never the only way to re-measure | v116; Q4 |
| The `## Internal dispatch cost` row of `c30-gu-r2-w1` | one spent planned dispatch | "Aborted reservations stay spent". It is cost history and binds no later `(guide, feedback)` | `references/execution-cost-controls.md` |

## Additive recommendations found and dropped

- **A pre-commit refusal of an unrelated reuse in the verification draft reader.** This would make `verification_measurement_errors` report `_attempt_report`'s refusal instead of swallowing it. It is additive and belongs to the lens owning draft readiness. The operator gate covers the case today (Priced and kept).
- **Wording, for the `impl-verify` lens.** `…-1033`'s Recommendation and Handoff `Next` name `/start-impl … IMPL-3 …-1033` for a card whose unmet bullets are integration-owner records (Q4). Routed, not a row here.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `0ea5105ef64a140159ff78da8ea6d07bde852a65`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v118.md`
