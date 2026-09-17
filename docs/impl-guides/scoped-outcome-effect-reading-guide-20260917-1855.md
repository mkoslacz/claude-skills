# Implementation guide — comparable carried-admission effect reading

**Toolkit version:** 15.0.0
**Source:** `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md`
**Generated:** 2026-09-17T18:55:43.503860+02:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
**First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`

## Triage notes

This ordinary effect repair targets only the source report's medium Class C EFF-01. The preceding seven cards are independently verified in `docs/impl-guides/scoped-outcome-reader-repair-verify-report-20260917-1720.md`; BC-1–5 and all three global criteria are true. Those conformance outcomes remain intact. The effect finding concerns the immutable original IV's inadmissible emission value, not unfinished implementation or a newly established failure of scoped admission.

The independent outcome records that the original IV's reader exited 1 with `ScopeViolation` and never reached `admitted=True`. The current Expected effects rule explicitly refuses that as a comparable emission value. This EFF is an ordinary finding immediately, with ordinary priority, lineage, cost and closure consequences. It is never provisional.

Read-only provenance at `256be81c9b1b27c2a4ccde0a93619e469b26c67f` establishes:

| Immutable artifact | Adding commit | SHA-256 | Reading |
|---|---|---|---|
| `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` | `83ce96825eb74dffda4130ddebf20a4371d1d513` | `76b94e394e983375152c3c5856186f0460fa7ccb731fb6ee1e6eb5da3d07259f` | Current bytes equal the original adding blob and HEAD blob. |
| `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md` | `256be81c9b1b27c2a4ccde0a93619e469b26c67f` | `4c5ff0ec647bb6bb7524bd50369b23a0e42445369c2a3d2ddab6b3b7cf7b9ad4` | Current bytes equal the original adding blob and HEAD blob. |

The retained complete baseline is 3,623 tests across 58 modules, zero failed modules, and all 12 published commands exiting 0, measured at `b8adaed4097ca65b756d52056f141bd7b52961c9` in `/tmp/scoped-outcome-continuation/round3-verification-gates/result.json`. The independent closing verifier and both completed outcomes inspect that retained evidence. This is the admitted previous baseline, not a new run at this draft's HEAD.

## Continuation and round accounting

The three current ordered root outcomes are committed against the same 1720 verification head: `docs/audits/outcome-review-scoped-outcome-repair-verify-report-20260917-1556-20260917-1805.md` — one achieved; `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md` — one Class C and this EFF; `docs/audits/outcome-review-operator-findings-20260917-1137-scoped-outcome-20260917-1843.md` — five achieved, no new EFF. The last was committed at `e310b3a58c3fc375cc1ab3b3086aa6ff7a24721d`. The first queued EFF report becomes both work source and effect source. The map contains only this guide's IMPL-01 to that report's EFF-01, covering its exact emitted batch. The original OP root, the two additional IV measurement roots, their already recorded outcomes, and the original package identity remain in the chronological replay.

The first three implementation attempts have been spent. This new effect-reading admissibility subject has no earlier attempted card: the prior carried-IV implementation repaired admission behavior; it did not publish the replacement comparable reading now required. Keep the global spent count 3 of 5 and preserve actual entering-ref subject/prior-cycle/current-cost accounting in the phase evidence. Guide authoring, outcomes and admission do not separately spend a round; the next actual implementation admission starts attempt 4 of 5. Recompute the ordinary convergence and scope gates from the exact subject history; nothing here resets them or authorizes an exception.

| Entering ref | Subject | Prior cycle count | Current cycle cost |
|---|---|---|---|
| `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md#EFF-01` | inadmissible emission baseline for `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01` | 0 | 3 |

The prior-cycle count is 0 for this exact measurement-defect subject. Searching every existing implementation guide for the original IV ref returns only the 1419 and 1633 repair guides. Their IMPL-01 and IMPL-02 respectively repair or retain admission conformance; neither plans publication and independent measurement of a new admissible effect source. The 1419 guide already supplied a successful refusal-observation wrapper as guide-time readability evidence; that is retained prior work, not erased, and its card never claimed to repair the source's inadmissible emission contract. Current cycle cost 3 counts the three completed paid implementation→fresh-verification attempts in this cycle at EFF emission, not three attempted repairs of the new EFF subject. These are distinct counters.

## Interpretation of the new linked source

