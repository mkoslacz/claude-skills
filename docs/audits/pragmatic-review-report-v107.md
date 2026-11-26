# Pragmatic Review — v107

## Review moment
- **Date:** 2026-11-26 11:55:07
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 0497ea382a8ec468b1ec2f2ac64cd3dec9913785 — references/guardian-mode.md: compare absolute git-common-dir for P1 and use this host's ListAgents wording [IMPL-2]
- **Scope:** one consumer failure, taken under the standing G-162 route. The Q-05 wave-machinery freeze does not apply because this is a real consumer failure.
  - **The report.** The `cr-v4-cycle` session reported it on 16.12.27: "inner_redispatch deadlocks a round once an implement-phase O(n) is recorded mid-round, the step its own amend-request refusal demands".
  - **Consumer.** The `nop-figma-parity-20261102` worktree at `c3d238f5`, read only through `git log` and `git show`.
    - Ledger `docs/cycle-state/review-cycle-delivery-20261126-0845-ledger-20261126-1013.md`, at `c3d238f5` and at `c3d238f5~1`.
    - The execution plan of guide `docs/impl-guides/code-review-report-v4-impl-guide-20261126-0845.md`.
  - **Toolkit text read:**
    - `tools/inner_redispatch.py`: `amend`, `admit` (the `continued` predicate and the delivery-round check), `_pending_implementation`, `_effective_limit_as_of` and `cycle_identity_error`;
    - `tools/round_close.py`: `observe` and the resume replay of `implement` observations;
    - `tools/observation_correction.py`: `correct` and `derive`;
    - `references/execution-cost-controls.md`, `### Internal redispatch bound` and `#### Explicit operator continuation`;
    - `start-impl/SKILL.md`, the card results and wave-status rules;
    - `references/inline-repair.md`.
  - **History read:**
    - `ee103dad`, which introduced the delivery-round check, with `docs/diagnostics/20260926-0925-holistic-iv-and-execution-cost.md`;
    - `2c22bf27`, which introduced `continued`;
    - `8beffc32`, v24 `CR-02`, which introduced the observe-route refusal text;
    - pragmatic reviews v6 `CR-03` and v51 `CR-02`.
    - Searched v49 to v106 for `already spent`, `recorded cap`, `amend-request`, `_pending_implementation` and `exact O(n) predecessor`. Only v51 matched, and it concerns a spent repair cycle, not this check.
  - **Where readings ran.** Fresh `git clone --shared` clones under `…/c30-next-20261116/v107/`. `head` is clean at the reviewed commit. `clone` holds `fix.patch`. The e2e repro is `scripts/repro_v107_e2e.py`, a `DeliveryFlowFixture` subclass. Every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.27

## Summary

**The defect.** `admit` refuses every `feedback: initial` dispatch once the ledger holds a row for this guide whose `Delivery round` is above the inherited count. An `implement` O(n) taken inside round 1 is such a row, even though it records the in-flight attempt with its costs unchanged. The check's only way past is `continued`, which needs an operator amendment. The amendment needs a spent cap, and spending the cap needs the dispatch the check refuses.

**The cause of the misdirection.** The amendment's first refusal checks for a pending implementation before it checks the cap, so it sent the consumer to `observe` while repair cycle 1 was still free.

**Reproduction.** Both refusals and the deadlock reproduce on the `tests.test_inner_redispatch` fixture (`test.log` Run 1 and Run 1b) and on the delivery-flow e2e fixture (Run 3c): `wave_driver.py prepare` for wave 2 is refused only after the `implement` O(1).

**The fix.** It removes one false refusal and reorders one check, adding no new mechanism:
- `tools/inner_redispatch.py` changes by +13/−8 lines and +352 B;
- one test line now pins the refusal the state actually earns.

