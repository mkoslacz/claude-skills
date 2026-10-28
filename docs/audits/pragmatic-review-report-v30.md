# Pragmatic Review — v30

## Review moment
- **Date:** 2026-10-28 08:20:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 039d17cdc211ab413b3970c95879a6208110738a — docs: observe O(4) of the 16.9.0 cycle after the target-IV replan verification
- **Scope:** two evidence-assembly defects this 16.9.0 cycle measured on its own multi-round delivery, judged under G-48.
- **Evidence:** readings are under `R30` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v30/out/`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.8.3

## Summary

Each wave's collection and each round's launch-verify capture is sound on its own. Two seams between them are left for the orchestrator to fill by hand.
- `CR-01`: in a cycle of several rounds, `launch-outcome` cannot assemble the cycle's union. Every round's launch-verify writes its final capture under the same owner, `orchestrator:integration-final`, so the round collections refuse to merge. The lifecycle-only commits between waves are in no collection, so the union check refuses. This cycle needed eight hand-built `round_evidence.py gap` collections.
- `CR-02`: an orchestrator commit made between a wave's reservation and its close is in no capture, because the integration capture starts after integration. `close-round`'s collect step then refuses the whole wave. This cycle needed a hand-made capture from a clone.
Both fixes reuse what already exists: `gap_collection` (16.9.0 `IMPL-6`) and the capture command, keyed by owner.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ⚠️ med. | `tools/wave_driver.py` `launch_outcome` (merge of the given collections) and `FINAL_INTEGRATION_OWNER = "orchestrator:integration-final"` used by every launch-verify | **Two refused launches and eight hand-built gap collections** for the closing outcome of this cycle (3 rounds, 7 runs). With every round's launch-verify final collection passed, merge refused: `writer 'orchestrator:integration-final' is admitted by more than one collection` (`R30/03-outcome-dup-owner.txt`). With only the last, launch-preconditions refused: `admission is stale: admitted tree changed paths differ from terminal writer union` (`R30/04-outcome-union.txt`). The launch passed only after eight `round_evidence.py gap` collections covered the lifecycle-only ranges between waves (`R30/05-resume-lines.txt`). | **Nothing.** Each gap is lifecycle-only and is refused otherwise, as `gap_collection` already does. One owner per capture stays. | `resume`'s own `next_action` asks for every wave's collection plus the launch-verify final, which already assumes one round. Nothing records a multi-round case. | **Derive the gaps and name each final owner by its head.** `launch-outcome` fills each lifecycle-only range between consecutive given collections through the existing `gap_collection`. launch-verify's final capture owner carries its head, as the wave integration owners already do (`orchestrator:integration-w2-<head12>`). Rejected: a new `--gap` flag, which would keep the hand assembly. |
| CR-02 | 2 | ⚠️ med. | `tools/round_close.py` `integrate`: the capture's expected base is the integrated head (`capture_base or integration_base`), so commits between the wave base and integration are uncaptured | **One refused final close and a hand-made capture.** A blocking defect (v29 `CR-01`) had to land between `attempt3-wave1`'s reservation and its close. The rerun refused at collect: `admitted tree changed paths differ from terminal writer union`. It passed only with `--capture` of a capture made in a clone at `efafdb37` from base `2f9e065d`, owner `orchestrator:pre-integration-w1-efafdb37` (`R30/05-resume-lines.txt`). | **Nothing.** Ownership still applies, so code paths need `--integration-path`/`--integration-repair` as before. | The coordinator's no-commits-between-cut-and-close rule (from the 16.6.0 delivery, where mid-wave documentation commits caused 3 of 4 close-round refusals) stays the default. A landed repair that the close itself needs has no other way in. | **Capture the pre-integration range when HEAD has moved past the wave base before integrating.** `close-round` records one integration capture over `base..pre-integration HEAD` under an owner named by that head, before it integrates the writers. Rejected: lifting the rule, or treating those paths as lifecycle. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v30.md#CR-01` | Whether launch-outcome assembles a multi-round cycle by itself | From the repository root: `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners`. The observable is the exit status. | Exit 1, `FAILED (errors=1)`: the test is absent at `039d17cd` (`R30/01-absent-cr01.txt`) |
| `docs/audits/pragmatic-review-report-v30.md#CR-02` | Whether close-round captures orchestrator commits made before integration | From the repository root: `python3 -m unittest tests.test_wave_driver.CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration`. The observable is the exit status. | Exit 1, `FAILED (errors=1)`: the test is absent at `039d17cd` (`R30/02-absent-cr02.txt`) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The writer-union equality at launch | One refusal per uncaptured range | It is what proves no landed change escapes attribution; `CR-01` and `CR-02` supply the missing captures instead of loosening it. | `R30/04-outcome-union.txt` |

## Additive recommendations found and dropped

- **A verifier or integrator scratch cleanup grant:** the agents could not delete their own scratch clones. That is a permission setting, so it is out of this lens; the orchestrator removed the clones with the operator's approval.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `039d17cdc211ab413b3970c95879a6208110738a`
- Next: `/add-to-cycle` for the running 16.9.0 Review Cycle, beside v23–v29