The deliverable is a new linked **executable source** in the existing subject test module: a named observable/command, the corrected reader, and explicit original-IV/current-EFF provenance. It mints no OP or IV and changes no immutable report or effect row. This follows the actual re-emission accepted in `docs/audits/outcome-review-outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418-20260825-1740.md`: its independent reviewer judged the new published source functions and commands admissible while preserving the original finding unchanged. The older guide's multi-source routing is not imported.

This source-form interpretation is explicit for independent review. It does not claim that publishing text makes the EFF achieved: the current EFF's own expected effect must still be re-measured against the replacement source under the current rubric. A fresh finding identity is unnecessary to repair this EFF and would create a separate open subject outside its exact target union. The Aug 22 memoization successor route actually terminated at that scope gate; do not reproduce it silently.

## Execution constraints

- One high/default worker owns `tests/test_review_cycle_phase_contract.py`; use the actual current catalogue resolution. Stronger earlier independent measurement rungs remain the floor for final protected verification/outcome; do not describe high/default as a fixed model name.
- Preserve scoped/closing admission, complete carried provenance, dirty-card refusal, concurrent repair, ordinary EFF consequences, declared-scope remeasurement, all original BC-1–5, four terminators, six gates and independent closure authority. No production oracle or skill semantics change is planned.
- Root owns lifecycle authoring, canonical commits and collection; independent report authors own semantic verdicts. No old source/guide/report is edited and no new package is minted.
- Preserve the exact original IV reader as immutable baseline evidence. The new source makes its observation comparable; it does not retroactively reinterpret exit 1 as an admissible old value.
- Use actual diff-derived assertion inventory, managed mutation/restoration evidence and current card walks. No retained or predicted sample is relabelled fresh. Serialize heavyweight gates and retain actual status/completion markers; a pending or failed full block is never PASS.

### IMPL-01: Publish an admissible carried-admission reading with both observed values

**Source:** `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md#EFF-01`
**Severity/Priority:** medium
**Workstream:** A — comparable effect reading
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_review_cycle_phase_contract.py`
**Test baseline:** 3,623 tests, 58 modules, zero failed modules; all 12 published commands exit 0 at `b8adaed4097ca65b756d52056f141bd7b52961c9`. See the exact retained result in Triage notes; no new suite is claimed here.

#### Context

The source recommendation requires a new linked source with an admissible effect and a reader returning explicit comparable values for refusal and admission, demonstrating both sides. The original IV's purpose remains: scoped admission after a legal carried-IV replan and fresh explicit verification preserves the complete admitted provenance mapping. Repair the reading and publish its durable source; the underlying behavior is already independently verified.

#### Reading at guide time

Read how: Re-run this skill's admissibility check against the new linked source effect under `references/review-lifecycle.md` → Expected effects; retain `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01` as immutable baseline provenance.

Source Value at emission: Inadmissible at `84175b8a7c3c6f88f47694a30cfb34c0846047d1`: the original source records exit 1 and unreached `admitted=True`.

Guide-time observation at `e310b3a58c3fc375cc1ab3b3086aa6ff7a24721d`, 2026-09-17T18:54:42.445989+02:00: the original emission still records exit 1, which the current rubric explicitly makes inadmissible. No replacement executable source has been published. The planned function is absent from the actual module AST; only two outcome reports changed since the effect measurement. Exact current planning evidence: `/tmp/scoped-outcome-continuation/effect-round4-preparation/root-final/guide-time-observation.json`; unchanged source hashes above. This is the guide author's admissibility observation, not an independent outcome or closure.

#### What to do

1. Publish `SCOPED_CARRIED_ADMISSION_READING_COMMAND` and `scoped_carried_admission_reading()` in `tests/test_review_cycle_phase_contract.py`, beside its existing carried-IV fixtures. Link the exact immutable IV and current EFF refs in the source. State the original observable and a runnable command such as `python3 -B -c 'import json; from tests.test_review_cycle_phase_contract import scoped_carried_admission_reading; print(json.dumps(scoped_carried_admission_reading(), sort_keys=True))'`. The final published command is executed verbatim; this prospective name is not an existing reading or a result.
2. Preserve the original IV reader's concrete setup: a legally admitted one-card carried-IV guide mapped to current IV, predecessor IV and canonical OP; a fresh explicit verified outcome for that card; then scoped admission of the current IV with the full mapping. Reuse existing helpers where they preserve that setup. Return a small explicit JSON-compatible reading distinguishing admission and complete provenance. Catch only the scoped-admission refusal at that final call and return a comparable refusal value; construction errors, unrelated exceptions and broken imports remain failures. Inspect the returned admission's actual mapping before reporting complete provenance; do not infer it from the input mapping or a successful call alone.
3. Give the re-emitted source enough information to run and compare without reading finding prose: exact subject and provenance, observable, command, value meanings and the actual current/refusal observations with their committed tree or managed mutation identity. Keep measured evidence in the new implementation report, linked to the new executable source. This is a publication for the current EFF; it neither adds a `## Findings` row nor clones an Expected effects row into a report where its finding does not exist.
4. Add two focused public-reading regressions: one checks the genuine live admission and complete returned mapping, and one checks that a real final-call refusal becomes explicit comparable output while unrelated errors still escape. Derive raw A/S from the actual assertions. Through the existing managed probe runner, restore the old strict mapping-union rejection to obtain the refusal side, and separately drop returned provenance to challenge a falsely successful reading. Record before/applied/restored values and exact command status; both recognized refusal and admitted states must print nonempty output with exit 0. Restore and re-read the intact tree. Do not replay the 24/28 prior card walks as if newly required by this one-card change.

