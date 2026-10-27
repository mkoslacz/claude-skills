# Implementation guide — 16.9.0: outcome, close and launch routes, verifier probes and host hygiene (pragmatic review v22)

**Toolkit version:** 16.8.3
**Source:** `docs/audits/pragmatic-review-report-v22.md`
**Generated:** 2026-10-27 11:11 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261027-1057.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz's instruction of 2026-10-27, "przepuść to wszystko co podsumowaliśmy że chcemy zrobic w 16.9.0 przez pragmatic review, a następnie uruchom review cycle z delegowaniem standard i niżej do luny" (quoted by `docs/audits/operator-decisions-20261027-1055-v22-cycle-decisions.md`), opens 16.9.0. The one root is `docs/audits/pragmatic-review-report-v22.md`, twenty findings `CR-01`..`CR-20`. The severity filter is `low`, so every finding clears it. `CR-18` is already closed `landed` by `docs/audits/operator-decisions-20261027-1055-v22-cycle-decisions.md#G-115` (direct commit `2f132ea30956559898412ccb9f84a2c004f30083`), so it gets no card; `python3 references/finding_guard.py open --root .` at the guide base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` lists 75 open refs, of which exactly the other nineteen v22 refs belong to this root, and each becomes one card. `CR-17`'s phase-contract half landed as `0b2a44c018f8bf12f591312d39c013899ac59237` (`PROD` in `LIFECYCLE_ID` plus a `package-preflight` regression), so IMPL-17 carries only the rest. No finding is a persisting recurrence of another open ref. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row; the decisions it relies on are already committed (`## Triage notes`).

Card numbering follows the source: IMPL-n plans `CR-n` for n ≤ 17, IMPL-18 plans `CR-19` and IMPL-19 plans `CR-20`.

Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany": every card's Definition of Done ends in the production effect its finding's `Read how` measures at the round's result commit, never in a unit test alone, and each card's new test fails against the guide's base, so reverting the change turns a named test red. The subtraction cards (IMPL-1, IMPL-3, IMPL-10, IMPL-14, IMPL-18) name, for every test method they delete, the surviving test that covers what it pinned; no test is weakened, and the Goal's integrity criterion reads the whole-tree count at the closing head against the base.

Evidence abbreviations, as the source's `## Review moment` defines them: `R22` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/` and `E` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/asystent-beta-path-20261023/`. `R22/g*/RESULT.md` holds each item's reproduction, prototype, rejected alternatives and breakage reading; IMPL cards point at it rather than restating it.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `CR-01` `launch-outcome`'s derived capture route | 16.7.0 `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md#IMPL-7` built it (`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-03`); `docs/audits/pragmatic-review-report-v15.md` `CR-01`, `CR-02` repaired it by direct commits | `IMPL-7` `verified` (converged); the v15 rows are decisions, not cards; G-105 is the fresh finding | 0 |
| `CR-02` a prospective observation dated at HEAD | none; `70b80d7e` added it outside any card, G-106 queued it by decision | not attempted | 0 |
| `CR-03` the scoped outcome's own effect branch | the scoped-outcome contract (`references/prototype-delivery-phase-machine.md` `## Scoped outcome admission`); v21 queued the additive fix by decision | not attempted for this subject | 0 |
| `CR-04` scoped reuse's covering-card scope | 16.7.0 `…-2135.md#IMPL-1`, `#IMPL-2` (`ceb356f2`) and 16.5.0 IMPL-22 (`37f4c586`) built it | `verified` (converged); the wrong-guide lookup is fresh (v21 queued it) | 0 |
| `CR-05` repeated Git reads in recovery validation | 16.3.2 `docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424.md#IMPL-1`, `#IMPL-2` | `verified` (converged); the cost is fresh | 0 |
| `CR-06`, `CR-07` launch-verify inputs | 16.6.0 IMPL-10 (`b98afe38`, between-collections fill and the derived verification); OP-23 (`7167b4cb`) the attempt-base refusal; 16.8.1 and 16.8.3 moved sibling readers to the physical path (landed) | all `verified` or `landed` (converged); the leading/trailing gaps and this third reader are fresh | 0 |
| `CR-08` sibling retention | `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-06` (`c50f4d00`) | `verified` (converged) | 0 |
| `CR-09` report-kit card list | 16.5.0 IMPL-11 (`1769792d`); 16.6.0 OP-19 | `verified` (converged) | 0 |
| `CR-10` the integrator row refusal | 16.6.0 IMPL-15 (`5a14299a`, OP-21); `docs/audits/pragmatic-review-report-v12.md#CR-01` (`e402e136`, landed) | converged; the refusal itself was the writer's addition | 0 |
| `CR-11`, `CR-12` the measurement-repair supplement | `288cd96e` (round-12 measurement repair) | not carded for either subject | 0 |
| `CR-13` the final gate's clean clone | `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-04` (`f84dfb29`) | `verified` (converged) | 0 |
| `CR-14` probe test inventory | `9fc4a38b` (runner), `2d789f7a` (Node half generalised) | converged; the Python half was never carded | 0 |
| `CR-15` review recommendation for drifted prose | none | not attempted | 0 |
| `CR-16` the suite's TMPDIR leak | none (16.7.0 `evidence_retention` is a different subject) | not attempted | 0 |
| `CR-17` finding-prefix copies | `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-02` (`f2840427`); `0b2a44c0` (direct commit, this cycle's entry) | converged; the remaining copy is fresh | 0 |
| `CR-19` the reading lead | 16.5.0 IMPL-21 (`partial`, repaired by `…-1535.md#IMPL-2`, `verified`); 16.6.0 OP-15, OP-16 (`verified`); `docs/audits/pragmatic-review-report-v20.md#CR-01` (landed) | every cycle closed what it named (converged); the bold lead is a fresh format, and IMPL-18 generalises the lead instead of adding a sixth case | 0 |
| `CR-20` the Codex candidate refusal | none (`d5e99e77` outside any card) | not attempted | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire; every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. Every card is `standard`: none repeats a card that recorded `failed` or `partial`, and none names an architectural change. Two were weighed against the architectural arm and stay `standard`. IMPL-3 (`CR-03`) removes one side effect of `finish_scoped_outcome` (the queued effect batch and the target-set entry of a scoped EFF) and the two sentences that state it; the closing partition that already re-measures every non-achieved scoped finding is unchanged, no caller's signature changes and no new mechanism appears, so it is a subtraction inside an existing contract, not a rewrite of one. IMPL-6 (`CR-06`) extracts one helper from code `launch-verify` already has and calls it from two more places; no other card depends on it. Standard cards run on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06` (economy and standard, this session's invocation `claude-code:1258f657-43fe-4670-8028-1e2563a71196`); no card is `high`, so nothing runs natively and no wave mixes native and delegated agents (`WAVE_DRIVER_MIXED_WAVE`).

Wave derivation. Relation 1 is read as `cross_owner_import_relation_defects` reads it, over the module-scope imports of every owned test module at the guide base:
- `tests/test_wave_driver.py` imports `tools/round_close.py`, `tools/round_evidence.py` and `tools/wave_driver.py`; `tests/test_launch_outcome_routes.py` imports `tools/round_close.py` and `tools/wave_driver.py`; `tests/test_terminal_owner.py` imports `tools/round_close.py`, `tools/round_evidence.py`, `tools/report_preflight.py` and `tools/terminal_owner.py`; `tests/test_report_kit.py` and `tests/test_round_close_outcome_resume.py` import `tools/round_close.py`; `tests/test_delivery_flow_e2e.py` imports `tools/round_close.py` and `tools/report_preflight.py`. IMPL-1 must change both `tools/wave_driver.py` and `tools/round_close.py`. Any split of the cards owning these files into two agents puts an importer in a wave no later than its import's other owner, in either order. So IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-11, IMPL-13 and IMPL-18 share one agent (Agent 7). That is eleven cards, under the cap of twelve one agent's serial run is bounded by.
- Agent 7's own test modules import files four other cards change: `tests/test_review_cycle_phase_contract.py`, `tests/test_terminal_owner.py` and `tests/test_round_evidence.py` import `tools/worker_terminal_record.py` (IMPL-5); `tests/test_runtime_execution_contract.py` imports `tools/probe_runner.py` and `references/scratch_workspace.py` (IMPL-14); `tests/test_codex_wave.py` and `tests/test_round_evidence.py` import `tools/launch_preconditions.py` (IMPL-19). So IMPL-5, IMPL-14 and IMPL-19 run in wave 1 and Agent 7 in wave 2.
- The wave-1 agents' test modules import nothing Agent 7 owns: `tests/test_probe_runner.py` imports `tools/probe_runner.py`; `tests/test_scratch_workspace_contract.py` imports `references/scratch_workspace.py` and `tools/probe_runner.py`; `tests/test_codex_runtime.py` imports `tools/codex_runtime.py` (no card) and `tools/launch_preconditions.py`; `tests/test_workflow_codex_reports.py` imports `tools/workflow_codex.py`; `tests/test_concurrent_test_run.py` imports `tools/concurrent_test_run.py`. IMPL-5 and IMPL-17 write new test modules instead of extending `tests/test_worker_terminal_record.py` and `tests/test_reader_adjudications.py`, whose module-scope imports reach `tools/report_preflight.py` (Agent 7, wave 2): `tests/test_recovery_read_memo.py` imports only `tools/worker_terminal_record.py` and `tools/outcome_measurement_recovery.py`, and `tests/test_finding_prefix_census.py` imports no owned module.
- IMPL-10 (`tools/workflow_codex.py`) and IMPL-16 (`tools/concurrent_test_run.py`) have no relation to any other card. They run in wave 1, so the runner change is first measured at wave 1's close, before Agent 7's long run.
- IMPL-17's census reads the text of every `tools/*.py` and `references/*.py`, which Agent 7 rewrites in wave 2. Its subject is only the finding-prefix alternations that contain `CR`, and no step of any wave-2 card adds or edits one. IMPL-18 rewrites `READING_LEAD`, whose alternation holds reading leads, not finding classes. The census is a whole-tree test, so its DoD reads it at the round's result commit, which is the final text.
- Agent 8 (IMPL-12, IMPL-15) changes two Markdown references that no Agent 7 card's named tests read, and no Python import reaches them. It runs in wave 2 beside Agent 7, so the context-budget re-record is done once, after wave 2 (below).

Relations 2 to 5. No card states a byte count, payload size or headroom over a sibling's path (relation 2). No card extends an artifact a sibling creates this round (relation 3). Relation 4 was derived by running `CLAUDE.md`'s context-budget one-liner over every scoped tracked path. Every `tools/` and `references/*.py` path prints `[]`. `references/measurement-corrections.md` (IMPL-12) prints `[(25153, 'delivery')]`; `outcome-review/SKILL.md` and `references/prototype-delivery-phase-machine.md` (IMPL-3) print `[(84550, 'delivery')]` and `[(75445, 'delivery')]`; `references/review-areas.md` (IMPL-15) prints `[(21548, 'review')]`. Under the 1.10 floor, the delivery ceiling of 264,000 B binds every invocation at 240,000 B. That leaves 1,153 B over the measured maximum of 238,847 B (`impl-verify`); IMPL-12 adds about 60 B and IMPL-3 replaces two sentences at no net growth. The review ceiling of 214,000 B binds at 194,545 B, which leaves 2,093 B over 192,452 B; IMPL-15 adds about 347 B. No card touches `impl-guide/SKILL.md` (47,999 B, 1 B under its 48,000 B target). Those three cards move recorded context figures, and the re-record is the integration writer's step, not a card's (`impl-guide/SKILL.md` Step 4), so no card owns `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` or `CLAUDE.md`. No card's subject exists only after a sibling's removal (relation 5). No pair of Definition-of-Done claims is mutually unsatisfiable.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement. Every card's test baseline is the 16.8.3 release gate's whole-tree run at `09075ddc`. The guide base differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here:
- `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`: economy and standard implementation in this session's invocation runs on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline; `high` stays native; protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261027-1055-v22-cycle-decisions.md#G-113`: `CR-01` as proposed. With neither `--collection` nor `--capture`, `launch-outcome` refuses before any step and names `--collection`, and resume's `next_action` names it. `--collection` stays the multi-run route. These are IMPL-1's approved criteria.
- `#G-114`: `CR-03` as proposed. The closing outcome's fresh reading owns every non-achieved scoped finding; the scoped-outcome reference sentence and its pinning unit change with the card; committed scoped reports keep their bytes and refs. These are IMPL-3's approved criteria.
- `#G-115`: `CR-18` is closed `landed`, so it is not carded.