**Fit and recovery.** The fix does not fit the inline bound. The consumer can finish round 1 today without it, at the price of one delivery round (`recovery.md`).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | ⚠️ med. | `tools/inner_redispatch.py` `admit`, the `feedback == "initial"` delivery-round check that raises "ledger already spent this guide's initial attempt; supply its exact verification" | **A false refusal blocks the round.** In round 1 of the consumer's cycle, the 28 cards of waves 2 to 6 cannot be dispatched, and neither can the repair of IMPL-04/05: 30 of 35 cards in all. The consumer's dry runs reproduce on the fixture. Before the `implement` O(1), repair cycle 1 on wave 1 reads `used 1 limit 1` and planned wave 2 reads `used 0 limit 1`. After it, both raise this refusal (Run 1, and Run 3c on the e2e fixture, where `wave_driver.py prepare` for wave 2 exits 2 with it). The only exemption, `continued = effective > bound and _pending_implementation(...)`, needs an amendment. `amend` refuses one while the cap is unspent, and the cap can only be spent by the dispatch this check refuses. The row it reads holds no spent cost: `observe` writes it as "the exact O(n) predecessor in the same delivery round (costs unchanged)", and resume replays an `implement` observation before its round's verification (`round_close.py` `replay_observations`). | **Nothing.** A closed-round row still refuses. `test_a_closed_round_observation_still_spends_the_initial_attempt` (`verify dirty` in round 1) passes with the fix, and so do the legacy no-Phase ledger (`test_initial_cannot_restart_after_a_spent_legacy_attempt`) and the successor `spent` case (`LedgerInitTests.test_a_metadata_successor_keeps_its_predecessor_spent_rounds`), all in Run 7. One existing test pinned the old text for a state it does not describe. `test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide` asks for repair cycle 2 at a spent cap 1/1, with no verification to supply, and now reads the accurate `extra cycle 2 exceeds 1/1 spent` (Run 2, Run 2b). | **Recorded, and kept.** `ee103dad` (2026-09-26) introduced the check. Its diagnostic `20260926-0925-holistic-iv-and-execution-cost.md` B says: "restart, new dispatch IDs and changed feedback cannot restore it". That measured guard stays; this fix only stops it from reading an in-round `implement` row as a restart. `8beffc32` (v24 `CR-02`) made `implement` count as a pending implementation for `amend`, but left this check reading the same row as spent. | **Remove the false refusal, not the guard.** Read the row's own `Phase` cell, `phase = dict(zip(columns, cells, strict=True)).get("Phase")`, and exempt `implement` and `implementation` from the refusal. That is 2 added lines. In `tests/test_inner_redispatch.py`, change line 455's expected text from `"already spent"` to `"exceeds 1/1 spent"`, and add `InRoundImplementObservationTests`. **Inline fit: no.** The source change is within 3/3, but the test file changes an existing line, and the bound admits only a test file whose change adds lines. Take the full route as one card. |
| CR-02 | 2 | ⚠️ med. | `tools/inner_redispatch.py` `amend`: the pending-implementation refusal ("Persist the in-flight attempt with round_close.py observe … then amend") runs before the cap check ("operator recovery requires the recorded cap to be spent") | **The refusal sends the operator the wrong way.** The consumer, holding an operator grant at cap 0 of 1, was told to write and commit an O(1) observation. The next refusal names no route at all. The right step was to reserve repair cycle 1, which `admit` accepted at that ledger. Both refusals reproduce (Run 1b): at O(0) `package` the observe text, and after O(1) the bare `requires the recorded cap to be spent`. `references/execution-cost-controls.md` already states the order the code does not follow: "This route refuses an unspent cap". Under CR-01 alone, following the misdirection costs one needless lifecycle commit and a dead-end refusal. Without CR-01 it is the deadlock. | **Nothing.** The observe text stays for the case it was written for: a spent cap whose latest row is not `implement`. The Discweave shape in v24 is pinned by `test_amend_refusal_names_the_observe_route_and_accepts_implement`, which passes with the fix (Run 7). The amendment's other checks (native message, verification scan, 0..9 range, single use) are unchanged; their tests pass in Run 2 and Run 7. | v24 `CR-02` measured the vocabulary miss and the one-sentence refusal. It never measured an unspent cap. `git log -S"exact O(n) predecessor"` returns only `8beffc32`, and `git log -S"recorded cap to be spent"` returns only `2c22bf27`. | **Reorder, then reword.** Move the five-line cap check (`bound`, `prior`, `effective`, `same`, and the raise) ahead of `_pending_implementation`, and delete its later copy. Its refusal becomes "…requires the recorded cap to be spent; {used} of {effective} cycles are reserved, so reserve repair cycle {used + 1} first; no observation or amendment is owed". Net change is +11/−8 lines, and no other test pins the old text (`grep -rn "cap to be spent" tests/` is empty). **Inline fit: no**, because 11 added lines exceed 3. It is one card with CR-01: same file, same `fix.patch`. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v107.md#CR-01` | whether a `feedback: initial` repair cycle 1 and a planned wave 2 are still admitted at an unspent cap after an in-round `implement` O(1) | From the repository root run `python3 -m unittest tests.test_inner_redispatch.InRoundImplementObservationTests.test_an_in_round_implement_observation_keeps_the_unspent_cap` — an exact structural reading: unittest's own result line, driving the real `admit` and `amend` | `FAILED (errors=1)` at `0497ea38`, where the class is absent (Run 6). With the test file alone, it is `FAILED (errors=1)` raising `ledger already spent this guide's initial attempt` (Run 1). With `fix.patch` it is `OK` (Run 7). |
| `docs/audits/pragmatic-review-report-v107.md#CR-02` | the refusal `amend` returns at an unspent cap, before and after an `implement` O(1) | From the repository root run `python3 -m unittest tests.test_inner_redispatch.InRoundImplementObservationTests.test_an_unspent_cap_amendment_names_the_next_repair_cycle` — an exact structural reading: unittest's own result line over two exact-string subtests | `FAILED (errors=1)` at `0497ea38`, where the class is absent (Run 6). With the test file alone it is `FAILED (failures=2)`, returning the observe-route text and the bare cap text (Run 1b). With `fix.patch` it is `OK` (Run 7). |

