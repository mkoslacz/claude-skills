# Implementation guide — consumer routes and pipeline cuts

**Toolkit version:** 16.5.0
**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md`, `docs/audits/pragmatic-review-report-v4.md`, `docs/audits/pragmatic-review-report-v5.md`
**Generated:** 2026-10-22 09:56 CEST
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261022-0915.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz's mandate of 2026-10-22, quoted verbatim by the source report (`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md` `**Source:**`), scopes this cycle: everything asystent-2, SPA, Litoralul and DIX need, the working list's items 1–21, DIX's minimal fix, the CR rows of pragmatic review v5, and item 20's rule. The roots, in order, are that operator-findings report (`OP-01`..`OP-23`), `docs/audits/pragmatic-review-report-v4.md` (`CR-01`..`CR-03`) and `docs/audits/pragmatic-review-report-v5.md` (`CR-01`..`CR-06`), as `docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md#G-39` decided; the CR rows are cited by their own refs and no OP duplicates one. The specification `docs/specs/consumer-routes-and-pipeline-cuts-20261022-0930.md` maps every scope and consumer item to a finding. The severity filter is `low`, so all 32 findings clear it and each becomes one card: 23 OP cards, 3 v4 CR cards and 6 v5 CR cards. `OP-06` is a persisting recurrence of `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-01`, which `finding_guard.py open` lists as open, so IMPL-9 cites both and closes both. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row; the decisions it relies on are already committed (`## Triage notes`).