Choices the source left to the planner, taken here and not operator decisions:
- IMPL-3: "as proposed" is read from `R22/g1/RESULT.md` item 3 as well as the row. A scoped report records a non-achieved reading in its Measurements without minting an `EFF-nn`; that is the one `outcome-review/SKILL.md` sentence IMPL-3 changes. `finish_scoped_outcome` still validates the emitted refs of an already-committed scoped report and keeps them in the global open set and its entering accounting, so committed history replays. It no longer queues a batch for them or adds them to the target open set, the target subset or the target lineage.
- IMPL-6: the terminal fills its trailing gap only when that gap is lifecycle-only (`worker_terminal_record.lifecycle_apart`), as both measured terminal tails were. A tail that touches a product path keeps today's refusal.
- IMPL-5: the read memo lives only for the span of one `validate_report` call, as the source requires, because a process-wide memo broke `test_recorded_heads_join_the_union_and_reachable_heads_are_re_read`.
- IMPL-17: the census is its own module and names `SOURCE_ID`'s `IV` as a deliberate exclusion, because IV is that reader's own adjudication column (`R22/g4a/RESULT.md` item 20).
- IMPL-16: each module gets one `mkdtemp` level directly under the runner's own `TMPDIR`, so it lengthens a module's temporary paths by at most 12 bytes (Step 3's `sun_path` rule).

Source assumptions carried into cards:
- A-01: everything under `R22` stays byte-identical until the closing outcome. `shasum -a 256 -c SHA256SUMS` there read all 248 files `OK` at planning; `SHA256SUMS` itself has SHA-256 `a85f41312d3d9c2c44d2f85a835538dfd4144b2262070dbca6ca290544937645`.
- A-02: the consumer readings run in `git clone --shared` copies of `/Users/botmateusz/workspaces/asystent-2` at the commits they pin (`fc914ba9a14bcae98061c60002e9bb6dc73f1fe8`, `db10e97593d328cd56ade2a3a58bd02980f30beb`, `d04f4a2367269491d55b3134c758e83fef7782a9`), all present at planning, with the recorded inputs under `E`.
- A-03: a reading that runs `tools/workflow_codex.py` (IMPL-10's) runs from a checkout outside any temporary directory, because `workflow_codex.durable` refuses `DELEGATED_RUN_NOT_DURABLE` under `/private/tmp` (measured at planning).
- A-04: `CR-13`'s after-value needs a `.venv` at the root of the asystent-2 clone the close-round runs from, as the operator's measured gate-run had (`E/i0b1/attempt2/integration/final/full-gate-record.json`, `RESULT: PASS — 7 of 7 stages passed`).

New shared mechanisms (Step 5) are listed in `## New Patterns This Guide Introduces`; each is created and used inside one agent.

Outside this guide's scope, and named so their absence is not read as completion: the 56 other refs `finding_guard.py open` lists at `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d`. They include `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02` to `#EFF-05` and the legacy `IV-nn` refs of 2026-08. The scope gate admits none of them without an operator answer. The source's four dropped items and its `## Priced and kept` rows are not findings and get no card. `CLAUDE.md`'s current-state lines that this batch changes are updated at the release step, after `CLAUDE.md`'s readers run. One of them is "ordinary scoped EFF findings remain queued work" (IMPL-3).

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v22.md#CR-01` | `wave_driver.py launch-outcome` → `launch_outcome`'s capture selection, and `round_close.py resume` → `resume_machine`'s `next_action`; IMPL-1, Agent 7 | `CR-01` reading; e2e closing launches | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-02` | `round_close.py observe --outcome` → `resume_machine`'s prospective observation → `_ClosingOutcomeReplay.replay`, `_replay_outcome_group`, `_require_history_order`; IMPL-2, Agent 7 | `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-03` | `round_close.py resume`/`observe` → scoped replay → the phase contract's `finish_scoped_outcome`; `outcome-review` scoped mode; IMPL-3, Agent 7 | `CR-03` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-04` | `round_close.py resume` → `scoped_scope_changes` and `_unchanged_scope_evidence` → `_changed_declared_scope`; IMPL-4, Agent 7 | `CR-04` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-05` | `finding_guard.py` `analyze` → `_validate_recovery_artifacts` → `outcome_measurement_recovery.validate_report` → `worker_terminal_record._commit_tree`, `_ancestor`; IMPL-5, Agent 1 | `CR-05` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-06` | `wave_driver.py launch-verify` → leading gap → `report_preflight` attempt base; `terminal_owner.launch`/collect → trailing gap; `round_evidence.gap_collection` and `round_evidence.py gap`; IMPL-6, Agent 7 | `CR-06` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-07` | `wave_driver.py launch-verify` → `collect_flags` → `round_evidence.py collect --attempt-context` → `repair_dispatch_context`; IMPL-7, Agent 7 | `CR-07` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-08` | `wave_driver.py close-round --with-run` → `retain` step → `retain_workflow_records` per run; the handover; IMPL-8, Agent 7 | `CR-08` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-09` | `round_close.py report-kit` → `report_kit.generate`'s card list; IMPL-9, Agent 7 | `CR-09` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-10` | `wave_driver.py close` → `workflow_codex.close_receipts` → `_close_agent`; IMPL-10, Agent 2 | `CR-10` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-11` | `wave_driver.py prepare` → `render_brief`'s `## Repair feedback`; `validate_writer_call` from `round_evidence.py declare` and `codex_wave.py`; IMPL-11, Agent 7 | `CR-11` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-12` | the orchestrator writing a supplement → `round_evidence.py measurement-repair` → `repair_measurement_corrections`; IMPL-12, Agent 8 | `CR-12` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-13` | `wave_driver.py close-round --final --gate-command` → `clone` and `target-gate` steps; `codex_wave.py close --final`; IMPL-13, Agent 7 | `CR-13` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-14` | `impl-verify`'s managed probes → `probe_runner.py --validate-only` and the pre-allocation `validate_preflight_spec_bytes` over `scratch_workspace._virtual_probe_files`; IMPL-14, Agent 3 | `CR-14` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-15` | `extended-code-review`/`redo-code-review` reading `references/review-areas.md` area 9; IMPL-15, Agent 8 | `CR-15` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-16` | the published gate block → `tools/concurrent_test_run.py` → `child_environment` and each child's run; IMPL-16, Agent 4 | `CR-16` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-17` | `round_close.py package-preflight`/`ledger-init` → `_package_bootstrap` → the phase contract's `_exact_ref` (landed); `reader_adjudications.read_reader_adjudications(allow_legacy=True)` → `SOURCE_ID`; IMPL-17, Agent 5 | `CR-17` reading; census | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-19` | `close-round --final`/`codex_wave.py close --final` → `final_readings` → `guide_readings` → `READING_LEAD`; the staged gate's `CutGuideReadingTests`; IMPL-18, Agent 7 | `CR-19` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v22.md#CR-20` | every Codex route → `launch_preconditions.resolved_codex_path` → `installed_codex_version`; IMPL-19, Agent 6 | `CR-20` reading | Orchestrator integrator |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One gap-collection helper for commits no collection covers | IMPL-6 | `tools/round_evidence.py` `gap_collection` (and its `gap` subcommand) | IMPL-6: `launch-verify`'s between-collections loop and leading gap, the terminal's trailing gap |
| One Python test-path predicate shared by the probe inventory and the virtual pre-allocation tree | IMPL-14 | `tools/probe_runner.py` `is_python_test_path` | IMPL-14: `python_test_inventory`, `_virtual_inventory`, `references/scratch_workspace.py` `_virtual_probe_files` |

**Note:** Each pattern is created and used inside the one card that introduces it, so no ordering beyond the execution plan follows from it.

## Cards

### IMPL-1: `launch-outcome` takes its captures from `--collection` or `--capture` and refuses before any step without them

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods (`git diff 09075ddc 6abbd5cd -- tests | grep -c '^+    def test_'` prints `3`). Modules: `tests.test_launch_outcome_routes` 53.3 s, `tests.test_round_close_outcome_resume` 130.3 s, `tests.test_delivery_flow_e2e` 1073.0 s; the seconds figures are retained only to size the run.

#### Context

`launch_outcome` (`tools/wave_driver.py`) derives each wave's captures from close-round records through `_recorded_outcome_wave_captures` (101 lines) when neither `--collection` nor `--capture` is given. All eight recorded `launch-outcome` runs were read (`R22/g1/RESULT.md` item 1). The derived route was tried twice, at the 16.8.0 closing outcome and at SPA's first launch, and both refused: the first `changed outside guide ownership: ['tests/test_brain_memory_contract.py']`, the second `wave 1 has no close-round captures`. Every successful run passed `--collection` or `--capture`, and `--collection` already carries the integration-owner adoption. No skill or reference documents `launch-outcome`; the only route namer is `resume_machine`'s `next_action` in `tools/round_close.py`, "… with wave_driver.py launch-outcome". G-113 approves the removal. OP-03's multi-run case stays served by `--collection`, which the c17 cycle used to close a multi-run round with repair (rounds 1 to 4).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v22.md#CR-01` — From the repository root: `python3 -c "import ast,sys;print(any(isinstance(n,ast.FunctionDef) and n.name=='_recorded_outcome_wave_captures' for n in ast.walk(ast.parse(open('tools/wave_driver.py').read()))))"`. The observable is the whole printed line, an exact structural AST reading.

Value at emission: `True` at `09075ddc`: the function is present, 101 lines (`R22/g1/out/1-derived-route-size.txt`)

Re-run at the guide base `6abbd5cd` in a `git clone --shared` scratch copy: `True`. The reading measures `tools/wave_driver.py`, which this card changes.

#### What to do

1. In `tools/wave_driver.py`, delete `_recorded_outcome_wave_captures` and its branch in `launch_outcome` (the `if not captures_by_wave[card_wave] and not inputs.collections:` block). When neither `--capture` nor `--collection` is given, `launch_outcome` refuses through its existing `refused_before_steps` before any step runs. The refusal names `--collection`, and says what to pass: each wave's close-round `collect.json` and the launch-verify `collect-final.json`. `--records-root` stays: prepare, retain and close use it. `--collection` with `--capture` keeps its existing first refusal.
2. In `tools/round_close.py` `resume_machine`, make the `next_action` sentence that ends "with wave_driver.py launch-outcome" name the same route: `wave_driver.py launch-outcome --collection <each wave's close-round collect.json> --collection <launch-verify collect-final.json>`. Update its two pinning tests in `tests/test_round_close_outcome_resume.py`, `test_clean_verification_without_an_outcome_names_the_first_pending_root` and `test_two_root_resume_names_the_next_root_after_the_first_outcome`, to the new text.
3. In `tests/test_launch_outcome_routes.py`, delete `test_launch_outcome_derives_multirun_wave_captures_after_replayed_writers` with the helper. Add a test that `launch-outcome` with neither flag returns that refusal and runs no step. Where another test of the module relied on derivation, pass an explicit `--capture` or `--collection` instead. For every test method you delete, name in the implementation report the surviving test that covers what it pinned, for example `test_a_wave_the_supplied_collections_hold_runs_no_collect` and the e2e paths below.
4. In `tests/test_delivery_flow_e2e.py`, the module's `launch_outcome` helper is called from `test_full_flow` and `test_discharged_partial`. Make both calls pass the close-round `collect.json` and the launch-verify `collect-final.json` the path already produces, as `--collection`. Keep `run_toolkit_step`'s signature and step log unchanged.

Follow the pattern in: `R22/g1/RESULT.md` item 1 (dependents in `R22/g1/out/1-derived-route-dependents.txt`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tools/round_close.py`, `tests/test_launch_outcome_routes.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `LaunchOutcomeRouteTests` test shows `launch-outcome` with neither `--collection` nor `--capture` refuses before any step with a message naming `--collection`; it fails against the guide's base `6abbd5cd`, where the derived route runs instead.
- [ ] `test_clean_verification_without_an_outcome_names_the_first_pending_root` and `test_two_root_resume_names_the_next_root_after_the_first_outcome` assert a `next_action` that names `--collection`.
- [ ] `tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_full_flow` and `test_discharged_partial` pass at the round's result commit with their closing launches passing `--collection`; every other path of the module passes unchanged.
- [ ] Every remaining `LaunchOutcomeRouteTests` test and every `tests.test_wave_driver.LaunchOutcomeTests` test passes; the implementation report names each deleted test method with the surviving test that covers what it pinned.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `False`.

#### Edge cases
- `--collection` alone assembles a multi-run wave's closing launch with its integration-owner adoption (`test_full_flow` closes through it).
- `--capture` alone keeps its behaviour: a test passing only `--capture` passes unchanged.
- `--collection` together with `--capture` still refuses with the existing message, before any step.
- The refusal leaves no `steps.json` row: no step of `launch-outcome` runs.

#### Test scenarios
- **Unit:** `launch-outcome` over a fixture with a verified wave and neither flag exits non-zero with a refusal naming `--collection` and an empty step list; at the guide base the same call tries derivation.
- **Integration:** `test_full_flow` drives prepare → close-round → launch-verify → `launch-outcome --collection …` through `run_toolkit_step` and reaches its outcome step.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: The closing observation is ordered strictly after HEAD, so `observe --outcome` runs at the outcome commit

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_round_close_outcome_resume` 130.3 s, `tests.test_round_close_effect_branch` 231.9 s; the seconds figures are retained only to size the run.

#### Context

`resume_machine` (`tools/round_close.py`) dates an uncommitted (prospective) observation at `HEAD`: `snapshot_history[...] = (opened, git(... "rev-parse", "HEAD"))`. `_ClosingOutcomeReplay.replay` cuts at `added == before_commit`, `_replay_outcome_group` refuses "report precedes its observation or prior outcome", and `_require_history_order` compares the same commits. Right after the closing outcome is committed, `HEAD` is that outcome's own commit, so the default flow (commit the outcome review, then `observe --outcome`) refuses. With an emitted EFF it refuses `entering subject needs explicit IV finding evidence` instead, because the outcome is never replayed. This was measured three times: asystent-2 on 2026-10-20, 16.7.0 (passed only because a decision commit came in between), and c18 (G-106). Each time it cost a refusal plus a separating commit made by hand. No record gives a reason for dating at `HEAD`.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -B R22/g1/readings/g106_observe_at_head.py . at-head listed`. The observable is the whole printed line: the CLI's exit and its first stderr line.

`docs/audits/pragmatic-review-report-v22.md#CR-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g1/readings/g106_observe_at_head.py . at-head listed` — the source cell with `R22` expanded; script SHA-256 `cb314049d9da5edb012dbeaef5eac94fce6a17e077bee13bbba0a0c246e433a0`. It builds `tests.test_round_close_outcome_resume.OutcomeResumeFixture` with HEAD at the closing outcome's commit and runs the measured tree's `tools/round_close.py observe --outcome … --outcome-accounting …`.

Value at emission: `at-head listed exit=1 err=round close blocked: resume: entering subject needs explicit IV finding evidence: docs/audits/outcome-review-source-20260101-1200.md#EFF-01` (`R22/g1/out/2-g106-reading.txt`)

Re-run at the guide base `6abbd5cd` in a scratch clone: the same line, byte for byte.

#### What to do

1. In `tools/round_close.py`, store a prospective observation's commit as a sentinel meaning "after HEAD" instead of `HEAD`'s SHA. `_require_history_order` admits the sentinel as the later side and refuses it as the earlier side. `_ClosingOutcomeReplay.replay` skips its `before_commit` cut for it, and `_replay_outcome_group` treats every committed report as preceding it. Committed observations keep their strict comparison.
2. Follow the pattern in: `R22/g1/out/2-g106-prototype.diff` (+11/−4; SHA-256 `e6b0ffd4a6d495abc49a3b6847e9356852a5055e17c69558bfc19a0f42db7cfb`), whose reading turned all four arms into the `after-head` result while `tests.test_round_close_outcome_resume` (37) and `tests.test_round_close_effect_branch` (21) passed.
3. Add a test to `tests/test_round_close_outcome_resume.py` that drives the public `observe --outcome` CLI at the outcome commit, with an outcome that emitted an EFF and with one that emitted none.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `observe --outcome` at the closing outcome's own commit exits 0 both for an outcome listing an emitted EFF and for one emitting none; it fails against the guide's base `6abbd5cd`.
- [ ] A test shows a committed observation that names a later commit than a report still refuses "report precedes its observation or prior outcome", as before.
- [ ] `tests.test_round_close_outcome_resume`, `tests.test_round_close_effect_branch`, `tests.test_round_close`, `tests.test_round_close_2` and `tests.test_resume_closures` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `at-head listed exit=0 err=`.

#### Edge cases
- An observation already committed keeps its own commit and its strict ordering; only the uncommitted prospective one is ordered after HEAD.
- With one unrelated commit after the outcome (the source's `after-head listed` arm) the reading still prints `exit=0`.
- An observation that omits a still-open target ref still refuses "ledger target subset must retain every still-open target ref" (the `after-head unlisted` arm).

#### Test scenarios
- **Unit:** `_require_history_order` admits (committed report, prospective observation) and refuses (prospective observation, committed report).
- **Integration:** `observe --iter 2 … --outcome <outcome> --outcome-accounting <json>` over `OutcomeResumeFixture` at the outcome commit exits 0; at the guide base it exits 1 with the `entering subject` refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: A scoped outcome's non-achieved reading opens no effect branch; the closing outcome's fresh reading owns it

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_round_close_outcome_resume` 130.3 s, `tests.test_review_cycle_phase_contract` 15.9 s; the seconds figures are retained only to size the run.

#### Context

`finish_scoped_outcome` (`references/review-cycle-phase-contract.py`) turns a scoped report's emitted `EFF-nn` refs into an `EffectBatch` on `outcomes.effect_pending`. It also adds them to the target open set, the target subset and the cycle's target lineage. `references/prototype-delivery-phase-machine.md` `## Scoped outcome admission` states this ("contributes an ordinary queued effect branch. The scoped report is that branch's stable origin…"), and `outcome-review/SKILL.md` `## Scoped admission` says "Any scoped EFF is ordinary effect work". But the closing partition reuses only `achieved` scoped evidence and freshly re-measures every other scoped finding, so the scoped branch duplicates one the closing pass opens anyway. In SPA's one occurrence the closing outcome re-emitted both subjects (O1 `EFF-01` = O2 `EFF-01`, O1 `EFF-02` = O2 `EFF-04`), and SPA paid a planning stop, two probes and an operator register rejecting both scoped EFFs. `tools/round_close.py` feeds the emitted refs from the replay (`scoped_emitted`, the `scoped_effect_entered` ordering). `ScopedOutcomeReplayTests.test_scoped_report_replays_before_its_effect_enters_the_observation` pins today's shape. G-114 approves the change, and this card stays `standard` (`## Subject history and triage`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v22.md#CR-03` — From the repository root: `python3 -m unittest tests.test_round_close_outcome_resume.ScopedOutcomeReplayTests.test_scoped_report_replays_before_its_effect_enters_the_observation`. The observable is the exit status, read with its assertion on `machine.outcomes.effect_pending`.

Value at emission: Exit 0 with `effect_pending[0].refs == (scoped EFF,)` asserted, as committed at `09075ddc` (the branch exists)

Re-run at the guide base `6abbd5cd` in a scratch clone: `Ran 1 test`, `OK`, with the committed assertion that the branch exists. After this card the same named test asserts `machine.outcomes.effect_pending` is empty and exits 0.

#### What to do

1. In `references/review-cycle-phase-contract.py` `finish_scoped_outcome`, keep validating `emitted_effect_refs` exactly as today (exact tuple, `EFF-` refs, duplicate-free, its entering-ref accounting), so a committed scoped report that carries EFF rows still replays. Stop creating the `EffectBatch`, and stop adding those refs to `target_open_refs`, `target_subset` and `_cycle_target_lineage`. Keep them in `global_open_set` and `global_entered` with their accounting, because they are findings `finding_guard.py open` still lists. `measured_refs` and `achieved_refs` are unchanged, and so is the closing partition (`_closing_scope`), which already freshly measures every non-achieved scoped finding.
2. In `tools/round_close.py`, remove the replay ordering that exists only for a scoped EFF entering a branch (`scoped_effect_entered` and what reads it), and keep `scoped_emitted` wherever the entering accounting still needs it. Committed scoped reports keep their bytes and refs (G-114).
3. In `references/prototype-delivery-phase-machine.md` `## Scoped outcome admission`, replace the two sentences from "`finish_scoped_outcome` reconciles…" to "…cannot overwrite one another." with a statement of the new contract. `finish_scoped_outcome` reconciles the exact measured and achieved refs against the admission and opens no effect branch, and the closing outcome's fresh reading owns every non-achieved scoped finding. Spend no more bytes than you remove.
4. In `outcome-review/SKILL.md` `## Scoped admission`, replace "Any scoped EFF is ordinary effect work with ordinary consequences, never provisional." with one sentence of no greater length. A scoped report records a non-achieved reading in its Measurements without minting an `EFF-nn`, because the closing outcome re-measures it.
5. Change `ScopedOutcomeReplayTests.test_scoped_report_replays_before_its_effect_enters_the_observation` to assert `machine.outcomes.effect_pending == ()`, keeping its name and every other assertion. In `tests/test_review_cycle_phase_contract.py`, the tests that call `finish_scoped_outcome` with an emitted EFF assert the new contract: no batch, and the ref not in the target open set. Keep their names. Change no assertion that does not read the scoped branch.

Follow the pattern in: `R22/g1/RESULT.md` item 3 (machinery census `R22/g1/out/3-scoped-eff-machinery.txt`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_round_close_outcome_resume.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `ScopedOutcomeReplayTests.test_scoped_report_replays_before_its_effect_enters_the_observation` asserts `machine.outcomes.effect_pending == ()` and passes; with its old assertion restored it fails at the round's result commit.
- [ ] A phase-contract test shows `finish_scoped_outcome` with one emitted EFF leaves `outcomes.effect_pending` empty and the ref outside `target_open_refs`, while the same ref is in `global_open_set`; the call still refuses a list, a duplicate and a non-`EFF-` ref as before.
- [ ] A resume-level test shows a cycle whose scoped report did not achieve a finding enters closing with that finding among `fresh_refs`, and that the closing outcome's own EFF opens the branch.
- [ ] `tests.test_round_close_outcome_resume`, `tests.test_review_cycle_phase_contract`, `tests.test_round_close_effect_branch`, `tests.test_resume_closures`, `tests.test_prototype_delivery_handoff_contract`, `tests.test_outcome_review_achieved_contract` and `tests.test_continuous_mode_contract` pass at the round's result commit.
- [ ] `references/prototype-delivery-phase-machine.md` and `outcome-review/SKILL.md` are no larger than at the guide base (`wc -c` on each at both commits).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, after the integration owner's context re-record.
- [ ] Production effect: `CR-03`'s reading, run from the toolkit repository root at the round's result commit, exits 0 with its assertion `machine.outcomes.effect_pending == ()`.

#### Edge cases
- A committed scoped report carrying `EFF-nn` rows (SPA's shape) replays without refusal, and its refs open no branch.
- An `achieved` scoped finding is still reused at closing iff no covering card's declared scope changed, as before.
- A scoped report with nothing emitted behaves exactly as before.
- The closing outcome's own emitted EFFs still open one ordered effect branch.

#### Test scenarios
- **Unit:** `finish_scoped_outcome(..., emitted_effect_refs=("…#EFF-01",), entering_ref_accounting=…)` leaves `outcomes.effect_pending == []` and `"…#EFF-01" not in pointers.target_open_refs`; at the guide base the batch is queued.
- **Integration:** `round_close` resume over `ScopedOutcomeReplayTests`' fixture with `scoped="not read"` replays the scoped report, leaves the effect queue empty, and the closing scope's `fresh_refs` contains the non-achieved finding.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: Scoped reuse reads each covering card's declared scope from the guide that owns the card

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_round_close_outcome_resume` 130.3 s, `tests.test_resume_closures` 62.1 s; the seconds figures are retained only to size the run.

#### Context

`_changed_declared_scope` (`tools/round_close.py`) looks a covering card up by bare card number (`sections.get(tier_honouring.normalise_card(card.rpartition("#")[2]), "")`). The sections come from `round_evidence.card_sections` of `machine.pointers.current_guide`, passed in by `scoped_scope_changes`, and of `guide_text`, passed in by `_unchanged_scope_evidence`. After a replan the current guide is not the guide that owns the card, so both directions go wrong. A changed scope is **missed**, which lets closing reuse a stale `achieved` scoped reading. And an unrelated file triggers a **needless** re-measurement, as happened to SPA's `CR-37` and `CR-50`. `references/prototype-delivery-phase-machine.md` requires "a file in any covering card's declared scope", meaning that card's own scope.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -B R22/g1/readings/d3_scope_by_own_guide.py . own-files-changed`. The observable is the whole printed line, `own-files-changed missed=[…] needless=[…]`.

`docs/audits/pragmatic-review-report-v22.md#CR-04` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g1/readings/d3_scope_by_own_guide.py . own-files-changed` — the source cell with `R22` expanded; script SHA-256 `9b57865287166f42cb9aa9426849010334089be1452e35ac55642bc5038966c8`. It calls the measured tree's `tools/round_close.py` `scoped_scope_changes` over a fixture whose covering cards belong to `first-guide.md`, with an IV replan guide passed as the current guide.

`docs/audits/pragmatic-review-report-v22.md#CR-04` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g1/readings/d3_scope_by_own_guide.py . replan-file-changed` — the second arm of the same reading (`R22/g1/out/4-d3-reading.txt` holds both).

Value at emission: Both lists non-empty at `09075ddc`: the lines in `R22/g1/out/4-d3-reading.txt`

Re-run at the guide base `6abbd5cd` in a scratch clone: `own-files-changed missed=['docs/impl-guides/first-guide.md#IMPL-1', 'docs/impl-guides/first-guide.md#IMPL-2'] needless=[]` and `replan-file-changed missed=[] needless=['docs/impl-guides/first-guide.md#IMPL-1']`.

#### What to do

1. In `tools/round_close.py` `_changed_declared_scope`, resolve each covering card's guide from its own ref (`card.rpartition("#")[0]`) and read that guide's committed `card_sections` once per guide. A bare card id with no guide part falls back to the sections passed in.
2. Then remove the `sections` argument from `scoped_scope_changes` and `_unchanged_scope_evidence` where no caller needs it any more.
3. Follow the pattern in: `R22/g1/out/4-d3-prototype.diff` (+13/−3; SHA-256 `a2c65af09165b7e957bb74aaf1fc4caf308fc20e7859f963f5f548bf30ad427f`).
4. Add a test to `tests/test_round_close_outcome_resume.py` with a scoped admission whose covering cards belong to the first guide, and a replan guide as the current guide. Cover both arms: a change to a covering card's own file, and a change to a file only the replan guide's same-numbered card declares.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows a change to a file in a covering card's own declared scope is reported for that card when a replan guide is current, and a change to a file only the replan guide's same-numbered card declares is not; both cases fail against the guide's base `6abbd5cd`.
- [ ] `test_scope_changes_match_directory_prefixes_and_exact_declared_files` passes unchanged.
- [ ] `tests.test_round_close_outcome_resume` and `tests.test_resume_closures` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `own-files-changed missed=[] needless=[]`, and its second arm prints exactly `replan-file-changed missed=[] needless=[]`.

#### Edge cases
- With no replan, the current guide is the owning guide, and every result equals today's.
- A covering card whose ref names no guide reads the sections passed in, as before.
- A card's guide is read from committed bytes once per guide, however many cards it covers.

#### Test scenarios
- **Unit:** `scoped_scope_changes` over a first guide whose `IMPL-1` declares `src/a.py` and a replan guide whose `IMPL-1` declares `src/replan.py`: a change to `src/a.py` is reported for `first-guide.md#IMPL-1`; a change to `src/replan.py` reports nothing.
- **Integration:** resume over the outcome-resume fixture after an IV replan re-measures exactly the scoped findings whose own covering scope changed.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: One recovery validation reads each immutable Git object once

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Recovery read memo
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_worker_terminal_record` 27.3 s, `tests.test_round_close_outcome_recovery` 450.0 s, `tests.test_outcome_measurement_recovery` 822.2 s; the seconds figures are retained only to size the run.

#### Context

`references/finding_guard.py` `_validate_recovery_artifacts` validates every committed not-read-recovery report through `tools/outcome_measurement_recovery.py` `validate_report`. That call computes `_source_subject(…, live=False)` itself and again inside `render_report`. It also runs 18 protected admissions whose `tools/worker_terminal_record.py` `_commit_tree` (`ls-tree -rz --full-tree <sha>^{commit}`, up to 18× per SHA) and `_ancestor` (`merge-base --is-ancestor`, up to 36× per pair) repeat identical full-SHA reads. On asystent-2 that one report is 95% of `analyze` (343 of 362 s profiled). Its `open` makes 3,232 Git calls, only 1,323 of them unique, and takes 126 s against 13.9 s for the toolkit's own corpus. `observe` and the staged gate pay it again. A memo scoped to one `validate_report` call brought `open` to 68.7 s and 1,746 calls with identical stdout. A process-wide memo broke `tests.test_worker_terminal_record`'s `test_recorded_heads_join_the_union_and_reachable_heads_are_re_read`, so the memo is span-scoped. The 16.3.2 rule that a committed recovery re-validates is kept.

#### Reading at guide time

Source `Read how`, verbatim: `python3 -B R22/g1/readings/p5_count_git.py <toolkit root> <asystent-2 clone at d04f4a2> <out.json>`, then read the `calls=` field of its whole output line, with `stdout_sha256_16=` unchanged. It is an exact counter.

`docs/audits/pragmatic-review-report-v22.md#CR-05` — From the toolkit repository root: With `A` a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` checked out at `d04f4a2367269491d55b3134c758e83fef7782a9`, run `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g1/readings/p5_count_git.py . "$A" <out.json>` (script SHA-256 `6c68683658f7968d7c201accc978b88496df48964de1d58aba1a5afa6418e087`) and read its `calls=` and `stdout_sha256_16=` fields. It wraps `subprocess.run` and runs the measured tree's `references/finding_guard.py` `open`, so it measures `tools/worker_terminal_record.py` and `tools/outcome_measurement_recovery.py` as that call reaches them. About 2 minutes; the wall time it prints depends on load and is not the observable.

Value at emission: `calls=3232 unique=1323`, `stdout_sha256_16=00f06dd240bf2bdb` (`R22/g1/out/5-asys-gitcount-baseline2.txt`); wall time 126 s

The measured files are byte-identical at the guide base (`git diff --stat 09075ddc 6abbd5cd -- tools/worker_terminal_record.py tools/outcome_measurement_recovery.py references/finding_guard.py` prints nothing), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. In `tools/worker_terminal_record.py`, add a module-level memo that is `None` except during one validation span, and route `_commit_tree`'s `ls-tree` and `_ancestor`'s `merge-base --is-ancestor` through it when both arguments are full SHAs. Outside a span every read goes to Git as today.
2. In `tools/outcome_measurement_recovery.py` `validate_report`, open that span and a span-scoped memo of the committed (`live=False`) `_source_subject`, which returns a deep copy, around `_validate_report`. Restore the previous values in a `finally`, so an exception leaves no memo behind. `live=True` subjects are never memoised.
3. Follow the pattern in: `R22/g1/out/5-prototype.diff` (+42/−2; SHA-256 `b14c4626b2a5bfba158fc381e172a6333082e7e0e52f7695fc401f2368a154e7`).
4. Leave `references/finding_guard.py` unchanged; it reaches the memo through `validate_report`.
5. Put the tests in the new module `tests/test_recovery_read_memo.py`, which imports at module scope only `tools.worker_terminal_record` and `tools.outcome_measurement_recovery` (and unowned `tests.*` helpers, if needed). Do not extend `tests/test_worker_terminal_record.py`: its imports reach `tools/report_preflight.py`, which a wave-2 card changes.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/worker_terminal_record.py`, `tools/outcome_measurement_recovery.py`
- New files: `tests/test_recovery_read_memo.py`
- Dependencies: none
- Named by the source's Location cell and changed by no step: `references/finding_guard.py` (its `_validate_recovery_artifacts` calls `validate_report`, which owns the span)

#### Definition of Done
- [ ] A test shows two identical full-SHA `_commit_tree` reads and two identical `_ancestor` reads inside one `validate_report` span start one Git subprocess each, and that outside a span each starts its own; the in-span case fails against the guide's base `6abbd5cd`.
- [ ] A test shows the memo is `None` again after `validate_report` returns and after it raises, and that a `live=True` subject is recomputed on every call.
- [ ] `tests.test_worker_terminal_record` (its `test_recorded_heads_join_the_union_and_reachable_heads_are_re_read` among them), `tests.test_round_close_outcome_recovery` and `tests.test_outcome_measurement_recovery` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-05`'s reading at the round's result commit prints `calls=` at most `1746` and `stdout_sha256_16=00f06dd240bf2bdb`.

#### Edge cases
- A committed recovery still re-validates its protected proof on every `analyze`; only identical reads inside one validation are shared.
- A pruned commit read in one validation and re-read in the next is asked of Git again (`test_recorded_heads_join_the_union_and_reachable_heads_are_re_read`).
- A short or symbolic revision is never memoised: `_ancestor` with a non-full-SHA argument always asks Git.
- `open`'s printed table is byte-identical with and without the memo (`stdout_sha256_16` unchanged).

#### Test scenarios
- **Unit:** with `subprocess.run` counted, `validate_report` driving two `_commit_tree(root, sha, …)` calls for one full SHA makes one `ls-tree` call; the same two calls outside `validate_report` make two.
- **Integration:** `finding_guard.py open` over a fixture holding one committed recovery report prints the same table with the memo as without it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: One gap collection fills `launch-verify`'s leading gap and the terminal's trailing lifecycle gap

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_wave_driver_routes` 249.4 s, `tests.test_round_evidence` 280.9 s, `tests.test_report_preflight` 98.0 s, `tests.test_terminal_owner` 719.6 s; the seconds figures are retained only to size the run.

#### Context

`_collect_between_collections` (`tools/wave_driver.py`, IMPL-10 of 16.6.0, `b98afe38`) fills only the gaps *between* collections. It uses an integration-only `capture` and `collect` per gap.

Two gaps are left unfilled, and nothing records why:
- **Leading gap.** This runs from the attempt base to the first collection. `report_preflight._skipped_card_errors` reads the attempt base, and its OP-23 check (`7167b4cb`) refuses there: "the collection starts at …, after the attempt base …, changed outside every collected writer". asystent-2's I0b-1 attempt 2 paid two refused `launch-verify` runs, then a hand-built `gap-0` collection.
- **Trailing gap.** `tools/terminal_owner.py` `launch` and its collect path check a hand-listed `collected` set with `round_evidence.admitted_probe`. When the union stops short of HEAD, they refuse `admitted tree changed paths differ from terminal writer union`. I0a and I0b-1 each paid two terminal refusals, a consultation and a 25-line hand script. Both tails held only lifecycle files.

The OP-23 refusal and the integration-ownership guard are kept (`## Priced and kept` in the source).

#### Reading at guide time

Source `Read how`, verbatim: In a `git clone --shared` of asystent-2 at `fc914ba`, run `python3 tools/wave_driver.py launch-verify` with the inputs recorded in `E/i0b1/attempt2/verify/launch2/` (the three `runs/attempt2-wave{1,2,3}-codex/collect.json`, `--head fc914ba`, `--wave 3`, the `-2340` report). Read the `exit` of step `before-verifier` in that run's `steps.json`. It is an exact structural reading.

`docs/audits/pragmatic-review-report-v22.md#CR-06` — From the toolkit repository root: In a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `fc914ba9a14bcae98061c60002e9bb6dc73f1fe8`, run the measured tree's `tools/wave_driver.py launch-verify` with the argv recorded in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/asystent-beta-path-20261023/i0b1/attempt2/verify/launch2/` (no hand-made `gap-0` collection) and read the `exit` of step `before-verifier` in the new run's `steps.json`; the leading gap is filled by `tools/round_evidence.py` `gap_collection`.

Value at emission: `1` (`E/i0b1/attempt2/verify/launch2/steps.json`, `R22/g2a/out/6-launch-steps-before-verifier.txt`)

The reading needs a consumer clone and its recorded inputs; it was not re-run at planning. The guide base differs from `09075ddc` in `tools/round_evidence.py` only by `2f132ea3`'s parent-symlink guard inside `capture`, and the step the reading reads (`before-verifier`, `report_preflight._skipped_card_errors`) does not run `capture` over a symlinked parent.

#### What to do

1. In `tools/round_evidence.py`, add `gap_collection(root, guide, wave, base, head, owner, output) -> Path`, extracted from `_collect_between_collections`. It runs `capture` and `collect --integration-only` in-process over `base..head` and refuses to replace an existing artifact, as the loop does today. Expose it as `round_evidence.py gap`.
2. In `tools/wave_driver.py`, make `_collect_between_collections` call it for each between gap with unchanged results and file names. For the leading gap, seed the loop's first `previous` with the attempt base, but only when the attempt-base refusal would fire: non-lifecycle paths changed between the base and the first collection's base.
3. In `tools/report_preflight.py`, extract the function that reads the attempt base out of `_skipped_card_errors`, so the refusal and the fill read one base. Leave the refusal itself firing for a hand-built readiness file.
4. In `tools/terminal_owner.py`, at `launch`, when the collected union's reach is a strict ancestor of HEAD and the tail is lifecycle-only (`worker_terminal_record.lifecycle_apart`), write `<context>.gap-collection.json` through `gap_collection` and append it to the collected set. At collect, refuse if that file is absent or changed. A tail touching a product path keeps today's refusal.
5. Follow the pattern in: `R22/g2a/RESULT.md` item 6 (its reproductions `R22/g2a/out/a-before-verifier-repro.out` and `R22/g2a/out/b-terminal-probe-without-gap.out`).
6. Add tests to `tests/test_wave_driver_routes.py` (leading gap), `tests/test_round_evidence.py` (`gap` CLI), `tests/test_terminal_owner.py` (trailing gap) and `tests/test_report_preflight.py` (the extracted base reader).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/report_preflight.py`, `tools/terminal_owner.py`, `tests/test_wave_driver_routes.py`, `tests/test_round_evidence.py`, `tests/test_report_preflight.py`, `tests/test_terminal_owner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `WaveDriverRouteTests` test shows `launch-verify` over collections whose first base lies after the attempt base, with a product file changed in between, writes a leading gap collection and passes `before-verifier`; it fails against the guide's base `6abbd5cd` with the attempt-base refusal.
- [ ] A test shows no leading gap collection is written when the first collection starts at the attempt base, or when only lifecycle paths changed before it.
- [ ] `test_between_collection_commit_uses_integration_only_collect_route` passes unchanged, with the same artifact names.
- [ ] A `tests.test_round_evidence` test shows `round_evidence.py gap` over a base..head range writes one capture and one integration-only collection and exits 0; at the guide base the subcommand does not exist (`invalid choice: 'gap'`).
- [ ] A `tests.test_terminal_owner` test shows a terminal whose collected union stops at a strict ancestor of HEAD with only lifecycle files after it launches with a gap collection and collects; the same tail with a product file still refuses `admitted tree changed paths differ from terminal writer union`; a gap file changed between launch and collect refuses; the first case fails against the guide's base.
- [ ] Every existing `tests.test_report_preflight` attempt-base case passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-06`'s reading at the round's result commit reads `exit` `0` for step `before-verifier`.

#### Edge cases
- A hand-built readiness file whose collections start after the attempt base is still refused by `_skipped_card_errors` (the fill lives in `launch-verify`, not in the check).
- A foreign cycle's interleaved commits inside the final integration span are not swallowed: `collect`'s integration-ownership branch is unchanged (`## Priced and kept`).
- A gap collection never replaces an existing one at the same path.
- The terminal's gap file is bound at launch; a different file at collect refuses.

#### Test scenarios
- **Unit:** `gap_collection(root, guide, 1, base, head, "orchestrator:integration", out)` over a range changing `src/a.py` returns a collection whose manifest names `src/a.py` under the integration owner.
- **Integration:** `launch-verify` over a fixture with a product commit between the attempt base and the first collection passes `before-verifier`; `terminal_owner.launch` over a union ending one lifecycle commit before HEAD collects.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: `launch-verify` hands `collect` the verification by its physical path

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_wave_driver_routes` 249.4 s; the seconds figures are retained only to size the run.

#### Context

`launch_verify` (`tools/wave_driver.py`) canonicalises `--verification` to `docs/impl-guides/…` and then passes it on as `physical_verification`. The guide and the report go through `_physical`; the verification does not. The attempt context records the physical path, and `round_evidence.repair_dispatch_context` compares the two byte for byte. So under a `docs/plumbrule/` root, `collect` refuses `invalid attempt context: attempt context differs from dispatch`. `close-round --final` hands over exactly these flags, so the toolkit's own handover fails on every `docs/plumbrule/` repair. 16.8.1 and 16.8.3 moved two other readers of this class to the physical path; this third one was not measured then.

#### Reading at guide time

Source `Read how`, verbatim: In a `git clone --shared` of asystent-2 at `fc914ba`, re-run `python3 tools/wave_driver.py launch-verify` with the argv recorded in `E/i0b1/attempt2/verify/launch/steps.json`. Read step `collect`'s `exit` in the new `steps.json`. It is an exact structural reading.

`docs/audits/pragmatic-review-report-v22.md#CR-07` — From the toolkit repository root: In a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `fc914ba9a14bcae98061c60002e9bb6dc73f1fe8`, re-run the measured tree's `tools/wave_driver.py launch-verify` with the argv recorded in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/asystent-beta-path-20261023/i0b1/attempt2/verify/launch/steps.json` and read step `collect`'s `exit` in the new `steps.json`.

Value at emission: `1`, detail `invalid attempt context: attempt context differs from dispatch` (`E/i0b1/attempt2/verify-launch.out`, `R22/g2a/out/7-collect-repro.txt`)

The reading needs a consumer clone and its recorded inputs; it was not re-run at planning. `launch_verify` and `repair_dispatch_context` are byte-identical at the guide base, apart from `2f132ea3`'s guard inside `capture`, which this step does not reach through a symlinked parent.

#### What to do

1. In `launch_verify`, set `physical_verification = _physical(root, inputs.head, verification)`, as the guide and the report already resolve. That is one line, and `repair_dispatch_context`'s equality stays byte-exact.
2. Add a `WaveDriverRouteTests` test with a `docs/plumbrule/` artifact root whose `launch-verify` passes `--verification` and `--attempt-context`, and assert that `collect` succeeds.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `launch-verify` under a `docs/plumbrule/` root with `--verification` and `--attempt-context` reaches `collect` with exit 0; it fails against the guide's base `6abbd5cd` with `invalid attempt context: attempt context differs from dispatch`.
- [ ] `tests.test_wave_driver.LaunchVerifyTests` (its `docs/impl-guides/` fixtures, among them `test_repair_inputs_without_a_verification_are_refused_before_any_step`) passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-07`'s reading at the round's result commit reads step `collect`'s `exit` `0`.

#### Edge cases
- Under `docs/impl-guides/` the physical path equals the canonical one, so every existing fixture's argv is unchanged.
- A verification path that resolves to no committed file still refuses before any step, as today.
- The attempt binding stays: an attempt context naming a different verification still refuses `attempt context differs from dispatch`.

#### Test scenarios
- **Unit:** `launch_verify`'s `collect` argv under a `docs/plumbrule/` root carries `--verification docs/plumbrule/impl-guides/…`.
- **Integration:** the same `launch-verify` with an attempt context recorded by `prepare` passes `collect`; one with a context naming another report refuses.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: `close-round` retains each `--with-run` sibling in its own retain step

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_wave_driver` 564.0 s; the seconds figures are retained only to size the run.

#### Context

`close_round`'s `retain` step (`tools/wave_driver.py`) calls `retain_workflow_records(run_dir, workflow_dir)` for the main run only. `_close_round_step_rows` then plans per-sibling precommit steps that read each sibling's `records/`. In both of asystent-2's split waves, the sibling's precommit failed with `cannot read native evidence` until `retain <native-run>` was run by hand and close-round re-run. The handover's `## Sibling Workflow records` section (`sibling_retention`, `c50f4d00`) tells the operator to retain siblings after a close that already needed them. `DelegatedAndSiblingCloseTests.test_close_with_sibling_runs_unions_cards_honours_and_reclaims_both_runs` passes only because `add_sibling_run` pre-creates `records/`. `--workflow-dir` is already repeatable, and transcripts are matched by their generated prompt.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v22.md#CR-08` — From the repository root: `python3 -m unittest tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_close_round_retains_each_sibling_run_from_its_workflow_dir`. Its fixture must not pre-create the sibling's `records/`. The observable is the exit status.

Value at emission: Exit 1 (`AttributeError`, the test is absent at `09075ddc`); consumer step `precommit-attempt2-wave1-native-agent-3` reads `failed` (`R22/g2a/out/8-close-round-w1.txt`)

Re-run at the guide base `6abbd5cd` in a scratch clone: exit 1, `Ran 1 test`, `FAILED (errors=1)` (the test is absent).

#### What to do

1. In `close_round`'s `retain` step, after the main run, call `retain_workflow_records(records_root / sibling_id, workflow_dir)` for each `--with-run` sibling, so that one list of `--workflow-dir` directories serves every run. Keep the step's name, so `close_round_plan` stays unchanged.
2. Delete the handover's `## Sibling Workflow records` section and the `sibling_retention` text that builds it.
3. Add `DelegatedAndSiblingCloseTests.test_close_round_retains_each_sibling_run_from_its_workflow_dir`. Its sibling has no pre-created `records/`, its transcripts live in a second `--workflow-dir`, and it asserts that the sibling's precommit step succeeds and its `records/` is populated. Update `test_close_with_sibling_runs_unions_cards_honours_and_reclaims_both_runs`'s handover assertion to the section's absence.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_close_round_retains_each_sibling_run_from_its_workflow_dir` passes at the round's result commit and fails against the guide's code at `6abbd5cd` (sibling precommit `cannot read native evidence`).
- [ ] The close-round handover holds no `## Sibling Workflow records` section, and `test_close_with_sibling_runs_unions_cards_honours_and_reclaims_both_runs` asserts that.
- [ ] Every other `DelegatedAndSiblingCloseTests` and `CloseRoundTests` test passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-08`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- A close with no `--with-run` retains exactly as before.
- A sibling whose transcripts are in the same `--workflow-dir` as the main run's is retained from it.
- A sibling whose transcript is missing in every `--workflow-dir` fails the `retain` step and names the sibling, before any precommit.

#### Test scenarios
- **Unit:** the `retain` step over a main run and one sibling with two `--workflow-dir` values writes both runs' `records/`.
- **Integration:** `close-round 1 <run> --with-run <sibling> --workflow-dir A --workflow-dir B` closes with every precommit step ok and no handover retention section.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: `report-kit` lists the attempt's cards from the attempt context its run dirs name

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-09`
**Severity/Priority:** 💡 low
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_report_kit` 3.9 s; the seconds figures are retained only to size the run.

#### Context

`report_kit.generate` (`tools/report_kit.py`) lists every card heading of the guide as `card_ids`. The attempt's own selection is `repair-preflight`'s `attempted_cards`, which `prepare` records as `attempt_context` in every run's `launch-input.json`. report-kit already takes those run dirs and never reads the field. For asystent-2's I0b-1 attempt 2 the brief listed 15 cards against an attempted set of 14, and both the drafter and the signer had to exclude IMPL-166 by judgment. A drafter that followed the brief literally would have hit the attempted-set preflight refusal.

#### Reading at guide time

Source `Read how`, verbatim: In a clone of asystent-2 at `db10e97`, run `python3 tools/round_close.py report-kit` with the run dirs and collections recorded in `R22/g2a/RESULT.md` item 10. Then run `python3 R22/readings/kit_card_count.py <out>/drafter-brief.md` and read its whole line. proxy: list lines starting ``- ` `` inside the `## Card IDs` section; negative control: the attempt context's `attempted_cards` list → 14 entries, 0 of them IMPL-166

`docs/audits/pragmatic-review-report-v22.md#CR-09` — From the toolkit repository root: In a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `db10e97593d328cd56ade2a3a58bd02980f30beb`, run the measured tree's `tools/round_close.py report-kit` with the four run dirs and three collections `R22/g2a/RESULT.md` item 10 records, then `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/readings/kit_card_count.py <out>/drafter-brief.md` (SHA-256 `55fe86826c2b3ea8a6580c8d6b90d1f81eaa864c1ee1793d4067012fe3ea9476`) and read its whole line; it measures `tools/report_kit.py` `generate`.

Value at emission: `card ids: 15`, IMPL-166 listed once (`R22/g2a/out/10-report-kit-card-count.txt`)

The reading needs a consumer clone; it was not re-run at planning. `tools/report_kit.py` is byte-identical at the guide base.

#### What to do

1. In `generate`, read `attempt_context` from each run dir's `launch-input.json`. When the run dirs name exactly one attempt context, take `card_ids` from its `attempted_cards`. When they name different ones, refuse and name both. When none names one, keep the guide-heading list.
2. Add tests to `tests/test_report_kit.py` with one attempt context listing a strict subset of the guide's cards, and with two run dirs naming different contexts.
3. No new flag.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows report-kit over run dirs whose `launch-input.json` names one attempt context with two of a guide's three cards lists exactly those two under `## Card IDs` in both briefs; it fails against the guide's base `6abbd5cd` (three listed).
- [ ] A test shows run dirs naming two different attempt contexts make report-kit refuse and name both paths.
- [ ] `test_report_kit_cli_writes_both_briefs_hashes_and_route_scripts` (no attempt context) passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-09`'s reading at the round's result commit prints `card ids: 14` with IMPL-166 listed 0 times.

#### Edge cases
- A gated card with no writer that belongs to the attempt is listed (it is in `attempted_cards`), unlike a list derived from the run dirs' agent cards.
- Several run dirs naming the same attempt context are one context, not a disagreement.
- A first attempt without an attempt context lists every guide card, as today.

#### Test scenarios
- **Unit:** `generate` over a guide with `IMPL-1`..`IMPL-3` and an attempt context naming `IMPL-1`, `IMPL-3` writes `card_ids` for exactly `IMPL-1`, `IMPL-3`.
- **Integration:** `round_close.py report-kit` with two run dirs naming one context writes briefs whose `## Card IDs` lists that context's cards.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: The integrator admits a `no-test-owed` row beside real `test` rows

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-10`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Integrator receipt rows
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_workflow_codex_reports` 10.5 s, `tests.test_integrator_brief_rows` 13.6 s; the seconds figures are retained only to size the run.

#### Context

`_close_agent` (`tools/workflow_codex.py`) refuses `DELEGATED_REMEASUREMENT_REQUIRED: … lacks named tests/readings` when a card's integrator table holds a `no-test-owed` row beside `test` rows: the `no_test_owed_rows and (len(no_test_owed_rows) != 1 or (test_rows and not (corpus_sweep_required …)))` disjunct. The refusal blocks every later card in the workstream. It cost asystent-2's I0a close about 9 minutes and a resumed integrator→fix run. `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-21` asked only that a `no-test-owed` row stand in for the `test` row; the writer of `5a14299a` added the refusal on its own, and `e402e136` already had to carve it once. No test pins it.

#### Reading at guide time

Source `Read how`, verbatim: Copy `R22/g2b/out/11-probe-test_probe_g2b_both_rows.py` into `tests/test_probe_g2b_both_rows.py`, then run `python3 -m unittest tests.test_probe_g2b_both_rows`. The observable is the exit status, with its assertion `assertEqual(closed.refusals, [])`.

`docs/audits/pragmatic-review-report-v22.md#CR-10` — From the toolkit repository root: In a `git clone --shared` of the measured commit placed outside any temporary directory (A-03: `workflow_codex.durable` refuses `/private/tmp`), copy `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g2b/out/11-probe-test_probe_g2b_both_rows.py` (SHA-256 `098d737b3ee8ca2fad32c469280ab7a331efcd562b112a6015562702b5698cc2`) to `tests/test_probe_g2b_both_rows.py`, run `python3 -m unittest tests.test_probe_g2b_both_rows` and read its exit status; it drives `tools/workflow_codex.py` `close_receipts`.

Value at emission: Exit 1 at `09075ddc` (`R22/g2b/out/11-probe-before.txt`)

Re-run at the guide base `6abbd5cd` in such a clone under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/`: exit 1, `FAILED (failures=1)`, `AssertionError` listing the `IMPL-8` refusal. A clone under `/private/tmp` errors with `DELEGATED_RUN_NOT_DURABLE` instead, which is not this observable.

#### What to do

1. In `_close_agent`, delete the disjunct that refuses a `no-test-owed` row beside `test` rows (a 14-line subtraction). Keep every other refusal unchanged: a card with neither a `test` nor a `no-test-owed` row, one with no `reading` row, and an empty cell.
2. Follow the pattern in: `R22/g2b/out/11-scratch-diff.txt` (SHA-256 `601a4f633babc3f6be11219f9379b13a027289007664f727f107db55e3da6dab`).
3. Add to `tests/test_workflow_codex_reports.py` (`DelegatedCardAdmissionTests`) a test that asserts what the probe asserts: a card with `test`, `no-test-owed` and `reading` rows is admitted with `refusals == []`, and the next card of the workstream is admitted too.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `DelegatedCardAdmissionTests` test shows `close_receipts` admits a card whose integrator rows are `test`, `no-test-owed` and `reading`, with `refusals == []`; it fails against the guide's base `6abbd5cd` with `DELEGATED_REMEASUREMENT_REQUIRED: … lacks named tests/readings`.
- [ ] Tests show a card with no `test` or `no-test-owed` row, and one with no `reading` row, are still refused.
- [ ] `tests.test_workflow_codex_reports` and `tests.test_integrator_brief_rows` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-10`'s reading at the round's result commit exits 0.

#### Edge cases
- The corpus-sweep `no-test-owed` row (`e402e136`) is still admitted.
- Two `no-test-owed` rows with no `test` row are judged as today.
- An empty cell is still refused.

#### Test scenarios
- **Unit:** `close_receipts` over an integrator table with rows `test`, `no-test-owed`, `reading` for `IMPL-8` and a passing `IMPL-9` returns no refusal for either card.
- **Integration:** `wave_driver.py close` over a delegated run whose integrator table carries the same rows admits the workstream's later cards.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: A repair writer's brief names the measurement-repair supplement its card is corrected by

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-11`
**Severity/Priority:** 💡 low
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_wave_driver` 564.0 s, `tests.test_codex_wave` 170.3 s; the seconds figures are retained only to size the run.

#### Context

`render_brief` (`tools/wave_driver.py`) renders `## Repair feedback` from `verification` only. `prepare` passes `measurement_repairs` only to `round_evidence.repair_guide_text`, which projects just the reader path into the agent's Files line. The IMPL-168 writer brief at asystent-2 (`e4eb4b0f…`) names the supplement 0 times. The writer found it by listing `impl-guides/` and read both the superseded `-1530` file and the `-1600` one. `references/measurement-corrections.md` tells the orchestrator to "Include the full IV recommendation … in that owner's task", but a generated brief must never be hand-edited, so only the renderer can carry it. `validate_writer_call` re-renders the brief from the same inputs; its callers are `tools/round_evidence.py` `declare` and `tools/codex_wave.py`.

#### Reading at guide time

Source `Read how`, verbatim: Render the brief with `python3 tools/wave_driver.py prepare … --verification <feedback> --measurement-repairs <supplement>`, then run `grep -c '<supplement basename>' <brief>`. proxy: substring of the supplement path in the brief; negative control: the verification report basename `verify-report-20261026-1257.md` in the same brief → 1

`docs/audits/pragmatic-review-report-v22.md#CR-11` — From the toolkit repository root: In a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `fc914ba9a14bcae98061c60002e9bb6dc73f1fe8`, render IMPL-168's writer brief with the measured tree's `tools/wave_driver.py prepare` over the I0b-1 guide, `--verification` the `-1257` verification report and `--measurement-repairs` the `-1600` supplement (as `R22/g2b/RESULT.md` item 12 records), then count lines naming the supplement basename `measurement-repair-20261026-1600` in that brief with `grep -c`; negative control `grep -c 'verify-report-20261026-1257.md'` on the same brief → 1.

Value at emission: `0` in brief `e4eb4b0f…` (`R22/g2b/out/12-brief-counts.txt`)

The reading needs a consumer clone; it was not re-run at planning. `render_brief` is byte-identical at the guide base.

#### What to do

1. Pass the supplement path to `render_brief` beside `verification`. For each correction whose card is in this agent, append one sentence to `## Repair feedback` naming the supplement path, its SHA-256 and its `reader_scope` verbatim. The sentence states that the supplement admits editing that reader only within that scope. The adopted reading is already the IV Recommendation in the verification report the brief names, so do not quote it again.
2. Thread `measurement_repairs` through `validate_writer_call` and its two callers, `tools/round_evidence.py` `declare` and `tools/codex_wave.py`, so the re-rendered brief matches byte for byte.
3. A brief with no supplement, or for an agent none of whose cards a correction names, stays byte-identical to today's.
4. Add tests to `tests/test_wave_driver.py` beside the existing `## Repair feedback` cases.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tools/round_evidence.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows a repair brief rendered with a supplement whose correction names the agent's card carries, under `## Repair feedback`, exactly one line naming the supplement path, its SHA-256 and its reader scope; it fails against the guide's base `6abbd5cd` (0 lines).
- [ ] A test shows a brief rendered without a supplement, and one for an agent the supplement does not name, are byte-identical to the base rendering.
- [ ] A test shows `validate_writer_call` accepts the brief when re-rendered with the same supplement, and refuses it when re-rendered with a different supplement digest.
- [ ] `tests.test_wave_driver` repair-feedback cases and `tests.test_codex_wave` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-11`'s reading at the round's result commit counts `1` line naming the supplement basename, with its negative control still `1`.

#### Edge cases
- A brief with no supplement is byte-identical to the base, so every committed dispatch digest still validates.
- The supplement's text is not copied into the brief; only its path, digest and reader scope are.
- Two corrections for two cards of one agent give two sentences, one per correction.

#### Test scenarios
- **Unit:** `render_brief(..., verification=V, measurement_repairs=S)` for an agent owning the corrected card contains `S`'s path and SHA-256 once under `## Repair feedback`.
- **Integration:** `prepare --verification V --measurement-repairs S` then `round_evidence.py declare` validates the dispatched brief.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: The supplement route names the heading its parser reads

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-12`
**Severity/Priority:** 💡 low
**Workstream:** H — Review and repair references
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_skill_behaviour` 23.5 s; the seconds figures are retained only to size the run.

#### Context

`round_evidence.repair_measurement_corrections` parses a supplement only under `## Repair measurement corrections`. `references/measurement-corrections.md` `## Create a correction during dirty-card repair` never names that heading ("Keep the supplement limited to this table and its exact guide/feedback explanation"). The tool reads committed bytes only, so each malformed supplement stays in history for good: asystent-2 kept a permanent superseded file (`296f9ac` → `d8c1b4f`), and that file then became item 12's second discovery candidate. The file is on the delivery family's mandatory path (one-liner `[(25153, 'delivery')]`), so the context figures move and the integration owner re-records them.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v22.md#CR-12` — From the repository root: ``grep -c '`## Repair measurement corrections`' references/measurement-corrections.md``. proxy: the backticked heading string; negative control: ``grep -c '`## Repair measurement verification`'`` on the same file → 2

Value at emission: `0` at `09075ddc` (`R22/g2b/out/13-reference-heading-reading.txt`)

Re-run at the guide base `6abbd5cd`: `0` (grep exit 1), and the negative control `2`.

#### What to do

1. In `references/measurement-corrections.md`, extend "Keep the supplement limited to this table and its exact guide/feedback explanation" so it also says the table sits under the exact heading `## Repair measurement corrections` (about 60 B).
2. Change no other sentence. The "commit it before launch" instruction already covers an uncommitted supplement.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/measurement-corrections.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reference grows by at most 80 B (`wc -c references/measurement-corrections.md` at the guide base and at the round's result commit).
- [ ] `tests.test_measurement_corrections` passes at the round's result commit.
- [ ] `tests.test_skill_behaviour` passes at the round's result commit after the integration owner's two-pass context re-record.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-12`'s reading, run from the toolkit repository root at the round's result commit, prints `1`, and its negative control still prints `2`.

#### Edge cases
- The parser's heading string is unchanged; the reference names it, the parser does not move.
- Not testable as a parser change, and why: the card changes no code; the reading is the reference text itself.

#### Test scenarios
- **Unit:** not testable beyond the reading, and why: the subject is one sentence of a reference, read exactly by the card's `grep -c`.
- **Integration:** `tests.test_skill_behaviour`'s context budget, after the integration re-record, accepts the delivery family's new maximum.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: `close-round --final` and `codex_wave.py close --final` take a declared `--gate-overlay`

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-13`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_wave_driver` 564.0 s, `tests.test_codex_wave` 170.3 s; the seconds figures are retained only to size the run.

#### Context

`close-round --final --gate-command` (`tools/wave_driver.py`) runs the target gate in a `git clone --shared` with no consumer environment. `target_gate_arguments` also hard-codes `--python python3`. All three recorded final closes on asystent-2 (`9592ecd`, `db10e97`, `b0cb45c`) failed 5 of 7 stages for environment reasons only: `ruff`, `mypy` and `coverage` were not importable, because the consumer's `check.sh` uses `.venv/bin/python3` only when it exists and `.venv/` is git-ignored. Each time the readings step never ran, and the operator re-ran the gate by hand with a venv (7/7 at `db10e97` in 4.5 min). The same shape exists in `tools/codex_wave.py` `close --final --gate-command`. On a toy repository a symlink alone fails the clean-checkout check, while a symlink plus a clone-local `.git/info/exclude` entry passes it (`R22/g2b/out/14-toy-*.txt`).

#### Reading at guide time

Source `Read how`, verbatim: Read `python3 -c "import json;print(json.load(open('E/i0b1/attempt2/runs/attempt2-wave3-codex/close-round/target-gate.record.json'))['last_line'])"`, and the same field after a close-round `--final --gate-command ./check.sh --gate-overlay .venv` at asystent-2 `db10e97`. It is the exact whole line.

`docs/audits/pragmatic-review-report-v22.md#CR-13` — From the toolkit repository root: In a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `db10e97593d328cd56ade2a3a58bd02980f30beb` with a `.venv` built at its root (A-04), run the measured tree's `tools/wave_driver.py close-round <wave> <run> --final --gate-command ./check.sh --gate-overlay .venv` and read `last_line` of the run's `close-round/target-gate.record.json`; the recorded baseline is `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/asystent-beta-path-20261023/i0b1/attempt2/runs/attempt2-wave3-codex/close-round/target-gate.record.json`.

Value at emission: `RESULT: FAIL — 5 of 7 stages failed: format, lint, type, test, coverage`

The reading needs a consumer clone with a built `.venv` and a 4.5-minute gate; it was not re-run at planning. `close_round`'s clone and target-gate steps are byte-identical at the guide base.

#### What to do

1. Add a repeatable `--gate-overlay <path>` to `close-round` and its twin in `codex_wave.py close --final`. In the `clone` step, for each overlay, symlink `<root>/<path>` into the clone at the same relative path and append `/<path>` to the clone's own `.git/info/exclude`, so the gate's clean-checkout checks hold.
2. Refuse, before the clone, an overlay path that is absolute, contains `..`, is tracked in the root, or does not exist in the root.
3. Record the overlays in the close-round record.
4. Leave `target_gate_arguments`' `--python` unchanged: the overlay is the measured fix.
5. Add tests to `tests/test_wave_driver.py` (`CloseRoundTests`) and `tests/test_codex_wave.py` (`CodexWaveCloseTests`).

Follow the pattern in: `R22/g2b/RESULT.md` item 14 (toy measurements `R22/g2b/out/14-toy-link-exclude.txt`, `R22/g2b/out/14-toy-link-slash.txt`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `CloseRoundTests` test shows `close-round --final --gate-command <gate> --gate-overlay .venv`, over a root whose ignored `.venv/` (pattern `.venv/`) the gate needs, runs the gate to exit 0 and passes the clean-checkout check; the same close without the flag fails the gate; the first case fails against the guide's base `6abbd5cd` (unknown option).
- [ ] A test shows an absolute, `..`, tracked or missing overlay path is refused before the clone step runs.
- [ ] A `CodexWaveCloseTests` test shows `codex_wave.py close --final --gate-overlay .venv` passes the same gate.
- [ ] A close without `--gate-overlay` runs the same steps with the same argv as at the guide base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-13`'s reading at the round's result commit reads `last_line` exactly `RESULT: PASS — 7 of 7 stages passed`.

#### Edge cases
- Only the declared paths are linked: no other ignored directory reaches the clone.
- The overlay's exclude line lives in the clone's `.git/info/exclude`, never in the root's.
- A gate that writes into the overlay still fails the clean check only if it changes a tracked or unexcluded path.

#### Test scenarios
- **Unit:** the `clone` step with `--gate-overlay .venv` leaves `<clone>/.venv` a symlink to `<root>/.venv` and `<clone>/.git/info/exclude` ending with `/.venv`.
- **Integration:** a fixture gate script that imports a module only `.venv` provides passes under the overlay and fails without it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: One shared predicate resolves Python tests outside `tests/`, and Node `.ts` tests

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-14`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Probe test inventory
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_probe_runner` 43.3 s, `tests.test_scratch_workspace_contract` 132.0 s, `tests.test_managed_probe_entrypoint_contract` 144.0 s; the seconds figures are retained only to size the run.

#### Context

Three copies of one `tests/`-only `.py` condition decide which Python tests a probe may predict:
- `tools/probe_runner.py` `python_test_inventory` walks `root / "tests"` only.
- `tools/probe_runner.py` `_virtual_inventory` checks `relative.parts[0] == "tests" and suffix == ".py"`.
- `references/scratch_workspace.py` `_virtual_probe_files` repeats that condition.

Separately, `NODE_TEST_SUFFIXES` holds `.js`, `.cjs` and `.mjs` only.

asystent-2's trial kit keeps its tests outside `tests/` and has Node `.test.ts` files, so all 42 sampled probes of the I0b-1 verifier were refused `predicted-test-unknown` before allocation. That covered 6 cards, and `impl-verify` makes that sample mandatory. The Node half was generalised in `2d789f7a`; the Python half never was. Node 26 on this host collects `*.test.ts` by default.

#### Reading at guide time

Source `Read how`, verbatim: `python3 R22/g2b/out/15-virtual_check.py <toolkit root> <asystent-2 clone> fc914ba9a14bcae98061c60002e9bb6dc73f1fe8 R22/g2b/out/15-specs/impl-165-a.json R22/g2b/out/15-specs/impl-168-a.json R22/g2b/out/15-specs/impl-166-a.json R22/g2b/out/15-specs/impl-163-a.json R22/g2b/out/15-specs/control-typo.json` prints one count per spec. proxy: counts `predicted-test-unknown` in the validator's returned reasons; negative control: `control-typo.json` (prediction `test_does_not_exist_xyz`) → 1 refusal with the prototype change

`docs/audits/pragmatic-review-report-v22.md#CR-14` — From the toolkit repository root: With `A` a `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `fc914ba9a14bcae98061c60002e9bb6dc73f1fe8`, run `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g2b/out/15-virtual_check.py . "$A" fc914ba9a14bcae98061c60002e9bb6dc73f1fe8` followed by the five spec paths the source cell names under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g2b/out/15-specs/` (script SHA-256 `9e8351342a2f1b6319fd9c8a471bed1fdc5917dbc6b8ba984e92edafba5b0ee4`) and read the `predicted-test-unknown` count per spec; it measures `tools/probe_runner.py` and `references/scratch_workspace.py`.

Value at emission: `5/6/2/6` at `09075ddc` (`R22/g2b/out/15-virtual-before.txt`)

The reading needs a consumer clone; it was not re-run at planning. `tools/probe_runner.py` and `references/scratch_workspace.py` are byte-identical at the guide base.

#### What to do

1. In `tools/probe_runner.py`, define one `is_python_test_path(relative)` predicate. It is true for a `.py` file under `tests/`, or for a `test*.py` file anywhere (the default pattern of `unittest discover`).
2. Use it in `python_test_inventory`, sharing the existing pruned `os.walk` of `node_test_files`, and in `_virtual_inventory`.
3. Inject it into `references/scratch_workspace.py` `_virtual_probe_files` beside `is_node_test_path`.
4. Add `.ts`, `.cts` and `.mts` to `NODE_TEST_SUFFIXES`.
5. Remove the three old copies of the condition.
6. Follow the pattern in: `R22/g2b/out/15-scratch-diff.txt` (+20/−8; SHA-256 `d0c570a329d5339a7b9c6fb5b75b0742e4a4c01593dce0107cde028d5f6f3c63`).
7. In `NodeTestInventoryTests.test_discovery_follows_the_runner_patterns_and_prunes_vendored_trees`, flip its `"a.test.ts": False` row to `True`, which is the measured intent. Add tests for a Python test outside `tests/`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/probe_runner.py`, `references/scratch_workspace.py`, `tests/test_probe_runner.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `python_test_inventory` resolves `test_x` in `trial/part/test_mod.py` and `_virtual_inventory` admits that path; both fail against the guide's base `6abbd5cd`.
- [ ] A test shows a prediction naming no declared test (`test_does_not_exist_xyz`) is still refused `predicted-test-unknown`.
- [ ] `NodeTestInventoryTests` passes with `"a.test.ts": True`; a `.mts` and a `.cts` test file are collected.
- [ ] `ScratchWorkspaceContractTests.test_virtual_preflight_materializes_installed_runner_node_test_paths` and a new `ScratchWorkspaceContractTests` test for a Python test outside `tests/` pass.
- [ ] `tests.test_probe_runner` and `tests.test_managed_probe_entrypoint_contract` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-14`'s reading at the round's result commit prints `predicted-test-unknown` counts `0/0/0/0` for the four verifier specs and `1` for `control-typo.json`.

#### Edge cases
- Vendored trees the Node walk already prunes stay pruned for Python too.
- A `helpers.py` outside `tests/` that is not `test*.py` is not a test path.
- Widening is additive: every path resolved at the base still resolves.

#### Test scenarios
- **Unit:** `is_python_test_path("trial/i0b1/part/test_mod.py")` and `is_python_test_path("tests/helpers.py")` are true; `is_python_test_path("trial/helpers.py")` is false.
- **Integration:** `probe_runner.py --spec <spec naming test_x in trial/part/test_mod.py> --root <fixture> --validate-only` exits 0; the same with `test_does_not_exist_xyz` exits 1 with `predicted-test-unknown`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: Review area 9 routes drifted orienting prose to removal

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-15`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — Review and repair references
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_skill_behaviour` 23.5 s, `tests.test_tests_review_contract` 1.6 s; the seconds figures are retained only to size the run.

#### Context

In szallasappsource, `code-review-report-v2.md` findings 36 and 39 recommended generalising an anti-drift test. That became `app/test/docs_anchor_drift_test.dart`: 1,299 lines and 30 tests, 7.3 to 24.4 s per run. 8 of its 13 commits are `docs:` commits that had to edit the test. `references/review-areas.md` `### 9. Readability, Modularity & Maintainability` routes no removal for drifted orienting prose. `impl-verify` already admits a documentation-only card with a recorded zero, but nothing routes a prose finding there. The toolkit's own prose readers stay (`## Priced and kept`): its Markdown is its executed product. The file is on the review family's mandatory path (one-liner `[(21548, 'review')]`), so the integration owner re-records the context figures.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 R22/g3/out/16-area9-reading.py references/review-areas.md`. It prints `area 9 routes volatile prose to removal: {bool}`. proxy: a bullet starting `- **Orienting documents` containing `remov` inside the area-9 section; negative control: the same bullet placed under area 18 (`R22/g3/out/16-controls/negative-area18.md`) → `False`

`docs/audits/pragmatic-review-report-v22.md#CR-15` — From the toolkit repository root: `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g3/out/16-area9-reading.py references/review-areas.md` — the source cell with `R22` expanded; script SHA-256 `f9ea025f35cdcdf8e033d68c346a76633a8e83f8093acb99137e6e893ce6ecc1`.

Value at emission: `area 9 routes volatile prose to removal: False` (`R22/g3/out/16-reading.txt`)

Re-run at the guide base `6abbd5cd`: `area 9 routes volatile prose to removal: False`.

#### What to do

1. Add one bullet (about 347 B) to `references/review-areas.md` `### 9. Readability, Modularity & Maintainability`, starting `- **Orienting documents (CLAUDE.md, README, docs/):**`. Its content follows `R22/g3/RESULT.md` item 16:
   - a line anchor, count, file size or duplicated passage that disagrees with the tree is a finding whose recommendation removes that content (name the symbol, drop the number);
   - a test that reads repository Markdown is recommended only to bind a contract or safety table to code or configuration.
2. Change nothing else in the file. Area headings, their numbering and the cluster split stay as they are.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/review-areas.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reference grows by at most 400 B (`wc -c references/review-areas.md` at the guide base and at the round's result commit), and its area count is unchanged (`tests.test_skill_behaviour` area-inventory tests).
- [ ] `tests.test_tests_review_contract` and `tests.test_lifecycle_gate_dispatch` pass at the round's result commit.
- [ ] `tests.test_skill_behaviour` passes at the round's result commit after the integration owner's two-pass context re-record.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-15`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `area 9 routes volatile prose to removal: True`, and its negative control still prints `False`.

#### Edge cases
- A Markdown-reading test that binds a contract or safety table to code stays recommendable (the bullet keeps it).
- The bullet sits inside area 9, not area 18 (the negative control).
- Not testable as code, and why: the subject is review guidance; the card's reading reads the bullet's place and verb.

#### Test scenarios
- **Unit:** not testable beyond the reading, and why: one guidance bullet, read by the card's script.
- **Integration:** `tests.test_skill_behaviour`'s review family budget, after the integration re-record, accepts the new maximum.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-16: Each test module runs under its own `TMPDIR`, removed when the module exits

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-16`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Per-module temporary directory
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_concurrent_test_run` 4.7 s; the seconds figures are retained only to size the run.

#### Context

`child_environment` (`tools/concurrent_test_run.py`) hands every test module the caller's `TMPDIR`. `tools/protected_workspace.py` `ProtectedWorkspace` creates `mkdtemp(prefix="protected-verifier-")` and never removes it when it has no evidence dir. Between 8 and 26 October the host's `TMPDIR` accumulated 20,191 `protected-verifier-*` directories (737 MiB), plus 79 `plumbrule-suite-*` and 952 `tmp*` leftovers. One module run through the published runner under an isolated `TMPDIR` leaves 17. A per-module `TMPDIR` that the runner removes covers all three leaks at one site. Fixtures that bind sockets already use short relative names from a `chdir`-ed directory (`references/scratch_workspace.py`'s `sun_path` note: `tempfile.gettempdir()` is 56 B there, 48 B on this host at planning). The operator steps the source names (`close` and `prune` of finished evidence runs, `git worktree prune`) are not code and are not this card's.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root, with `T` a new empty directory: `TMPDIR=$T python3 tools/concurrent_test_run.py --module tests.test_protected_codex_flow --timing-log ''`, then `python3 R22/readings/tmp_leftovers.py $T`. It is an exact count line.

`docs/audits/pragmatic-review-report-v22.md#CR-16` — From the toolkit repository root: `T=$(mktemp -d) && TMPDIR="$T" python3 tools/concurrent_test_run.py --module tests.test_protected_codex_flow --timing-log '' >/dev/null && python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/readings/tmp_leftovers.py "$T"; rm -rf "$T"` — the source cell with `T` created and removed and `R22` expanded; script SHA-256 `8c995648ecf55deee44f313cb0b8763dd99e8ec9bfea10d82182e1538f22478f`.

Value at emission: `protected-verifier dirs: 17` (`R22/readings/18-leftovers.txt`; runner exit 0, `R22/readings/18-runner.out`)

Re-run at the guide base `6abbd5cd` in a scratch clone: runner exit 0, `protected-verifier dirs: 17`.

#### What to do

1. In `child_environment`, set `TMPDIR` for each module to a directory created with `tempfile.mkdtemp(prefix="pm-")`, one level directly under the runner's own `TMPDIR`. Keep the existing `COVERAGE_FILE` shard selection and the `GATE_SCOPE_ENVIRONMENT` pop.
2. In the runner, remove that directory (`shutil.rmtree(..., ignore_errors=True)`) after the child exits, whether it passed, failed, timed out or was signalled.
3. Leave `tools/protected_workspace.py` unchanged; the per-module directory removes what it leaves.
4. Add tests to `tests/test_concurrent_test_run.py` (`ChildContractTests` and `RunTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none
- Named by the source's Location cell and changed by no step: `tools/protected_workspace.py` (its `mkdtemp` lands inside the per-module directory the runner removes)

#### Definition of Done
- [ ] A test shows two modules' children receive two different `TMPDIR` values, each a direct child of the runner's `TMPDIR`, and that both directories are gone after the run, including for a module that fails and one that times out; it fails against the guide's base `6abbd5cd` (the caller's `TMPDIR` is inherited).
- [ ] The per-module directory adds at most 12 bytes (`/pm-` plus 8 random characters) to any path a module derives from `tempfile.gettempdir()`, so the bytes the kernel is handed for a socket a fixture binds by its short relative name from a `chdir`-ed directory are unchanged against `sun_path` (104 bytes); a test asserts `len(child TMPDIR) - len(runner TMPDIR) <= 12`.
- [ ] `test_the_whole_tree_run_never_inherits_a_gate_scope_selector` passes unchanged, and `COVERAGE_FILE` still names the module's own shard.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run, run through this runner, and the quality gates pass at the round's result commit (this answers whether any module shares a `TMPDIR`-rooted resource across modules).
- [ ] Production effect: `CR-16`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `protected-verifier dirs: 0`.

#### Edge cases
- A module that leaves files under its `TMPDIR` leaves nothing in the runner's `TMPDIR` after the run.
- The host gate lock is unaffected: a suite run outside a real gate already takes its own per-process lock directory, and a real holder's token is inherited through the environment, not `TMPDIR`.
- Removal never follows a symlink out of the per-module directory (`shutil.rmtree` on the directory itself).

#### Test scenarios
- **Unit:** `child_environment(root, "tests.test_a")["TMPDIR"]` is a new directory whose parent is the runner's `TMPDIR`; a second module's value differs.
- **Integration:** a runner run over a fixture module that creates `TMPDIR/leak` leaves no `leak` and no `pm-*` directory behind.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-17: `reader_adjudications.SOURCE_ID` admits `PROD`, and one census keeps every finding-prefix list equal to the guard's

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-17`
**Severity/Priority:** ❌ crit.
**Workstream:** E — Finding-prefix census
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_reader_adjudications` 4.1 s; the seconds figures are retained only to size the run.

#### Context

`references/review-cycle-phase-contract.py` `LIFECYCLE_ID` lacked `PROD`, the class product-review emits, so `package-preflight` and `ledger-init` refused any consumer with an open `PROD-nn`. That half landed as `0b2a44c0` with a `package-preflight` regression. `tools/reader_adjudications.py` `SOURCE_ID` (`\b(?:OP|CR|LCR|PR|UX|CONV|LEG|VAULT|EFF)-\d+\b`, used on the `allow_legacy` path) still lacks `PROD`. It also lacks `IV`, which is plausibly deliberate because IV is the adjudication's own column, though nothing records it. Hand copies drift: `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-02` budgeted "one alternation" and missed two copies. Importing `finding_guard` into the dependency-free contract was rejected, because it would pull `markdown_it` and a 4,000-line module into a file three tools load by path.

#### Reading at guide time

Source `Read how`, verbatim: `python3 R22/g4a/out/scripts/repro20.py <toolkit root>`, then read the `exit` field of the row labelled `valid PROD`. proxy: the row selected by its case label; negative control: the `bad fragment unknown class` row → `exit 1`

`docs/audits/pragmatic-review-report-v22.md#CR-17` — From the toolkit repository root: `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g4a/out/scripts/repro20.py .` — the source cell with `R22` expanded and `.` as the toolkit root; script SHA-256 `4e265ef3daa5656172b2dadf0cef8c1b3ae86d3fc4e81bb13134865fe3190ec2`. It runs the measured tree's `tools/round_close.py package-preflight` once per identity case.

`docs/audits/pragmatic-review-report-v22.md#CR-17` — From the toolkit repository root: `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g4a/out/scripts/census20.py .` — the census reading of the same source block (`R22/g4a/RESULT.md` item 20; SHA-256 `72a61b64d97ea0e9942bf1e7d507b64ddb7a6acb41cb71f454c239f92a981148`): every hard-coded finding-prefix alternation holding `CR` in `tools/*.py` and `references/*.py`, compared with `references/finding_guard.py` `FINDING_TOKEN`; it reads `tools/reader_adjudications.py` `SOURCE_ID`. Exit status and the whole last line.

Value at emission: `valid PROD` row `exit 1` (`R22/g4a/out/20-repro-identity-HEAD.txt`)

Re-run at the guide base `6abbd5cd` (after `0b2a44c0`): the `valid PROD` row reads `exit 0`, and the `bad fragment unknown class` row `exit 1`. The census exits 1, its only `DIFF` row is `tools/reader_adjudications.py:18 missing=['IV', 'PROD'] extra=[]`, and its last line is `disagreeing copies: 1`.

#### What to do

1. Add `PROD` to `tools/reader_adjudications.py` `SOURCE_ID`, before `PR`, so a `PROD-nn` is one whole token. Leave `IV` out.
2. Add the new module `tests/test_finding_prefix_census.py`, which imports no tool module at module scope. Its one census test reads, with `ast`, every string constant in `tools/*.py` and `references/*.py` that holds a `(?:A|B|…)` alternation of four or more upper-case prefixes including `CR`. It asserts that each one's set (ignoring `IMPL`) equals `references/finding_guard.py` `FINDING_TOKEN`'s set, also read with `ast`.
3. The test names the one deliberate exclusion in a literal mapping, `tools/reader_adjudications.py` `SOURCE_ID` → `{"IV"}`, with its reason (IV is the adjudication's own column). An unlisted difference, or a listed one that no longer differs, fails the test and names the file, line and missing or extra prefixes.
4. Follow the pattern in: `census20.py` above (the reading).
5. Leave `references/review-cycle-phase-contract.py` unchanged: its half landed in `0b2a44c0`, and a wave-2 card owns the file.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/reader_adjudications.py`
- New files: `tests/test_finding_prefix_census.py`
- Dependencies: none
- Named by the source's Location cell and changed by no step: `references/review-cycle-phase-contract.py` (`LIFECYCLE_ID` gained `PROD` in `0b2a44c0`; IMPL-3 owns the file in wave 2 and does not touch `LIFECYCLE_ID`)

#### Definition of Done
- [ ] `tests.test_finding_prefix_census` passes at the round's result commit and fails against the guide's base `6abbd5cd`, naming `tools/reader_adjudications.py` and `PROD`.
- [ ] The census test fails, naming the file and prefix, when `PROD` is removed from `references/review-cycle-phase-contract.py` `LIFECYCLE_ID` in a scratch copy, and when the `IV` exclusion entry is removed from its mapping.
- [ ] `tests.test_reader_adjudications` and `tests.test_round_close.RoundCloseReplayTests` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-17`'s reading at the round's result commit reads the `valid PROD` row `exit 0` and the `bad fragment unknown class` row `exit 1`, and the census reading exits 0 with the last line `disagreeing copies: 0`.

#### Edge cases
- `PR-nn` refs stay admitted by both lists (`PR` is never removed).
- A `PRODX-11` or lowercase `prod-11` is still refused by the phase contract (the `bad fragment` rows).
- An alternation without `CR` (for example a reading-lead regex) is outside the census.

#### Test scenarios
- **Unit:** the census over the result tree finds every list equal to `FINDING_TOKEN`'s set except `SOURCE_ID`, whose only difference is `{"IV"}`.
- **Integration:** `read_reader_adjudications(..., allow_legacy=True)` over an immutable report whose observable names `docs/audits/product-review-report-v1.md#PROD-11` binds that source; at the base the `PROD-11` token is not read.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-18: One generalised reading lead, the template's absent-row sentence read as manual, and a separate `unrecognised` remedy

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-19`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Outcome, close and launch routes
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_runtime_execution_contract` 148.0 s, `tests.test_wave_driver` 564.0 s; the seconds figures are retained only to size the run.

#### Context

`READING_LEAD` (`tools/wave_driver.py`) is the one production reader of a card's `#### Reading at guide time`, used by `guide_readings` and `final_readings`. It does not match `**Read how:**`. The staged gate's `cut_reading_cards` (`tests/test_runtime_execution_contract.py`) merges a genuinely shlex-cut command with "no recognised lead" under one remedy, "fence the command with a backtick run longer…".

The cost:
- Discweave's guide had 13 manual observations in 12 cards refused with an impossible remedy.
- 154 `- **Read how:**` lines in 12 of the toolkit's own committed guides are unread.
- Across the corpus, about 98% of what the "cut" message names is not cut (863 flagged, 12 genuinely cut).
- The template's own sentence `source carries no expected-effect row` is refused too.
- `READING_LEAD` was widened five times in 13 days, once per format.

#### Reading at guide time

Source `Read how`, verbatim: `python3 R22/g4a/out/scripts/repro22.py <toolkit root> <out dir>`, then read the `guide_readings:` column of row IMPL-1. It is an exact structural cell.

`docs/audits/pragmatic-review-report-v22.md#CR-19` — From the toolkit repository root: `python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g4a/out/scripts/repro22.py . "$(mktemp -d)/guide.md"` — the source cell with `R22` expanded, `.` as the toolkit root and the fixture guide written to a fresh temporary path; script SHA-256 `3e670cbde4a1328ab88d02106e24f058f7789305a6e998fdf9d6ec570421944b`. It runs the measured tree's `tools.wave_driver.guide_readings` and the gate's `cut_reading_cards` from `tests.test_runtime_execution_contract` over a nine-card fixture.

Value at emission: `guide_readings: NONE`; the staged gate names IMPL-1, 3, 5, 6 and 9 "cut guide-time command" (`R22/g4a/out/22-repro-readers-HEAD.txt`, `R22/g4a/out/22-staged-gate-HEAD.txt`)

Re-run at the guide base `6abbd5cd` in a scratch clone: row IMPL-1 `guide_readings: NONE`, with the gate flagging IMPL-1, 3, 5, 6 and 9, which is the same as at emission.

#### What to do

1. In `tools/wave_driver.py`, replace `READING_LEAD`'s separate `Read how:` and `- **Read how (verbatim):**` alternatives with one lead. It takes an optional `-`/`*`/`+` bullet, an optional `**`, `Read how`, an optional ` (verbatim)`, `:`, and an optional closing `**`. The `` `ref` — From the … root`` and `` `ref` — Read how:`` forms stay.
2. In `guide_readings`, read a line that is exactly the template's `source carries no expected-effect row` as a manual (absent) reading.
3. In `tests/test_runtime_execution_contract.py`, split `cut_reading_cards`' verdict into `cut`, which keeps the backtick remedy, and `unrecognised`. The `unrecognised` message names the accepted leads and the exact absent sentence. Make `CutGuideReadingTests.test_staged_new_guides_refuse_cut_readings` print the kind-specific remedy.
4. Command validation is unchanged. A genuinely cut command is still refused as `cut`, and a manual reading that opens with a code span stays a command (the known residual the source names).
5. Follow the pattern in: `R22/g4a/out/22-fix.diff` (SHA-256 `405880a7704a5284e20a454e554855f4022f8beb468358b36dec110f2fe6fe47`).
6. Add tests to `tests/test_wave_driver.py` (`ReadingAndArtifactTests`) and `tests/test_runtime_execution_contract.py` (`CutGuideReadingTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `guide_readings` reads a `**Read how:** Independent reviewer reads …` line as a manual reading, a `**Read how:** `cmd`` line as the command `cmd`, a bare `- Read how:` line and the exact `source carries no expected-effect row` line; each fails against the guide's base `6abbd5cd`.
- [ ] A test shows the staged gate names a genuinely cut command with the `cut` remedy and a reading block with no recognised lead with the `unrecognised` remedy, and that the template's absent sentence is not named.
- [ ] Every existing `guide_readings`, `final_readings`, `ReadingAndArtifactTests` and `CutGuideReadingTests` test passes; `tests.test_wave_driver_routes` and `tests.test_codex_wave`'s reading tests pass unchanged.
- [ ] Over the committed guide corpus, no reading the base reads is lost or reclassified; the implementation report records the counts `R22/g4a/out/scripts/corpus22.py` prints at the result commit beside its `R22/g4a/out/22-corpus-diff.txt` baseline.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-19`'s reading at the round's result commit prints row IMPL-1 `guide_readings: manual`, flags only IMPL-5 as cut, and the staged `CutGuideReadingTests.test_staged_new_guides_refuse_cut_readings` over that fixture names only IMPL-5, with the backtick remedy (`R22/g4a/out/22-staged-gate-FIXED.txt`).

#### Edge cases
- A genuinely cut command (fixture IMPL-5) is still refused, with the backtick remedy.
- A manual reading that opens with a code span is still read as a command (fixture IMPL-7); the source names it a known residual and rejects the "prose after a code span" rule, which reclassified 19 committed commands.
- A line that merely mentions `Read how` mid-sentence is not a lead.

#### Test scenarios
- **Unit:** `READING_LEAD.match("**Read how:** Independent reviewer reads `Package.swift`.")` captures the text after the lead; at the base it is `None`.
- **Integration:** `final_readings` over a guide whose card uses the bold lead records the manual reading instead of refusing `selected card has no command or manual reading`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-19: The Codex installation refusal names each skipped candidate and why

**Source:** `docs/audits/pragmatic-review-report-v22.md#CR-20`
**Severity/Priority:** 💡 low
**Workstream:** F — Codex candidate diagnostics
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5766 tests in 2383.8s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` (the 16.8.3 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/release-1683-gate.log`, SHA-256 `ecd93353d3a05d45be5d4d91e4a905742d9c5b2828ab6bc122378db04cabf684`); the guide's base `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` differs from it under `tools/`, `references/` and `tests/` only by `0b2a44c0` and `2f132ea3`, which add three test methods. Modules: `tests.test_codex_runtime` 20.9 s; the seconds figures are retained only to size the run.

#### Context

`resolved_codex_path` (`tools/launch_preconditions.py`) skips each candidate whose `--version` fails, using `except (OSError, ValueError): continue`, and discards the reason. `installed_codex_version` raises `installed codex-cli version is unreadable` with no exit code and no stderr. A real Discweave launch reported `no executable Codex installation` while an executable npm wrapper existed: Node failed to start on a missing dynamic library, so the operator debugged the wrong thing. The only reader of the refusal text is `tests/test_codex_runtime.py` `test_toolkit_wrapper_is_never_recursively_selected`, whose `assertRaisesRegex("no executable Codex")` is a prefix match. Selection is unchanged.

#### Reading at guide time

Source `Read how`, verbatim: `python3 R22/g4b/out/scripts/repro23.py <toolkit root>` and read its `refusal:` line. proxy: substring `(exit 134: dyld[1]: Library not loaded` plus the candidate path ending `/npm/codex:`; negative control: the same script at `09075ddc` → the whole line `refusal: CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation`, substring absent

`docs/audits/pragmatic-review-report-v22.md#CR-20` — From the toolkit repository root: `SCRATCH="${TMPDIR:-/tmp}" python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/g4b/out/scripts/repro23.py .` — the source cell with `R22` expanded, `.` as the toolkit root and the script's required `SCRATCH` directory set; script SHA-256 `c98809530779d30f49dff528c75350a58a4183557272741a12bd0a3e02fdad01`. It calls the measured tree's `tools/launch_preconditions.py` `resolved_codex_path` with one executable candidate that prints a `dyld` line and exits 134.

Value at emission: `refusal: CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation` (`R22/g4b/out/23-repro.txt`)

Re-run at the guide base `6abbd5cd` in a scratch clone: `candidate executable: True`, then `refusal: CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation`.

#### What to do

1. In `resolved_codex_path`, collect `f"{path}: {error}"` for each candidate skipped on `OSError` or `ValueError`. When no candidate remains, append each one to the existing refusal after `; `.
2. In `installed_codex_version`, make the non-zero-exit refusal end with `(exit N: <first stderr line, or "no stderr">)`.
3. Change nothing else: selection, ordering, the wrapper exclusion and the refusal's prefix stay as they are.
4. Follow the pattern in: `R22/g4b/out/23-guard.patch` (SHA-256 `99eaed0e7ed5a5f9ed3eb6c2c094acb21d1c0c4e68ac23472aea89a3a4d071a6`).
5. Add tests to `tests/test_codex_runtime.py` (`RuntimeSelectionTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/launch_preconditions.py`, `tests/test_codex_runtime.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `RuntimeSelectionTests` test shows that with one executable candidate whose `--version` exits 134 after printing `dyld[1]: Library not loaded: …`, the refusal starts `CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation` and ends with that candidate's path, `(exit 134: dyld[1]: Library not loaded: …)`; it fails against the guide's base `6abbd5cd`.
- [ ] A test shows a working older candidate later in `PATH` is still selected when a newer one fails, with no refusal.
- [ ] `test_toolkit_wrapper_is_never_recursively_selected` and every `tests.test_codex_runtime` test pass unchanged; `tests.test_launch_preconditions` passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `CR-20`'s reading at the round's result commit prints a `refusal:` line that contains `(exit 134: dyld[1]: Library not loaded` and a candidate path ending `/npm/codex:`.

#### Edge cases
- A candidate whose `--version` exits non-zero with empty stderr is reported `(exit N: no stderr)`.
- No candidate at all keeps the bare refusal, with nothing appended.
- The refusal never repairs or substitutes anything: selection is byte-for-byte the base's.

#### Test scenarios
- **Unit:** `installed_codex_version(path)` for a script printing `dyld[1]: x` to stderr and exiting 134 raises a `ValueError` whose message ends `(exit 134: dyld[1]: x)`.
- **Integration:** `resolved_codex_path()` with `PATH` holding only that script raises a refusal naming the script's path.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Every agent is `standard` and runs through the Claude Workflow delegated pipeline on Codex `gpt-6-luna` at `max`, under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`. No card is `high`, so no wave mixes native and delegated writers. Within an agent, cards run in the listed order: the delegated admission prefix admits only the cards before a refused one, so Agent 7 puts its smallest and surest cards first and IMPL-6 last. No commit lands between a wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Recovery read memo** — IMPL-5 — files: `tools/worker_terminal_record.py`, `tools/outcome_measurement_recovery.py`, `tests/test_recovery_read_memo.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: Integrator receipt rows** — IMPL-10 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: Probe test inventory** — IMPL-14 — files: `tools/probe_runner.py`, `references/scratch_workspace.py`, `tests/test_probe_runner.py`, `tests/test_scratch_workspace_contract.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: Per-module temporary directory** — IMPL-16 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: Finding-prefix census** — IMPL-17 — files: `tools/reader_adjudications.py`, `tests/test_finding_prefix_census.py` — complexity: S — reasoning: standard
- **Agent 6 — Workstream F: Codex candidate diagnostics** — IMPL-19 — files: `tools/launch_preconditions.py`, `tests/test_codex_runtime.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: a card's test reads a file it does not own — Agent 7's `tests/test_review_cycle_phase_contract.py`, `tests/test_terminal_owner.py` and `tests/test_round_evidence.py` import `tools/worker_terminal_record.py` (Agent 1, IMPL-5); its `tests/test_runtime_execution_contract.py` imports `tools/probe_runner.py` and `references/scratch_workspace.py` (Agent 3, IMPL-14); its `tests/test_codex_wave.py` and `tests/test_round_evidence.py` import `tools/launch_preconditions.py` (Agent 6, IMPL-19)
- Relation forced by: file ownership — Agent 7 is one agent because `tools/wave_driver.py`, `tools/round_close.py`, `tools/round_evidence.py` and `tools/report_preflight.py` are each changed by several of its cards and imported at module scope by its other cards' test modules (`## Subject history and triage`)
- **Agent 7 — Workstream G: Outcome, close and launch routes** — IMPL-7, IMPL-9, IMPL-4, IMPL-2, IMPL-3, IMPL-1, IMPL-8, IMPL-18, IMPL-11, IMPL-13, IMPL-6 — files: `tools/wave_driver.py`, `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `tools/round_evidence.py`, `tools/report_preflight.py`, `tools/terminal_owner.py`, `tools/codex_wave.py`, `tools/report_kit.py`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_launch_outcome_routes.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_routes.py`, `tests/test_round_evidence.py`, `tests/test_report_preflight.py`, `tests/test_terminal_owner.py`, `tests/test_codex_wave.py`, `tests/test_report_kit.py`, `tests/test_runtime_execution_contract.py` — complexity: XL — reasoning: standard
- **Agent 8 — Workstream H: Review and repair references** — IMPL-12, IMPL-15 — files: `references/measurement-corrections.md`, `references/review-areas.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6 | 6 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 13 | XL | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, never a whole slow module. Concretely:
- IMPL-5: `python3 -m unittest tests.test_recovery_read_memo tests.test_worker_terminal_record`.
- IMPL-10: `python3 -m unittest tests.test_workflow_codex_reports tests.test_integrator_brief_rows`.
- IMPL-14: `python3 -m unittest tests.test_probe_runner` and `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_virtual_preflight_materializes_installed_runner_node_test_paths` plus its new sibling.
- IMPL-16: `python3 -m unittest tests.test_concurrent_test_run`.
- IMPL-17: `python3 -m unittest tests.test_finding_prefix_census tests.test_reader_adjudications`.
- IMPL-19: `python3 -m unittest tests.test_codex_runtime`.
- Agent 7: the classes each card names (`ScopedOutcomeReplayTests`, `OutcomeResumeTests`, `LaunchOutcomeRouteTests`, `WaveDriverRouteTests`, `DelegatedAndSiblingCloseTests`, `CloseRoundTests`, `LaunchVerifyTests`, `ReadingAndArtifactTests`, `ReportKitTests`, `CodexWaveCloseTests`, `RoundEvidenceTests`, `VerifierReadinessTests`, `TerminalOwnerTests`, `CutGuideReadingTests`), plus `tests.test_review_cycle_phase_contract`. Of `tests.test_delivery_flow_e2e`, only `test_full_flow` and `test_discharged_partial`.
- Agent 8: `python3 -m unittest tests.test_measurement_corrections tests.test_tests_review_contract`.

A reading that needs a consumer clone (IMPL-5, IMPL-6, IMPL-7, IMPL-9, IMPL-11, IMPL-13, IMPL-14) runs once, serially, from a `git clone --shared` of the result, never in the primary checkout. IMPL-10's reading runs from a clone outside any temporary directory (A-03).

Runs and integration:
- The runs are named `c19-w1` and `c19-w2`. Each is prepared with `--executor-choice docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06 --cycle-invocation claude-code:1258f657-43fe-4670-8028-1e2563a71196 --orchestrator-runtime claude-code`. The integration owner is `orchestrator:integration-final`.
- Wave 1's `close-round` runs the integration lane over the importer closure of its changed files. That is the first run of IMPL-16's runner.
- After wave 2's writers are integrated, and before the official gates run, the integration owner re-records the context figures that IMPL-3, IMPL-12 and IMPL-15 move. It runs `python3 tools/context_budget_rerecord.py apply --advance-provenance` in two passes, as separate commits, per `CLAUDE.md`'s gotcha. Until then, a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.
- The orchestrator then runs the integrated whole-tree gate once, at the round's final integration commit, through `round_evidence.py gate-run`, under the host lock, with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- `CLAUDE.md`'s current-state lines that this batch changes are updated at the release step, after `CLAUDE.md`'s readers run.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v22.md`
- Scope: `docs/audits/pragmatic-review-report-v22.md#CR-01`, `docs/audits/pragmatic-review-report-v22.md#CR-02`, `docs/audits/pragmatic-review-report-v22.md#CR-03`, `docs/audits/pragmatic-review-report-v22.md#CR-04`, `docs/audits/pragmatic-review-report-v22.md#CR-05`, `docs/audits/pragmatic-review-report-v22.md#CR-06`, `docs/audits/pragmatic-review-report-v22.md#CR-07`, `docs/audits/pragmatic-review-report-v22.md#CR-08`, `docs/audits/pragmatic-review-report-v22.md#CR-09`, `docs/audits/pragmatic-review-report-v22.md#CR-10`, `docs/audits/pragmatic-review-report-v22.md#CR-11`, `docs/audits/pragmatic-review-report-v22.md#CR-12`, `docs/audits/pragmatic-review-report-v22.md#CR-13`, `docs/audits/pragmatic-review-report-v22.md#CR-14`, `docs/audits/pragmatic-review-report-v22.md#CR-15`, `docs/audits/pragmatic-review-report-v22.md#CR-16`, `docs/audits/pragmatic-review-report-v22.md#CR-17`, `docs/audits/pragmatic-review-report-v22.md#CR-19`, `docs/audits/pragmatic-review-report-v22.md#CR-20`
- State: `planned`
- Evidence: `uncommitted`; planned at `6abbd5cd2d63d2cc8ac718200cabb8165e7bac1d` (its `tools/`, `references/` and `tests/` trees equal the baseline `09075ddc2985c09bc1571920af2cb05dd9a94ab0` apart from `0b2a44c0` and `2f132ea3`)
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`