#### Scope

- Files: `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: existing carried-IV fixtures and the public production phase oracle, read without modifying it

#### Definition of Done

- [ ] A third party can run the published command against the linked executable source and get explicit comparable refusal/admission values; the source preserves the original IV's exact behavioral purpose and names immutable IV/EFF provenance. Current complete admission and the old-union refusal are both actually demonstrated.
- [ ] The reader derives completeness from the returned admission, recognizes only the final scoped-admission refusal, and leaves unrelated errors visible. Its focused tests pass and reject provenance loss, refusal misclassification or constant success.
- [ ] Actual managed mutation/restoration evidence covers every listed edge/scenario and the new/changed assertion sample obligations. The unchanged source report, EFF report and prior conformance evidence retain their original blobs.
- [ ] The unchanged published full block completes with all commands successful and fresh complete coverage; the independent verifier establishes card conformance and holistic consistency. Only its verified outcome closes this EFF; the subsequent protected outcome independently decides whether its re-emitted source effect is admissible and achieved.

#### Edge cases

- The old strict-union rejection produces explicit comparable refusal output; a broken import or error before the final admission call is not mislabeled as that expected refusal.
- An admission that drops the canonical OP from its returned provenance cannot produce the same complete-admission reading as the intact implementation.

#### Test scenarios

- **Unit:** focused public-reading tests assert the actual successful return, refusal normalization and unrelated-error behavior with exact expected values; controlled mutations must reach the claimed assertions.
- **Integration:** execute the exact published command on intact, strict-union-rejected and restored production through managed probes, retaining status/stdout and source cleanup; the fresh verifier independently checks the source's admissibility and current full block.

#### Dependencies

- Blocked by: completion of the three original ordered closing outcomes and canonical admission of this EFF guide
- Blocks: this effect branch's own clean verification and subsequent outcome

## New Patterns This Guide Introduces

None. Reuse the existing fixture, named published-reading pattern, managed probes and ordinary EFF branch. No state store, new finding identity, source mutation exception or measurement policy is introduced.

## Execution plan

### Guide execution wave 1 (sequential ownership)

- Relation forced by: underivable — packed conservatively. One card and one writer own the complete scope.
- **Agent 1 — Workstream A: comparable effect reading** — IMPL-01 — files: `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | high | default | ordinary EFF guide admission after the three root outcomes | `/Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome` | full — no admitted shallow recall; `python3 tools/concurrent_test_run.py` | full — no admitted shallow recall; `python3 tools/concurrent_test_run.py` | `python3 tools/concurrent_test_run.py` |

Targeted commands supply edit feedback without replacing the published gate. Preserve any actual sequencing deviation explicitly in the implementation report and do not mark unmet full-block criteria complete.

## Handoff

- Source: `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md`
- Scope: `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md#EFF-01`
- State: `planned`
- Evidence: committed EFF source `256be81c9b1b27c2a4ccde0a93619e469b26c67f`; all three root outcomes committed by `e310b3a58c3fc375cc1ab3b3086aa6ff7a24721d`; current guide-time observation and exact hashes above. New observations/stages are `docs/cycle-state/review-cycle-direct-change-20260917-1137-ledger-20260917-1855.md` and `docs/cycle-state/review-cycle-direct-change-20260917-1137-stages-20260917-1855.md`. Three attempts are paid; canonical effect-plan replay and actual implementation admission are required before the next worker. No fourth attempt or semantic success is asserted here.
- Next: `/start-impl docs/impl-guides/scoped-outcome-effect-reading-guide-20260917-1855.md` after canonical EFF-plan replay and actual attempt admission.