Mateusz's standing direction is "czysto, szybko, oszczednie i jakosciowo" and "Bez efektu produkcyjnego nie ma zmiany": every card's Definition of Done ends in the production effect its root row's `Read how` measures, run by the closing verifier, and never in a unit test alone. The nine CR cards are subtractions: each deletes what its CR names, keeps the surviving owner the CR names, and names, for every test method it deletes, the surviving test that covers the behaviour or the deleted precondition the test pinned. The Goal's integrity criterion reads the whole-tree count at the closing head against the base's 5,628.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| OP-01, OP-02 the closing-outcome launch | 16.3.0 `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431.md` built `launch-outcome`; 16.5.0 `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-23`, `#IMPL-25`, `#IMPL-26` (physical paths, input refusals) | `verified` at `…-1519-verify-report-20261021-0254.md` and `…-1454.md`; a reservation committed after the writer base and an effect-pending-only subset are fresh shapes (E-10, E-16) | 0 (converged) |
| v4 CR-01..CR-03, OP-03..OP-05 global-gate resumption | 16.5.0 `…-impl-guide-20261020-1519.md#IMPL-12` (the two narrow acts) and `#IMPL-13` (SPA's native resume) | `IMPL-12` `verified`; `IMPL-13` `partial` at `…-0254.md`, `verified` at `…-1454.md`; cycle B closed both (converged). The general act, `observe`'s carry and the handover text were never carded | 0 (converged) |
| OP-06, EFF-01 retaining a launcher resume | 16.4.0 `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-11` | `verified` at `…-0455-verify-report-20261020-1931.md` (converged); `fb9ceea0` (`…-1519.md#IMPL-20`, `verified`) later regressed it, which EFF-01 measured: a fresh finding of the next cycle, not a failed attempt | 0 (converged) |
| OP-07, OP-08, OP-18, v5 CR-01, CR-02 close-round steps | 16.3.0 `…-20261015-1428-…` (`--gate-command`, `--no-context-budget`, the final lane); 16.5.0 `…-1519.md#IMPL-22` (non-final lane) | all `verified`; the consumer lane, the default context skip, the rerun log, the final lane's deletion and the empty-index commit were never carded | 0 (converged) |
| OP-09, OP-10, OP-21 delegated close admission and brief | 16.5.0 `…-1519.md#IMPL-1`, `#IMPL-2` (header forms, per-card admission) | `verified`; measure-only no-delivery, the documentation row and the copy instructions are fresh (E-13) | 0 (converged) |
| OP-11, OP-12 launch-verify inputs and floor | 16.3.0 `…-1428-…` built `launch-verify`; 16.5.0 `…-1519.md#IMPL-24` | `verified`; derivation of base, cards, between-wave commits and target, and the early floor, are fresh (E-12) | 0 (converged) |
| OP-13, v5 CR-05 reading rows | 16.5.0 `…-1519.md#IMPL-21` (Claude close) and its repair `…-1535.md#IMPL-2` | `IMPL-21` `partial` at `…-1454.md`, repaired by `…-1535.md#IMPL-2` (`verified` at `…-2253.md`; the lead finding `1924#IV-01` landed `371f70f3`): the Claude subject converged; the Codex close was never carded | 0 (converged) |
| OP-15, OP-16 one reading grammar | 16.5.0 `…-1519.md#IMPL-21` and `1924#IV-01` (the toolkit-root lead) | converged as above; the two consumer grammars and the staged reader are fresh (E-06, E-07, E-15) | 0 |
| OP-19 report kit | 16.5.0 `…-1519.md#IMPL-11` | `verified` (converged); route files, the report-bound signer and the expiry guard are fresh (E-14) | 0 (converged) |
| OP-20 IV reach grammar | 16.2.0 `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831.md` (the `Reach:` clause) | `verified` (converged); the `pipeline` class is fresh (G-35) | 0 (converged) |
| v5 CR-03 committed not-read recovery | 16.3.2 `docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424.md#IMPL-1`, `#IMPL-2`; 16.5.0 `…-1519.md#IMPL-4` and its repair `…-1535.md#IMPL-1` | 16.3.2 `verified` (converged); `IMPL-4` `partial` at `…-1454.md`, closed by `…-1535.md#IMPL-1` (`verified`): converged. The test-module deletion was never carded | 0 (converged) |
| v5 CR-04 staged reservation, v5 CR-06 per-wave decisions | none (`ee103dad`, `dcd2adc8` added them outside any guide) | not attempted | 0 |
| OP-14, OP-17, OP-22, OP-23 | none in this repository's guides | not attempted | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire; every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. Thirty cards are `standard` by subject: none repeats a card that recorded `failed` or `partial`, and none but two names an architectural change. IMPL-19 (`docs/audits/pragmatic-review-report-v4.md#CR-01`) is `high` because its triage line names one: one phase-contract act and one transition replace two across `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/round_evidence.py` and `tools/report_preflight.py`, and IMPL-20 to IMPL-24 build on it. IMPL-25 (`docs/audits/pragmatic-review-report-v5.md#CR-04`) is `high` for the same reason: the reservation contract is rewritten across `tools/inner_redispatch.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/codex_native.py` and `tools/codex_wave.py`, for both runtimes, and this cycle's own wave 4 runs on it. The drafter's other high proposals are not taken. Standard cards run on Codex `gpt-6-luna` at `max` through the delegated pipeline under the executor act `docs/audits/operator-decisions-20261022-0817-cycle-delegation-and-pipeline-findings.md#X-04`; the `high` agent runs natively on Claude.

Wave derivation. Relation 1 is read as `cross_owner_import_relation_defects` reads it — the module-scope imports of every owned test module — and it fixes the structure rather than leaving it to choice:
- `tests/test_wave_driver.py` imports `tools/round_close.py` and `tools/round_evidence.py`, so every agent that edits it runs after every other owner of those two tools.
- The resumption test modules IMPL-19 deletes, and `tests/test_round_close.py`, import `tools/round_close.py` and `tools/round_evidence.py`, so the DIX cards' owner must be the last owner of those tools.
- IMPL-25 must edit `tools/round_close.py`, `tools/round_evidence.py`, `tests/test_round_close.py`, `tests/test_inner_redispatch.py` and `tests/test_codex_native_flow.py`. The last two import `tools/wave_driver.py`, `tools/codex_wave.py` and `tools/inner_redispatch.py`, so IMPL-25's owner must also be the last owner of those.
- Hence the DIX cards, IMPL-25 and every card that must edit `tests/test_wave_driver.py` or `tests/test_codex_wave.py` (IMPL-26 `docs/audits/pragmatic-review-report-v5.md#CR-01`, IMPL-27 `#CR-05`, IMPL-28 `OP-13`, IMPL-29 `#CR-06`) share one agent (Agent 5). IMPL-30 (`OP-19`) joins it because it needs `tools/round_close.py`'s parser and `tests/test_report_kit.py`, which imports `tools/round_close.py`. Any other split puts an importer in a wave no later than its import's owner.
- Agent 5 takes wave 3: the DIX cards may not run in waves 1 or 2 (`docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md#G-39`; `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-12`'s `Read how` prints the names IMPL-19 removes, so cycle B's closing outcome runs between waves 1 and 2).
- Every other `tools/wave_driver.py` card goes to wave 2 (Agent 2) with a new test module, `tests/test_wave_driver_routes.py`, that imports `tools.wave_driver` alone at module scope. Wave 1's launch-outcome agent (Agent 1) likewise writes `tests/test_launch_outcome_routes.py`. Neither edits `tests/test_wave_driver.py`; their changes leave its existing assertions true (`grep` at the guide base: no existing test asserts a refusal they remove).
- Wave 4 holds what imports Agent 5's files: `tests/test_recovery_committed_evidence.py` and `tests/test_outcome_measurement_recovery.py` import `tests/test_round_close.py`, `tools/round_close.py` and `tools/round_evidence.py` (IMPL-31), and `tests/test_runtime_execution_contract.py` imports `tools/round_evidence.py` (IMPL-32).
- Agent 3 owns `tools/workflow_codex.py` with `tests/test_workflow_codex_reports.py` (imports `tools/workflow_codex.py` alone) and `tests/test_integrator_brief_rows.py` (imports the unowned `tests/test_workflow_codex.py`), and Agent 4 owns `tests/test_falsifiable_card_contract.py`, whose imports no agent owns, so both run in wave 2.

The cost of that structure is Agent 5: twelve cards in one native `high` agent. IMPL-20 to IMPL-24 and IMPL-26 to IMPL-30 are `standard` by subject and pay the uplift; a separate agent for them would not cost an extra wave boundary — it is impossible, because relation 1 would need it both before and after Agent 5. Within each agent cards run in the listed order, subtraction cards before the OP cards that edit the same function.

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17` is measured on wave 4. Waves 1 to 3 are exempt under A-03: each wave's `close-round` starts on a tree without `docs/audits/pragmatic-review-report-v5.md#CR-04` (IMPL-25, wave 3). Wave 4 is the first wave closed after `docs/audits/pragmatic-review-report-v5.md#CR-02` (IMPL-3), `OP-15` (IMPL-6), `OP-18` (IMPL-7), `OP-17`'s own record (IMPL-8) and CR-04 have all landed. The orchestrator names the runs `c16-w1`..`c16-w4` under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/` and writes nothing named `close-round-*.json` into a run directory itself.

Context budget, at `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` with CLAUDE.md's live one-liner. `impl-verify/SKILL.md`, `impl-guide/SKILL.md` and `review-cycle/SKILL.md` (IMPL-17, IMPL-18, IMPL-19) lie on the delivery family's mandatory path, each reached only by its own skill's invocation. The one-liner prints `[(25254, 'delivery')]`, `[(45773, 'delivery')]` and `[(75461, 'delivery')]`. Under the 1.10 floor the delivery ceiling of 264,000 B binds every invocation at 240,000 B, which leaves `impl-verify` 1,254 B (its invocation is 238,746 B), `impl-guide` 21,773 B and `review-cycle` 51,461 B. Tighter still is the 48,000 B payload target `tools/skill_payload_budget.py` enforces with exit 1: `impl-guide/SKILL.md` has 152 B and `review-cycle/SKILL.md` 121 B of it at the base, so IMPL-17 and IMPL-18 offset their words inside those files, and IMPL-19's table edit shrinks `review-cycle/SKILL.md`. `references/review-cycle-phase-contract.py`, `references/execution-cost-controls.md` and every `tools/` file reach no mandatory path. No card owns `tests/fixtures/skill-behaviour/context-budget.json`: after waves 2 and 3 integrate, the integration writer re-records any context figure that moved (two passes, `context_budget_rerecord.py apply --advance-provenance`, as separate commits per CLAUDE.md's gotcha).

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement. Every card's test baseline is the last whole-tree reading, cycle B's b4-w1 final close.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here: `docs/audits/operator-decisions-20261022-0817-cycle-delegation-and-pipeline-findings.md#X-04` (economy and standard implementation in this session's invocation `claude-code:cfd7ba33-9940-40c7-8e6c-493268dac53a` runs on Codex) and `#G-33` (this cycle routes a pipeline-only `IV-nn` to the next release by decision row; IMPL-17 makes the toolkit propose that routing for later cycles); `docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md#G-34` (OP-17 carries the argv and run count), `#G-35` (the `pipeline` reach class), `#G-36` (P3 and P4 deferred, so OP-18 accepts the smaller repair), `#G-37` (Litoralul 3b and 6 get no card), `#G-38` (asystent-2 gets no finding; IMPL-31 keeps its `finding_guard.py check` at exit 0 as its pin) and `#G-39` (the roots and wave 1).

Source conflicts and assumptions carried into cards: C-03 (`docs/audits/pragmatic-review-report-v5.md#CR-03`'s reading already printed `0 True` at emission against its recorded `17 True`; IMPL-31's remaining work is the test module, and its target is `0 False`); A-01 (the reading scripts under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/` stay unchanged until the closing outcome); A-02 (before a reading that resolves a Claude route, run `python3 tools/claude_models.py refresh`; a `CLAUDE_CATALOGUE_EXPIRING` refusal is an environment refusal, never a value); A-03 (OP-17's exempt waves, above); A-04 (OP-20's checked form is the `pipeline` class, decided by G-35); A-05 (OP-02 is read on a docs-only SPA clone); A-06 (OP-09's admitted receipt shape is IMPL-14's design).

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-19`'s after-value allows `signer-script=deferred`, but its own reading computes `stale-guard` over both scripts, so a deferred signer script can never read `stale-guard=True`; IMPL-30 therefore targets the arm in which the signer script equals the signer route. The reading is unchanged.

Outside this guide's scope, and named so their absence is not read as completion: `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02`, `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-03`, `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04`, `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05` (classes B and C of the same outcome review, about readings of closed findings, no card here states their requirement) and the 52 legacy refs `finding_guard.py open` lists at `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9`; the scope gate admits none of them without an operator answer.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-01` | `wave_driver.py launch-outcome` → `_outcome_wave_captures` and the per-wave `round_evidence.py collect`; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-02` | `wave_driver.py launch-outcome` → `_validate_outcome_observation` over `round_close`'s resume reader; IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-03` | `round_close.py observe` and `round_evidence.py repair-preflight` with `--global-gate-resumption` → `resume_machine`; IMPL-22, Agent 5 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-04` | `round_close.py resume` → `_accept_verification`'s `GLOBAL_GATE` handover; IMPL-23, Agent 5 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-05` | `round_close.py resume`/`repair-preflight` → `_resume_observations`; IMPL-24, Agent 5 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-06` | `wave_driver.py retain` and `close-round`'s retain step → `retain_workflow_records`; IMPL-9, Agent 2 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-07` | non-final `close-round` → `close_round_plan`, `run_integration_lane`; IMPL-4, Agent 2 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-08` | final `close-round` → the close's `context` step; IMPL-5, Agent 2 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-09` | `wave_driver.py close` → `workflow_codex.close_receipts` → `_close_agent`; IMPL-14, Agent 3 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-10` | `wave_driver.py prepare` → `workflow_codex.stages` (integrator brief); IMPL-16, Agent 3 | OP-10 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-11` | `wave_driver.py launch-verify` input derivation; IMPL-10, Agent 2 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-12` | `wave_driver.py launch-verify` before its first step; IMPL-11, Agent 2 | OP-12 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-13` | `codex_wave.py close --final` → `_close_final` → the shared readings step; IMPL-28, Agent 5 | OP-13 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-14` | `wave_driver.py prepare` → `inner_redispatch.admit`; IMPL-12, Agent 2 | OP-14 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-15` | `close-round --final`'s `readings` step and the Codex final close → `guide_readings`; IMPL-6, Agent 2 | OP-15 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-16` | the staged-role gate's runtime reader → `cut_reading_cards`; IMPL-32, Agent 7 | OP-16 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17` | `close-round` → its per-run record; IMPL-8, Agent 2 | OP-17 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-18` | `close-round --final`'s gate steps → `round_evidence.py gate-run`; IMPL-7, Agent 2 | OP-18 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-19` | `round_close.py report-kit` → `report_kit.generate`; IMPL-30, Agent 5 | OP-19 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-20` | the falsifiability reader the staged gate runs; `impl-guide` triage and `impl-verify`'s legend; IMPL-17, Agent 4 | OP-20 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-21` | `wave_driver.py close` → `workflow_codex._close_agent`; integrator brief; IMPL-15, Agent 3 | OP-21 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-22` | `wave_driver.py prepare`'s printed result; IMPL-13, Agent 2 | OP-22 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-23` | `impl-guide/SKILL.md` card rules read by every planner; IMPL-18, Agent 4 | OP-23 reading | Orchestrator integrator |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-01` | the same `retain_workflow_records` path; IMPL-9, Agent 2 | EFF-01 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v4.md#CR-01` | `round_close.py resume`/`observe`, `round_evidence.py repair-preflight`, `report_preflight` → `global_gate_resumption` and `resume_global_gate`; IMPL-19, Agent 5 | CR-01 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v4.md#CR-02` | the act reader and `resume_global_gate`; IMPL-20, Agent 5 | CR-02 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v4.md#CR-03` | `global_gate_resumption.report_errors` and `required_implementation_cards`; IMPL-21, Agent 5 | CR-03 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v5.md#CR-01` | final `close-round` → `CLOSE_ROUND_FINAL_STEPS`; IMPL-26, Agent 5 | CR-01 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v5.md#CR-02` | `wave_driver.py close`'s `commit` step; IMPL-3, Agent 2 | CR-02 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v5.md#CR-03` | `finding_guard.py check` → `_validate_recovery_artifacts` → `outcome_measurement_recovery.validate_report` (unchanged), with its test module; IMPL-31, Agent 6 | CR-03 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v5.md#CR-04` | `wave_driver.py prepare`/`codex_wave.py` → `inner_redispatch.admit` and the close and capture paths; IMPL-25, Agent 5 | CR-04 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v5.md#CR-05` | `codex_wave.py close --final` → `wave_driver`'s readings function; IMPL-27, Agent 5 | CR-05 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v5.md#CR-06` | `wave_driver.py prepare --decisions` and `codex_wave.py --decisions` → `read_decisions`; IMPL-29, Agent 5 | CR-06 reading | Orchestrator integrator |

## Cards

### IMPL-1: `launch-outcome` collects a wave whose ledger reservation was committed after its writer base

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — Closing-outcome launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_outcome_wave_captures` (`tools/wave_driver.py` near 6236) selects a wave's writer captures and walks `base..head` for the first commit whose changed-path map equals the captures' produced entries exactly (near 6290); a ledger reservation committed between the writer base and the head adds a lifecycle path no capture produced, so no candidate matches and `launch_outcome` (near 6317) refuses `WAVE_DRIVER_OUTCOME: wave 1 has no producing head matching its captures`. Without `--capture` the covered wave is collected without `--integration-only` and `collect` refuses `captures do not cover the card subset exactly once` (E-10, E-16). Cycle B's b4-w1 reservation `4f5e841f` is that shape, and `docs/audits/pragmatic-review-report-v5.md#CR-04` (IMPL-25) gives every later wave a committed reservation, so every wave will have it.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-01` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/launch_outcome_cases.py tools/wave_driver.py cycle-b` — from the toolkit repository root, with fresh Claude model evidence (A-02); exact structural reading: launch-outcome's JSON `status`, `failed_step` and per-step statuses, or its exit status, with the failing step's last stderr line for display

Value at emission: At `be960ff5`: `no-capture: status=failed failed_step=collect observation=ok collect=failed ok_steps=2 (round evidence blocked: captures do not cover the card subset exactly once); writer-capture: exit=2 wave driver: WAVE_DRIVER_OUTCOME: wave 1 has no producing head matching its captures`; after this finding: both arms print `status=ok failed_step=None observation=ok collect=ok`

#### What to do

1. In `tools/wave_driver.py` `_outcome_wave_captures`, let the producing-head comparison leave out the paths a candidate changes that lie under the integration boundary `round_evidence.INTEGRATION_BOUNDARY` (the execution ledger's reservation rows are one) and that no capture produced, so the writer commit is found behind a later reservation commit; a candidate that changes any other unproduced path still matches nothing.
2. In `launch_outcome`, collect a wave the supplied captures do not cover with `--integration-only` (the existing `round_evidence.py collect` route), so the documented default with no `--capture` reaches `collect=ok`.
3. Keep every other refusal of the selection byte-identical: duplicate captures, overlapping produced entries, captures with different or non-full expected bases, and a base outside the head's history.
4. Create `tests/test_launch_outcome_routes.py`, this agent's test module, importing `tools.wave_driver` and `tools.round_close` and no other tool at module scope (`## Subject history and triage` says why); it may import the launch-outcome fixture helpers of `tests/test_wave_driver.py`, which this agent does not edit.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`
- New files: `tests/test_launch_outcome_routes.py`
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_launch_outcome_routes` passes at the round's result commit, and its reservation-after-base case fails against the guide's base.
- [ ] `tests.test_wave_driver` passes unchanged at this wave's integration commit (the existing launch-outcome refusals keep their text).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-01's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `status=ok failed_step=None observation=ok collect=ok` for both its `no-capture` and its `writer-capture` arm; and between this wave and wave 2 the orchestrator's real `wave_driver.py launch-outcome` for cycle B's two roots (`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md` and `docs/audits/pragmatic-review-report-v3.md`, against `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`) reaches `status=ok` with this card's code.

#### Edge cases
- A candidate commit that changes `src/x.py`, which no capture produced, is still refused `no producing head matching its captures`.
- Two captures for one agent are still refused `duplicate captures`.
- A wave with no reservation commit selects the same producing head it selects at the guide's base.

#### Test scenarios
- **Unit:** `_outcome_wave_captures` over a repository with base → writer commit → a commit changing only an execution ledger under `docs/cycle-state/` returns the writer commit; the same fixture whose second commit also changes `src/x.py` raises `no producing head matching its captures`.
- **Integration:** `launch_outcome` over a cycle-B-shaped fixture (writer base before a committed reservation) reaches `collect=ok` with no `--capture` and with the writer capture.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: The outcome observation check admits a latest subset made only of resume's effect-pending refs

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-02`
**Severity/Priority:** critical
**Workstream:** A — Closing-outcome launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_validate_outcome_observation` (`tools/wave_driver.py` near 5418) refuses any non-empty latest exact target subset (near 5459), while `round_close.resume` (`tools/round_close.py` near 6705) reports `outcome_pending` with `effect_pending` (near 6615) for SPA's queued scoped EFF refs `outcome-review-code-review-report-v1-20261017-1931.md#EFF-01` and `#EFF-02`, and `observe` (near 1360) refuses an O(5) that drops them (`ledger target subset must retain every still-open target ref`). The two readers contradict each other on queued scoped EFF work, which CLAUDE.md calls ordinary queued work (E-07).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/launch_outcome_cases.py tools/wave_driver.py spa` — from the toolkit repository root, with fresh Claude model evidence (A-02); exact structural reading as for OP-01

Value at emission: At `be960ff5`: `effect-pending-subset: exit=2 wave driver: WAVE_DRIVER_OUTCOME: latest O(4) has a non-empty exact target subset`; after this finding: `effect-pending-subset: status=… failed_step=… observation=ok …` (the observation step ok; SPA's full launch is read in SPA's repository, A-05)

#### What to do

1. Give `tools/round_close.py` one predicate naming the refs a replayed machine holds as effect-pending (the refs of `machine.outcomes.effect_pending`), and make `resume`'s printed `effect_pending` read through it.
2. In `tools/wave_driver.py` `_validate_outcome_observation`, replay the cycle through `round_close`'s existing resume reader on the inputs `launch-outcome` already takes (`--guide`, `--verification`, `--ledger`, `--source`) and admit a latest subset iff every ref in it is one that predicate returns; any other ref keeps today's refusal text.
3. `observe`'s retention rule is unchanged: a subset still retains every still-open target ref.
4. Add the tests below to `tests/test_launch_outcome_routes.py` (created by IMPL-1).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tools/round_close.py`, `tests/test_launch_outcome_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the effect-pending-subset case fails against the guide's base.
- [ ] `tests.test_wave_driver.LaunchOutcomeTests.test_observation_requires_continuous_rows_and_an_empty_latest_target_subset_before_output` passes unchanged: a subset holding an `OP-nn` ref is still refused.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-02's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `effect-pending-subset:` with `observation=ok` on the SPA docs clone (A-05: SPA's full launch in its own repository is SPA's acceptance after the release).

#### Edge cases
- A latest subset `{EFF-01, OP-01}` is refused with today's `non-empty exact target subset` text.
- An empty latest subset passes exactly as at the guide's base.
- An EFF ref that resume does not report as effect-pending (already closed) in the latest subset is refused.

#### Test scenarios
- **Unit:** the shared predicate over a replayed machine whose effect queue holds two EFF batches returns exactly their refs, and `resume`'s printed `effect_pending` equals it.
- **Integration:** `launch_outcome` over a fixture ledger whose latest O(n) subset is exactly the effect-pending refs passes the `observation` step; the same ledger with one `OP-nn` ref added is refused before any step.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The close's commit step reports done on an empty index without a message file

**Source:** `docs/audits/pragmatic-review-report-v5.md#CR-02`
**Severity/Priority:** critical
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`close` (`tools/wave_driver.py` near 3448) defers the `commit` step with `round_close.py integrate owns the writer commits` whenever `inputs.message_file is None`, before it reads the index, so a final close without a message file fails `close:commit` and needs `--skip commit=REASON` and a rerun; `RESUME.md` records at least seven such reruns, and SPA's final close #2 is one. The same branch already reports an empty index as done.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v5.md#CR-02` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/wave_driver.py').read_text());print(sum(1 for x in ast.walk(t) if isinstance(x,ast.Constant) and x.value=='round_close.py integrate owns the writer commits'))"` from the repository root. It is an exact structural reading: whole-string equality of AST constants

Value at emission: `1`

#### What to do

1. In `tools/wave_driver.py` `close`, read the index first on a final close: an empty index reports `ok` ("nothing is staged, the commit is already in the tree") with or without a message file; a non-empty index without a message file stays a refusal that names the staged paths.
2. Delete the `deferred(..., "round_close.py integrate owns the writer commits")` call; a non-final close keeps deferring the step with the reason it gives the `context` step ("not the final wave; pass --final").
3. A `--skip commit=…` an older script passes is still honoured before the branch.
4. Create `tests/test_wave_driver_routes.py`, this agent's test module, importing `tools.wave_driver` and no other tool at module scope (`## Subject history and triage` says why); it may import fixture helpers from `tests/test_wave_driver.py`, which this agent does not edit.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`
- New files: `tests/test_wave_driver_routes.py`
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the empty-index-without-message case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-02's reading, run from the toolkit repository root at the round's result commit, prints `0`; and no `close-round` of this cycle after this wave's integration passes `--skip commit` (read by OP-17's reading on wave 4).

#### Edge cases
- A final close with `src/a.py` staged and no message file is refused, and the refusal names `src/a.py`.
- A final close with an empty index and no message file reports the commit step `ok` with the detail `done: nothing is staged, the commit is already in the tree`.
- `--skip commit=legacy` still records the step `skipped` with that reason.

#### Test scenarios
- **Unit:** `close` over a fixture with an empty index, `--final` and no `--message-file` returns the commit step `ok`; with one staged path it returns a refusal naming that path.
- **Integration:** `close-round --final` over a consumer-shaped fixture with no `--message-file` and no `--skip` exits 0 with `close:commit=ok`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A non-final close in a repository without the toolkit runner records its lane without failing

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-07`
**Severity/Priority:** high
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`close_round_plan` (`tools/wave_driver.py` near 4430) always appends `clone, integration-lane` to a non-final plan, and `run_integration_lane` (near 4456) runs `<clone>/tools/concurrent_test_run.py`, which a consumer repository does not have, so SPA attempt 5 wave 1's non-final close failed; `--skip integration-lane` is refused `SKIP_STEP_UNKNOWN` (E-07, E-11).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-07` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/consumer_close.py tools/wave_driver.py nonfinal-lane` — from the toolkit repository root (temporary repository and host gate lock); exact structural reading: close-round's JSON step statuses

Value at emission: At `be960ff5`: `run1: exit=1 failed_step=integration-lane integration-lane=failed (can't open file '<tmp>/records/run-1/close-round/final-clone/tools/concurrent_test_run.py': [Errno 2] No such file or di)`; after this finding: `run1: exit=0 failed_step=None integration-lane=skipped` (or a step that ran a declared gate, `=ok`)

#### What to do

1. In `tools/wave_driver.py` `run_integration_lane`, when the clone has no `tools/concurrent_test_run.py`, run the declared `--gate-command` as the lane when one is given, and otherwise record the lane `skipped` with the reason `the target declares no integration lane`; never `failed` for that absence.
2. Accept `--gate-command` on a non-final `close-round` for that purpose, if the parser does not already.
3. The toolkit's own non-final lane (the transitive importer closure through `concurrent_test_run.integration_modules`) is unchanged.
4. Add the tests below to `tests/test_wave_driver_routes.py` (created by IMPL-3).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the consumer-shaped non-final case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-07's reading, run from the toolkit repository root at the round's result commit, prints `run1: exit=0 failed_step=None integration-lane=skipped` (or the lane `=ok` when a gate is declared).

#### Edge cases
- In the toolkit repository a non-final close still runs `tools/concurrent_test_run.py --module …` over the importer closure.
- A consumer non-final close whose declared gate exits 1 records the lane `failed` and `close-round` exits 1.

#### Test scenarios
- **Unit:** `run_integration_lane` over a clone with no `tools/concurrent_test_run.py` and no gate command returns `skipped` with `the target declares no integration lane`.
- **Integration:** A non-final `close-round` over a temporary consumer repository exits 0 with `integration-lane=skipped`, and with `--gate-command true` records `integration-lane=ok`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: The context step is skipped by default when the target has no context-budget fixture

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-08`
**Severity/Priority:** medium
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`close_round` (`tools/wave_driver.py` near 4693) skips the close's `context` step only behind `--no-context-budget` (parser near 7493); a consumer final close without it fails `close:context` with `[Errno 2] … tests/fixtures/skill-behaviour/context-budget.json` (SPA final close #1, E-07, E-11).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-08` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/consumer_close.py tools/wave_driver.py context` — from the toolkit repository root; exact structural reading: the close step's inner `context` status and skip reason

Value at emission: At `be960ff5`: `exit=1 failed_step=close:context context=failed: [Errno 2] No such file or directory: '<tmp>/consumer/tests/fixtures/skill-behaviour/context-budget.json'`; after this finding: `exit=0 failed_step=None context=skipped: the target declares no context budget`

#### What to do

1. In `tools/wave_driver.py` `close_round`, when the target root has no `tests/fixtures/skill-behaviour/context-budget.json`, add the automatic skip `context=the target declares no context budget` (the reason `--no-context-budget` already records) instead of running `context_budget_rerecord.py apply`.
2. The toolkit's own repository, which has the fixture, still runs the step; `--no-context-budget` stays accepted, and its conflict with `--skip context` keeps its refusal.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the fixture-absent case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-08's reading, run from the toolkit repository root at the round's result commit, prints `exit=0 failed_step=None context=skipped: the target declares no context budget`.

#### Edge cases
- A target that has the fixture still runs `context_budget_rerecord.py apply` on a final close.
- `--no-context-budget` together with `--skip context` is still refused with `--no-context-budget conflicts with --skip context`.

#### Test scenarios
- **Unit:** `close_round`'s skip set for a final close over a root with no context-budget fixture contains `context=the target declares no context budget` with no flag given.
- **Integration:** A final `close-round --gate-command true` over a temporary consumer repository without the flag exits 0 with the close's inner `context` step skipped for that reason.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: `guide_readings` reads the two committed consumer reading grammars

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-15`
**Severity/Priority:** high
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`READING_LEAD` (`tools/wave_driver.py` near 3668) needs a leading backticked ref and an em dash before `From the … root:` or `Read how:`; Litoralul's committed guide writes `` Read how: `<cmd>`; proxy: … `` lines with no leading ref, and SPA's writes `- **Read how (verbatim):** …` bullets, so `guide_readings` (near 3999) reads 0 of 15 and 0 of 7 cards and `close-round --final` refuses `selected card has no command or manual reading` (SPA final close #4, Litoralul item 1; E-06, E-07, E-15). Both guides are immutable.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-15` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/consumer_readings.py tools/wave_driver.py` — from the toolkit repository root (guides read with `git show` at `1912082` and `a1cc222e`); exact structural reading: card sections with a reading block, and the cards `guide_readings` returns

Value at emission: At `be960ff5`: `litoralul: cards-with-reading-block=15 cards-read=0; spa: cards-with-reading-block=7 cards-read=0`; after this finding: `litoralul: cards-with-reading-block=15 cards-read=15; spa: cards-with-reading-block=7 cards-read=7`

#### What to do

1. In `tools/wave_driver.py`, let the reading lead inside a `#### Reading at guide time` block also open with a bare `Read how:` and with the bullet `- **Read how (verbatim):**`; a code span after the lead reads as a command and plain text as a manual reading, exactly as for the current lead.
2. Every line the current lead reads stays read identically, the `From the toolkit repository root:` form `1924#IV-01` landed included, and no line outside a reading block becomes a reading.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the two consumer-grammar cases fail against the guide's base.
- [ ] `guide_readings` over this guide returns at least one reading for each of its cards, as at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-15's reading, run from the toolkit repository root at the round's result commit, prints `litoralul: cards-with-reading-block=15 cards-read=15; spa: cards-with-reading-block=7 cards-read=7`.

#### Edge cases
- A prose line inside a reading block that carries neither lead yields no reading.
- `` Read how: `echo A`; proxy: x `` yields the command `echo A` once, and a second identical line in the same card yields no second reading.
- A `- **Read how (verbatim):** the operator opens the page` bullet yields the manual reading `manual — the operator opens the page`.

#### Test scenarios
- **Unit:** `guide_readings` over a three-card guide using the current lead, the bare `Read how:` lead and the SPA bullet returns one reading per card, a command for the code spans and a manual reading for the prose bullet.
- **Integration:** `close-round --final`'s `readings` step over a fixture guide in Litoralul's grammar writes one row per card instead of refusing `selected card has no command or manual reading`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-27, IMPL-32

### IMPL-7: A same-head `close-round --final` rerun passes its gate step

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-18`
**Severity/Priority:** high
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`close_round`'s `full-gate`, `quality-gate` and `target-gate` steps hand `round_evidence.py gate-run` a fixed `--log` path under the close-round directory (`tools/wave_driver.py` near 4863 and 4886); `gate-run` refuses to overwrite a log, so the rerun the close's own failed-step handover recommends refuses `log …/target-gate.log already exists` (SPA final close #5; cycle B b4-w1's `full-gate.log`; E-07, E-11, E-16). G-36 deferred the reuse arm (P4), so either repair below meets OP-18.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-18` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/consumer_close.py tools/wave_driver.py rerun` — from the toolkit repository root (temporary repository and host gate lock; the real `gate-run`); exact structural reading: each run's exit, failed step and `target-gate` status

Value at emission: At `be960ff5`: `run1: exit=0 failed_step=None target-gate=ok; run2: exit=1 failed_step=target-gate target-gate=failed (round evidence blocked: log <tmp>/records/run-1/close-round/target-gate.log already exists)`; after this finding: `run1: exit=0 failed_step=None target-gate=ok; run2: exit=0 failed_step=None target-gate=ok`

#### What to do

1. In `tools/wave_driver.py`, before a gate step runs, move an earlier run's log and its `.record.json` and `.environment.json` siblings aside to a run-numbered name, or reuse an exit-0 `full-gate-run-v1` record measured at the same head with the same argv (the `gate-reuse` v3 identity); take the smaller one.
2. Do not edit `tools/round_evidence.py`: `gate-run`'s no-overwrite rule stays.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the second-run case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-18's reading, run from the toolkit repository root at the round's result commit, prints `run1: exit=0 failed_step=None target-gate=ok; run2: exit=0 failed_step=None target-gate=ok`.

#### Edge cases
- The first run's log bytes survive the second run under their moved name, unchanged.
- A rerun whose earlier gate exited 1 runs the gate again; it never reuses a failing record.

#### Test scenarios
- **Unit:** the step that prepares a gate log over a close-round directory already holding `target-gate.log` moves it to a run-numbered name (or selects the exit-0 record) and leaves the original bytes intact.
- **Integration:** The same `close-round --final --gate-command true` run twice on one head of a temporary consumer repository exits 0 both times with `target-gate=ok`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: `close-round` keeps one record per run with its argv and run count

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17`
**Severity/Priority:** high
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The record a wave's close leaves under its run directory (`close-round-<wave>.json`) carries no argv and no run count, and a rerun overwrites it, so scope item 15's acceptance as the operator set it — each delivery wave closes in exactly one `close-round` run with zero `--skip` flags, read from each run's count and argv — cannot be read (E-16; specification P1, accepted as G-34 in `docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md`). The reading globs `close-round-*.json` per run directory and reads the lexically last record's `run` and `argv`.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/wave_close_runs.py tools/wave_driver.py` — from the toolkit repository root; exact structural reading: each wave's newest `close-round-<wave>*.json` — its `run` count, its `argv` and the `--skip` arguments in it, or, without argv, its skipped steps

Value at emission: At `be960ff5`: `cycle-B: b2-w2: runs=unrecorded skipped-steps=2 argv=unrecorded, b2-w3: runs=unrecorded skipped-steps=1 argv=unrecorded, b3-w1: runs=unrecorded skipped-steps=1 argv=unrecorded, b4-w1: runs=unrecorded skipped-steps=1 argv=unrecorded; c16: no waves yet`; after this finding: the same cycle-B part, and `c16-w<N>: runs=1 skip-flags=0` for every non-exempt wave (A-03)

#### What to do

1. In `tools/wave_driver.py` `close_round`, write the run's own record into the run directory as `close-round-<wave>-run-<n>.json` (n = 1 for the first run on that wave), holding `argv` (the invocation's arguments as given), `run` (n) and the steps the printed result carries; never overwrite an earlier run's record.
2. Keep the printed JSON otherwise unchanged.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the two-run case fails against the guide's base.
- [ ] The record name sorts so that the lexically last `close-round-<wave>*.json` of a run directory is its newest run while n ≤ 9.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-17's reading, run from the toolkit repository root at the closing verification, prints the same cycle-B part as at emission and, for this cycle's `c16-w<N>` run directories, `c16-w4: runs=1 skip-flags=0`; waves 1 to 3 are exempt under A-03 (each wave's `close-round` starts on a tree without `docs/audits/pragmatic-review-report-v5.md#CR-04`, which IMPL-25 lands in wave 3), and the verifier names each by its start commit. Wave 4 is the first wave closed after CR-02 (IMPL-3), OP-15 (IMPL-6), OP-18 (IMPL-7), this card and CR-04 (IMPL-25) have all landed.

#### Edge cases
- A second run on wave 2 writes `close-round-2-run-2.json` beside `close-round-2-run-1.json`, whose bytes stay unchanged.
- A run invoked with `--skip readings=x` records `--skip` in its `argv`, so the reading counts one skip flag for it.

#### Test scenarios
- **Unit:** `close_round`'s record writer over a run directory already holding `close-round-1-run-1.json` writes `close-round-1-run-2.json` with `run: 2` and the given argv.
- **Integration:** Two `close-round` runs on one temporary repository wave leave two records whose `run` values are 1 and 2 and whose `argv` lists equal the two invocations.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: `retain` keeps a launcher resume read from two Workflow directories

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-06`, `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-01`
**Severity/Priority:** medium
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

Since `fb9ceea0` (`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-20`), `retain_workflow_records` (`tools/wave_driver.py` near 2126) refuses `WAVE_DRIVER_RETAIN: Agent 1/integrator has a transcript after its launcher returned …` (near 2623) for a delegated pipeline resumed from its launcher in a second Workflow directory, while the integrator-only resume still retains. EFF-01 measured the regression: `4cf8c382`, `c3ff0d1a` and `fb9ceea0~1` print `retained` for the launcher resume, `fb9ceea0` and later print the refusal. This card cites EFF-01 as an additional Source, so it closes with OP-06.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-06` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/retain_resume.py tools/wave_driver.py` — from the toolkit repository root (runs EFF-01's recorded `d6_resume_retain.py` verbatim); proxy: a refusal is classified by the substrings `found 0` and `overwrite`; negative control: first-run (the first attempt's own retain) → retained integrator,launcher,writer

Value at emission: At `be960ff5`: `first-run=retained integrator,launcher,writer; integrator-only=retained integrator,integrator attempt 1,launcher,writer; launcher-resume=WAVE_DRIVER_RETAIN (WAVE_DRIVER_RETAIN: Agent 1/integrator has a transcript afte)`; after this finding: the same first two arms and `launcher-resume=retained integrator,integrator attempt 1,launcher,launcher attempt 2,writer` (its value before `fb9ceea0`)

`docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-01` — From the toolkit repository root: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d6_resume_retain.py` — from the repository root; proxy: a refusal is classified by the substrings `found 0` and `overwrite`; negative control: first-run (the first attempt's own retain) → retained integrator,launcher,writer

Value at emission: `first-run=retained integrator,launcher,writer; integrator-only=retained integrator,integrator attempt 1,launcher,writer; launcher-resume=WAVE_DRIVER_RETAIN (WAVE_DRIVER_RETAIN: Agent 1/integrator has a transcript afte)` at `e771c2ba`

#### What to do

1. In `tools/wave_driver.py` `retain_workflow_records`, when the transcripts come from more than one Workflow directory and a later directory holds a launcher attempt, read the integrator transcript that follows the resumed launcher as owed by that attempt, as before `fb9ceea0`, beside `fb9ceea0`'s receipt-less launcher rule.
2. A single-directory run whose integrator transcript follows a launcher that returned no delivery keeps its refusal (the case `tests/test_wave_driver.py` pins near 2546).
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the launcher-resume case fails against the guide's base.
- [ ] `tests.test_wave_driver` passes unchanged at this wave's integration commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-06's and EFF-01's readings, run from the toolkit repository root at the round's result commit, both print `first-run=retained integrator,launcher,writer; integrator-only=retained integrator,integrator attempt 1,launcher,writer; launcher-resume=retained integrator,integrator attempt 1,launcher,launcher attempt 2,writer`.

#### Edge cases
- The integrator-only resume still retains `integrator attempt 1` beside the kept launcher.
- An integrator transcript after a no-delivery launcher in one Workflow directory is still refused `has a transcript after its launcher`.

#### Test scenarios
- **Unit:** `retain_workflow_records` over a run retained once and then resumed from its launcher in a second Workflow directory retains `launcher attempt 2` and the integrator.
- **Integration:** `close-round`'s `retain` step over the same two directories reports the retained owners and no refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: `launch-verify` derives its base, cards, verification, between-wave commits and target

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-11`
**Severity/Priority:** high
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`launch_verify` (`tools/wave_driver.py` near 5660) requires `--integration-base` (parser near 7124) although it must equal the last collection's head (near 5765); without `--cards`/`--verification` a same-guide repair defaults to every guide card and refuses `missing card receipts: IMPL-1, IMPL-3`; a `--commit-index` commit between waves (the 16.5.0 release) refuses at `before-verifier` without a hand-made between-waves collection; and the `--target` clone must exist beforehand (`payload` refuses). Cycle B paid 4, 5 and 2 launch attempts (E-12, E-16).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-11` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/launch_verify_derive.py tools/wave_driver.py derive` — from the toolkit repository root, with fresh Claude model evidence (A-02); exact structural reading: launch-verify's JSON status, failed step and ok-step count, or its argparse exit

Value at emission: At `be960ff5`: `minimal=exit 2: wave_driver.py launch-verify: error: the following arguments are required: --integration-base; with-base=failed failed_step=admitted-state ok_steps=6 (round evidence blocked: missing card receipts: IMPL-1, IMPL-3); between-waves=failed failed_step=before-verifier ok_steps=4 ({"errors":["before-verifier writer provenance: admitted tree changed paths differ from ter); recipe=failed failed_step=payload ok_steps=9 ({"decision":"blocked","reasons":["git rev-parse --show-toplevel 9336ded8f8d7dfe4e089f0c305)`; after this finding: `minimal=ok`, `with-base=ok`, `between-waves=ok` and `recipe=ok`, each with `failed_step=None`

#### What to do

1. In `tools/wave_driver.py`, make `--integration-base` optional: absent, it is the last collection's head; present, today's equality check stays.
2. Default the cards and the verification head from the implementation report itself: its attempted card subset (through `finding_guard.effective_attempted_cards`) and the verification-chain head it names.
3. Collect the non-card commits between two collections through the existing `round_evidence.py collect --integration-only` route inside `launch-verify`, so no hand-made between-waves collection is needed.
4. Create the target as a `git clone --shared` at the head when it is absent, and reuse it when it exists at that head; a target at another head is refused.
5. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the minimal-invocation case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-11's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `minimal=ok`, `with-base=ok`, `between-waves=ok` and `recipe=ok`, each with `failed_step=None`.

#### Edge cases
- An explicit `--integration-base` that differs from the last collection's head is still refused.
- An existing target at another head is refused, never re-cloned over.
- A repair report naming `IMPL-2` alone yields cards `IMPL-2` and its own verification head, never every guide card.

#### Test scenarios
- **Unit:** the defaulting helper over attempt 4's report shape returns its one attempted card and its named verification head.
- **Integration:** `launch-verify` over a fixture with two collections and an intervening `--commit-index` commit, no base, cards, verification or target given, completes every step.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-11

### IMPL-11: `launch-verify` checks the judgment floor before its first step

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-12`
**Severity/Priority:** medium
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`launch_verify` refuses an effort below the writers' judgment floor only in its `preflight` step (the eighth of `LAUNCH_VERIFY_STEPS`, `tools/wave_driver.py` near 3625), through `protected_runtime_record.py --preflight`, after seven steps have run and written artifacts (E-12): `claude-opus-5-5/high is not one of the family minimums claude-opus-5-5/max …`.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-12` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/launch_verify_derive.py tools/wave_driver.py floor` — from the toolkit repository root, with fresh Claude model evidence (A-02); exact structural reading as for OP-11

Value at emission: At `be960ff5`: `floor=failed failed_step=preflight ok_steps=7 (WAVE_DRIVER_PREFLIGHT: the launch preflight is not ready); recipe=failed failed_step=payload ok_steps=9 ({"decision":"blocked","reasons":["git rev-parse --show-toplevel 9336ded8f8d7dfe4e089f0c305)` (the preflight refusal: `claude-opus-5-5/high is not one of the family minimums claude-opus-5-5/max …`); after this finding: `floor=` refused with `ok_steps=0` before any step, naming the floor; `recipe=` as OP-11 leaves it

#### What to do

1. In `tools/wave_driver.py` `launch_verify`, resolve the writers' judgment floor with the function `--preflight` already uses (import it; keep one copy) and check `--model`/`--effort` against it before the `capture` step; a refusal runs no step and names the floor's accepted pairs.
2. `tools/protected_runtime_record.py` is read, not changed; the `preflight` step itself stays.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the below-floor case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-12's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `floor=` refused with `ok_steps=0` naming the floor, and `recipe=` as OP-11 leaves it.

#### Edge cases
- A below-floor effort leaves the `--out` directory without any step artifact.
- An effort at the floor reaches the `capture` step exactly as at the guide's base.

#### Test scenarios
- **Unit:** the floor check over a tier-high writer and `opus/high` refuses naming `claude-opus-5-5/max`; over `opus/max` it passes.
- **Integration:** `launch-verify` with a below-floor effort exits with `ok_steps=0` and writes nothing under `--out`.

#### Dependencies
- Blocked by: IMPL-10
- Blocks: nothing

### IMPL-12: `prepare` resolves a target-IV replan guide's first-pass initial budget

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-14`
**Severity/Priority:** medium
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`prepare` (`tools/wave_driver.py` near 1259) hands `inner_redispatch.admit` (`tools/inner_redispatch.py` near 1005) the budget `feedback: "initial"`, which refuses `INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan` (near 1143, 1254) for every guide but the cycle's first; cycle B's attempt 3 needed `--cards <all>`, `--verification <head>` and `feedback=<head>` typed by hand (scope item 8, E-15, E-16).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-14` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/iv_replan_prepare.py tools/wave_driver.py initial` — from the toolkit repository root, with fresh Claude model evidence (A-02); exact reading: prepare's exit status and last stderr line

Value at emission: At `be960ff5`: `initial=exit 2: wave driver: INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan; recorded-recipe=prepared`; after this finding: `initial=prepared; recorded-recipe=prepared`

#### What to do

1. For a guide whose `**Source:**` is exactly one verification report (a direct target-IV replan) and whose ledger records no attempt of it yet, resolve `initial` to that verification report and the guide's own cards, under the same identity checks the hand recipe passes; any other guide's `initial` keeps today's refusal.
2. Keep one rule: change `tools/inner_redispatch.py` `admit` or `tools/wave_driver.py` `prepare`, whichever keeps the resolution in one place, and leave the other byte-identical where possible.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the replan-initial case fails against the guide's base.
- [ ] `tests.test_inner_redispatch` passes unchanged at this wave's integration commit (its three `another guide cannot restart` refusals still hold).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-14's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `initial=prepared; recorded-recipe=prepared`.

#### Edge cases
- A second guide whose Source is an operator-findings report still refuses `another guide cannot restart this cycle`.
- A replan guide whose first attempt is already recorded in the ledger does not resolve `initial` again.

#### Test scenarios
- **Unit:** the resolution over a replan guide whose Source is one verification report returns that report and the guide's card set.
- **Integration:** `prepare` with `feedback: "initial"` over cycle B's replan shape writes its declaration and briefs with no `--cards` or `--verification`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-25

### IMPL-13: `prepare` prints when its Claude model evidence goes stale

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-22`
**Severity/Priority:** low
**Workstream:** B — Close-round, launch-verify and prepare routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`prepare`'s launch script throws `CLAUDE_MODEL_EVIDENCE_STALE: prepare again before launch` after `modelEvidenceExpiresAt` (`tools/wave_driver.py` near 1246), but `prepare`'s own output names no instant, so Litoralul learned it from a signer refused 47 s after `staleAt`; `report-route` already prints `model_evidence_stale_at` through `claude_models.validity` (`tools/implementation_authorship.py` near 220; E-06, E-14).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-22` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/iv_replan_prepare.py tools/wave_driver.py stale` — from the toolkit repository root, with fresh Claude model evidence (A-02); proxy: a regex for an RFC 3339 UTC stamp after a `stale_at`/`staleAt`/`stale at` label in stdout and stderr; negative control: `wave_driver.py prepare --help` → `False` (and `report-route --role drafter` stdout → `True`)

Value at emission: At `be960ff5`: `recorded-recipe=prepared; prints-model-evidence-stale-at=False`; after this finding: `recorded-recipe=prepared; prints-model-evidence-stale-at=True`

#### What to do

1. In `tools/wave_driver.py` `prepare`, print `model_evidence_stale_at` (RFC 3339 UTC, from `claude_models.validity`, the reader `report-route` uses) in the result for the Claude model evidence the launch script binds.
2. `tools/claude_models.py` is read, not changed.
3. Add the tests below to `tests/test_wave_driver_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the stale-instant case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-22's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `recorded-recipe=prepared; prints-model-evidence-stale-at=True`.

#### Edge cases
- The printed instant equals the launch script's `modelEvidenceExpiresAt` to the second.
- A Codex-only wave with no Claude call prints no `model_evidence_stale_at`.

#### Test scenarios
- **Unit:** `prepare`'s result over a fixture cache whose `staleAt` is known carries that instant in RFC 3339 UTC.
- **Integration:** `wave_driver.py prepare` stdout carries `model_evidence_stale_at`, and the generated `launch.workflow.js` expires at that instant.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: A no-delivery workstream whose cards are all measure-only is admitted

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-09`
**Severity/Priority:** high
**Workstream:** C — Delegated close and integrator brief
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_close_agent` (`tools/workflow_codex.py` near 1171) raises `DELEGATED_NO_DELIVERY: executor delivered no changed or untracked paths` (near 1177) before it reads the integrator table's `measure-only` rows (near 1228), so SPA attempt 5 wave 2's one measure-only card `IMPL-7` refused the wave `DELEGATED_CLOSE_REFUSED: no delegated workstream was admitted` (E-07, E-13). The finding's area also names `tools/wave_driver.py` `close`; `close` decides admission through `close_receipts` (near 1432) and needs no change, and Agent 2 owns that file in this wave.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-09` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/spa_close.py tools/wave_driver.py measure-only` — from the toolkit repository root (SPA read through a sparse shared clone at `a1cc222e`; records copied first); exact reading: the close JSON's `delegated_admission`, or its refusal

Value at emission: At `be960ff5`: `exit=2 refused: wave driver: DELEGATED_CLOSE_REFUSED: no delegated workstream was admitted; Agent 4 (IMPL-7): DELEGATED_NO_DELIVERY: executor delivered no changed or untracked paths`; after this finding: `admission=complete` with Agent 4 admitted and `refusals=[]`

The reading drives `wave_driver.py close`, which admits delegated workstreams through `tools/workflow_codex.py` `close_receipts`.

#### What to do

1. In `tools/workflow_codex.py` `_close_agent`, read the integration table before the no-delivery check: a workstream with no delivered path whose every card is declared `measure-only` in a well-formed table is admitted with no commit, its capture and measurement rows kept.
2. A no-delivery workstream with any card not declared measure-only still refuses `DELEGATED_NO_DELIVERY`; the executor-`FAILED` → `Fixed-by` rule (v3 priced and kept it) is unchanged.
3. Add the tests below to `tests/test_workflow_codex_reports.py`, which imports `tools.workflow_codex` alone.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the all-measure-only case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-09's reading, run from the toolkit repository root at the round's result commit, prints `admission=complete` with Agent 4 admitted and `refusals=[]`.

#### Edge cases
- A no-delivery workstream with one measure-only card and one ordinary card is refused `DELEGATED_NO_DELIVERY`.
- A malformed measure-only row is still refused `has a malformed measure-only declaration`.
- An executor-`FAILED` card with no `Fixed-by` commit is still refused `DELEGATED_CARD_COMMIT`.

#### Test scenarios
- **Unit:** `close_receipts` over a one-card no-delivery workstream whose table declares the card `measure-only` returns one receipt with no commit and no refusal.
- **Integration:** `write_close_record` over that result writes `status: complete` with the workstream admitted.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: A `no-test-owed` row stands in for a documentation card's `test` row

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-21`
**Severity/Priority:** low
**Workstream:** C — Delegated close and integrator brief
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_close_agent` refuses `DELEGATED_REMEASUREMENT_REQUIRED: <card> lacks named tests/readings` (`tools/workflow_codex.py` near 1226) unless every card carries both a `test` and a `reading` row, and the integrator brief rendered by `stages` (near 853) tells the integrator to run the existing-tests-pass command for a card with no test of its own, so a documentation card pays a whole-suite run to fill a row (Litoralul item 3a; E-06, E-13). `tests/test_integrator_brief_rows.py` pins that brief sentence as `NO_TEST_SENTENCE`.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-21` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/integration_rows.py tools/workflow_codex.py` — from the toolkit repository root (the `_close_fixture` worktree under the home directory); exact structural reading: the cards `close_receipts` admits and refuses

Value at emission: At `be960ff5`: `docs-card: admitted=none refused=IMPL-8 reason=DELEGATED_REMEASUREMENT_REQUIRED; control: admitted=IMPL-8 refused=none reason=none`; after this finding: `docs-card: admitted=IMPL-8 refused=none reason=none; control: admitted=IMPL-8 refused=none reason=none`

#### What to do

1. In `tools/workflow_codex.py`, accept a `no-test-owed` row, whose Command / reading cell names the card DoD's reason, in place of the `test` row of a card; its `reading` row stays required.
2. Rewrite the integrator brief's no-test sentence in `stages` to name the `no-test-owed` row instead of the existing-tests-pass command, and update `NO_TEST_SENTENCE` in `tests/test_integrator_brief_rows.py` with it; the launcher and fix briefs stay without it.
3. Add the admission tests to `tests/test_workflow_codex_reports.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_integrator_brief_rows.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the documentation-card case fails against the guide's base.
- [ ] `tests.test_integrator_brief_rows` passes with the new sentence only in the integrator brief.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-21's reading, run from the toolkit repository root at the round's result commit, prints `docs-card: admitted=IMPL-8 refused=none reason=none; control: admitted=IMPL-8 refused=none reason=none`.

#### Edge cases
- A card with a `no-test-owed` row and no `reading` row is refused `lacks named tests/readings`.
- A `no-test-owed` row with an empty Command / reading cell is refused.

#### Test scenarios
- **Unit:** `close_receipts` over a documentation card with `no-test-owed` and `reading` rows admits it; without the `reading` row it refuses.
- **Integration:** the rendered integrator brief names the `no-test-owed` row once and the launcher brief never.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-16: The integrator brief tells disposable copies to share Git objects, skip dependency directories and clean up

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-10`
**Severity/Priority:** medium
**Workstream:** C — Delegated close and integrator brief
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The delegated integrator brief rendered by `stages` (`tools/workflow_codex.py` near 755) says nothing about disposable copies; SPA's integrators copied `lib/vendor` into scratch copies and never removed them, and the disk filled (scope item 14, E-07, E-13).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-10` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/integrator_cleanup.py tools/workflow_codex.py` — from the toolkit repository root, with fresh Claude model evidence (A-02); proxy: lower-cased substrings `git clone --shared`, `never copy` with `vendor`, and `remove every disposable` or `delete every disposable` in the rendered brief; negative control: the launcher brief rendered by the same call → `shared-clone=False no-vendor-copy=False cleanup=False`

Value at emission: At `be960ff5`: `integrator: shared-clone=False no-vendor-copy=False cleanup=False; launcher-control: shared-clone=False no-vendor-copy=False cleanup=False`; after this finding: `integrator: shared-clone=True no-vendor-copy=True cleanup=True; launcher-control: shared-clone=False no-vendor-copy=False cleanup=False`

#### What to do

1. Add to the integrator brief in `tools/workflow_codex.py` `stages`, and to no other stage's brief: a disposable copy is made with `git clone --shared`; ignored dependency directories such as `lib/vendor` or `node_modules` are linked or overlaid and never copied; every disposable copy is removed before the stage returns ("remove every disposable copy").
2. Add a test to `tests/test_integrator_brief_rows.py` that the three instructions appear in the integrator brief and in neither the launcher nor the fix brief.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_integrator_brief_rows.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new test passes at the round's result commit and fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-10's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `integrator: shared-clone=True no-vendor-copy=True cleanup=True; launcher-control: shared-clone=False no-vendor-copy=False cleanup=False`.

#### Edge cases
- The launcher brief rendered by the same call contains none of `git clone --shared`, `never copy` or `remove every disposable`.
- The fix brief contains none of them either.

#### Test scenarios
- **Unit:** the integrator brief rendered for a fixture workstream contains each of the three instructions once.
- **Integration:** `wave_driver.py prepare` over a delegated fixture writes an integrator brief carrying the three instructions and a launcher brief carrying none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-17: A pipeline-only IV is declarable and is proposed for the next release, not a repair round

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-20`
**Severity/Priority:** high
**Workstream:** D — Pipeline-only IV routing and gate-record guidance
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`IV_REACH_CLASSES` and `iv_reach_declaration_defect` (`tests/test_falsifiable_card_contract.py`) know four reach classes and refuse `Reach: pipeline`; `impl-verify/SKILL.md`'s Reach legend defines four; `impl-guide/SKILL.md` triage step 6 proposes `rejected` only for `synthetic`/`none`. The operator's rule (scope item 20) routes an IV whose reach is only the toolkit's own delivery machinery to the next release's source report by a decision row; G-33 applies it to this cycle by hand, and G-35 chose the `pipeline` class (P2). At the guide base `impl-guide/SKILL.md` is 47,848 B and `review-cycle/SKILL.md` 47,879 B under the 48,000 B payload target `tools/skill_payload_budget.py` enforces.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-20` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/iv_pipeline_routing.py tests/test_falsifiable_card_contract.py` — from the toolkit repository root; proxy: the backticked `` `pipeline` `` inside impl-guide's step-6 text (with `next release` in the same sentence) and inside impl-verify's Reach legend; negative control: `ux-review/SKILL.md` → 0 mentions (the first two keys are exact reader verdicts)

Value at emission: At `be960ff5`: ``pipeline-reach=declares unknown reach class `pipeline`; use production, rea; production-reach=admitted; triage=False; verify-template=False``; after this finding: `pipeline-reach=admitted; production-reach=admitted; triage=next-release; verify-template=True`

#### What to do

1. Add `pipeline` to the IV reach grammar in `tests/test_falsifiable_card_contract.py` (`IV_REACH_CLASSES` and the reader `iv_reach_declaration_defect`).
2. Extend the Reach legend in `impl-verify/SKILL.md` with `pipeline`: the IV's reach is only the toolkit's own delivery machinery — no consumer repository, no product behaviour.
3. Extend triage step 6 in `impl-guide/SKILL.md`: an `IV-nn` whose `Reach:` is `pipeline` is proposed a decision row routing it to the next release's source report, its `Revisit when` that release, never a repair card or round.
4. Add one sentence to `review-cycle/SKILL.md`: a `pipeline` IV opens no repair attempt.
5. Keep `impl-guide/SKILL.md` and `review-cycle/SKILL.md` at or under 48,000 B: offset the new words by tightening adjacent text of the same file, never a sentence a test pins.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`, `impl-verify/SKILL.md`, `impl-guide/SKILL.md`, `review-cycle/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new reader tests pass at the round's result commit, and the `pipeline` declaration case fails against the guide's base.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-20's reading, run from the toolkit repository root at the round's result commit, prints `pipeline-reach=admitted; production-reach=admitted; triage=next-release; verify-template=True`.

#### Edge cases
- `Reach: pipeline; trigger: x; evidence: y` passes `iv_reach_declaration_defect`, and `Reach: pipline; …` is still refused as an unknown class.
- An IV with `Reach: production` is still proposed a repair card, never the next-release row.

#### Test scenarios
- **Unit:** `iv_reach_declaration_defect` over a Problem cell ending `Reach: pipeline; trigger: …; evidence: …` returns no defect.
- **Integration:** the falsifiability reader's staged run over a verification report whose `IV-01` declares `pipeline` reach admits it.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-18

### IMPL-18: impl-guide tells a card that quotes a gate-run record to admit its base with `gate-reuse`

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-23`
**Severity/Priority:** medium
**Workstream:** D — Pipeline-only IV routing and gate-record guidance
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`impl-guide/SKILL.md` says nothing about gate-run records, so Litoralul's IMPL-15 executor checked `HEAD == measured` as its planner wrote it and stalled after a lifecycle-only commit (Litoralul item 2, E-06, E-15); `docs/audits/pragmatic-review-report-v5.md#CR-04` puts a reservation commit before every wave base. `round_evidence.py gate-reuse --measured <commit> --head HEAD` already admits lifecycle-only differences a committed `.plumbrule/full-gate-boundary.json` declares unread. The finding's area also names `tools/round_evidence.py` `gate-reuse`, which this card cites and does not change.

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-23` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/gate_quoting_guidance.py impl-guide/SKILL.md` — from the toolkit repository root; proxy: one blank-line paragraph holding `gate-run` or "gate record" and, in it, `gate-reuse`; negative control: the same reading over `references/full-measurements.md` → `gate-record-guidance=with-gate-reuse` (a file that carries it), so an absent result is the subject's

Value at emission: At `be960ff5`: `gate-record-guidance=absent`; after this finding: `gate-record-guidance=with-gate-reuse`

#### What to do

1. Add one paragraph to the card rules of `impl-guide/SKILL.md`: a card that quotes a gate-run record admits its base with `python3 <toolkit>/tools/round_evidence.py gate-reuse --measured <record's measured> --head HEAD` exiting 0, instead of commit equality, and a consumer declares its lifecycle roots unread in `.plumbrule/full-gate-boundary.json`.
2. Keep `impl-guide/SKILL.md` at or under 48,000 B together with IMPL-17's addition, by the same rule.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `impl-guide/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-23's reading, run from the toolkit repository root at the round's result commit, prints `gate-record-guidance=with-gate-reuse`.

#### Edge cases
- The paragraph names `gate-reuse` and the gate-run record in one blank-line paragraph, which is what the reading's proxy reads.
- No sentence of `impl-guide/SKILL.md` a test pins changes bytes.

#### Test scenarios
- **Unit:** not testable as a unit, and why: the change is one paragraph of skill text, read by OP-23's reading and by the payload-budget gate.
- **Integration:** `tests.test_runtime_execution_contract`'s readers of `impl-guide/SKILL.md` (Step 4 relations) pass over the edited file.

#### Dependencies
- Blocked by: IMPL-17
- Blocks: nothing

### IMPL-19: One general Global-gate resumption act replaces the two narrow kinds

**Source:** `docs/audits/pragmatic-review-report-v4.md#CR-01`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`tools/resource_resumption.py` (347 lines) and `tools/readiness_resumption.py` (402) back two phase-contract dataclasses (`ResourceGlobalGateResumption` near 2495 and `ReportReadinessGlobalGateResumption` near 2546 of `references/review-cycle-phase-contract.py`) and two transitions (`resume_resource_global_gate` near 6083, `resume_report_readiness_global_gate` near 6156), reached through two options of `round_close.py resume` (near 8451) and `round_evidence.py repair-preflight` (near 4994, 5049) and read by `report_preflight` (near 1410, 1482). They cover 2 of the 4 recorded `GLOBAL_GATE` stops (SPA's two), not this toolkit's 16.4.0 stop (G-16) or DIX's FAIL/FAIL/PASS stop. `dix-resume/minimal-fix.md` outcome 1 is the design, adopted here. This card's triage line names the architectural change: one phase-contract act and transition replace two across the phase contract, `round_close`, `round_evidence` and `report_preflight`, and IMPL-20 to IMPL-24 build on it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v4.md#CR-01` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('references/review-cycle-phase-contract.py').read_text());n={x.name for x in ast.walk(t) if isinstance(x,(ast.ClassDef,ast.FunctionDef))};print({s:(s in n) for s in ('ResourceGlobalGateResumption','ReportReadinessGlobalGateResumption','resume_resource_global_gate','resume_report_readiness_global_gate')},{'tools/readiness_resumption.py':pathlib.Path('tools/readiness_resumption.py').exists()})"`, run from the repository root. It is an exact structural reading: set membership of whole AST definition names, plus a path-existence test

Value at emission: `{'ResourceGlobalGateResumption': True, 'ReportReadinessGlobalGateResumption': True, 'resume_resource_global_gate': True, 'resume_report_readiness_global_gate': True} {'tools/readiness_resumption.py': True}`

#### What to do

1. Create `tools/global_gate_resumption.py` from `tools/resource_resumption.py`'s reader (`reference`, `read`, `report_errors`): one `Kind` `global-gate-resumption-v1`, both legacy kinds read through the common fields, so SPA's committed RESUME-01 and RESUME-02 still replay.
2. Remove `tools/resource_resumption.py` once its reader lives in the new module.
3. Delete `tools/readiness_resumption.py`.
4. In `references/review-cycle-phase-contract.py`, replace the two dataclasses with one `GlobalGateResumption` (fields `decision`, `guide`, `report`, `implementation_report`, `implementation_order`, `round_bound`, `failed_global_checks`) and the two transitions with one `resume_global_gate` whose body is today's `resume_resource_global_gate`; `required_implementation_cards` keeps one recovery-card set.
5. Replace the two options with one `--global-gate-resumption` in `tools/round_close.py` `resume` and `tools/round_evidence.py` `repair-preflight`, threaded as one parameter; `tools/report_preflight.py` reads the act through the new module.
6. The reader refuses the act when it changed after its first committed write, when the blocked report's commit is not an ancestor of the act's first write, when either named report's bytes or SHA-256 differ, when `Failed global checks` differs from the handover's, when the guide, report, implementation or bound differs from the blocked attempt, when it was already used, when it is the second act for the same blocked report, and when the bound is exhausted; one act per blocked report, never per guide.
7. Create `tests/test_global_gate_resumption.py` with `test_failed_regression_and_quality_resume_under_one_act`, `test_act_failed_checks_must_equal_the_handover`, `test_no_act_keeps_the_global_gate_terminal`, `test_one_act_per_blocked_report_and_bound_unchanged`, `test_legacy_resource_and_readiness_acts_still_read` and `test_resumed_verification_must_pass_every_global_check`, as `minimal-fix.md` states them.
8. Delete `tests/test_resource_resumption.py` and `tests/test_report_readiness_resumption.py`; name in the implementation report, for each deleted test method, the surviving test that covers its behaviour or the deleted precondition it pinned.
9. Update the `review-cycle/SKILL.md` step-table row near line 450 to name `tools/global_gate_resumption.py` alone (one tool-name edit; `tests/test_continuous_mode_contract.py` reads that table against the shipped tools).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/report_preflight.py`, `review-cycle/SKILL.md`, `tools/resource_resumption.py`, `tools/readiness_resumption.py`, `tests/test_resource_resumption.py`, `tests/test_report_readiness_resumption.py`
- New files: `tools/global_gate_resumption.py`, `tests/test_global_gate_resumption.py`
- Dependencies: none

#### Definition of Done
- [ ] `tests/test_global_gate_resumption.py` holds the six named tests, each passing at the round's result commit, and the module is at most 630 lines (`wc -l`, half of the two deleted modules' 1,260).
- [ ] `git grep -c -E "report-readiness-resumption|resource-resumption" -- tools references` prints nothing, and `--global-gate-resumption` is added once in each of the two parsers (an AST reading of `add_argument` constants).
- [ ] `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-13`'s reading prints at the round's result commit the value cycle B's closing outcome recorded for it (the read-only SPA docs clone still resumes natively).
- [ ] `tests.test_continuous_mode_contract` passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-01's reading, run from the toolkit repository root at the round's result commit, prints `{'ResourceGlobalGateResumption': False, 'ReportReadinessGlobalGateResumption': False, 'resume_resource_global_gate': False, 'resume_report_readiness_global_gate': False} {'tools/readiness_resumption.py': False}`.

#### Edge cases
- A DIX-shaped blocked report (full regression FAIL, quality gates FAIL, holistic PASS, seven `partial`, one `verified`, one holistic IV) resumes under one act with `next_attempt == 2`, `spent_rounds == 1` and all eight cards to repair.
- An act naming only `quality gates` for a FAIL/FAIL stop is refused.
- SPA-shaped acts of both legacy kinds resume unchanged.
- A resumed attempt whose fresh verification still fails a gate stops `GLOBAL_GATE` again and imports no verdict.

#### Test scenarios
- **Unit:** `tools/global_gate_resumption.py`'s reader over an act edited after its first committed write refuses, and over two acts for one blocked report refuses the second.
- **Integration:** `round_close.py resume --global-gate-resumption <act>` over a DIX-shaped fixture admits the next delivery round with all eight cards; with no act the `GLOBAL_GATE` handover is unchanged.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24

### IMPL-20: The Global-gate resumption act keeps only the shared invariants

**Source:** `docs/audits/pragmatic-review-report-v4.md#CR-02`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The two narrow readers carry kind-specific preconditions that classify why the gate failed and decide nothing a later transition reads: the `Resource refusal`, capacity-proof JSON, required and observed free bytes, the live `shutil.disk_usage` re-check, the `Terminal evidence` absolute-path digest and the `holistic audit`-only restriction in `tools/resource_resumption.py`; the readiness refusal, the `wave_gate_status_errors` classification and `_blocked_card_errors` in `tools/readiness_resumption.py`; and in `references/review-cycle-phase-contract.py` the `failed_global_checks == ("holistic audit",)`, refusal-literal and all-`not checked` conjuncts that make DIX inadmissible. The next verification must pass every global check anyway (`_accept_verification`'s `GLOBAL_GATE` branch).

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v4.md#CR-02` — From the toolkit repository root: `python3 -c "import ast,pathlib;fs=['tools/resource_resumption.py','tools/readiness_resumption.py','references/review-cycle-phase-contract.py','tools/round_close.py'];print(sum(1 for f in fs if pathlib.Path(f).exists() for x in ast.walk(ast.parse(pathlib.Path(f).read_text())) if isinstance(x,ast.Constant) and x.value in ('min-free-bytes-reserve','missing-wave-gate-status')))"`, run from the repository root. It is an exact structural reading: whole-string equality of AST constants, and a deleted file counts 0

Value at emission: `6`

#### What to do

1. In `tools/global_gate_resumption.py` and `references/review-cycle-phase-contract.py`, delete those preconditions and the two refusal literals `min-free-bytes-reserve` and `missing-wave-gate-status`; the survivor checks the shared invariants IMPL-19 lists, and the act's `Failed global checks` must equal the handover's `failed_global_checks` exactly.
2. Cover the remaining behaviour in `tests/test_global_gate_resumption.py`: an act naming any failed-check set equal to the handover's resumes, whatever the cause.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/global_gate_resumption.py`, `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tests/test_global_gate_resumption.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The tests in `tests/test_global_gate_resumption.py` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-02's reading, run from the toolkit repository root at the round's result commit, prints `0`.

#### Edge cases
- A stop whose failed checks are `full regression, quality gates` resumes under an act naming exactly those two.
- No capacity file or terminal-evidence path is opened while an act is read.

#### Test scenarios
- **Unit:** the act reader over a fixture with no capacity proof and no terminal-evidence file admits an approved act whose failed checks equal the handover's.
- **Integration:** `round_close.py resume` with that act over a holistic-PASS stop resumes without reading the host's free disk space.

#### Dependencies
- Blocked by: IMPL-19
- Blocks: nothing

### IMPL-21: The phase contract's recovery set is the one owner of the cards a resumed attempt repairs

**Source:** `docs/audits/pragmatic-review-report-v4.md#CR-03`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`report_errors` in both narrow readers derives its own card set — the resource copy from the blocked report's verdicts, the readiness copy from every guide card — and refuses with three exact messages, while the oracle's `required_implementation_cards` derives the repair set from cumulative accepted outcomes; in DIX's shape the copies disagree (7 cards against 8, because `IMPL-55`'s `verified` comes from the refused verification).

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v4.md#CR-03` — From the toolkit repository root: `python3 -c "import ast,pathlib;m={'resource resumption: implementation must re-evidence exactly every unverified guide card','resource resumption: verification must cover exactly every unverified guide card','report readiness resumption: implementation must re-evidence every guide card'};print(sum(1 for f in pathlib.Path('tools').glob('*.py') for x in ast.walk(ast.parse(f.read_text())) if isinstance(x,ast.Constant) and x.value in m))"`, run from the repository root. It is an exact structural reading: whole-string equality of AST constants under `tools/`

Value at emission: `3`

The reading counts the three refusal constants under `tools/`; at the guide base they sit in `tools/resource_resumption.py` and `tools/readiness_resumption.py`, and after IMPL-19 the survivor `tools/global_gate_resumption.py` must hold none of them.

#### What to do

1. In `tools/global_gate_resumption.py` `report_errors`, delete the card-set derivation and its three refusals; keep the act-field, Source-binding and next-delivery-round checks.
2. Pin in `tests/test_global_gate_resumption.py` that a DIX-shaped draft naming eight cards passes `report_errors` and that the oracle, not the draft reader, refuses a draft missing a card.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/global_gate_resumption.py`, `tests/test_global_gate_resumption.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The tests in `tests/test_global_gate_resumption.py` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-03's reading, run from the toolkit repository root at the round's result commit, prints `0`.

#### Edge cases
- A resumed implementation draft re-evidencing seven of eight unverified cards is refused by `required_implementation_cards`, not by `report_errors`.
- A draft whose Source does not bind the guide and blocked report is still refused by `report_errors`.

#### Test scenarios
- **Unit:** `report_errors` over a draft with a valid act field, Source binding and next round returns no error whatever card set it names.
- **Integration:** `round_evidence.py repair-preflight --global-gate-resumption <act>` with seven of eight cards is refused by the oracle's recovery set.

#### Dependencies
- Blocked by: IMPL-19
- Blocks: nothing

### IMPL-22: `observe` and `repair-preflight` carry the act, so a first-round gate stop can be observed

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-03`
**Severity/Priority:** high
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

DIX's round-1 `GLOBAL_GATE` stop cannot be continued: `round_close.observe` (`tools/round_close.py` near 1360) takes no resumption act, so no O(1) can be written at a gate stop, and `repair-preflight` needs one (E-03, E-08). `minimal-fix.md` outcome 2.

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-03` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/dix_resume.py tools/round_close.py observe` — from the toolkit repository root (a disposable shared DIX clone at `120712f8`; the act is committed only inside it); proxy: the O(1) row is the ledger table line whose first cell is `1` (a line-prefix match); negative control: DIX's ledger at `120712f8` → no such line (`False`)

Value at emission: At `be960ff5`: `no-act: exit=1; act: exit=2 round_close.py: error: unrecognized arguments: --global-gate-resumption docs/audits/operator-decisions-2026102; repair-preflight: not-run`; after this finding: `no-act: exit=1; act: exit=0 O(1)-row=written; repair-preflight: exit=0`

#### What to do

1. Give `round_close.observe` in `tools/round_close.py` a `global_gate_resumption` argument forwarded to its prospective `resume_machine` call, and the CLI `observe` the same option; nothing else in `observe` changes.
2. `tools/round_evidence.py` `repair-preflight` forwards the option IMPL-19 gave it.
3. Add to `tests/test_global_gate_resumption.py`: `test_observe_writes_the_blocked_round_under_an_act`, `test_blocked_reports_own_iv_enters_as_a_target` and `test_same_cardinality_open_set_change_observes_cleanly`, as `minimal-fix.md` states them.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tools/round_evidence.py`, `tests/test_global_gate_resumption.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The three named tests pass at the round's result commit, and `test_observe_writes_the_blocked_round_under_an_act` fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-03's reading, run from the toolkit repository root at the round's result commit, prints `no-act: exit=1; act: exit=0 O(1)-row=written; repair-preflight: exit=0` on its disposable DIX clone at `120712f8`.

#### Edge cases
- Without an act, `observe` at a gate stop refuses with the `GLOBAL_GATE` handover and writes no ledger row or snapshot.
- The blocked report's own IV omitted from the target subset stops at `SCOPE_GATE`; declared outside the cycle it is refused as own lineage.

#### Test scenarios
- **Unit:** `observe` over a fixture with only O(0), a blocked round-1 verification and a committed act writes O(1) at delivery round 1 and its `…-open-refs-1.json` snapshot.
- **Integration:** `round_evidence.py repair-preflight --global-gate-resumption <act> --cards <all unverified>` exits 0 after that O(1).

#### Dependencies
- Blocked by: IMPL-19
- Blocks: nothing

### IMPL-23: The `GLOBAL_GATE` handover's next action names the resumption route

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-04`
**Severity/Priority:** low
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_accept_verification` (`references/review-cycle-phase-contract.py` near 6340) sets the `GLOBAL_GATE` `next_action` to `fix the failed global gates before a new verification run` (near 6387), naming no continuation, so DIX found no restart option (E-03, E-08).

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-04` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/dix_resume.py tools/round_close.py next-action` — from the toolkit repository root; exact structural reading: the handover's `stop_reason:` and `next_action:` key lines

Value at emission: At `be960ff5`: `no-act: exit=1; stop_reason: global gate; next_action: fix the failed global gates before a new verification run`; after this finding: the same `stop_reason`, and a `next_action` naming the committed operator Global-gate resumption act and `--global-gate-resumption`

The reading drives `round_close.py resume`, whose `GLOBAL_GATE` handover `references/review-cycle-phase-contract.py` `_accept_verification` builds.

#### What to do

1. Change that `next_action` in `references/review-cycle-phase-contract.py` to `fix the failed global gates; continue only under a committed operator Global-gate resumption act (round_close.py observe/resume --global-gate-resumption)`, as `minimal-fix.md` words it; add no mandatory-path prose.
2. Pin the new text in `tests/test_global_gate_resumption.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tests/test_global_gate_resumption.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The pinning test passes at the round's result commit and fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-04's reading, run from the toolkit repository root at the round's result commit, prints the same `stop_reason: global gate` and a `next_action` naming the committed operator Global-gate resumption act and `--global-gate-resumption`.

#### Edge cases
- The `stop_reason` stays `global gate`.
- No other handover's `next_action` changes bytes.

#### Test scenarios
- **Unit:** `_accept_verification` over a verification failing a global check returns the new `next_action` text.
- **Integration:** `round_close.py resume` over that stop prints the new `next_action`.

#### Dependencies
- Blocked by: IMPL-19
- Blocks: nothing

### IMPL-24: The O(n) digest refusal names the open-set change and `observe`

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-05`
**Severity/Priority:** low
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

With no snapshot history, `_resume_observations` (`tools/round_close.py` near 2827) refuses `resume: O(n) cardinality/digest does not bind the reconstructed canonical set` (near 2887), which names neither the cause (the open set moved since O(n)) nor the route (DIX's own `repair-preflight`; E-08). `minimal-fix.md` outcome 3.

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-05` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/dix_resume.py tools/round_close.py digest` — from the toolkit repository root; exact reading: exit status and the last stderr line

Value at emission: At `be960ff5`: `preflight-before-O(1): exit=1; round evidence blocked: resume: O(0) cardinality/digest does not bind the reconstructed canonical set`; after this finding: `exit=1` with a refusal saying the open set changed since O(0) and naming `round_close.py observe`

#### What to do

1. In `tools/round_close.py` `_resume_observations`, when no snapshot history exists and the digest fails, keep today's message as its prefix and add that the open set changed since O(n) and that O(n+1) is written with `round_close.py observe` first; nothing else changes.
2. Update the expected message of the existing digest test in `tests/test_round_close_2.py`; assertions elsewhere that match the unchanged prefix (`tests/test_terminal_owner.py`, `tests/test_observation_correction.py`, `tests/test_iv_identity.py`, `tests/test_round_close_outcome_resume.py`) keep passing as they are.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_2.py`, `tests/test_terminal_owner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_round_close_2`, `tests.test_terminal_owner`, `tests.test_observation_correction`, `tests.test_iv_identity` and `tests.test_round_close_outcome_resume` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-05's reading, run from the toolkit repository root at the round's result commit, prints `preflight-before-O(1): exit=1` with a refusal saying the open set changed since O(0) and naming `round_close.py observe`.

#### Edge cases
- With a retained snapshot history the refusal text is unchanged.
- The refusal still exits 1; no observation is written.

#### Test scenarios
- **Unit:** `_resume_observations` over a ledger whose O(0) digest no longer binds, with no snapshot history, raises a message starting with today's text and naming `round_close.py observe`.
- **Integration:** `round_evidence.py repair-preflight` over that ledger exits 1 with the new message on its last stderr line.

#### Dependencies
- Blocked by: IMPL-19
- Blocks: nothing

### IMPL-25: The ledger reservation is committed before the wave base is read

**Source:** `docs/audits/pragmatic-review-report-v5.md#CR-04`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`inner_redispatch.admit` appends and stages a cost reservation, and five allowances let that staged row ride through a wave: `pending_records` (`tools/inner_redispatch.py` near 1557) and `suspend_pending_records` (near 1450), used by `round_close.py` integrate (near 435), `round_evidence.py` declare and start-native (near 3878, 3925), `codex_native.py` `admit_workspace` (near 209) and `codex_wave.py` (near 260, 1285). Every delivered wave of the last window ended with a hand commit of the reservation (9 of them), a hand-made `capture-ledger*.json` passed to `close-round --capture` and usually a rerun, and the staged ledger made `add-to-cycle` answer refuse to DIX. This card's triage line names the architectural change: the reservation contract is rewritten across five modules and both runtimes, and this cycle's own wave 4 runs on it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v5.md#CR-04` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/inner_redispatch.py').read_text());n={x.name for x in ast.walk(t) if isinstance(x,ast.FunctionDef)};print({s:(s in n) for s in ('pending_records','suspend_pending_records')})"` from the repository root. It is an exact structural reading: set membership of whole definition names

Value at emission: `{'pending_records': True, 'suspend_pending_records': True}`

#### What to do

1. Make `tools/inner_redispatch.py` commit the appended reservation itself through `tools/lifecycle_gate_dispatch.py --commit-index` (a lifecycle-only path) before `prepare` reads the run's base, so the base contains it; both runtimes share the call. Aborted reservations stay spent, and the planned-relaunch `abandons` rule reads the committed ledger.
2. Delete `pending_records` and `suspend_pending_records` and their allowances in `tools/round_close.py` integrate, `tools/round_evidence.py` declare and start-native, `tools/codex_native.py` `admit_workspace` and `tools/codex_wave.py`; replace the native cost-record proof by reading the reservation from the committed ledger at the base.
3. In `references/execution-cost-controls.md` strike the sentences "stages only that record … commit it with the next existing execution checkpoint" and "Resume compares both HEAD and index" (a conditional reference, not a mandatory path).
4. Rewrite the pending-state tests in `tests/test_inner_redispatch.py`, `tests/test_codex_native_flow.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py` and `tests/test_wave_driver.py` as tests of the committed reservation; a reservation-dependent test this leaves red in another module is a plan defect to report, not an edit outside this Scope.
5. Change `tools/wave_driver.py` `prepare` only where it must read the base after the reservation commit.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/inner_redispatch.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/codex_native.py`, `tools/codex_wave.py`, `tools/wave_driver.py`, `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py`, `tests/test_codex_native_flow.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The rewritten tests pass at the round's result commit; a test asserting that `prepare` leaves the index clean and the base contains the reservation fails against the guide's base.
- [ ] `add-to-cycle`'s staged-index reading over a running wave prepared at the result commit reads no staged path.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-04's reading, run from the toolkit repository root at the round's result commit, prints `{'pending_records': False, 'suspend_pending_records': False}`; and wave 4's own `prepare` commits its reservation, so its `close-round` needs no hand commit or `--capture` of a ledger (OP-17's reading on `c16-w4`).

#### Edge cases
- A writer commit that touches the committed ledger is still refused at collection.
- An aborted reservation's row stays in the committed ledger and counts as spent.
- Two waves prepared in sequence leave two reservation commits, each in its own wave's base.

#### Test scenarios
- **Unit:** `inner_redispatch.admit` over a fixture ledger leaves the index clean and HEAD one commit ahead whose only changed path is the ledger.
- **Integration:** `wave_driver.py prepare` followed by `close-round` over a delegated fixture integrates with no staged path and no `--capture` of a ledger.

#### Dependencies
- Blocked by: IMPL-12
- Blocks: nothing

### IMPL-26: The final close runs no integration lane before its full gate

**Source:** `docs/audits/pragmatic-review-report-v5.md#CR-01`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`CLOSE_ROUND_FINAL_STEPS` (`tools/wave_driver.py` near 3617) runs `integration-lane` before `full-gate`; the lane is a strict subset of the full gate (86 of 113 modules, ~2,320 s on b2-w3), so the final close pays it twice, while a consumer final close and `codex_wave.py close --final` already run no lane. The lane's premise (`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-04`, minutes-long) is measured false.

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v5.md#CR-01` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/wave_driver.py').read_text());print(next('integration-lane' in [e.value for e in n.value.elts] for n in t.body if isinstance(n,ast.Assign) and any(getattr(x,'id',None)=='CLOSE_ROUND_FINAL_STEPS' for x in n.targets)))"` from the repository root; proxy: Python `in` membership of the whole constant `'integration-lane'` in the AST-derived list of `CLOSE_ROUND_FINAL_STEPS` members, never a substring of source text; negative control: the same reading with the needle `'integration-lan'` at `334daca0` → `False`

Value at emission: `True`

#### What to do

1. Delete `"integration-lane"` from `CLOSE_ROUND_FINAL_STEPS` in `tools/wave_driver.py`; the final close becomes `clone, full-gate, quality-gate, readings`.
2. Keep `run_integration_lane` for the non-final close, IMPL-4's consumer arm included.
3. Adjust the `tests/test_wave_driver.py` tests that assert the final step list; tests of the non-final lane stay as they are.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_wave_driver` passes at the round's result commit with a test asserting the final plan has no `integration-lane` step, which fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-01's reading, run from the toolkit repository root at the round's result commit, prints `False`; and wave 4's final `close-round` record lists no `integration-lane` step.

#### Edge cases
- A non-final close still runs `integration-lane`.
- A final close with `--gate-command` still runs `clone, target-gate, readings`.

#### Test scenarios
- **Unit:** `close_round_plan` for a final close without a gate command returns no `integration-lane`.
- **Integration:** a final `close-round` over the toolkit fixture records the steps `clone`, `full-gate`, `quality-gate`, `readings` after the close steps.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-27: One readings step serves the Claude and the Codex final close

**Source:** `docs/audits/pragmatic-review-report-v5.md#CR-05`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`codex_wave._close_final` (`tools/codex_wave.py` near 1823, 138 lines) carries its own clone, gate-run and reading runner (`run_guide_reading` near 1934), a second copy of `wave_driver.close_round`'s steps that has diverged: on empty stdout Codex refuses `CODEX_WAVE_READING: {card} printed nothing` while Claude records `(no stdout; exit N)`, and without `--cards` Codex selects every wave through the closing wave while Claude selects every guide card. Two writers produce the same rows (`required-readings.json`, `readings.json`).

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v5.md#CR-05` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/codex_wave.py').read_text());print(sum(1 for x in ast.walk(t) if isinstance(x,ast.Attribute) and x.attr=='run_guide_reading'))"` from the repository root. It is an exact structural reading: whole attribute-name equality over the AST

Value at emission: `1`

#### What to do

1. Extract `wave_driver`'s readings step in `tools/wave_driver.py` as one function, `final_readings(clone, guide, cards)`, writing the rows `G-24` fixed.
2. Make `codex_wave._close_final` in `tools/codex_wave.py` call it, with the same `gate-run` invocation the target-gate branch uses, and delete its own reading runner; keep the Codex CLI route and the `readings_path` key its result returns.
3. Adjust the `tests/test_codex_wave.py` final-close tests to the shared semantics (Claude's card selection and empty-stdout rows).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_codex_wave.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_codex_wave` and `tests.test_wave_driver` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-05's reading, run from the toolkit repository root at the round's result commit, prints `0`.

#### Edge cases
- A selected card with no reading is still refused, now with the Claude close's `selected card has no command or manual reading`.
- The Codex final close's result still carries `readings_path`.

#### Test scenarios
- **Unit:** `final_readings` over a clone and a two-card guide returns one row per card in the `G-24` shape.
- **Integration:** `codex_wave.py close --integration --final --gate-command true` over a fixture writes the same rows the Claude close writes for the same guide.

#### Dependencies
- Blocked by: IMPL-6
- Blocks: IMPL-28

### IMPL-28: The Codex final close records a reading's exit and an empty stdout as the Claude close does

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-13`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The Codex final close records a reading that prints and exits non-zero as bare stdout and refuses one that prints nothing (`CODEX_WAVE_READING: IMPL-2 printed nothing (exit 0)`), the defect cycle B fixed only in the Claude close (scope item 7, E-13). `docs/audits/pragmatic-review-report-v5.md#CR-05` (IMPL-27) delivers the mechanism; this card is its acceptance.

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-13` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/codex_final_readings.py tools/codex_wave.py` — from the toolkit repository root (temporary repository, real `gate-run` with gate argv `true`); exact structural reading: the readings JSON `result` per card, or the refusal

Value at emission: At `be960ff5`: `exit-arm: IMPL-1=seven, IMPL-3=ok; all: refused CodexWaveError: CODEX_WAVE_READING: IMPL-2 printed nothing (exit 0)`; after this finding: `exit-arm: IMPL-1=seven (exit 7), IMPL-3=ok; all: IMPL-1=seven (exit 7), IMPL-2=(no stdout; exit 0), IMPL-3=ok`

#### What to do

1. After IMPL-27, confirm through `tools/codex_wave.py` `_close_final` that the rows equal the Claude close's for an exit-7 reading, an empty-stdout reading and a control, and add that test to `tests/test_codex_wave.py`.
2. Keep the `readings_path` key the reading reads.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/codex_wave.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new test passes at the round's result commit and fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-13's reading, run from the toolkit repository root at the round's result commit, prints `exit-arm: IMPL-1=seven (exit 7), IMPL-3=ok; all: IMPL-1=seven (exit 7), IMPL-2=(no stdout; exit 0), IMPL-3=ok`.

#### Edge cases
- A reading that prints `ok` and exits 0 records `ok` with no exit suffix.
- A reading that prints nothing records `(no stdout; exit 0)` instead of refusing.

#### Test scenarios
- **Unit:** `_close_final`'s rows over the three readings equal the Claude close's rows for the same guide.
- **Integration:** `codex_wave.py close --final` over a temporary repository with a real `gate-run` and gate argv `true` writes those rows.

#### Dependencies
- Blocked by: IMPL-27
- Blocks: nothing

### IMPL-29: An operator decisions file refuses only a key that names no guide card

**Source:** `docs/audits/pragmatic-review-report-v5.md#CR-06`
**Severity/Priority:** low
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`read_decisions` (`tools/wave_driver.py` near 707) refuses `{key} is outside wave {wave}` and `{key} is outside the selected cards …` (near 754, 757), shared by `codex_wave._read_decisions` (near 293), so every multi-wave or repair round splits one set of decisions into per-wave files; `writer_dispatch` binds only the agent's own cards' lines, so another wave's key never reaches a brief.

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v5.md#CR-06` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/wave_driver.py').read_text());print(sum(1 for x in ast.walk(t) if isinstance(x,ast.Constant) and x.value==' is outside wave '))"` from the repository root. It is an exact structural reading: whole-string equality of an f-string's literal part

Value at emission: `1`

#### What to do

1. In `tools/wave_driver.py` `read_decisions` and `tools/codex_wave.py` `_read_decisions`, delete the two refusals; accept and ignore keys of other waves or unselected cards, and keep refusing a key that names no card of the guide.
2. The digest binding stays over the whole file.
3. Adjust the tests in `tests/test_wave_driver.py` and `tests/test_codex_wave.py` that assert the deleted refusals.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_wave_driver` and `tests.test_codex_wave` pass at the round's result commit, with a test that one guide-level decisions file serves two waves, which fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-06's reading, run from the toolkit repository root at the round's result commit, prints `0`; and this cycle's later waves use one guide-level decisions file.

#### Edge cases
- A key `IMPL-99` that names no guide card is still refused.
- A wave-2 brief carries only wave 2's decision lines when the file also holds wave 1 keys.

#### Test scenarios
- **Unit:** `read_decisions` over a file with keys of waves 1 and 2, read for wave 2, returns wave 2's lines and no refusal.
- **Integration:** `wave_driver.py prepare --decisions <one file>` for wave 1 and then wave 2 succeeds both times, each brief binding the file's digest.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-30: `report-kit` writes route files, binds the signer to a card-outcome map and refuses stale evidence

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-19`
**Severity/Priority:** medium
**Workstream:** E — Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`report_kit.generate` (`tools/report_kit.py` near 206) resolves both report roles through `_route` (near 160) at kit time, the signer without `--report`, writes no route file and pins `signer.workflow.js` to that early route: for cycle B's attempt-4 one-card, all-`implemented` report the kit pins `claude-opus-5-5 high` while `report-route --role signer --report <report>` resolves `claude-sonnet-5-5 high`, and the orchestrator re-pinned it by hand; neither kit script refuses once the model evidence expires (scope items 16 and 19, Litoralul item 4; E-14). The signer class depends only on the report's card-outcome map (`implementation_authorship.single_author_class`). The finding's after-value allows `signer-script=deferred`, but its reading's `stale-guard` key reads both scripts, so a deferred signer script cannot reach `stale-guard=True`; the target here is the signer script equal to the signer route.

By subject this card is `standard`; it runs at `high` because Agent 5 resolves to one tier (`## Subject history and triage` says why it cannot leave that agent).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-19` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/report_kit_routes.py tools/round_close.py` — from the toolkit repository root, with fresh Claude model evidence (A-02: report-route refuses under a 600 s margin); proxy: the regex `model: "<id>", effort: "<level>"` over the signer script, and the regex `throw new Error\(["'][A-Z_]*STALE` over both scripts; negative control: the attempt-4 kit's generated `signer.generated.js` → `False` (and prepare's attempt-5 SPA `launch.workflow.js` → `True`)

Value at emission: At `be960ff5`: `route-files=none; signer-script=claude-opus-5-5 high; signer-route=claude-sonnet-5-5 high; stale-guard=False`; after this finding: `route-files=drafter-route.json,signer-route.json; signer-script=` equal to `signer-route=` (or `deferred`); `stale-guard=True`

#### What to do

1. In `tools/report_kit.py`, write `drafter-route.json` and `signer-route.json` beside the scripts, each the route the script pins and the basis it was resolved from.
2. Bind the signer route to a card-outcome map: the drafted report's when `round_close.py report-kit --report <draft>` names one (add that option in `tools/round_close.py`), and otherwise the map the round's collections predict (each attempted card a collection admitted reads `implemented`); extend `tools/implementation_authorship.py` `resolve_route` to take that map, keeping its report-text path.
3. Both generated scripts throw a `…_STALE` error after the model evidence's expiry, following the launch-script guard `prepare` writes (`tools/wave_driver.py` near 1246; do not import from it).
4. Add the tests below to `tests/test_report_kit.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/report_kit.py`, `tools/round_close.py`, `tools/implementation_authorship.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_report_kit` passes at the round's result commit, with a test that the attempt-4-shaped kit pins the standard-tier signer, which fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-19's reading, run from the toolkit repository root with fresh Claude model evidence at the round's result commit, prints `route-files=drafter-route.json,signer-route.json; signer-script=claude-sonnet-5-5 high; signer-route=claude-sonnet-5-5 high; stale-guard=True` (the two signer values equal).

#### Edge cases
- A kit whose collections admit three cards pins the signer at the runtime floor, as `report-route` without the class would.
- `report-kit --report <draft>` over a draft recording one card `failed` pins the floor signer, not the standard-tier one.
- A kit script launched after the evidence's `staleAt` throws before calling `agent`.

#### Test scenarios
- **Unit:** `resolve_route('signer', …)` over the outcome map `{IMPL-2: implemented}` returns the standard-tier signer, and over `{IMPL-2: failed}` the floor signer.
- **Integration:** `round_close.py report-kit` over attempt 4's guide, run directory and collection writes both route files and a signer script whose pinned model equals `signer-route.json`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-31: The committed-evidence recovery test module goes; one structural test keeps its behaviour

**Source:** `docs/audits/pragmatic-review-report-v5.md#CR-03`
**Severity/Priority:** medium
**Workstream:** F — Recovery test subtraction
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md#IMPL-1` (`8bcf1c68`, verified at `e2568afb`) already removed the committed-only branches (`_native_rollout_present`, `recorded_capture`, `recorded_proof`) from `tools/outcome_measurement_recovery.py`: CR-03's reading printed `0 True` at the emission head against its recorded `17 True` (C-03). What remains is `tests/test_recovery_committed_evidence.py` (6 tests, 184.8 s of gate CPU for its 4 tests at v5's measurement). Its callers `references/finding_guard.py` `_validate_recovery_artifacts` and `tools/round_close.py` `_replay_not_read_recovery`, named in the finding's area, are read, not changed.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v5.md#CR-03` — From the toolkit repository root: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/outcome_measurement_recovery.py').read_text());n={'_native_rollout_present','recorded_capture','recorded_proof'};print(sum(1 for x in ast.walk(t) if (isinstance(x,ast.Name) and x.id in n) or (isinstance(x,ast.arg) and x.arg in n) or (isinstance(x,ast.FunctionDef) and x.name in n) or (isinstance(x,ast.keyword) and x.arg in n)),pathlib.Path('tests/test_recovery_committed_evidence.py').exists())"` from the repository root. It is an exact structural reading: whole-identifier equality over AST names, arguments, keywords and definitions, plus a path-existence test

Value at emission: `17 True`

#### What to do

1. Delete `tests/test_recovery_committed_evidence.py`.
2. Keep its behaviour in one structural test in `tests/test_outcome_measurement_recovery.py`: a published recovery fixture whose `$TMPDIR` evidence directory and rollouts are moved aside validates, and finding_guard reports no error; move beside it, unchanged, only the draft-refusal and rewritten-after-first-write tests no other module asserts, and name in the implementation report each deleted test with the surviving test that covers its behaviour.
3. Confirm `tools/outcome_measurement_recovery.py` keeps the draft path's live check; change it only to drop a docstring sentence that names the deleted module.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_recovery_committed_evidence.py`, `tests/test_outcome_measurement_recovery.py`, `tools/outcome_measurement_recovery.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The structural test passes at the round's result commit.
- [ ] `python3 references/finding_guard.py check --root <fresh git clone --shared of /Users/botmateusz/workspaces/asystent-2> --base HEAD` exits 0 with no `not-read recovery:` line at the round's result commit (G-38's regression pin, read by its command, never inside the consumer checkout).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: CR-03's reading, run from the toolkit repository root at the round's result commit, prints `0 False`.

#### Edge cases
- An unpublished draft whose root rollout is absent is still refused `DELEGATED_CHILDREN_UNREADABLE`.
- A published recovery rewritten after its first write is still refused `published recovery was modified`.

#### Test scenarios
- **Unit:** `validate_report` over a published `RecoveryFixture` recovery returns its proof with every host path the proof names moved aside.
- **Integration:** `finding_guard.analyze` over that fixture repository reports zero errors and the accepted closure.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-32: The staged guide reader names a card whose reading the readings step cannot read

**Source:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-16`
**Severity/Priority:** low
**Workstream:** G — Staged guide reading reader
**Wave:** 4
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5628 tests in 2219.9s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `21706400214766ea9f9ee4d98ba185c4d9767fa6` (log SHA-256 `83bec835df69c0be99c442715a27dd22558ee17c2d55be68313d6fb7b04eb1e5`), cycle B's b4-w1 final close (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/close-round/full-gate.record.json`), reused as the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md`; the guide's base `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 21706400 76c3ad93 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`cut_reading_cards` (`tests/test_runtime_execution_contract.py` near 3743), the reader the staged gate applies to every staged-new guide, names only a card whose guide-time command cannot be shell-split; a card whose `#### Reading at guide time` block yields no reading under `wave_driver.guide_readings` (the readings step's own parser) passes and fails about 75 minutes into the final close (scope item 15(b), E-15). The finding's area also names `tools/wave_driver.py` `guide_readings`, which this card calls and does not change (IMPL-6 extends it in wave 2).

#### Reading at guide time

`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-16` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/guide_reading_gate.py tests/test_runtime_execution_contract.py` — from the toolkit repository root; exact structural reading: the card list `cut_reading_cards` returns, and `len(guide_readings(...))`

Value at emission: At `be960ff5`: `unreadable: named=[] guide_readings=0; readable: named=[] guide_readings=1`; after this finding: `unreadable: named=['IMPL-1'] guide_readings=0; readable: named=[] guide_readings=1`

#### What to do

1. In `tests/test_runtime_execution_contract.py`, make `cut_reading_cards` also name a card that has a `#### Reading at guide time` block from which `wave_driver.guide_readings` returns no reading; import `tools.wave_driver` inside the function, never at module scope, so no later plan inherits an import edge to it.
2. The rule binds staged-new guides only, as the reader it extends does; run it over this guide, the round's own, and record its result in the implementation report.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader's new test passes at the round's result commit and fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: OP-16's reading, run from the toolkit repository root at the round's result commit, prints `unreadable: named=['IMPL-1'] guide_readings=0; readable: named=[] guide_readings=1`.

#### Edge cases
- A card whose reading block holds a readable `From the toolkit repository root:` line is not named.
- A card with no reading block is not named by this rule.

#### Test scenarios
- **Unit:** `cut_reading_cards` over a one-card guide whose reading block holds only prose names that card.
- **Integration:** the staged runtime reader over a staged-new guide carrying such a card fails naming it.

#### Dependencies
- Blocked by: IMPL-6
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A wave agent whose tool's test module imports later-owned tools writes its tests into a new module importing that tool alone | IMPL-1, IMPL-3 | `tests/test_launch_outcome_routes.py`, `tests/test_wave_driver_routes.py` | IMPL-1 to IMPL-13 |
| One general Global-gate resumption act, read through the common fields of both legacy kinds | IMPL-19 | `tools/global_gate_resumption.py`, `references/review-cycle-phase-contract.py` | IMPL-19 to IMPL-24 |
| The reservation is a commit before the wave base, never a staged row | IMPL-25 | `tools/inner_redispatch.py` | IMPL-25 and every later wave of this cycle |
| One readings function for the Claude and the Codex final close | IMPL-27 | `tools/wave_driver.py` | IMPL-27, IMPL-28 |
| A per-run close-round record with argv and run count | IMPL-8 | `tools/wave_driver.py` | IMPL-8 and OP-17's reading |
| The `pipeline` IV reach class, routed to the next release | IMPL-17 | `tests/test_falsifiable_card_contract.py`, `impl-guide/SKILL.md` | later verifications and replans |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Every `standard` agent runs through the delegated Codex pipeline on `gpt-6-luna` at `max` under the executor act `docs/audits/operator-decisions-20261022-0817-cycle-delegation-and-pipeline-findings.md#X-04` (economy and standard); Agent 5 is `high` and runs natively on Claude. Within an agent, cards run in the listed order. Between wave 1's close and wave 2's preparation the orchestrator runs cycle B's closing `/outcome-review` for both its roots through `wave_driver.py launch-outcome` (`docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md#G-39`); it is no card of this guide, and no commit lands between a wave cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Closing-outcome launch** — IMPL-1, IMPL-2 — files: `tools/wave_driver.py`, `tests/test_launch_outcome_routes.py`, `tools/round_close.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: file ownership — Agent 2 owns `tools/wave_driver.py`, which wave 1 rewrites; dependency — the operator's ordering (`docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md#G-39`) runs cycle B's closing outcome on wave 1's code before this wave
- **Agent 2 — Workstream B: Close-round, launch-verify and prepare routes** — IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13 — files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`, `tools/inner_redispatch.py` — complexity: XL — reasoning: standard
- **Agent 3 — Workstream C: Delegated close and integrator brief** — IMPL-14, IMPL-15, IMPL-16 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_integrator_brief_rows.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: Pipeline-only IV routing and gate-record guidance** — IMPL-17, IMPL-18 — files: `tests/test_falsifiable_card_contract.py`, `impl-verify/SKILL.md`, `impl-guide/SKILL.md`, `review-cycle/SKILL.md` — complexity: S — reasoning: standard

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: a card's test reads a file it does not own — Agent 5's `tests/test_inner_redispatch.py` and `tests/test_codex_native_flow.py` import `tools/wave_driver.py` and `tools/inner_redispatch.py`, which Agent 2 changes in wave 2; file ownership — Agent 5 owns `tools/wave_driver.py`, `tools/round_close.py`, `tools/inner_redispatch.py` and `review-cycle/SKILL.md` after Agents 1, 2 and 4; dependency — IMPL-25 is blocked by IMPL-12 and IMPL-27 by IMPL-6, and the DIX cards may not run before wave 3 (`docs/audits/operator-decisions-20261022-0911-consumer-routes-specification.md#G-39`)
- **Agent 5 — Workstream E: Lifecycle core: global-gate resumption, committed reservation, final close, readings, decisions and report kit** — IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29, IMPL-30 — files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/report_preflight.py`, `review-cycle/SKILL.md`, `tools/resource_resumption.py`, `tools/readiness_resumption.py`, `tests/test_resource_resumption.py`, `tests/test_report_readiness_resumption.py`, `tools/global_gate_resumption.py`, `tests/test_global_gate_resumption.py`, `tests/test_round_close_2.py`, `tests/test_terminal_owner.py`, `tools/inner_redispatch.py`, `tools/codex_native.py`, `tools/codex_wave.py`, `tools/wave_driver.py`, `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py`, `tests/test_codex_native_flow.py`, `tests/test_round_close.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`, `tools/report_kit.py`, `tools/implementation_authorship.py`, `tests/test_report_kit.py` — complexity: XL — reasoning: high (resolved from high+standard; IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-26, IMPL-27, IMPL-28, IMPL-29, IMPL-30 pay the uplift)
- Mixed bundle: Agent 5 resolves to `high`; IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-26, IMPL-27, IMPL-28, IMPL-29 and IMPL-30 pay the uplift. A split would cost no extra guide-execution-wave boundary, since the launch call has per-agent selectors, but relation 1 forbids it: any separate agent for those cards would have to run both before and after Agent 5 (`## Subject history and triage`).

### Guide execution wave 4 (parallel; after wave 3)
- Relation forced by: a card's test reads a file it does not own — `tests/test_recovery_committed_evidence.py` and `tests/test_outcome_measurement_recovery.py` import `tests/test_round_close.py`, `tools/round_close.py` and `tools/round_evidence.py`, and `tests/test_runtime_execution_contract.py` imports `tools/round_evidence.py`, all of which Agent 5 changes in wave 3; dependency — IMPL-32 is blocked by IMPL-6
- **Agent 6 — Workstream F: Recovery test subtraction** — IMPL-31 — files: `tests/test_recovery_committed_evidence.py`, `tests/test_outcome_measurement_recovery.py`, `tools/outcome_measurement_recovery.py` — complexity: S — reasoning: standard
- **Agent 7 — Workstream G: Staged guide reading reader** — IMPL-32 — files: `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 3 | 16 | XL | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 12 | XL | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 4 | 2 | 2 | S | standard | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. Readings that resolve a Claude route run after `python3 tools/claude_models.py refresh` (A-02); consumer readings run on fresh `git clone --shared` copies, never inside a consumer checkout. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`; each wave's `close-round` runs its own integration lane. Runs are named `c16-w1`..`c16-w4`; `close-round` writes its own per-run record from wave 2's integration on, and the orchestrator redirects its stdout to a name outside `close-round-*.json`. Waves 2 and 3 are prepared by code without IMPL-25, so their ledger reservation is committed by hand before `close-round`, as in 16.5.0; wave 4 is prepared by IMPL-25's code. One guide-level decisions file serves every wave from wave 4 on (IMPL-29); until then the per-wave split of 16.5.0 applies. Writers: one delegated Codex executor per `standard` agent (Agents 1 to 4, 6 and 7) and the native `high` Agent 5; each wave's integration owner is `orchestrator:integration-w{N}`, and the round's final one `orchestrator:integration-final`. The integration writer re-records the context figures after waves 2 and 3 if IMPL-17, IMPL-18 or IMPL-19 moved one. `CLAUDE.md`'s current-state lines are updated at the release step, after running `CLAUDE.md`'s readers.

## Handoff
- Source: `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md`, `docs/audits/pragmatic-review-report-v4.md`, `docs/audits/pragmatic-review-report-v5.md`
- Scope: `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-01`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-02`, `docs/audits/pragmatic-review-report-v5.md#CR-02`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-07`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-08`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-15`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-18`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-06`, `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-01`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-11`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-12`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-14`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-22`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-09`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-21`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-10`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-20`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-23`, `docs/audits/pragmatic-review-report-v4.md#CR-01`, `docs/audits/pragmatic-review-report-v4.md#CR-02`, `docs/audits/pragmatic-review-report-v4.md#CR-03`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-03`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-04`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-05`, `docs/audits/pragmatic-review-report-v5.md#CR-04`, `docs/audits/pragmatic-review-report-v5.md#CR-01`, `docs/audits/pragmatic-review-report-v5.md#CR-05`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-13`, `docs/audits/pragmatic-review-report-v5.md#CR-06`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-19`, `docs/audits/pragmatic-review-report-v5.md#CR-03`, `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-16`
- State: `planned`
- Evidence: `uncommitted`; planned at `76c3ad93357eb9b0923ce2c9df17c245d5bd93b9` (the source report's commit; its `tools/`, `references/` and `tests/` trees equal the emission head `be960ff55e2d3c3da6eebda2479dc956b76e0ee6` and the baseline `21706400214766ea9f9ee4d98ba185c4d9767fa6`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md`