## Questions answered

1. **Reproduced.**
   - **Unit fixture.** On the `RedispatchFixture` of `tests/test_inner_redispatch.py`, the consumer's shape is limit 1, planned cycle 0 on wave 1, O(0) `package`, and then O(1) `implement` in delivery round 1. The dry runs read `(1, 1)` and `(0, 1)` before O(1). After it they raise the consumer's refusal (Run 1).
   - **Amendment refusals.** At O(0) the amendment returns the observe-route text. At O(1) it returns `requires the recorded cap to be spent` (Run 1b).
   - **E2E fixture.** `DeliveryFlowFixture` closes wave 1, then runs `round_close.py observe --phase implement` and commits it. Before the observation, the `inner_redispatch.py --request` dry runs exit 0. After it, both exit 2, and `wave_driver.py prepare` for wave 2 is refused with the same text (Run 3c, 10 s). This is the consumer's own `c3d238f5~1` against `c3d238f5` proof.
   - **Why no test caught it.** The existing `test_mid_round_observation` takes its `implement` row after both waves have closed, so nothing dispatches after it.
2. **Recovery on 16.12.27 as installed works, at the cost of one delivery round.** The exact sequence is in `recovery.md`.
   - **`correct-observation`: not legal here.** It refuses before writing with "only a completely omitted target subset can be restored" (Run 5), and it needs a `--verification` that the consumer does not have. It appends a JSON block that `admit` never reads, so it could not unblock admission anyway.
   - **Close round 1 partial: works.** Measured end to end on the e2e fixture (Run 5, 78 s):
     - the implementation report lists the blocked card;
     - the protected verification reads it as `partial`;
     - O(2) is `verify dirty` in round 1;
     - `resume` reads `verify dirty` with the card dirty and `next_attempt 2`;
     - round 2 under the verification's feedback admits planned wave 2 (`used 0 limit 1`) and repair cycle 1 (`used 1 limit 1`).
   - **What the consumer pays on that route.** Round 1 delivers 5 of 35 cards. IMPL-04, IMPL-05 and IMPL-08..35 are recorded `blocked`. Round 2 of 5 carries them. D5-A lapses, because the amendment extends only a pending initial attempt with no verification.
   - **Anything else.** An amendment, a hunt, an integration checkpoint or an `abandons` relaunch under `feedback: initial` all reach the same check. Rewriting the committed ledger is not sanctioned.
   - **Must the consumer wait for a release?** Not for this route. Only the zero-cost route, Route A in `recovery.md`, needs the release that carries `fix.patch`.
3. **The smallest change is both, in one card.**
   - **CR-01** adds 2 source lines: an `implement` row spends nothing. This is the consumer's option (a), applied per row rather than through `continued`. Basing it on the latest row would also exempt an earlier closed-round row of the same guide.
   - **CR-02** reorders the amendment so that an unspent cap is refused first, naming repair cycle `{used + 1}`.
   - **Price and evidence.** `fix.patch` (SHA-256 in `test.log`) changes `tools/inner_redispatch.py` by +13/−8 lines, 82,097 → 82,449 B. It adds `InRoundImplementObservationTests` (4 tests, +119 lines) and changes 1 existing test line. It applies on `0497ea38`, which is the toolkit HEAD. Ruff and mypy are clean. The 4 new tests and 7 existing readers of the changed paths pass one at a time (Run 7), and the e2e repro admits wave 2 with it (Run 4, Run 7).
   - **Inline fit: no.** The test file changes an existing line, and CR-02 adds 11 lines.

## Open operator questions

1. **Route A or Route B for `cr-v4-cycle`?**
   - **Route A** waits for the release that carries `fix.patch`. It keeps round 1 of 5 and D5-A.
   - **Route B** finishes now. It spends round 2 of 5, one extra verification, and D5-A.
   - **Recommendation.** Route A if `fix.patch` can be admitted into 16.12.28 under G-64 through `/add-to-cycle` before the consumer's next session. Otherwise Route B.
2. **Should `fix.patch` enter the running 16.12.28 round or the next one?** HEAD is mid-round: wave 1 of `operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md` is reserved. `/add-to-cycle` decides admit or queue from the index and the phase in flight. This report does not pick.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| the delivery-round check in `admit` | 53 lines, from `if feedback == "initial":` to its raise (`awk 'NR>=1300 && NR<=1365'` over the file) | a recorded measured failure: repeated full-wave declarations before any verification, and the rule that restart and changed feedback cannot restore spent cost | `docs/diagnostics/20260926-0925-holistic-iv-and-execution-cost.md` B; CR-01 keeps every non-`implement` row refusing |
| `_pending_implementation` as the amendment's precondition | 8 lines | v6 `CR-03` and v24 `CR-02` kept it deliberately: a grant needs a durable in-round observation | `docs/audits/pragmatic-review-report-v24.md#CR-02`; Discweave `8919d95`/`61efd50` |
| `observation_correction.py` | 506 lines | an unrelated, measured repair, an omitted target subset; refusing this case is correct | `CLAUDE.md` Current state, "`round_close.py correct-observation` appends an immutable proof block for an omitted target subset" |

## Additive recommendations found and dropped

- **A `round_close.py` command that retracts a metadata-only O(n).** Dropped. It would be a second ledger mutation route, and CR-01 makes the row harmless instead.
- **Making `observe` refuse an `implement` row while the cap is unspent.** Dropped. It would be an added refusal in a path v24 sanctioned, and it would break the Discweave route.
- **A `references/execution-cost-controls.md` sentence saying that an in-round `implement` observation spends nothing.** Dropped. The reference already says "costs unchanged" through the refusal text and "This route refuses an unspent cap". CR-01 and CR-02 make the code agree with it.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `0497ea382a8ec468b1ec2f2ac64cd3dec9913785`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v107.md`
