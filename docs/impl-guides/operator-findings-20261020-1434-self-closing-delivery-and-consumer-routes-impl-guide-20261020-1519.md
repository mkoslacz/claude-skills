# Implementation guide — self-closing delivery and consumer routes

**Toolkit version:** 16.4.0
**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md`, `docs/audits/pragmatic-review-report-v3.md`
**Generated:** 2026-10-20 15:19 CEST
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261020-1437.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz scoped this round to his launch prompt of 2026-10-20 as the accepted specification `docs/specs/self-closing-delivery-and-consumer-routes-20261020-1434.md` states it: items 1–7 of that prompt, the proposals P1–P3 he accepted the same day (items 8–10) and asystent-2's pruned-rollout request he routed in (item 11), with D13 struck (fixed earlier by G-12) and the out-of-scope list of B-16 binding. The same day (about 15:2x) he added the subtractive pragmatic review `docs/audits/pragmatic-review-report-v3.md` (`CR-01`..`CR-06`, all carded) as a second source and decided that `OP-04` and `OP-21` of the first source are rejected as superseded by `CR-04` and `CR-05`; those two rows are recorded in this round's operator-decisions register, which the orchestrator commits before this guide, and are named under `## Triage notes`. The severity filter is `low`, so every other finding clears it and is carded: 22 OP findings and 6 CR findings in 28 cards. `OP-24` is the consumer acceptance of `OP-23` and is a second `**Source:**` of IMPL-4; `CR-06` spans two components and is carded twice, IMPL-8 (`tools/round_close.py`, wave 2) and IMPL-18 (`tools/wave_driver.py`, wave 3), both citing it. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

Each CR card is a subtraction card: it deletes the named code, keeps the surviving owner the finding names, replaces every test of the deleted behaviour with one asserting that owner (the whole-tree test count does not drop, the Goal's integrity guardrail), and runs before any OP card of the same agent that edits the same function. The operator chose `CR-03`'s deletion over the 2026-10-14 guide's keep-it note.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| OP-01 executor report header forms | 16.4.0 `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-10` (relay framing, base control) and G-01's orchestrator edit `48e5b4e7` (heading, period, repeated card status) | `verified` in `…-impl-guide-20261019-0455-verify-report-20261020-0310.md`; trailing header text and a repeated header are fresh forms (E-03) | 0 (converged) |
| OP-02 died wrapper retry and retain | 16.3.1 `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504.md#IMPL-6` (retry subset) and 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-11` (resumed pipeline retained) | both `verified`; a sidecar-less died wrapper and a launcher with no parsable receipt are fresh (E-03) | 0 (converged) |
| OP-03 per-card delegated admission | 16.3.0 workstream-level partial admission and 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-10` | both `verified`; card granularity was never carded | 0 (converged) |
| OP-05 the `readings` step | 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-14` (one required reading per shared command) | `partial` in round 1, `verified` in round 2; the lead, crash and skip forms are a different requirement | 0 (converged) |
| OP-07, OP-08 the integration lane | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-16` and 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-12` | both `verified`; per-wave placement and transitive selection are fresh (E-05) | 0 (converged) |
| OP-14 the supersession grammar's refusal text | the 16.4.0 cycle's `…-impl-guide-20261019-0455.md#IMPL-20` reads the supersession sentence | `partial` in rounds 1 and 2, its same-guide repair running in round 3 in that cycle (B-16 keeps it there); OP-14 states a different requirement (the strict and authorship refusals name the canonical ending, answer A) and is not a repeat of IMPL-20. Counted against IMPL-20's subject it would read 2 attempted cycles with no fresh finding emitted by either, below both thresholds | 0 |
| OP-12, OP-13 global-gate resumption and SPA's resume | the 16.4.0 cycle's G-11 and `…-impl-guide-20261019-0455.md#IMPL-20`/`#IMPL-21` repaired the reading that stopped SPA's resume one step earlier | resumption acts were never carded in this repository (E-07); the SPA port is review material | 0 |
| OP-11 reading reachability at emission | the 16.4.0 verification `…-impl-guide-20261019-0455-verify-report-20261020-0310.md` (IV-01, IV-02) recorded the two unreachable readings; they were repaired by a measurement supplement, never by a card for this subject | not attempted | 0 |
| CR-04 the wave gate's overlap copy | 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-3` taught the gate's copy the same-agent chain (`verified`); the 1434 source's `OP-04` would have taught it the integration chain and is rejected for this deletion | the subject is the deletion, never attempted | 0 |
| CR-05 the launcher-shape start proof | 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-11` added it (`verified`); the 1434 source's `OP-21` would have widened it and is rejected for this deletion | the subject is the deletion, never attempted | 0 |
| CR-06 `integrate`'s base equality and `--after-close` | 16.4.0 `…-impl-guide-20261019-0455.md#IMPL-15` added `--after-close` (`verified`) | the subject is the deletion, never attempted | 0 |
| CR-01 to CR-03 the never-run close steps; every other subject (OP-06, OP-09, OP-10, OP-15 to OP-20, OP-22 to OP-24) | none in this repository's guides | not attempted | 0 |

No subject reaches the non-converging gate, and no subject's earlier cycles were paperwork-only: each changed a tool or test file. `finding_guard.py open --root .` at `940afb63879af5459fbeb6bd4119c21b24c31e87` lists 82 open refs: the 24 rows of the first source and 58 legacy refs, none of which states one of these requirements. The six CR rows join the open set when the orchestrator commits `docs/audits/pragmatic-review-report-v3.md`, and `OP-04` and `OP-21` leave it when it commits their decision rows; that commit, not this guide, fixes `O(0)`.

Every card but one runs at `standard`: none repeats a card that recorded `failed` or `partial`, and none is named as an architectural change. OP-12 is the nearest candidate (two new phase transitions that OP-13 depends on), but the mechanism is already designed and executed in the port (`d45e5ce8`, `8462da66`, `8ddea7e5`), so its card ports and re-derives rather than designs; the CR cards delete code whose surviving owner the finding names. IMPL-6 (OP-20) runs at `economy`: one docs-only register row with an exact reading, no design choice and no planning or verification role. Standard and economy cards are delegated to Codex `gpt-6-luna` at `max` under the operator's executor act `docs/audits/operator-decisions-20261020-0935-codex-delegation.md#X-03` (economy and standard); no card is `high`.

The waves are derived from relation 1 as `cross_owner_import_relation_defects` reads it (module-scope imports of each owned test module), not chosen; that reader also refuses one module owned in two waves when an earlier owner's test imports it, so every module here has one owner, and CR-06's two halves each change their own owner's file. `references/finding_guard.py`, which OP-23 changes, is imported at module scope by `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py` and `tests/test_falsifiable_card_contract.py`, so the recovery component (Agent 2) runs in wave 1 with a new test module that imports none of the later owners' modules, and every owner of those three test modules runs later. `tests/test_wave_driver.py` imports `tools/round_close.py` and `tools/round_evidence.py`, and `tests/test_delegated_routing.py` imports `tools/workflow_codex.py` and `tools/round_evidence.py`, so the wave-driver component (Agent 7) runs after the round-close component (Agent 5, wave 2) and the executor-report component (Agent 1, wave 1). `tests/test_delegated_pipeline_integrity.py` imports both `tools/workflow_codex.py` and `tools/delegated_routing.py`, and `tests/test_delegated_routing.py`, which CR-05 must change, imports `tools/wave_driver.py`; so `tools/delegated_routing.py` (CR-05, OP-02) belongs to Agent 7 with `tools/wave_driver.py`, Agent 1 owns only `tools/workflow_codex.py`, and Agent 1's tests go into a new module, `tests/test_workflow_codex_reports.py`, that imports `tools/workflow_codex.py` alone and reuses the unowned `tests/test_delegated_pipeline_integrity.py`'s `_close_fixture`. One component agent owns `tools/round_close.py`, `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tools/report_preflight.py`, `tools/implementation_authorship.py` and the phase contract, because OP-12's hooks reach all of them and CR-04 and CR-06's first half share them. Within each agent the CR cards come first: CR-01 to CR-03 rewrite `CLOSE_STEPS` and `close_round_plan`, which OP-05 and OP-07 then extend; CR-05 rewrites `_launcher_session` and the launcher selection in `retain`, which OP-02 then extends. IMPL-28 (OP-11) carries an open operator decision and sits in wave 3, so waves 1 and 2 launch while the operator answers; its own relation needs only a wave after Agent 2. The new test module of IMPL-4 reaches `tools/round_close.py` only through the unowned fixture `tests/outcome_recovery_fixture.py`, whose recovery publication path no wave-2 card changes.

CR-06's split leaves one window: between wave 2's integration and IMPL-18's, `wave_driver.py close --after-close` forwards an option `round_close.py integrate` no longer accepts. With the base-equality refusal gone no close needs that option, so the orchestrator passes none in that window.

The 16.4.0 cycle's same-guide repair of its `IMPL-20` (run `rr3-w2`) changes `tools/round_close.py` (`_attempt_successors`, progress) and its tests in that cycle; its first commit `1622447a` landed on this branch during planning and touches only `_attempt_successors` and `tests/test_round_close_2.py`. No card here depends on the current bytes of `_attempt_successors` or `render_progress`: Agent 5's cards plan against the head `wave_driver.py prepare` reads for wave 2.

Context budget (CLAUDE.md's live one-liner and the 1.10 floor at `940afb63879af5459fbeb6bd4119c21b24c31e87`): `references/review-lifecycle.md`, which IMPL-28 grows, and `start-impl/SKILL.md`, which IMPL-16 shrinks by ` [--next M]`, lie on mandatory paths. `references/review-lifecycle.md` reaches four families: experience (largest invocation `conversion-review` 147,209 B under a 162,000 B ceiling; 63 B before the floor needs a higher ceiling), delivery (`start-impl` 238,430 B under 263,000 B; 660 B), review (`redo-code-review` 192,094 B under 214,000 B; 2,451 B) and memory (`vault-review` 105,109 B under 123,000 B; 6,709 B). The rule sentence the specification proposes is about 600 B, so IMPL-28 carries that choice in its `**Decision needed:**` beside the trigger-breadth question. IMPL-16's change is byte-negative and needs no ceiling. `impl-guide/SKILL.md` is 152 B and `start-impl/SKILL.md` 440 B under the 48,000 B payload target, and only IMPL-16 edits a `SKILL.md`, shrinking it. `references/implementation-report-authorship.md` (IMPL-3, IMPL-11, IMPL-15 to IMPL-17, in three waves) reaches no mandatory path. No card edits `CLAUDE.md`; its 16.3.0 `--no-install` mention and its recorded context figures are the orchestrator's at the release step, after the integration writer re-records the figures once.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none` and the default verifier owner has nothing to own; each card's own reading and tests are its measurement.

## Triage notes

**Deliberately not carded here, and named so the absence is not read as completion.** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-04` and `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-21` are decided outside planning scope: Mateusz (2026-10-20, in session) rejected them as superseded by `docs/audits/pragmatic-review-report-v3.md#CR-04` (IMPL-7) and `docs/audits/pragmatic-review-report-v3.md#CR-05` (IMPL-19), and their `rejected` decision rows are recorded in this round's operator-decisions register, which the orchestrator commits before this guide. This guide writes neither row.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-01` | `workflow_codex.final_block_lines` and `_executor_report_lines` behind `collect`, `completed` and the delegated close in `close-round`; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-02` | `wave_driver.py prepare --routing-retries` through `delegated_routing.codex_retry`, and `wave_driver.py retain` / `close-round`'s retain step through `retain_workflow_records`; IMPL-20, Agent 7 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-03` | `workflow_codex.close_receipts` and `write_close_record` (IMPL-2, Agent 1), consumed by `close-round` through `wave_driver._admit_delegated_run` and `close_round_admission` (IMPL-27, Agent 7) | OP-03 reading; IMPL-27's end-to-end test | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-05` | `close-round --final`'s `readings` step through `guide_readings` and `run_guide_reading`; `--skip readings=REASON`; IMPL-21, Agent 7 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-06` | `wave_driver.py prepare`, `retain`, `close-round`, `close-round --final`, `launch-verify` over one composed run directory; IMPL-27, Agent 7 | OP-06 reading and the named end-to-end test | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-07` | non-final `close-round` through `close_round_plan`, `perform` and `run_integration_lane`; IMPL-22, Agent 7 | OP-07 reading plus the card's executing close in a temporary Git repository | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-08` | `concurrent_test_run.integration_modules`, called by `run_integration_lane` (`--module` selection); IMPL-5, Agent 3 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-09` | `round_close.py report` through `render_report` and `validate_facts_shapes`; IMPL-9, Agent 5 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-10` | the new `round_close.py report-kit` subcommand; IMPL-11, Agent 5 | OP-10 reading plus the card's run of the generator in a temporary directory | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-11` | the falsifiability reader the staged-role gate runs for a staged source report (`tools/lifecycle_gate_dispatch.py` `FALSIFIABILITY_READER`, unchanged); IMPL-28, Agent 8 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-12` | public `round_close.py resume` with the two flags and the report field, `round_evidence` repair preflight and `report_preflight` readiness; IMPL-12, Agent 5 | OP-12 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-13` | native `round_close.resume` on the read-only SPA docs clone; IMPL-13, Agent 5 | OP-13 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-14` | `round_close.superseded_report(strict=True)` in draft preflight and the guide's own reads, and `implementation_authorship._authorship_subject` in the signer's authorship check; IMPL-10, Agent 5 | OP-14 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-15` | `wave_driver.py launch-outcome` (`launch_outcome`) through its Git reads, `_artifact_from_text` and `collect --guide`/`--verification`; IMPL-23, Agent 7 | OP-15 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-16` | `wave_driver.py launch-outcome` input validation; IMPL-25, Agent 7 | OP-16 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-17` | `wave_driver.py launch-outcome` input validation before `OUTCOME_LAUNCH_STEPS`; IMPL-26, Agent 7 | OP-17 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-18` | `lifecycle_gate_dispatch.py --then-commit` argument validation in `main`; IMPL-14, Agent 6 | OP-18 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-19` | the new `workflow_codex.py threads` subcommand the orchestrator runs after a delegated launch; IMPL-3, Agent 1 | OP-19 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-20` | the operator-decisions register this card creates under `docs/audits/`; IMPL-6, Agent 4 | OP-20 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-22` | `wave_driver.py launch-verify` (`launch_verify`) through its Git reads; IMPL-24, Agent 7 | OP-22 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-23` | `finding_guard.py check`/`analyze` through `_validate_recovery_artifacts` → `outcome_measurement_recovery.validate_report`; IMPL-4, Agent 2 | OP-23 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-24` | the same `finding_guard.py check` run over a shared clone of asystent-2; IMPL-4, Agent 2 | OP-24 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v3.md#CR-01` | `wave_driver.py close` and `close-round` step lists and parsers; IMPL-15, Agent 7 | CR-01 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v3.md#CR-02` | `wave_driver.py close`/`close-round` and the close-round handover's printed `prepare`; IMPL-16, Agent 7 | CR-02 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v3.md#CR-03` | `wave_driver.py close` step list and parser; the surviving re-test is `close-round`'s `integration-lane`; IMPL-17, Agent 7 | CR-03 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v3.md#CR-04` | the wave gate `worker_terminal_record.py` in `close`'s `gate` step and `codex_wave` close, over `round_evidence.py collect`'s manifest; IMPL-7, Agent 5 | CR-04 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v3.md#CR-05` | `close-round`'s honouring step through `tier_honouring` and `delegated_routing.executor_choice_proof` over the launcher record `retain` kept; IMPL-19, Agent 7 | CR-05 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v3.md#CR-06` | `round_close.py integrate` (IMPL-8, Agent 5) and its caller `wave_driver.py close` (IMPL-18, Agent 7) | CR-06 reading | Orchestrator integrator |

## Cards

### IMPL-1: An executor report header with trailing text or a verbatim repeat is read

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Delegated executor reports, admission and thread links
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_executor_report_lines` (`tools/workflow_codex.py` near 484) reads the brief's report header as the terminal state's fallback through `_WORKSTREAM_STATE` (near 54), whose pattern ends right after `complete|blocked` plus one optional `.` or `!`. Any text after the state word on the header line leaves no header state, and the same header repeated verbatim leaves two, so both end `DELEGATED_EXECUTOR_STATUS: missing terminal state` (E-03). `48e5b4e7` (G-01) made a heading marker, a period ending and an identically repeated card status legal; these two header forms stayed refused. The retained dlg-w1 workstream A block opens `**Agent 1 — Workstream A: complete.** The six-file change is ready for integration …`, and the production reader refuses it.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-01` — Read how: `python3 -B - tools/workflow_codex.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b1_d10_report_header.py` — from the repository root; proxy: the refusal text between the first ": " and " IMPL" of the ValueError; negative control: conflict report (IMPL-1 OK then FAILED) → duplicate card status, and two-terminal report → duplicate terminal state (different refusals, not the header one)

Value at emission: At `92b872b8`: `real-A-header=missing terminal state; repeated-header=missing terminal state; conflict=duplicate card status; two-terminal=duplicate terminal state`; after this finding: `real-A-header=admitted; repeated-header=admitted; conflict=duplicate card status; two-terminal=duplicate terminal state`

#### What to do

1. In `tools/workflow_codex.py`, let the header fallback read the state word when the header line carries text after it (after the state's own punctuation or the bold close), and read a header repeated with the same state as one state, as `_executor_report_lines` already reads a repeated identical card status.
2. Keep every ambiguity refusal byte-identical: a card with conflicting statuses (`duplicate card status`), two different terminal states (`duplicate terminal state`), an unknown, missing or malformed card status, and a malformed `Terminal state:` line.
3. `final_block_lines` keeps reading through the same function; add no second header reader.
4. Create `tests/test_workflow_codex_reports.py`, this agent's test module, importing `tools.workflow_codex` and no other tool at module scope (the triage says why), and add the tests below to it.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`
- New files: `tests/test_workflow_codex_reports.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `real-A-header=admitted; repeated-header=admitted; conflict=duplicate card status; two-terminal=duplicate terminal state` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the trailing-text and repeated-header cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `**Agent 1 — Workstream A: complete.** The six-file change is ready for integration` reads terminal state `complete` with no `Terminal state:` line present.
- The same `complete` header twice reads one `complete`; a `complete` header and a `blocked` header in one report are refused `duplicate terminal state`.
- A card reported `OK` and then `FAILED` is still refused `duplicate card status`.

#### Test scenarios
- **Unit:** `_executor_report_lines` over the four report bodies of OP-01's reading returns `complete` for the trailing-text and repeated-header bodies and raises the two named refusals for the conflict and two-terminal bodies.
- **Integration:** `final_block_lines` over a relayed wrapper `.out` whose final block opens with the trailing-text header returns each card's status and `complete`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-27

### IMPL-2: Delegated admission is per card

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-03`
**Severity/Priority:** high
**Workstream:** A — Delegated executor reports, admission and thread links
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_close_agent` (`tools/workflow_codex.py` near 1169) takes no card parameter and raises on the first failing check: an executor-`FAILED` card without a `Fixed-by` commit raises `DELEGATED_CARD_COMMIT: <card> failed in the executor and has no Fixed-by commit` (near 1298) and drops the whole workstream's receipt, with every other card's executor commit, measurement rows and attribution; `close_receipts` (near 1352) isolates per agent only, and `wave_driver.close_round_admission` reports a workstream-level `partial` (E-03). dlg-w2r's admission was refused for IMPL-13 and IMPL-14, which failed only because the source's readings were defective, and the orchestrator closed from hand-made captures; repair round 2's `rr2-w3` refused a whole workstream for an executor-`FAILED` IMPL-28 the integrator re-measured `PASS`, and the wave was re-delivered as `rr2-w3b` (E-03, E-04).

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-03` — Read how: `python3 -B - tools/workflow_codex.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b1_d12_card_level_admission.py` — from the repository root

Value at emission: At `92b872b8`: `one-failed: admitted=none refused=IMPL-8,IMPL-9 reason=DELEGATED_CARD_COMMIT; all-ok-control: admitted=IMPL-8,IMPL-9 refused=none reason=none`; after this finding: `one-failed: admitted=IMPL-8 refused=IMPL-9 reason=DELEGATED_CARD_COMMIT; all-ok-control: admitted=IMPL-8,IMPL-9 refused=none reason=none`

#### What to do

1. In `tools/workflow_codex.py`, split `_close_agent`'s per-card checks from its workstream checks. A card that fails its own check (executor `FAILED` with no `Fixed-by` commit, no executor-attributed card commit, a malformed measure-only declaration) is refused alone: one refusal row naming the workstream, that card and its reason. The workstream's other cards are admitted in one receipt that carries only their cards, executor commits, measurement rows and attribution.
2. Checks about the workstream as a whole (the executor record and report, the worktree and base, the kept stage records `_compare_kept_stage_records` compares) still refuse the whole workstream as at the guide's base.
3. An all-`OK` workstream, and a `FAILED` card with a `Fixed-by` commit, produce the receipt they produce at the guide's base.
4. `write_close_record`'s `partial_result` names the workstream among `admitted_workstreams` and carries the refused card's row in `refusals`, in the shape `wave_driver.close_round_admission` already reads. The close-round path through `tools/wave_driver.py` (`_admit_delegated_run`, `close_round_admission`) and `collect` is exercised end to end by IMPL-27, which owns `tools/wave_driver.py`; this card does not edit it.
5. Per A-01 the receipt shape is this card's design: OP-03's reading's printer is adapted to it only if needed; its named card sets are not.
6. Add the tests below to `tests/test_workflow_codex_reports.py` (created by IMPL-1), reusing `_close_fixture` from `tests/test_delegated_pipeline_integrity.py`, which no agent owns this round.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `one-failed: admitted=IMPL-8 refused=IMPL-9 reason=DELEGATED_CARD_COMMIT; all-ok-control: admitted=IMPL-8,IMPL-9 refused=none reason=none` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the one-failed case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A workstream whose executor record is unbound is refused as a whole, naming every card, exactly as at the guide's base.
- A workstream whose two cards both fail their own checks yields two refusal rows and no receipt, so `write_close_record` still raises `DELEGATED_CLOSE_REFUSED` when no workstream is admitted.
- A `FAILED` card with a `Fixed-by` commit is admitted with its fix commit.

#### Test scenarios
- **Unit:** `close_receipts` over a two-card `_close_fixture` with IMPL-9 executor-`FAILED` and no `Fixed-by` returns one receipt naming only IMPL-8 and one refusal naming only IMPL-9 with `DELEGATED_CARD_COMMIT`.
- **Integration:** `write_close_record` over that result writes a `partial_result` that admits the workstream with IMPL-8 and refuses IMPL-9, and over an all-`OK` control writes `status: complete`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-27

### IMPL-3: The delegated tools print one `codex://threads/<id>` link per started worker

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-19`
**Severity/Priority:** low
**Workstream:** A — Delegated executor reports, admission and thread links
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

No `codex://` string exists in `tools/workflow_codex.py`, `tools/wave_driver.py` or `tools/codex_wave.py`: a delegated wave shows only `wrapper started` and a silent exit 75 (E-06). The thread id is the first `thread.started` line of `<prefix>.events.jsonl` (delegated) or `<label>-events.jsonl` (native, `tools/codex_wave.py`); `launch` returns before that line exists and `wait`'s output is digest-bound, so the link needs its own read-only command. The operator ordered the links on 2026-10-20.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-19` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b7a_thread_links.py` — from the repository root; proxy: the substring codex://threads/TID-A in stdout, plus links==1; negative control: an out-of-repository stub of threads that lists codex-B as pending → exit=0; link-printed: yes; links=1; pending-worker-listed-without-link: yes, and a stub that links every worker (codex-B too) → links=2; pending-worker-listed-without-link: no

Value at emission: At `92b872b8`: `exit=2; link-printed: no; links=0; pending-worker-listed-without-link: no`; after this finding: `exit=0; link-printed: yes; links=1; pending-worker-listed-without-link: yes`

The reading drives `tools/workflow_codex.py` (`from tools import workflow_codex as w`, then `w.main` with `threads --spec …`).

#### What to do

1. Add a read-only `threads` subcommand to `tools/workflow_codex.py` `main`, taking `--spec <prefix>.launch.json`. It reads the run directory the spec path names (the spec file itself need not exist), finds every worker events file there in either spelling (`*.events.jsonl`, `*-events.jsonl`), and prints one line per worker: its label and `codex://threads/<thread_id>` from the file's first `thread.started` line, or its label with a pending marker and no link when that line is absent. It exits 0, writes nothing and polls nothing.
2. Leave `launch`, `wait`, their outputs and their digests unchanged.
3. Name the command once in `references/implementation-report-authorship.md`'s `### Wait, resume and attribution` paragraph: the orchestrator runs `workflow_codex.py threads --spec <spec>` after a delegated launch to open each worker's thread.
4. Add the tests below to `tests/test_workflow_codex_reports.py` (created by IMPL-1).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_workflow_codex_reports.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-19's reading prints `exit=0; link-printed: yes; links=1; pending-worker-listed-without-link: yes` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the started-worker case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A worker whose events file has no `thread.started` line is listed with no `codex://` link.
- A native `<label>-events.jsonl` file yields its link under the same command as a delegated `<prefix>.events.jsonl`.
- `wait`'s stdout and its published digest are byte-identical to the guide's base for the same run.

#### Test scenarios
- **Unit:** `main(["threads", "--spec", …])` over a run directory with one started and one pending worker prints exactly one `codex://threads/` link and lists the pending label.
- **Integration:** after `launch` over a fixture wrapper that writes `thread.started`, `threads` prints that thread's link and `wait` still prints its digest-bound receipt unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A committed not-read recovery validates against the evidence it recorded

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-23`, `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-24`
**Severity/Priority:** high
**Workstream:** B — Not-read recovery evidence
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_validate_recovery_artifacts` (`references/finding_guard.py` near 2928) calls `validate_report(…, publication_commit=None)` for every not-read recovery report on every `check`, and `outcome_measurement_recovery._validate_report` (near 1558) re-reads the live native rollouts the recovery recorded (`_original_failure`, `_authorization`, through `_source_subject`). Once `~/.codex/sessions/2026/10/02` was emptied on 2026-10-20 09:32, every `finding_guard.py check` in asystent-2 (`3f64ad9`) exits 1 with `not-read recovery: DELEGATED_CHILDREN_UNREADABLE: root rollout file is unreadable` for a recovery committed at `0fc4e6cc`, plus a derived Handoff Scope error for its EFF-01 (E-10). At `92b872b8`, the repository's own fixture refuses with the root rollout moved aside and fails with a bare `[Errno 2]` with the consent rollout moved aside. OP-24 is the operator's consumer acceptance of the same mechanism.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-23` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b8_recovery_pruned_rollout.py` — from the repository root, about 90 s; proxy: the error-list flags (recovery-refusal is any error containing "not-read recovery:", DELEGATED_CHILDREN_UNREADABLE is a substring) and the first error clipped to 110 characters; negative control: the intact variant (same fixture, no rollout moved) → errors=0 recovery-refusal=False DELEGATED_CHILDREN_UNREADABLE=False

Value at emission: At `92b872b8`: `intact: errors=0 recovery-refusal=False DELEGATED_CHILDREN_UNREADABLE=False first='' &#124; original-pruned: errors=2 recovery-refusal=True DELEGATED_CHILDREN_UNREADABLE=True first='DELEGATED_CHILDREN_UNREADABLE: root rollout file is unreadable: cannot read native evidence: /private/var/fold' &#124; consent-pruned: errors=2 recovery-refusal=True DELEGATED_CHILDREN_UNREADABLE=False first="[Errno 2] No such file or directory: '/private/var/folders/..."`; after this finding: `intact: errors=0 …`, `original-pruned: errors=0 recovery-refusal=False` and `consent-pruned: errors=0 recovery-refusal=False`

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-24` — Read how: `sh /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b8b_asystent_guard_check.sh` — from the repository root, about 135 s; proxy: grep -c of DELEGATED_CHILDREN_UNREADABLE over the check output; negative control: the same finding_guard check on the SPA docs clone (clones/spa-b5, no not-read recovery) → exit=0 lines=0, output "finding guard: ok (123 findings, 148 cards, 45 open)"

Value at emission: At `92b872b8`: `exit=1; DELEGATED_CHILDREN_UNREADABLE lines=1; first ERROR: ERROR: docs/plumbrule/audits/outcome-review-alpha-acceptance-not-read-recovery-20261005-2252.md: not-read recovery: DELEGATED_CHILDREN_UNREADABLE: roo`; after this finding: `exit=0; DELEGATED_CHILDREN_UNREADABLE lines=0`

Both readings drive `references/finding_guard.py` (`finding_guard.analyze` in OP-23's script, `finding_guard.py check` in OP-24's) and, through `_validate_recovery_artifacts`, `tools/outcome_measurement_recovery.py`.

#### What to do

1. In `tools/outcome_measurement_recovery.py`, give a recovery report that is active at HEAD and unchanged since the commit that first wrote it (the `entry` branch of `_validate_report` already proves both through `_adding_commit` and `_blob`) a validation against the evidence it recorded: the captures and digests in its `Recovery evidence` proof stand for the native rollouts, so an absent original root rollout or consent rollout no longer refuses. A rollout that is present still has to match what the proof recorded; a mismatch still refuses.
2. Keep the live re-read for an unpublished draft (`publication_commit is None` with no committed entry) unchanged, and keep every other check of a committed recovery (identity, unchanged blob, ancestry, source unchanged after measurement, single use) unchanged.
3. In `references/finding_guard.py`, keep `_validate_recovery_artifacts` the one caller; change it only if the committed-evidence mode needs an explicit argument, so the derived Handoff Scope error disappears with the refusal.
4. The mechanism is this card's to design (OP-23); its readings, OP-23's fixture form and OP-24's consumer form, are the acceptance. Neither asystent-2's repository nor the SPA clone is changed; OP-24's clone is read-only.
5. The changed code stays covered by this card's own tests, inside the `tools/*` and `references/finding_guard.py` coverage floors. Add the tests below in a new module `tests/test_recovery_committed_evidence.py` that imports `references.finding_guard`, `tools.outcome_measurement_recovery` and `tests.outcome_recovery_fixture` and no other tool at module scope, so its owner stays ahead of the later owners of `tools/round_close.py` and `tools/round_evidence.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/finding_guard.py`, `tools/outcome_measurement_recovery.py`
- New files: `tests/test_recovery_committed_evidence.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-23's reading prints `intact: errors=0 …`, `original-pruned: errors=0 recovery-refusal=False` and `consent-pruned: errors=0 recovery-refusal=False` at the round's result commit.
- [ ] OP-24's reading prints `exit=0; DELEGATED_CHILDREN_UNREADABLE lines=0` at the round's result commit, with the pruned rollout still absent.
- [ ] The new tests pass at the round's result commit, and the original-pruned and consent-pruned cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An unpublished draft recovery whose recorded root rollout is absent is still refused `DELEGATED_CHILDREN_UNREADABLE`.
- A committed recovery whose present rollout differs from its recorded capture is still refused.
- A committed recovery edited after its first write is still refused `published recovery was modified`.

#### Test scenarios
- **Unit:** `validate_report` over a published `RecoveryFixture` recovery returns its proof with the original rollout moved aside, with the consent rollout moved aside, and with both present.
- **Integration:** `finding_guard.analyze` over the fixture repository reports zero errors in all three variants, and over an unpublished draft with the root rollout moved aside reports the `DELEGATED_CHILDREN_UNREADABLE` refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: The integration lane selects the transitive importer closure

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-08`
**Severity/Priority:** medium
**Workstream:** C — Integration-lane selection
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`integration_modules` (`tools/concurrent_test_run.py` near 430) returns the union of the `wave` depth modules, the `tests/test_*.py` files that import a changed `.py` module directly (one hop, by AST) and four forced modules; it is not transitive, and a helper under `tests/` that is not a `test_*.py`, such as `tests/outcome_recovery_fixture.py`, is invisible to it (E-05). Fed only each breaking commit's paths, it selects 1 of 1, 2 of 6, 4 of 4 and 3 of 6 of the modules that failed at the 16.4.0 final close: IMPL-8's four `outcome_*recovery*` modules and IMPL-26's three terminal modules reach the changed module only through a helper.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-08` — Read how: `python3 -B - tools/concurrent_test_run.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b2_lane_selection.py` — from the repository root, on the cycle branch whose history holds `2cb5eaa3`, `10938401`, `8b89223d` and `e1a8ae77`

Value at emission: At `92b872b8`: `failing-modules-selected IMPL-2/2cb5eaa3 1/1 (lane 61); IMPL-8/10938401 2/6 (lane 40); IMPL-20/8b89223d 4/4 (lane 63); IMPL-26/e1a8ae77 3/6 (lane 36)`; after this finding: `failing-modules-selected IMPL-2/2cb5eaa3 1/1 (lane N); IMPL-8/10938401 6/6 (lane N); IMPL-20/8b89223d 4/4 (lane N); IMPL-26/e1a8ae77 6/6 (lane N)` with the lane sizes reported, not gated

#### What to do

1. In `tools/concurrent_test_run.py`, make `integration_modules` select every `tests/test_*.py` module in the transitive importer closure of each changed `.py` path: a module importing a changed module, or importing any module (helpers under `tests/` included, such as `tests/outcome_recovery_fixture.py`) that is itself in the closure, by the same module-scope AST reading the selector uses today.
2. Keep the `wave` depth modules and the four forced modules in the union, keep a non-Python changed path adding nothing, and keep the repository-relative path refusal.
3. Lane sizes grow and are reported, never gated; add no size or time bound.
4. Add the tests below to `tests/test_concurrent_test_run.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `failing-modules-selected IMPL-2/2cb5eaa3 1/1 (lane N); IMPL-8/10938401 6/6 (lane N); IMPL-20/8b89223d 4/4 (lane N); IMPL-26/e1a8ae77 6/6 (lane N)` with each lane size reported, on the cycle branch at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the two-hop helper case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A test module that imports a changed module only through a non-`test_*.py` helper under `tests/` is selected.
- An import cycle among helper modules terminates and selects each module once.
- A changed Markdown path selects only the `wave` depth and forced modules.

#### Test scenarios
- **Unit:** over a temporary tree where `tests/test_a.py` imports `tests/helper.py`, which imports `tools/x.py`, `integration_modules(root, ["tools/x.py"])` contains `test_a`; at the guide's base it does not.
- **Integration:** `run_integration_lane`'s `--module` selection over the changed paths of a fixture commit names the two-hop module.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: The round's operator-decisions register amends G-01's wording

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-20`
**Severity/Priority:** low
**Workstream:** D — Register amendment
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

G-01 of the committed register `docs/audits/operator-decisions-20261019-0815-delegation-cycle-gates.md` says the orchestrator edits `tools/workflow_codex.py` `_executor_report_lines` and `tests/test_workflow_codex.py`, while its executed fix `48e5b4e7` changed `tests/test_delegated_pipeline_integrity.py` and `tools/workflow_codex.py`, not the named test file. The committed implementation report records the mismatch in its Deviations item 4, but the register's own lineage stays wrong and a committed register is never edited (E-11). Mateusz asked for the correction as an `Amends G-01 (wording only)` row in the next register, never an edit (the specification's item 7(b), 2026-10-20); `G-11` in `docs/audits/operator-decisions-20261020-0917-delegation-cycle-repair-scope.md` is the precedent for an `Amends` row.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-20` — Read how: `sh /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b7b_g01_wording.sh` — from the repository root; proxy: file names counted by grep in git show --name-only and in committed registers; negative control: line 1 (48e5b4e7 touches test_workflow_codex.py) → 0, printed by the reading itself, where a reading counting register text would read 1

Value at emission: At `92b872b8` (five lines, in order): `48e5b4e7 touches test_workflow_codex.py: 0` / `48e5b4e7 touches test_delegated_pipeline_integrity.py: 1` / `register G-01 row names test_workflow_codex.py: 1` / `committed correction rows naming G-01 and the integrity test: 0` / `impl-report deviation names the mismatch: 1`; after this finding the fourth line reads `1` and the others are unchanged

#### What to do

1. Create this round's operator-decisions register of record, `docs/audits/operator-decisions-YYYYMMDD-HHMM.md` (minute stamp at write), in the shape of `docs/audits/operator-decisions-20261020-0917-delegation-cycle-repair-scope.md`: `**Generated:**`, `**Source:**` (Mateusz's launch prompt of 2026-10-20 as the specification `docs/specs/self-closing-delivery-and-consumer-routes-20261020-1434.md` states it, item 7(b)), `**Target:**`, a short `## Context`, a `## Decisions` table with the same six columns, and a complete `## Handoff` whose Scope decides no finding.
2. Write exactly one row, numbered `G-14` (the next unused `G-nn` across the committed registers at the guide's base): its approved scope begins `Amends G-01 (wording only).`, names `tests/test_delegated_pipeline_integrity.py`, `tools/workflow_codex.py` and `48e5b4e7` as what G-01's executed edit changed, says the approval and every other clause of G-01 are unchanged, and records Mateusz as operator with status `approved`.
3. Edit no other register and no other file; `docs/audits/operator-decisions-20261019-0815-delegation-cycle-gates.md` stays byte-identical. Name `G-01` and `tests/test_delegated_pipeline_integrity.py` together in no other committed register.
4. The register the orchestrator commits before this guide (with the operator's `rejected` rows for `OP-04` and `OP-21`) is immutable once committed, so this card creates its own; later gate answers go to the orchestrator's own gate registers.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `docs/audits/`
- New files: `docs/audits/` (the minute-stamped register, named at write)
- Dependencies: none

#### Definition of Done
- [ ] OP-20's reading prints its fourth line `committed correction rows naming G-01 and the integrity test: 1` and its other four lines unchanged (`0`, `1`, `1`, `1`) at the round's result commit.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the register staged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `docs/audits/operator-decisions-20261019-0815-delegation-cycle-gates.md` is byte-identical to the guide's base.
- The new register's Handoff Scope names no finding, so it closes nothing.

#### Test scenarios
- **Unit:** not testable by a unit test, because the card adds no code; OP-20's reading is the check.
- **Integration:** the staged-role gate admits the staged register before its commit.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: The wave gate drops its copy of the overlap rule; `collect` owns it

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_overlaps`, `_ownership_agent_groups`, `_path_claimants` and the `ownership overlap` clause of `normalize_ownership` (`tools/worker_terminal_record.py`, 84 lines) are a second implementation of the overlap rule `round_evidence.generate_round` already enforces, run over `generate_round`'s own manifest: `wave_driver.close`'s `gate` step reads `<run>/manifest.json` written by its `collect`, and `codex_wave` close passes `collected["manifest"]`. The two copies diverged twice, and each time the wave record was rebuilt by hand (`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-07`, and `#OP-04` of the 1434 source). The operator chose this subtraction over that `OP-04` on 2026-10-20: `OP-04` is rejected as superseded by `CR-04` and has no card here. The gate keeps its record, ownership-shape and changed-path-union checks; `round_evidence.py`'s per-entry `normalize_ownership([entry])` never reaches the overlap clause.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-04` — Read how: `python3 -c "import ast,pathlib;d={n.name for n in ast.parse(pathlib.Path('tools/worker_terminal_record.py').read_text()).body if isinstance(n,ast.FunctionDef)};print({k:k in d for k in ('_overlaps','_path_claimants','_ownership_agent_groups')})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'_overlaps': True, '_path_claimants': True, '_ownership_agent_groups': True}`

#### What to do

1. In `tools/worker_terminal_record.py`, delete `_overlaps`, `_ownership_agent_groups`, `_path_claimants` and the `ownership overlap` clause of `normalize_ownership`, with every argument that only fed them; keep the gate's record, ownership-shape and changed-path-union checks unchanged.
2. Keep `round_evidence.generate_round`'s overlap admission (its `_writer_precedes` proof and its `ownership overlap` refusal) byte-identical: it stays the rule's one owner.
3. Grep `tools/` and `tests/` for each deleted name before deleting it; a caller outside this card's files refuses the deletion and is reported, not rewritten.
4. Replace each test that asserted the gate's own `ownership overlap` refusal (`tests/test_round_evidence.py` near 4054 and 4122, `tests/test_worker_terminal_record.py` near 819) with one asserting the surviving owner: `collect` over the same claims refuses `ownership overlap`, and the gate over `collect`'s admitted manifest passes. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-04's reading prints `{'_overlaps': False, '_path_claimants': False, '_ownership_agent_groups': False}` at the round's result commit.
- [ ] The replacement tests pass at the round's result commit: `collect` refuses an unproven overlap, and the gate over `collect`'s admitted manifest for a proven chained re-delivery exits 0.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `collect` over two writers of distinct agents claiming one path still refuses `ownership overlap`.
- The gate over a manifest whose terminal records omit a declared writer still refuses as at the guide's base.
- `launch_preconditions.py`'s own `ownership overlap` check (a separate tool) is unchanged.

#### Test scenarios
- **Unit:** `normalize_ownership` over two workers claiming one path returns both claims with no `ownership overlap` error.
- **Integration:** the public `collect` over an unproven chain exits 1 `ownership overlap`, and over a proven chain writes a manifest the wave gate admits.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: `integrate` keeps its ancestry check and drops the base-equality refusal and `--after-close`

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`round_close.integrate` refuses `HEAD != (resumed_head or base)`, and `_after_close_head` (`tools/round_close.py` near 380, 47 lines) plus the `--after-close` plumbing in `round_close`, `wave_driver` and their tests exist to recover from that refusal. Recorded: rr3's first close (`integrate/base: HEAD 940afb63… is not the wave base 2acf58f3…`) and 7 hand-run `round_close.py integrate --base <moved HEAD>` workarounds; the 0412 report's `#OP-04` says that route "passes the base check trivially, so it would admit an unrecorded commit on HEAD as well". The invariant stays with `collect`, whose writer-union provenance check refused rr3's spec commit until a reason was declared, and `integrate` keeps its `_is_ancestor(base, HEAD)` refusal. CR-06 spans two components: this card removes the refusal, `_after_close_head`, `integrate`'s `after_close` parameter and `round_close.py`'s `--after-close` option; IMPL-18 (wave 3) removes `wave_driver.py`'s `--after-close` option and its forwarding.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-06` — Read how: `python3 -c "import ast,pathlib;d={n.name:n for n in ast.parse(pathlib.Path('tools/round_close.py').read_text()).body if isinstance(n,ast.FunctionDef)};print({'_after_close_head':'_after_close_head' in d,'integrate_after_close':'after_close' in [a.arg for a in d['integrate'].args.kwonlyargs]})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'_after_close_head': True, 'integrate_after_close': True}`

#### What to do

1. In `tools/round_close.py`, delete `integrate`'s base-equality refusal, `_after_close_head`, `integrate`'s `after_close` keyword and the `--after-close` option of `round_close.py integrate`; keep the `HEAD`-contains-base ancestry refusal and every other `integrate` check unchanged.
2. Between this wave and IMPL-18's, `wave_driver.py close --after-close` forwards an option `round_close.py integrate` no longer accepts; with the base-equality refusal gone, a close after HEAD moved needs no such option, so the orchestrator passes none in that window. `tools/wave_driver.py` is Agent 7's file in wave 3 and this card does not edit it.
3. Replace each `tests/test_round_close.py` test of the base-equality refusal or `--after-close` with one asserting the surviving owners: `integrate` over a HEAD that moved past the base by an unrelated commit integrates, and over a HEAD that does not contain the base refuses. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-06's reading prints `{'_after_close_head': False, 'integrate_after_close': False}` at the round's result commit.
- [ ] The replacement tests pass at the round's result commit, and the moved-head case fails against the guide's base.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `integrate` over a HEAD that does not contain the wave base still refuses.
- `round_close.py integrate --after-close X` is refused by the parser as an unknown option.
- `collect`'s writer-union provenance check still refuses an undeclared commit between the base and the integrated head.

#### Test scenarios
- **Unit:** `integrate(root, base=B, …)` with HEAD one unrelated commit past `B` integrates; with HEAD on a branch not containing `B` raises the ancestry refusal.
- **Integration:** `round_close.py integrate --wave 1 …` as a subprocess after an out-of-band documentation commit exits 0, with no `--after-close`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-18

### IMPL-9: The report renderer always emits the header-only `## Card walk` table

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-09`
**Severity/Priority:** medium
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`render_report` (`tools/round_close.py` near 659) takes every section body verbatim and accepts an empty string or prose for `## Card walk`; `validate_facts_shapes` (near 833) checks the table header only when the template and the rendered section already both have one; draft preflight reads no Card walk table, and only the staged-role gate at `report` publish refuses a report without it (`PRODUCED_SECTION_CONTRACTS` in `tests/test_report_content_contract_2.py`) (E-05). The last signer's first pass (970 s) reported every reader passing with `## Card walk` followed directly by `### IMPL-1 — …`; publish was refused and a second paid pass added only the table (`34a61e7c`).

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-09` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b3_card_walk_inserted.py` — from the repository root

Value at emission: At `92b872b8`: `card-walk prose-body[header=False count=0 refused=False]; empty-body[header=False count=0 refused=False]; table-supplied[header=True count=1 refused=False]`; after this finding: `card-walk prose-body[header=True count=1 refused=False]; empty-body[header=True count=1 refused=False]; table-supplied[header=True count=1 refused=False]`

#### What to do

1. In `tools/round_close.py`, make `render_report` (and so `report`) emit the template's header-only `## Card walk` table directly under the heading when the supplied body holds no table with that header; keep a supplied table exactly once, and leave a body that already carries the table with rows untouched.
2. Read the header from the template `render_report` already renders against, never from a typed copy.
3. Keep `validate_facts_shapes` refusing a supplied Card walk table whose header differs from the template's.
4. Add the tests below to `tests/test_round_close.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `card-walk prose-body[header=True count=1 refused=False]; empty-body[header=True count=1 refused=False]; table-supplied[header=True count=1 refused=False]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the prose-body and empty-body cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A prose Card walk body renders the header-only table directly under `## Card walk`, before the prose.
- A body that already holds the table renders it exactly once.
- A supplied table with a different header is still refused by `validate_facts_shapes`.

#### Test scenarios
- **Unit:** `render_report` over minimal v1 facts with a prose, an empty and a table-holding Card walk body renders exactly one header-only table in each.
- **Integration:** the rendered prose-body report passes the `ProducedReportSectionContractTests` reader's `produced_section_violates` for the implementation role.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: The supersession refusals name the canonical ending

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-14`
**Severity/Priority:** low
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The toolkit's only supersession grammar is ``This report supersedes `<old>` for the same delivery round and attempted card subset.`` (answer A, 2026-10-20: the port's `correct-supplement` fork is not ported and SPA regenerates its 1617 successor with the toolkit's writer). A port-written section ``This report supersedes `<old>` `` with no ending is refused by `superseded_report(strict=True)` (`tools/round_close.py` near 4406) with `Superseded report section needs exactly one This report supersedes <path> sentence`, a message that never names the ending, and `implementation_authorship._authorship_subject` then returns the successor's own bytes, so the signed digest ends `REPORT_SIGNATURE_STALE: report differs from signed decisions` (E-07). G-11's legacy rule for committed reports (`67a2f0c8`) and the 16.4.0 cycle's IMPL-20 repair of `_attempt_successors` are outside this card.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-14` — Read how: `python3 -B -c 'import subprocess,sys,tempfile;from pathlib import Path;sys.path.insert(0,".");from tools import round_close as rc,implementation_authorship as ia;exec("def msg(f,*a):\n try:\n  f(*a)\n  return None\n except Exception as e:\n  return str(e)");b=chr(96);O="docs/impl-guides/g-impl-report-20261017-1544.md";N="docs/impl-guides/g-impl-report-20261019-1617.md";old="# Implementation report\n\n## Summary\n- **Result commit:** "+b+"a"*40+b+"\n";port=old+"\n## Superseded report\n\nThis report supersedes "+b+O+b+"\n";ours=port.rstrip("\n")+" for the same delivery round and attempted card subset.\n";E="for the same delivery round and attempted card subset";t=tempfile.mkdtemp();g=lambda *a:subprocess.run(["git","-C",t,*a],check=True,capture_output=True);[g(*a) for a in (("init","-q","-b","main"),("config","user.email","a@b.c"),("config","user.name","n"))];Path(t,O).parent.mkdir(parents=True);Path(t,O).write_text(old);g("add","-A");g("commit","-qm","old");s=msg(lambda x:rc.superseded_report(x,strict=True),port);a=msg(ia._authorship_subject,port,Path(t),N);o=msg(lambda x:rc.superseded_report(x,strict=True),ours);print("port-strict-refused="+str(s is not None)+"; port-strict-names-ending="+str(E in str(s))+"; port-authorship-names-ending="+str(E in str(a))+"; ours-strict-refused="+str(o is not None))'` — from the repository root; proxy: the substring "for the same delivery round and attempted card subset" in the refusal messages of the strict reader and of the authorship subject function; negative control: the report carrying the canonical sentence → ours-strict-refused=False (printed by the reading), and the unfixed tree → both names-ending values False

Value at emission: At `92b872b8`: `port-strict-refused=True; port-strict-names-ending=False; port-authorship-names-ending=False; ours-strict-refused=False`; after this finding: `port-strict-refused=True; port-strict-names-ending=True; port-authorship-names-ending=True; ours-strict-refused=False`

The reading drives `tools/round_close.py` (`superseded_report`) and `tools/implementation_authorship.py` (`_authorship_subject`).

#### What to do

1. In `tools/round_close.py`, make the strict refusal of `superseded_report` name the canonical ending `for the same delivery round and attempted card subset`, and keep the canonical sentence accepted; change no other reading, no successor resolution and no legacy rule.
2. In `tools/implementation_authorship.py`, make `_authorship_subject` (or the refusal it leads to) name the same canonical ending when the successor's `## Superseded report` section is one the strict reader refuses, instead of ending only `REPORT_SIGNATURE_STALE`.
3. Grep `tests/` for the current refusal text before changing it, and update only the assertions in this card's Scope.
4. Add the tests below to `tests/test_round_close_2.py` and `tests/test_implementation_authorship.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tools/implementation_authorship.py`, `tests/test_round_close_2.py`, `tests/test_implementation_authorship.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-14's reading prints `port-strict-refused=True; port-strict-names-ending=True; port-authorship-names-ending=True; ours-strict-refused=False` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and both names-ending cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The canonical sentence is still read as its predecessor with no refusal.
- Two `This report supersedes` sentences in one section are still refused.
- A committed legacy section G-11 reads is still read by G-11's rule.

#### Test scenarios
- **Unit:** `superseded_report(port_section, strict=True)` raises a message containing `for the same delivery round and attempted card subset`.
- **Integration:** the authorship check of a port-grammar successor over its committed predecessor reports the canonical ending.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: `round_close.py report-kit` generates the drafter's and signer's briefs and launch scripts

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-10`
**Severity/Priority:** medium
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

No toolkit command writes the drafter's and signer's briefs, their SHA-256 files or their launch scripts: the last round did it with `make_role.py` (briefs from 22,010 B and 9,055 B templates, scripts embedding the brief digest), `build_facts.py`, `make_signed.py`, `authorship.py attach` and `bind`, `render.py`, `cost.py` and `run_readings.py`, all under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/report/` (reference material only); `round_close.py` offers `report-route`, `report-author`, `report`, `draft`, `cost-receipt` and `preflight` (E-05). The recorded reading proves only that the subcommand exists (the source's note on OP-10); the generated-content properties are this card's executing reading.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-10` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b3_report_kit_subcommand.py` — from the repository root; proxy: the exact subcommand name report-kit; negative control: report-route → True (printed by the reading itself as control report-route=True)

Value at emission: At `92b872b8`: `report-kit=False; control report-route=True; report-related=['cost-receipt', 'draft', 'report', 'report-author', 'report-route']`; after this finding: `report-kit=True; control report-route=True`

#### What to do

1. Add a `report-kit` subcommand to `tools/round_close.py`'s `_parser`, implemented in a new module `tools/report_kit.py`: from the guide, the run directories and the collections it writes, into an explicit output directory, the drafter's and the signer's briefs, one `.sha256` file per brief, and one launch script per role whose model and effort come from `report-route` (never typed) and which embeds its brief's SHA-256.
2. The briefs hold every card ID of the guide, name the mandatory empty tables (`## Card walk`, and `## Probe results` when no probe is owed) with their exact template headers, and leave no `{PLACEHOLDER}`; the brief templates live in `tools/report_kit.py`, never as a new `references/*.md` file (`test_every_reference_is_cited_by_an_active_instruction` would refuse an uncited one).
3. Name the command once in `references/implementation-report-authorship.md` where the drafter and signer are launched.
4. Add the executing tests below in a new module `tests/test_report_kit.py`: a run of `report-kit` in a temporary directory over a fixture guide. `tools/report_kit.py` stays covered by them, inside the `tools/*` coverage floor.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `references/implementation-report-authorship.md`
- New files: `tools/report_kit.py`, `tests/test_report_kit.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-10's reading prints `report-kit=True; control report-route=True` at the round's result commit.
- [ ] The executing test passes at the round's result commit: `report-kit` over a three-card fixture guide writes both briefs, both `.sha256` files and both scripts; each brief names all three card IDs and the `## Card walk` header and holds no `{UPPER_CASE}` placeholder, and each script's embedded digest equals its brief's SHA-256.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A guide card ID missing from a generated brief fails the executing test.
- An output directory that already holds a brief is refused rather than overwritten.
- A route `report-route` refuses makes `report-kit` refuse with that reason and write nothing.

#### Test scenarios
- **Unit:** the brief renderer over a fixture guide leaves no `{UPPER_CASE}` placeholder and names every card ID.
- **Integration:** `python3 tools/round_close.py report-kit …` as a subprocess, with the repository root filtered out of `PYTHONPATH`, writes the kit and exits 0.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: `round_close.py resume` admits the resource and report-readiness global-gate resumption acts

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-12`
**Severity/Priority:** high
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

A stop is terminal in the phase oracle (`GLOBAL_GATE` raised in `references/review-cycle-phase-contract.py`, surfaced by `resume` as `resume: …` with no recovery), so SPA's cycle, which ended twice at `GLOBAL_GATE` (a protected first verification with `holistic audit` NOT RUN after a managed-probe `min-free-bytes-reserve` refusal, and a later one with `missing-wave-gate-status`), could neither resume nor be replayed; SPA's committed reports carry `**Global-gate resumption:** …#RESUME-0n`, which no toolkit reader knows (E-07, E-09). The port holds both routes: `d45e5ce8` with `8462da66` (`tools/resource_resumption.py`, `ResourceGlobalGateResumption`, `resume_resource_global_gate`) and `8ddea7e5` (`tools/readiness_resumption.py`, `ReportReadinessGlobalGateResumption`, `resume_report_readiness_global_gate`), with their tests; the patches are at `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/research/port-{d45e5ce8,8462da66,8ddea7e5}.patch` and are review material only. Their new files apply clean; their hooks in `round_close.resume_machine`, `round_evidence.repair_preflight`/`repair_dispatch_context`, `report_preflight` and the phase contract do not, and the `tools/inner_redispatch.py` hunk is superseded by 16.4.0's `ledger_parent` (research `b5-b6.md`).

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-12` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b5_resumption_tools.py` — from the repository root; proxy: the substring "Global-gate resumption" in the concatenated tools/*.py and finding_guard.py source (the last token only, the first four tokens are structural); negative control: the unmodified source → False, and the same source with one injected "# **Global-gate resumption:** x" line → True

Value at emission: At `92b872b8`: `resource_resumption=missing readiness_resumption=missing phase_transitions=none round_close_resume_flags=none reader_for_Global-gate_resumption_field=False`; after this finding: `resource_resumption=present readiness_resumption=present phase_transitions=resume_resource_global_gate,resume_report_readiness_global_gate round_close_resume_flags=--resource-resumption,--report-readiness-resumption reader_for_Global-gate_resumption_field=True`

The reading looks up `tools/resource_resumption.py` and `tools/readiness_resumption.py` by module spec, the phase transitions on `references/review-cycle-phase-contract.py`'s machine, `tools/round_close.py`'s `resume` flags, and the field name across `tools/*.py` and `references/finding_guard.py`.

#### What to do

1. Port `tools/resource_resumption.py` and `tools/readiness_resumption.py` with their tests, re-derived against 16.4.0, and add the two acts and phase transitions (`ResourceGlobalGateResumption`/`resume_resource_global_gate`, `ReportReadinessGlobalGateResumption`/`resume_report_readiness_global_gate`) to `references/review-cycle-phase-contract.py`'s `DeliveryPhaseMachine`.
2. Re-derive the hooks by hand: `round_close.resume_machine` collects the acts from the reports' `**Global-gate resumption:**` field and the `--resource-resumption` and `--report-readiness-resumption` flags of `round_close.py resume`; `round_evidence.repair_preflight`/`repair_dispatch_context` take the resource act; `report_preflight` draft and verifier readiness read the field. Skip the port's `tools/inner_redispatch.py` hunk.
3. `resume` accepts a committed, approved `RESUME-nn` act of each kind for exactly one blocked `GLOBAL_GATE` verification per guide, and refuses a stale, reused or semantically failing act.
4. Keep `report_preflight.wave_gate_status_errors`; do not port the port's `readiness_resumption.wave_gate_status_errors` or `tests/test_wave_gate_status.py`, and adapt the ported readiness tests' fixtures to the toolkit's wave-gate format.
5. The acts SPA committed (RESUME-01, RESUME-02) are in the port's schema; read them byte-for-byte, with no change to SPA's repository. Add no `references/*.md` procedure file. The new test modules import no `tools/wave_driver.py` at module scope, and keep both new modules and the new transitions covered, inside the `tools/*` and phase-contract coverage floors.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tools/round_evidence.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: `tools/resource_resumption.py`, `tools/readiness_resumption.py`, `tests/test_resource_resumption.py`, `tests/test_report_readiness_resumption.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-12's reading prints `resource_resumption=present readiness_resumption=present phase_transitions=resume_resource_global_gate,resume_report_readiness_global_gate round_close_resume_flags=--resource-resumption,--report-readiness-resumption reader_for_Global-gate_resumption_field=True` at the round's result commit.
- [ ] The ported tests pass at the round's result commit, and a test of each kind's stale, reused and semantically failing act refuses.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A second resource act for the same guide is refused as reused.
- An act whose recorded blocked verification is not the guide's `GLOBAL_GATE` head is refused as stale.
- A report with a bare `wave 1: 0` wave-gate entry is still refused by `report_preflight.wave_gate_status_errors`.

#### Test scenarios
- **Unit:** `resume_resource_global_gate` over a machine blocked at `GLOBAL_GATE` by a resource refusal returns to the verification phase with spent rounds unchanged; the same with a readiness act.
- **Integration:** public `round_close.py resume --resource-resumption <act>` over a committed fixture cycle blocked at `GLOBAL_GATE` exits 0 and prints its result keys; without the act it refuses as at the guide's base.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-13

### IMPL-13: Native `resume` succeeds on the read-only SPA docs clone

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-13`
**Severity/Priority:** medium
**Workstream:** E — Round close, collection gate, reports and global-gate resumption
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The operator's acceptance for item 5: on a clone of SPA's docs at `4b348882`, `correct-supplement`, then O(3), then `resume` succeeds on the new toolkit. Measured after repair round 2: `correct-supplement` writes its successor and `resume` passes P2, then stops at `RoundCloseError: resume: linked completed attempts do not cover ledger baseline + 1 through current cost`; SPA's own measurement at `ad4371f5` ends `observe` O(3) `BLOCKED` with stop reason global gate (`holistic audit`) from attempt 1's `GLOBAL_GATE` terminal, which SPA resumed by RESUME-01 and RESUME-02 (E-09). The inference is that the two blocked rounds are linkable only through those acts, so IMPL-12's routes are expected to answer this stop; what follows it is unmeasured (A-05). B-07: a further reader gap the replay shows is a new finding of the next round, not this card's scope.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-13` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b5_spa_resume_native.py` — from the repository root, about 240 s under load

Value at emission: At `92b872b8`: `RoundCloseError: resume: linked completed attempts do not cover ledger baseline + 1 through current cost`; after this finding: `resume_ok keys=` followed by the first six sorted result keys (unmeasured until OP-12 lands, A-05)

The reading drives `tools/round_close.py` (`from tools import round_close as rc`, then `rc.resume`).

#### What to do

1. After IMPL-12, run OP-13's reading over the unmodified SPA docs clone (`GIT_OPTIONAL_LOCKS=0`, no monkeypatch).
2. Where `resume` still stops because the linked-attempt accounting does not count a round resumed by a committed act, repair that accounting in `tools/round_close.py` so the acts IMPL-12 admits account for the blocked rounds they resume.
3. Where it stops at a reader gap outside the two resumption routes, change nothing for it: record the exact stop in the implementation report's `## Deviations from plan`, so the next round can card it (B-07).
4. Neither SPA's nor asystent-2's repository is changed; the clone is read-only.
5. Add a regression test to `tests/test_resource_resumption.py` on a fixture cycle shaped like SPA's (two blocked rounds, each resumed by one committed act).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_resource_resumption.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-13's reading prints `resume_ok keys=` followed by the first six sorted result keys at the round's result commit.
- [ ] The regression test passes at the round's result commit, and it fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The same fixture cycle without its acts still refuses at the linked-attempt accounting.
- A resumed round counts once toward spent rounds, never twice.

#### Test scenarios
- **Unit:** the linked-attempt accounting over a fixture chain with two act-resumed blocked rounds covers baseline + 1 through current cost.
- **Integration:** public `resume` over that committed fixture cycle exits 0.

#### Dependencies
- Blocked by: IMPL-12
- Blocks: nothing

### IMPL-14: `--capture-base` is refused before any gate when it is not a full SHA

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-18`
**Severity/Priority:** medium
**Workstream:** F — Lifecycle gate dispatch
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The `--capture-base` shape check (`FULL_SHA.fullmatch(capture_base)` raising `--capture-base must be a full lowercase SHA`, `tools/lifecycle_gate_dispatch.py` near 1429) lives in `_commit_gated_plan`, which `main` calls only after `dispatch_plan` (near 1835) has run every gate; the earlier `--then-commit` guard (near 1789) checks only that the value is present, so a symbolic value such as `HEAD` costs a full gate run before the refusal (E-07). Decided on 2026-10-20: a non-SHA value is refused before any gate, with an example; `HEAD` is not resolved.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-18` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b6_capture_base_order.py` — from the repository root; proxy: dispatch_plan is replaced by a counter so no gate runs, and the refusal text is clipped to 80 characters; negative control: the same fixture with --capture-base set to a full 40-hex SHA instead of HEAD → exit=0 gates_executed_before_refusal=8 refusal='' commits=2

Value at emission: At `92b872b8`: `exit=1 gates_executed_before_refusal=8 refusal='dispatcher refused: --capture-base must be a full lowercase SHA' commits=1`; after this finding: `exit=1 gates_executed_before_refusal=0` and `commits=1`, the refusal naming `--capture-base` with an example SHA

The reading drives `tools/lifecycle_gate_dispatch.py` (`from tools import lifecycle_gate_dispatch as d`, then its real `main`).

#### What to do

1. In `tools/lifecycle_gate_dispatch.py` `main`, validate `--capture-base` against `FULL_SHA` in the `--then-commit` argument block, before planning or running any gate, and refuse with a message naming `--capture-base` and carrying an example full lowercase SHA.
2. Keep the check in `_commit_gated_plan` as the second line of defence; resolve no symbolic value.
3. Add the tests below to `tests/test_lifecycle_gate_dispatch.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-18's reading prints `exit=1 gates_executed_before_refusal=0` with `commits=1` and a refusal that names `--capture-base` and carries an example SHA at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the `HEAD` case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `--capture-base HEAD` exits 1 with no gate run and no commit.
- An abbreviated or upper-case SHA is refused the same way.
- A full 40-hex lowercase SHA runs the gates and commits as at the guide's base.

#### Test scenarios
- **Unit:** `main` with `--then-commit --capture-base HEAD` and a counting `dispatch_plan` returns 1 with zero calls.
- **Integration:** the dispatcher run as a subprocess over a staged lifecycle report with `--capture-base HEAD` prints the refusal naming `--capture-base` and leaves `HEAD` unmoved.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: `close` drops the `install` step and `--no-install`

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`install` ran 0 of 21 recorded close executions of the 2026-10-15..20 campaign, every skip reason "installation waits for the release step", and a consumer's final close passes `--no-install` to turn it off (16.3.0). The step runs the target repository's `install.sh`, which only this toolkit has; installation already happens at release (CLAUDE.md: "Verified activation … ran `./install.sh` from the primary checkout"). Its only recorded failure is that it ran when skipped (`docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-20`). The finding prices about 18 lines of `tools/wave_driver.py` (`CLOSE_STEPS` member `install`, its `close` branch, `CloseInputs.has_install`, `close_round_plan(has_install=)`, `--no-install` and its `--skip install` conflict refusal) plus the tests naming them.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-01` — Read how: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/wave_driver.py').read_text());s=[ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and [x.id for x in n.targets if isinstance(x,ast.Name)]==['CLOSE_STEPS']][0];o=[a.value for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'attr','')=='add_argument' for a in n.args if isinstance(a,ast.Constant)];print({'install_step':'install' in s,'no_install_option':'--no-install' in o})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'install_step': True, 'no_install_option': True}`

#### What to do

1. In `tools/wave_driver.py`, delete the `install` member of `CLOSE_STEPS`, its branch in `close`, `CloseInputs.has_install`, `close_round_plan`'s `has_install` parameter, `close-round`'s `--no-install` option and its `--skip install` conflict refusal; `prepare`'s unrelated workspace `install_command` stays.
2. In `references/implementation-report-authorship.md` `### Single-pass wave close`, drop `install` from the step list; installation stays the release step's own `./install.sh`. `CLAUDE.md`'s 16.3.0 `--no-install` mention is the orchestrator's at the release step; this card does not edit `CLAUDE.md`.
3. Replace each `tests/test_wave_driver.py` test of the step or the option with one asserting the subtraction: `close` runs no `install`, `--skip install=…` is refused `SKIP_STEP_UNKNOWN`, and `close-round --final` without `--no-install` installs nothing. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `references/implementation-report-authorship.md`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-01's reading prints `{'install_step': False, 'no_install_option': False}` at the round's result commit.
- [ ] The replacement tests pass at the round's result commit, and the `install`-absent case fails against the guide's base.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `close-round … --no-install` is refused by the parser as an unknown option, so a consumer script that passed it must drop it.
- `--skip install=REASON` is refused `SKIP_STEP_UNKNOWN`.
- `prepare`'s workspace `install_command` behaves as at the guide's base.

#### Test scenarios
- **Unit:** `close_round_plan` for a final close lists no `install` step; `parse_skip_declarations` refuses `install`.
- **Integration:** `close-round --final` over `CloseRoundTests`' stub toolkit runs no `install.sh` and records no `install` step.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-21, IMPL-22, IMPL-27

### IMPL-16: `close` drops `prepare-next` and `--next`

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`prepare-next` ran 0 of 20 recorded closes: 7 skips are `close-round`'s own code-owned reason ("close-round names the next wave's prepare in its handover"), 6 say "wave 2 is prepared by hand with its operator decisions", and 7 that the round or repair has one wave. The step builds `prepare`'s argv without `--decisions`, so any wave with operator answers is prepared again by hand anyway, and `close_round`'s handover already prints `wave_driver.py prepare <guide> <wave+1> <integrated head> …`. Code: the `close` branch (about 32 lines, `next_wave`), the handover's `prepared` lookup (about 8 lines), `--next` in `_add_close_options` (shared by `close` and `close-round`) and 19 lines of `tests/test_wave_driver.py`. `start-impl/SKILL.md` names the option in its close-round invocation (`[--next M]`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-02` — Read how: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/wave_driver.py').read_text());s=[ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and [x.id for x in n.targets if isinstance(x,ast.Name)]==['CLOSE_STEPS']][0];o=[a.value for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'attr','')=='add_argument' for a in n.args if isinstance(a,ast.Constant)];print({'prepare_next_step':'prepare-next' in s,'next_option':'--next' in o})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'prepare_next_step': True, 'next_option': True}`

#### What to do

1. In `tools/wave_driver.py`, delete the `prepare-next` member of `CLOSE_STEPS`, its `close` branch, `--next` and `CloseInputs.next_wave`, `close_round`'s `prepared` handover branch and its code-owned `prepare-next` skip; the handover's printed `prepare` command for `wave + 1` survives unchanged.
2. In `start-impl/SKILL.md`, remove ` [--next M]` from the `close-round` invocation and change nothing else (a byte-negative mandatory-path change: the integration writer re-records the context figures); in `references/implementation-report-authorship.md` `### Single-pass wave close`, drop `prepare-next` from the step list.
3. Replace each `tests/test_wave_driver.py` test of the step or the option with one asserting the subtraction: the handover names `prepare <guide> <wave+1> <head>`, and `--next` is refused by the parser. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `start-impl/SKILL.md`, `references/implementation-report-authorship.md`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-02's reading prints `{'prepare_next_step': False, 'next_option': False}` at the round's result commit.
- [ ] The replacement tests pass at the round's result commit, and the handover case names `prepare` for `wave + 1` at both the guide's base and the result commit.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] `start-impl/SKILL.md` differs from the guide's base only by the removed ` [--next M]`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A wave with operator decisions is prepared with `prepare --decisions`, exactly as before.
- The last wave's handover names no next `prepare` and names the final close, as at the guide's base.
- `--skip prepare-next=REASON` is refused `SKIP_STEP_UNKNOWN`.

#### Test scenarios
- **Unit:** `close_round`'s handover for wave 1 of a two-wave guide prints `wave_driver.py prepare <guide> 2 <head>`.
- **Integration:** `close-round 1 <run>` over `CloseRoundTests`' stub toolkit records no `prepare-next` step and exits 0.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-27

### IMPL-17: `close` drops the `re-test` step and `--retest`

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`re-test` ran 0 of 21 recorded closes: 8 skip reasons name "the integration lane and the full gate of this final close", 13 the orchestrator's own lane or module run after integration, and without a hand-supplied `--retest` command the step fails unless skipped. The re-measurement of the integrated head survives in `close-round --final`'s `integration-lane` and `full-gate`, and `OP-07` (IMPL-22, this agent) moves the lane to every non-final close. The guide `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831.md` once recorded "Leave `close` strict and `re-test` live: `--retest` is a real measurement"; the operator chose deletion over that note on 2026-10-20.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-03` — Read how: `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/wave_driver.py').read_text());s=[ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and [x.id for x in n.targets if isinstance(x,ast.Name)]==['CLOSE_STEPS']][0];o=[a.value for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'attr','')=='add_argument' for a in n.args if isinstance(a,ast.Constant)];print({'re_test_step':'re-test' in s,'retest_option':'--retest' in o})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'re_test_step': True, 'retest_option': True}`

#### What to do

1. In `tools/wave_driver.py`, delete the `re-test` member of `CLOSE_STEPS`, its `close` branch, `CloseInputs.retest` and `--retest`; `integration-lane` stays the one re-test of an integrated head.
2. In `references/implementation-report-authorship.md` `### Single-pass wave close`, drop `re-test` from the step list and the sentence `` `re-test` uses the admitted integrated HEAD. ``.
3. Replace each `tests/test_wave_driver.py` test of the step or the option with one asserting the subtraction: `close` records no `re-test` step, `--retest` is refused by the parser, and `--skip re-test=…` is refused `SKIP_STEP_UNKNOWN`. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `references/implementation-report-authorship.md`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-03's reading prints `{'re_test_step': False, 'retest_option': False}` at the round's result commit.
- [ ] The replacement tests pass at the round's result commit, and the `re-test`-absent case fails against the guide's base.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A close with no `--retest` and no `--skip re-test` passes the step list, where at the guide's base it failed.
- `close-round --final` still runs `integration-lane` and `full-gate`.

#### Test scenarios
- **Unit:** `CLOSE_STEPS` holds no `re-test`; `parse_skip_declarations` refuses `re-test`.
- **Integration:** `close 1 <run>` over the stub toolkit with no `--retest` exits 0 and records no `re-test` step.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-22, IMPL-27

### IMPL-18: `wave_driver.py` drops `--after-close`

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

IMPL-8 (wave 2) removed `integrate`'s base-equality refusal, `_after_close_head` and `round_close.py integrate --after-close`. `tools/wave_driver.py` still declares `--after-close` in `_add_close_options` (shared by `close` and `close-round`), carries it in `CloseInputs.after_close` and forwards each record as `--after-close` to `round_close.py integrate` (near 3300); `tests/test_wave_driver.py` `test_close_commands_keep_repeated_after_close_records_in_order` pins that forwarding.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-06` — Read how: `python3 -c "import ast,pathlib;d={n.name:n for n in ast.parse(pathlib.Path('tools/round_close.py').read_text()).body if isinstance(n,ast.FunctionDef)};print({'_after_close_head':'_after_close_head' in d,'integrate_after_close':'after_close' in [a.arg for a in d['integrate'].args.kwonlyargs]})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'_after_close_head': True, 'integrate_after_close': True}`

The reading reads `tools/round_close.py`, which IMPL-8 changes; this card removes the matching option and forwarding in `tools/wave_driver.py`, so no caller names the removed parameter.

#### What to do

1. In `tools/wave_driver.py`, delete `--after-close`, `CloseInputs.after_close` and its forwarding to `round_close.py integrate`.
2. Replace `test_close_commands_keep_repeated_after_close_records_in_order` with a test asserting the subtraction: a `close` after HEAD moved by an out-of-band commit forwards no `--after-close` and integrates. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-06's reading prints `{'_after_close_head': False, 'integrate_after_close': False}` at the round's result commit, and `git grep -n -- --after-close -- tools` prints nothing.
- [ ] The replacement test passes at the round's result commit.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `close … --after-close X` is refused by the parser as an unknown option.
- A close whose HEAD does not contain the wave base still refuses through `integrate`'s ancestry check.

#### Test scenarios
- **Unit:** the `integrate` argv `close` builds names no `--after-close`.
- **Integration:** `close 1 <run>` after an out-of-band documentation commit on HEAD integrates without a hand-run `round_close.py integrate --base <moved HEAD>`.

#### Dependencies
- Blocked by: IMPL-8
- Blocks: IMPL-27

### IMPL-19: Honouring reads the executor's session from the launcher record `retain` kept

**Source:** `docs/audits/pragmatic-review-report-v3.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`_launcher_started` (`tools/delegated_routing.py` near 463, 67 lines) and the brief re-parsing loop of `_launcher_session` (near 413) re-prove, by parsing the LLM launcher's Bash text byte for byte, the starting launcher that `retain` already picked from the toolkit's own prompt (`_launch_attempt` returns 1 for the generated prompt and *n* for a `Reattach n of m` lead; a reattaching transcript is kept beside it). After `08fae3b9` it refused twice for runs this session started: `rr2-w2` chained `wait` into the launch call, and `rr3-w2` rewrote the brief's path as `$R/codex-D.launch.json` and appended `echo LAUNCH_DONE_RC=$?`; each was resolved with `--skip honouring`, which also dropped the model/effort check. The operator chose this subtraction over `OP-21` on 2026-10-20: `OP-21` is rejected as superseded by `CR-05` and has no card here. The act, invocation, scope and model/effort legs of `executor_choice_proof` stay; only the 0412 `#OP-03` reading's `reattach-B` key changes, reporting `EXECUTOR_INVOCATION_MISMATCH` instead of `EXECUTOR_SESSION_UNPROVEN`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v3.md#CR-05` — Read how: `python3 -c "import ast,pathlib;d={n.name:n for n in ast.parse(pathlib.Path('tools/delegated_routing.py').read_text()).body if isinstance(n,ast.FunctionDef)};print({'_launcher_started':'_launcher_started' in d})"` — run from the repository root; proxy: Python `in` membership of each named member in the AST-derived list or set of names (a `CLOSE_STEPS` member, an `add_argument` constant or a top-level definition), never a substring of source text; negative control: the control copy of the four files with the subject removed → every key `False`

Value at emission: `{'_launcher_started': True}`

#### What to do

1. In `tools/delegated_routing.py`, delete `_launcher_started` and the brief-parsing loop of `_launcher_session`; read the executor's session with `launch_session` from the launcher record `retain_workflow_records` kept as the starting one (`stage_record(record, LAUNCHER_ROLE)`), refusing `EXECUTOR_SESSION_UNREADABLE` when that record is absent or names no session, as today.
2. Keep `executor_choice_proof`'s act, invocation, scope and model/effort legs byte-identical in behaviour: a launch from another session still refuses `EXECUTOR_INVOCATION_MISMATCH`, and a reused invocation still refuses on the act row.
3. Where `retain_workflow_records` (`tools/wave_driver.py`) must name which kept launcher record started the wrapper for this to hold, make that change here; `references/implementation-report-authorship.md` already says the starting launcher's transcript is the launcher record and stays unchanged.
4. Replace the tests that asserted `EXECUTOR_SESSION_UNPROVEN` (`tests/test_delegated_routing.py` near 437, `tests/test_tier_honouring.py` near 1879) with ones asserting the surviving legs: a reattaching launcher from another session refuses `EXECUTOR_INVOCATION_MISMATCH`, and a starting launcher whose result is `wrapper started` plus `LAUNCH_DONE_RC=0`, or that chained `wait`, passes honouring. The whole-tree test count does not drop.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] CR-05's reading prints `{'_launcher_started': False}` at the round's result commit.
- [ ] The replacement tests pass at the round's result commit: the `rr3-w2` and `rr2-w2` launcher shapes pass honouring with no `--skip honouring`, and another session's launcher refuses `EXECUTOR_INVOCATION_MISMATCH`.
- [ ] Every test the card replaces is named in the implementation report beside its replacement, and the whole-tree test count does not drop.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A launcher record that names no session still refuses `EXECUTOR_SESSION_UNREADABLE`.
- An absent launcher record still refuses `EXECUTOR_SESSION_UNREADABLE`.
- The model/effort pair check runs in every honouring that previously needed `--skip honouring` for a launcher-shape refusal.

#### Test scenarios
- **Unit:** `executor_choice_proof` over a run whose starting launcher's result is `wrapper started` / `LAUNCH_DONE_RC=0` returns the act's cycle invocation.
- **Integration:** `tier_honouring.py check` over a delegated run whose launcher chained `wait` passes, where at the guide's base it refused `EXECUTOR_SESSION_UNPROVEN`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-20, IMPL-27

### IMPL-20: A died wrapper's cards retry without a sidecar, and `retain` reads a launcher with no receipt

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-02`
**Severity/Priority:** medium
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`codex_retry` (`tools/delegated_routing.py` near 702) validates a retry's cards against the predecessor's, which `tier_honouring.read_record` takes from the record's `<record>.meta.json` sidecar; only `workflow_codex._bind_executor_record` writes it, and only after a readable final report (E-03). A wrapper that died with no final report leaves no sidecar, so every retry card is "outside the predecessor", although the cards are in the run's own launch input. Separately `retain_workflow_records` (`tools/wave_driver.py` near 2074) refuses a launcher whose relayed return is no parsable receipt header with `WAVE_DRIVER_RETAIN (needs exactly one completed transcript)`, while the wrapper's `<prefix>.out` and `<prefix>.done` already hold the `CODEX-EXIT` that `delegated_routing._reattached_return` (near 201) reads for honouring. A-02: the retain half is pinned to the specification's wording, so keeping a refusal plus `--skip` does not satisfy it. OP-02's reading calls `codex_retry` over a record with no sidecar and no launch input beside it, so the routing function itself must admit a predecessor that names no cards; the run's launch input is read by `prepare`. IMPL-19 (this agent, earlier) has already replaced the launcher-shape proof in the same file and in `retain`.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-02` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b1_d11_dead_launcher_retain.py` — from the repository root; proxy: refusal classified by the substring "exactly one completed" and a 59-character slice of the routing refusal; negative control: retain-failed-receipt (launcher returned a failing receipt header) → retained launcher,writer not-run fix,integrator, and a retry with a sidecar naming the cards (control-with-sidecar) → admitted [rung triple]

Value at emission: At `92b872b8`: `retain-failed-receipt=retained launcher,writer not-run fix,integrator; retain-no-receipt=WAVE_DRIVER_RETAIN (needs exactly one completed transcript); retry-after-died-wrapper=retry names cards outside the predecessor: IMPL-10, IMPL-11; control-with-sidecar=admitted [rung triple]`; after this finding: `retain-failed-receipt=retained launcher,writer not-run fix,integrator; retain-no-receipt=retained launcher,writer not-run fix,integrator; retry-after-died-wrapper=admitted [rung triple]; control-with-sidecar=admitted [rung triple]`, where `[rung triple]` is the promoted-rung model identifier and reasoning level the reading prints

#### What to do

1. In `tools/delegated_routing.py`, let `codex_retry` admit a predecessor record that names no cards (a died wrapper with no sidecar) on the calibrated rung, keeping every other retry check (the starting-rung match, the reason, the top-rung refusal, native rung availability); a predecessor that names cards keeps today's subset rule in `_validate_retry_cards`, including the refusal of a reported `OK` card.
2. In `tools/wave_driver.py` `prepare --routing-retries`, read the retried agent's cards from the run's own launch input (the `launch-input.json`/spec the earlier `prepare` wrote) and refuse a retry naming a card outside them, so the scope check the sidecar used to carry still holds with no hand-written sidecar.
3. In `retain_workflow_records`, classify a launcher whose relayed return is no parsable receipt from the wrapper's `<prefix>.out` and `<prefix>.done`, reusing `_reattached_return`'s reading rather than a copy: a failed or unfinished wrapper retains the launcher, marks the writer `not-run` and records the fix and integrator stages as it does for a failing receipt header; a launcher with neither a receipt nor wrapper files is still refused.
4. `tools/tier_honouring.py`, named in the finding's Area, stays unchanged: the cards come from the launch input and `read_record` keeps reading the sidecar when one exists.
5. Add the tests below to `tests/test_wave_driver.py` (`NativeRecordRetentionTests`) and `tests/test_delegated_routing.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `retain-failed-receipt=retained launcher,writer not-run fix,integrator; retain-no-receipt=retained launcher,writer not-run fix,integrator; retry-after-died-wrapper=admitted [rung triple]; control-with-sidecar=admitted [rung triple]` at the round's result commit, the rung triple being the promoted-rung model identifier and reasoning level the reading prints.
- [ ] The executing test passes at the round's result commit: `prepare --routing-retries` for a died wrapper's agent with no sidecar admits a retry naming its launch-input cards and refuses one naming another card.
- [ ] The new tests pass at the round's result commit, and the retain-no-receipt and sidecar-less retry cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A retry naming a card outside the run's launch input is refused by `prepare` with the predecessor scope named.
- A launcher with no parsable receipt and no wrapper `.out` or `.done` is still refused by `retain`.
- A predecessor with a sidecar keeps today's subset rule, including the refusal of a reported `OK` card.

#### Test scenarios
- **Unit:** `codex_retry` over a sidecar-less record returns the calibrated rung; `retain_workflow_records` over a launcher that returned prose with a wrapper `.out` holding `CODEX-EXIT=1` retains the launcher and reports the writer `not-run`.
- **Integration:** `wave_driver.py prepare --routing-retries` over a died wrapper's run directory admits the retry on the calibrated rung with no hand-written sidecar.

#### Dependencies
- Blocked by: IMPL-19
- Blocks: IMPL-27

### IMPL-21: The `readings` step reads the toolkit-root lead, records each exit and can be skipped

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-05`
**Severity/Priority:** medium
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`READING_LEAD` (`tools/wave_driver.py` near 3657) accepts only `From the repository root:` and `Read how:`, so a guide written with `— From the toolkit root:` yields no reading and the step refuses `selected card has no command or manual reading`; a reading that prints nothing on stdout raises `WaveDriverError`, abandons every later reading and writes no `required-readings.json`; each reading's exit status is only in the transcript, never in its row; and `readings` is not among the steps `parse_skip_declarations` admits for `close-round` (near 4552), so `--skip readings=REASON` is `SKIP_STEP_UNKNOWN` (E-03). The hotfix final close was refused twice for these reasons and the orchestrator ran all 42 readings by hand. A-03: `crash: exit 0 step=ok rows=2` is the pinned shape: the step continues, each reading's own exit is recorded in its row, and a crashed reading is not a step failure.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-05` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b1_d15_close_round_readings.py` — from the repository root; proxy: run_guide_reading is patched to stand for the shell run (the step logic is real); negative control: both readings printing values → control: exit 0 step=ok rows=2 (and the crash line differs: exit 1 step=readings rows=0)

Value at emission: At `92b872b8`: `lead(toolkit=0 repository=1 read-how=1); crash: exit 1 step=readings rows=0; control: exit 0 step=ok rows=2; skip: exit 2 wave driver: SKIP_STEP_UNKNOWN: 'readings'; expected one of:`; after this finding: `lead(toolkit=1 repository=1 read-how=1); crash: exit 0 step=ok rows=2; control: exit 0 step=ok rows=2; skip: exit 0 ok`

#### What to do

1. In `tools/wave_driver.py`, let `READING_LEAD`/`guide_readings` yield the command after the `— From the toolkit root:` lead too, with today's two leads unchanged.
2. In the `readings` step of `close-round`, record a reading that exits non-zero or prints nothing as a row carrying its exit status and continue with the next reading; write `required-readings.json` with every row; the step ends `ok` per A-03.
3. Add `readings` to the steps `close-round` admits under `--skip STEP=REASON`, recording the reason as for every other skipped step.
4. Add the tests below to `tests/test_wave_driver.py` (`CloseRoundTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading prints `lead(toolkit=1 repository=1 read-how=1); crash: exit 0 step=ok rows=2; control: exit 0 step=ok rows=2; skip: exit 0 ok` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the toolkit-lead, crash and skip cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A reading that exits 1 with an empty stdout is recorded with exit status 1, and the next card's reading still runs.
- `--skip readings=REASON` records `REASON` in the step log and runs no reading.
- A card with no reading under any of the three leads is still refused `selected card has no command or manual reading`.

#### Test scenarios
- **Unit:** `guide_readings` over a guide whose three cards use the three leads yields three commands.
- **Integration:** `close-round --final` over `CloseRoundTests`' stub toolkit with one crashing reading exits 0 and writes `required-readings.json` with both rows and their exit statuses.

#### Dependencies
- Blocked by: IMPL-15
- Blocks: IMPL-27

### IMPL-22: A non-final `close-round` runs the integration lane and stops before the next wave on a failure

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-07`
**Severity/Priority:** high
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`close_round_plan` (`tools/wave_driver.py` near 4419) returns right after `close` when the close is not final, and `CLOSE_ROUND_FINAL_STEPS` (near 3607) alone holds `clone`, `integration-lane`, `full-gate`, `quality-gate` and `readings`, so a non-final `close-round` runs no lane (E-05). 16.4.0's regressions of waves 1, 2 and 3 surfaced only at the final close, in attempts of 16 m 46 s, 33 m 22 s, 31 m 50 s and 86 m 35 s; of the 63 failing tests 21 came from wave 1 and sat unseen through waves 2 and 3. A-04: the recorded reading reads the planner only, so this card adds an executing reading of the stop-before-next-wave and no-repeat clauses in a temporary Git repository.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-07` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b2_nonfinal_close_plan.py` — from the repository root

Value at emission: At `92b872b8`: `non-final steps=6 integration-lane=False; final steps=11 integration-lane=True`; after this finding: `non-final steps=N, at least 8 integration-lane=True; final steps=M integration-lane=True` (list membership of the planner only, A-04)

#### What to do

1. In `tools/wave_driver.py`, make `close_round_plan` plan `clone` and `integration-lane` after `close` for a non-final close, over the paths that wave changed (`lane_inventory` over the wave's base and its closed head), and make `perform` run them as the final close does.
2. A failed lane makes the non-final `close-round` exit non-zero, names the lane in `close-round/handover.md` and writes no next-wave step.
3. Record each lane's measured head and range in the run directory, and let the final close skip a lane already measured at the same head for the same range, naming the earlier record.
4. `start-impl/SKILL.md` stays byte-identical (440 B under its payload target); the handover the tool writes carries the new step.
5. Add the executing tests below to `tests/test_wave_driver.py` (`CloseRoundTests`), each in a temporary Git repository.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `non-final steps=N, at least 8 integration-lane=True; final steps=M integration-lane=True` at the round's result commit.
- [ ] The executing test passes at the round's result commit: a non-final `close-round` whose lane fails exits non-zero with the lane named in its handover, and a final close at the same head and range runs no second lane.
- [ ] The new tests pass at the round's result commit, and the non-final lane case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A non-final close whose wave changed no Python path still runs the lane's `wave` and forced modules.
- A final close whose head differs from the last non-final lane's head runs its own lane.
- A non-final close with a green lane exits 0 and names the next wave as at the guide's base.

#### Test scenarios
- **Unit:** `close_round_plan` for a one-writer non-final wave lists `clone` and `integration-lane` after `close`.
- **Integration:** `close-round 1 <run>` over a temporary Git repository with a failing lane module exits non-zero; `close-round 2 <run> --final` at an unchanged head after a green non-final lane records the lane step as reused.

#### Dependencies
- Blocked by: IMPL-15, IMPL-17
- Blocks: nothing

### IMPL-23: `launch-outcome` reads Git through physical paths and keeps canonical identities

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-15`
**Severity/Priority:** high
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`launch_outcome` (`tools/wave_driver.py` near 6249) refuses unless the source tuple equals its canonical identities, then reads Git with those paths and hands `collect --guide` and `--verification` the same; in a repository whose artifact root is `docs/plumbrule/`, the canonical form is not a path in the tree (`WAVE_DRIVER_GIT: git show refused: … path 'docs/audits/source.md' does not exist`) and the physical form is refused as not canonical, so no form passes (E-07, E-08). asystent-2 ran `launch-outcome` only through a private wrapper patching `report_preflight._guard`, after `try1` failed at `collect`. `outcome_measurement_recovery._physical` (near 114) already resolves the physical path (`ls-tree`, both forms, exactly one). The specification's acceptance is `launch-outcome` without asystent-2's wrapper on a clone of asystent-2; OP-15's reading is its fixture form.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-15` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b6_outcome_physical_path.py` — from the repository root; proxy: the refusal message text (shas and path prefixes normalised, clipped to 150) and a patched report_preflight._guard standing for the consumer wrapper; negative control: the physical arm without the patch → source tuple paths must be canonical (the patch is what moves it to the reasoning-tier stage)

Value at emission: At `92b872b8`: `canonical: WAVE_DRIVER_OUTCOME: source tuple is not committed at --head: WAVE_DRIVER_GIT: git show refused: fatal: path 'docs/audits/source.md' does not exist in &#124; physical: WAVE_DRIVER_OUTCOME: source tuple paths must be canonical &#124; wrapper: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`; after this finding: the canonical and the physical arm both print `WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`

The reading drives `tools/wave_driver.py` (`from tools import report_preflight, wave_driver`, then the real `launch_outcome`).

#### What to do

1. In `tools/wave_driver.py`, accept the source tuple in either form, compare canonical identities as today, and resolve one physical path per artifact once through the same rule as `outcome_measurement_recovery._physical` (call it through a function-scope import; one rule, never a copy).
2. Use the physical path for the three `git show` reads, `_artifact_from_text`'s path argument and `collect --guide`/`--verification`; keep canonical paths for identity comparison and instruction text (`/outcome-review …`).
3. Keep every other refusal of the source tuple unchanged. `tools/outcome_measurement_recovery.py` (`_physical`) and `references/finding_guard.py` (`_canonical_artifact_path`), named in the finding's Area, stay unchanged: this card reuses both as they are.
4. Add the tests below to `tests/test_wave_driver.py` (`LaunchOutcomeTests`) with a `docs/plumbrule/` fixture.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-15's reading prints `WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier` for both the canonical and the physical arm at the round's result commit, with no wrapper.
- [ ] The new tests pass at the round's result commit, and the canonical-input case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- In a `docs/` repository the canonical and physical forms are the same path and behave as at the guide's base.
- An artifact present under both roots is refused by the exactly-one rule.
- The `/outcome-review` instruction text names the canonical paths.

#### Test scenarios
- **Unit:** the physical resolution over a `docs/plumbrule/` fixture returns the physical path for a canonical input and for a physical input.
- **Integration:** `launch-outcome` with the canonical tuple over a `docs/plumbrule/` fixture passes the source-tuple stage and hands `collect --guide` the physical path.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-24

### IMPL-24: `launch-verify` shares the physical-path resolution

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-22`
**Severity/Priority:** low
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`launch_verify` (`tools/wave_driver.py` near 5598) reads Git with the guide and report paths exactly as given (`git show` near 5703) and has no physical-path resolution; in a `docs/plumbrule/` repository the canonical form lifecycle artifacts print is not a path in the tree, and only the physical form passes (E-07). The operator accepted this as P2 on 2026-10-20.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-22` — Read how: `python3 -B -c 'import sys,unittest;sys.path.insert(0,".");import tests.test_wave_driver as T;r={};ph=lambda p:p.replace("docs/impl-guides/","docs/plumbrule/impl-guides/");run=lambda s,k,g,p:(setattr(T,"GUIDE_PATH",g),setattr(s,"REPORT",p),r.update({k:(lambda c,o,e:"code="+str(c)+" git-show-refused="+str("git show refused" in e))(*s.launch_verify())}));f=lambda s:[s.root.joinpath("docs/plumbrule").mkdir(parents=True),T.git(s.root,"mv","docs/impl-guides","docs/plumbrule/impl-guides"),T.git(s.root,"commit","-qm","physical root"),setattr(s,"head",T.git(s.root,"rev-parse","HEAD")),run(s,"canonical",T.GUIDE_PATH,s.REPORT),run(s,"physical",ph(T.GUIDE_PATH),ph(s.REPORT))];P=type("P",(T.LaunchVerifyTests,),{"test_x":f});unittest.TextTestRunner(stream=open("/dev/null","w")).run(unittest.TestSuite([P("test_x")]));print(r)'` — from the repository root; proxy: git-show-refused is a substring test on stderr, the toolkit is the fixture's stub; negative control: the physical form → code=0 git-show-refused=False (executed now)

Value at emission: At `92b872b8`: `{'canonical': 'code=2 git-show-refused=True', 'physical': 'code=0 git-show-refused=False'}`; after this finding: `{'canonical': 'code=0 git-show-refused=False', 'physical': 'code=0 git-show-refused=False'}`

#### What to do

1. In `tools/wave_driver.py`, resolve `launch_verify`'s guide and report through IMPL-23's physical-path resolution, use the physical paths for its Git reads and the collect it runs, and keep canonical paths for identity and instruction text.
2. Add the tests below to `tests/test_wave_driver.py` (`LaunchVerifyTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-22's reading prints `{'canonical': 'code=0 git-show-refused=False', 'physical': 'code=0 git-show-refused=False'}` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the canonical case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `docs/` repository's `launch-verify` argv is byte-identical to the guide's base.
- The verifier prompt names the canonical guide and report paths.

#### Test scenarios
- **Unit:** `launch_verify` over a `docs/plumbrule/` fixture with canonical paths reads Git through the physical paths.
- **Integration:** `launch-verify` run over that fixture exits 0 for both input forms.

#### Dependencies
- Blocked by: IMPL-23
- Blocks: nothing

### IMPL-25: `launch-outcome` refuses `--collection` with `--capture` before any step

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-16`
**Severity/Priority:** medium
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`launch_outcome` always runs a fresh `collect` per verified wave from the supplied `--capture` files and then `merge_collections` over the supplied `--collection` files plus those, and `round_evidence.merge_collections` refuses a repeated owner (`writer … is admitted by more than one collection`); a `--collection` that already admits the verified writers therefore always collides, yet `--capture` is required to find the wave head (E-07). asystent-2's `try2` failed at `merge` after the observation, the capture and two collects had run (E-08).

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-16` — Read how: `python3 -B -c 'import json,sys,unittest;sys.path.insert(0,".");from tests.test_wave_driver import LaunchOutcomeTests as L;r={};f=lambda self:(lambda c,o,e:r.update(code=c,failed_step=o.get("failed_step"),steps_run=len([s for s in o.get("steps",[]) if s["status"]=="ok"]),refusal_names_both_flags=("--collection" in e and "--capture" in e)))(*self.launch_outcome("--collection",str(self.directory/"outcome-collect.json")));P=type("P",(L,),{"test_x":f});unittest.TextTestRunner(stream=open("/dev/null","w")).run(unittest.TestSuite([P("test_x")]));print(r)'` — from the repository root; proxy: refusal_names_both_flags is a substring test on stderr for --collection and --capture; negative control: the same fixture with the default capture only (no --collection) → code=0 failed_step=None steps_run=9 refusal_names_both_flags=False (executed now)

Value at emission: At `92b872b8`: `{'code': 1, 'failed_step': 'merge', 'steps_run': 2, 'refusal_names_both_flags': False}`; after this finding: `{'code': 1, 'failed_step': None, 'steps_run': 0, 'refusal_names_both_flags': True}` for the refusal form

#### What to do

1. In `tools/wave_driver.py` `launch_outcome`'s input validation, refuse `--collection` together with `--capture` before the first step, with a message naming both flags; this is the refusal form the reading measures.
2. Keep each flag alone behaving as at the guide's base. `tools/round_evidence.py` (`merge_collections`), named in the finding's Area, stays unchanged: the refusal form never reaches `merge`.
3. Add the tests below to `tests/test_wave_driver.py` (`LaunchOutcomeTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-16's reading prints `{'code': 1, 'failed_step': None, 'steps_run': 0, 'refusal_names_both_flags': True}` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the combined-flags case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `--capture` alone runs every step as at the guide's base.
- The refusal runs no observation, capture or collect.

#### Test scenarios
- **Unit:** `launch_outcome` with both flags returns 1 with an empty step log.
- **Integration:** the `launch-outcome` CLI with both flags prints a refusal naming `--collection` and `--capture`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-26: `launch-outcome` checks the model cache before its first step

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-17`
**Severity/Priority:** low
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`claude_models.capture(…)` is first called inside `launch_outcome`'s seventh step, `preflight`, after `observation`, `capture`, `collect`, `merge`, `launch-preconditions` and `admitted-state`; a stale model cache is therefore found only then (`CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache`), as in asystent-2's `try3` (E-07, E-08). `launch_verify` has the same placement and is outside this finding.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-17` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b6_model_cache_order.py` — from the repository root; proxy: the stale cache is injected by write_cache(now minus 10 h) and the refusal text is clipped to 90 characters; negative control: the same fixture with the injection removed (fresh cache) → code=0 failed_step=None steps_run=9

Value at emission: At `92b872b8`: ``code=1 failed_step='preflight' steps_run=5 err='"ModelRefusal: CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run `python3 tools/claude_m'``; after this finding: `code=1 failed_step=None steps_run=0` with the same refusal text

The reading drives `tools/wave_driver.py`'s real `launch-outcome` through `tests.test_wave_driver.LaunchOutcomeTests`.

#### What to do

1. In `tools/wave_driver.py` `launch_outcome`, check the model-cache freshness and the requested pair in input validation, before the first step, with the same refusal text; the `preflight` step then reuses that captured evidence rather than capturing again.
2. `launch_verify` stays unchanged for this card.
3. Add the tests below to `tests/test_wave_driver.py` (`LaunchOutcomeTests`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-17's reading prints `code=1 failed_step=None steps_run=0` with the same refusal text at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the stale-cache case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A fresh cache runs every step as at the guide's base.
- A cache stale by nine hours refuses with `CLAUDE_MODEL_EVIDENCE_REQUIRED` and no step run.

#### Test scenarios
- **Unit:** `launch_outcome` over a cache written ten hours ago returns 1 with an empty step log.
- **Integration:** the `launch-outcome` CLI over a fresh cache records the same `preflight` model evidence it recorded at the guide's base.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-27: A wave with a failed card and a dead launcher closes by toolkit commands only

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-06`
**Severity/Priority:** high
**Workstream:** G — Wave driver: close steps, retain, delegated routing and launch routes
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

OP-01 to OP-05 are read one by one, but nothing shows they compose: the pieces live in three incompatible fixtures (the `NativeRecordRetentionTests` run directory, `_close_fixture`'s delegated close, `CloseRoundTests`' stub toolkit), `close-round` binds a delegated agent only through `launch-input.json`, `calls.json` and a records root, and a synthetic end-to-end needs a builder that does not exist (E-03). Last round's wave needed hand-built `next-round-1640/collect/{w1,w2,w3,w3b,w3c}`. The operator accepted the end-to-end test as P3 (item 10). OP-06's reading conjoins OP-01 to OP-05 and the D13 pin and checks the named test exists; the verifier also runs the named test. Its `b1_d14_gate_vs_collect_integration.py` line measured `OP-04`, which the operator rejected as superseded by `CR-04` (IMPL-7); that clause of the composite is superseded and the reading itself is unchanged. After `CR-01` to `CR-05` the composed close is smaller: no `install`, `re-test` or `prepare-next` step, no `--after-close`, no gate-side overlap rule and no launcher-shape start proof.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-06` — Read how: `python3 -B -c 'import importlib,subprocess,sys;sys.path.insert(0,".");m=importlib.import_module("tests.test_wave_driver");e=hasattr(getattr(m,"SelfClosingWaveTests",None),"test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only");o=subprocess.run([sys.executable,"-B","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b1_acceptance_composite.py"],capture_output=True,text=True).stdout.splitlines()[-1];print(o+"; e2e-test-exists="+str(e))'` — from the repository root; proxy: the last output line of the composite script and a hasattr test on the named test class and method; negative control: `92b872b8` itself, where no fix exists → closes-without-hand-built-collection: no; e2e-test-exists=False

Value at emission: At `92b872b8`: `closes-without-hand-built-collection: no; e2e-test-exists=False`; after this finding: `closes-without-hand-built-collection: yes; e2e-test-exists=True` (the first part is a conjunction of OP-01 to OP-05 and the D13 pin; the verifier also runs the named test)

#### What to do

1. In `tests/test_wave_driver.py`, add one builder that composes the retain, the delegated-close and the close-round fixtures into one run directory under a durable temporary root (outside the system temporary directory, as `_close_fixture` requires), reusing `NativeRecordRetentionTests`' run directory, `_close_fixture` from `tests/test_delegated_pipeline_integrity.py` and `CloseRoundTests`' stub toolkit rather than copying them.
2. Add `SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only`: a wave of two delegated agents, one with an `OK` card and an executor-`FAILED` card, one whose launcher died; it runs only `wave_driver.py` commands (`prepare --routing-retries`, `retain`, `close-round` partial with the `OK` card admitted and the `FAILED` card named, the retry's close, `close-round --final` with its readings recorded, `launch-verify --cards … --collection …`), asserts each exits 0 or the expected partial, and asserts the run directory holds no collection or capture JSON a toolkit command did not write. It skips no step by hand: honouring reads the starting launcher `retain` kept (IMPL-19), and the gate step runs over `collect`'s own manifest.
3. Where the composed run shows the per-card admission (IMPL-2) does not reach `close_round_admission`, complete that leg in `tools/wave_driver.py` (`_admit_delegated_run`, `close_round_admission`). `collect` builds its manifest from the captured receipts' own cards (`tools/round_evidence.py` near 4652), so a receipt covering a subset of an agent's cards needs no change there; if the composed run shows otherwise, record it under `## Deviations from plan`, because `tools/round_evidence.py` is Agent 5's in wave 2 and relation 1 keeps it out of this wave.
4. The conjunction alone is not the acceptance; the named test is.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-06's reading prints `closes-without-hand-built-collection: yes; e2e-test-exists=True` at the round's result commit, or, when the only composite line that differs from its recorded after-value is `b1_d14_gate_vs_collect_integration.py` (the superseded `OP-04` clause), `closes-without-hand-built-collection: no; e2e-test-exists=True` with that line recorded under `## Deviations from plan` as superseded by `CR-04` and every other composite line at its after-value.
- [ ] `python3 -m unittest tests.test_wave_driver.SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only` passes at the round's result commit.
- [ ] `close-round`'s handover in that test names the refused `FAILED` card and admits the `OK` card's commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A collection or capture file in the run directory that no toolkit command wrote fails the named test.
- The partial close names the executor-`FAILED` card and admits the other card of the same workstream.
- The retry of the dead launcher's cards is admitted with no hand-written sidecar.

#### Test scenarios
- **Unit:** the builder yields a run directory whose `launch-input.json`, `calls.json` and records root bind both delegated agents.
- **Integration:** the named end-to-end test over that run directory, every step a `wave_driver.py` command.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21
- Blocks: nothing

### IMPL-28: A bespoke reading declares a positive control before emission

**Source:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-11`
**Severity/Priority:** medium
**Workstream:** H — Reading reachability at emission
**Wave:** 3
**Reasoning tier:** standard
**Decision needed:** D1 — reachability trigger breadth (the source report's open question): the proposed trigger covers 33 of the 38 rows of `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md` to catch a defect that hit 2; which rows must declare `positive control: {stand-in} → {output}` — (A) every bespoke reader (a stdin script or `python3 -c` that builds its own inputs) whose `Value at emission` carries an `after this finding:` clause, as the specification states it; (B) as A, with one stand-in allowed to serve every row of the same reading file; (C) only rows whose reading imports a product symbol the finding's requirement changes (23 of the 33), approximated from the row's Area cell — the recorded OP-11 reading calls `positive_control_defect(read_how, value)` with two arguments and no Area cell, so under C the reading as recorded cannot print its after-value; (D) A or B, plus `positive control: not applicable — {reason}` for a reading that only reads committed structure? D2 — context ceiling: the rule sentence (about 600 B) grows `references/review-lifecycle.md`, whose 1.10-floor room at `940afb63879af5459fbeb6bd4119c21b24c31e87` is 63 B in the experience family (`conversion-review` 147,209 B under 162,000 B), 660 B in delivery (`start-impl` 238,430 B under 263,000 B), 2,451 B in review and 6,709 B in memory — do you re-floor the experience ceiling (and the delivery ceiling if the sentence exceeds 660 B) in its own commit before this growth lands, as commit `3d8e8bf` did, or keep this card's change to `references/review-lifecycle.md` byte-neutral?
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 5551 tests in 2190.9s across 108 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `92b872b847414894b00dda05fe51372838d80d10` (log SHA-256 `53ea338ee04b37a5b3ce6b8c953521e2639855f52ef2fd49c473c5a8ac52356e`), the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`; the guide's base `940afb63879af5459fbeb6bd4119c21b24c31e87` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`references/review-lifecycle.md` (near 376) obliges a row's author to name the tree a repair produces, but nothing executes or checks the naming: both defective readings of the previous source report (rows OP-37 and OP-38 of `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md`) carried an `after this finding:` clause typed by hand. OP-37's reading calls `operator_act_commits` with an explicit start the card removes from the product, so no product change can move its last clause; OP-38's indexes `same[1]` on rows `guide_readings` deduplicates and exits 1 with `IndexError`. Both cost a measurement supplement and two `partial` cards (E-06). The specification's proposal: a staged reader `positive_control_defect` beside `proxy_reading_defects` in `tests/test_falsifiable_card_contract.py`. The prototype `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b4_prototype_checker.py` is reference material only; like the `proxy:` rule, the control proves a declaration, not that the stand-in was honest.

#### Reading at guide time

`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-11` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b4_reachability_reading.py` — from the repository root; proxy: that a checker refuses a missing or mismatched declaration on the two recorded rows, not that any reading is unreachable; negative control: a flags-nothing stub injected as the checker → all five rows clean, and a flags-everything stub → all five rows flagged (the correct prototype checker prints OP-37=flagged; OP-38=flagged; declared-control-row=clean; wrong-result-row=flagged; non-bespoke-row=clean)

Value at emission: At `92b872b8`: `absent`; after this finding: `OP-37=flagged; OP-38=flagged; declared-control-row=clean; wrong-result-row=flagged; non-bespoke-row=clean`

The reading imports `positive_control_defect` from `tests/test_falsifiable_card_contract.py` (`from tests.test_falsifiable_card_contract import positive_control_defect`).

#### What to do

1. Wait for D1 and D2. In `tests/test_falsifiable_card_contract.py`, add `positive_control_defect(read_how: str, value: str) -> str | None` beside `proxy_reading_defects`: within the trigger D1 selects, refuse a missing `positive control:` declaration, an empty stand-in or result, and a result that is not a whitespace-normalised substring of the after-clause; exempt a non-bespoke reading. Reuse the proxy rule's `→` partition.
2. Add a row walk over a staged source report's `## Expected effects` (the same rows `expected_effect_rows` reads) as a `gate_scope(STAGED_ARTIFACT_SCOPE)` class with synthetic positives and negatives and one mutation case (deleting the declaration from a clean fixture reddens it). The rule is prospective and sweeps no committed report; `tools/lifecycle_gate_dispatch.py`'s falsifiability reader already runs this module for a staged source report and stays unchanged.
3. State the rule next to the proxy bullet in `references/review-lifecycle.md` as D2 decides (after a re-floor commit, or byte-neutral), and pin it beside `test_review_lifecycle_states_the_forward_half_of_discrimination`; keep that test's three pinned sentences byte-identical.
4. If the reader also reads a guide's `#### Reading at guide time`, run it first against this guide and record its defects in the implementation report.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`, `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-11's reading prints `OP-37=flagged; OP-38=flagged; declared-control-row=clean; wrong-result-row=flagged; non-bespoke-row=clean` at the round's result commit.
- [ ] The new reader tests pass at the round's result commit, including the mutation case.
- [ ] `references/review-lifecycle.md` carries the rule as D2 decides: after the re-floor commit, or byte-identical in size to the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A bespoke row with an after-clause and no declaration is flagged.
- A declared result that differs from the after-clause is flagged.
- A row whose reading is `python3 tools/skill_payload_budget.py` is clean.
- Every committed report is unaffected: no sweep reads them.

#### Test scenarios
- **Unit:** `positive_control_defect` over the five rows of OP-11's reading returns the five verdicts it prints.
- **Integration:** the staged falsifiability reader over a staged fixture source report with one undeclared bespoke row fails naming that row.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Per-card delegated admission: a card failing its own check is refused alone, its siblings admitted in one receipt | IMPL-2 | `tools/workflow_codex.py` | IMPL-2, IMPL-27 |
| The transitive importer closure, helpers under `tests/` included, as the lane's selector | IMPL-5 | `tools/concurrent_test_run.py` | IMPL-5, IMPL-22 |
| A committed not-read recovery validates against its recorded evidence; the live re-read stays for a draft | IMPL-4 | `tools/outcome_measurement_recovery.py` | IMPL-4 |
| One owner per close-time invariant: `collect` for overlap, `retain`'s starting launcher for the executor's session, `collect`'s writer union plus `integrate`'s ancestry for a moved head | IMPL-7, IMPL-19, IMPL-8 | `tools/round_evidence.py`, `tools/delegated_routing.py`, `tools/round_close.py` | IMPL-7, IMPL-8, IMPL-18, IMPL-19, IMPL-20, IMPL-27 |
| A subtraction card replaces each test of the deleted behaviour with one asserting the surviving owner, so the test count never drops | IMPL-7 | `tests/` | IMPL-7, IMPL-8, IMPL-15 to IMPL-19 |
| Global-gate resumption acts and their two phase transitions | IMPL-12 | `references/review-cycle-phase-contract.py`, `tools/resource_resumption.py`, `tools/readiness_resumption.py` | IMPL-12, IMPL-13 |
| One physical-path resolution for every Git read, canonical paths for identity | IMPL-23 | `tools/wave_driver.py` (through `outcome_measurement_recovery._physical`'s rule) | IMPL-23, IMPL-24 |
| One composed run-directory builder for delegated end-to-end tests | IMPL-27 | `tests/test_wave_driver.py` | IMPL-27 |
| A positive-control declaration read beside the proxy declaration | IMPL-28 | `tests/test_falsifiable_card_contract.py` | IMPL-28 |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Every `standard` and `economy` agent runs through the delegated Codex pipeline on `gpt-6-luna` at `max` under the operator's executor act `docs/audits/operator-decisions-20261020-0935-codex-delegation.md#X-03` (economy and standard). Wave 3's Agent 8 waits for the D1 and D2 answers on IMPL-28; waves 1 and 2 and wave 3's Agent 7 launch without them. Within an agent, cards run in the listed order, subtraction cards first.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Delegated executor reports, admission and thread links** — IMPL-1, IMPL-2, IMPL-3 — files: `tools/workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_workflow_codex_reports.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: Not-read recovery evidence** — IMPL-4 — files: `references/finding_guard.py`, `tools/outcome_measurement_recovery.py`, `tests/test_recovery_committed_evidence.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: Integration-lane selection** — IMPL-5 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py` — complexity: S — reasoning: standard
- **Agent 4 — Workstream D: Register amendment** — IMPL-6 — files: `docs/audits/` — complexity: S — reasoning: economy

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: a card's test reads a file it does not own — `tests/test_round_evidence.py` and `tests/test_lifecycle_gate_dispatch.py` import `references/finding_guard.py` (Agent 2); file ownership — Agent 5 owns `references/implementation-report-authorship.md` after Agent 1
- **Agent 5 — Workstream E: Round close, collection gate, reports and global-gate resumption** — IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13 — files: `tools/round_close.py`, `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tools/report_preflight.py`, `tools/implementation_authorship.py`, `references/review-cycle-phase-contract.py`, `references/implementation-report-authorship.md`, `tools/resource_resumption.py`, `tools/readiness_resumption.py`, `tools/report_kit.py`, `tests/test_worker_terminal_record.py`, `tests/test_round_evidence.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_implementation_authorship.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_resource_resumption.py`, `tests/test_report_readiness_resumption.py`, `tests/test_report_kit.py` — complexity: XL — reasoning: standard
- **Agent 6 — Workstream F: Lifecycle gate dispatch** — IMPL-14 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: S — reasoning: standard

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: a card's test reads a file it does not own — `tests/test_wave_driver.py` imports `tools/round_close.py` and `tools/round_evidence.py` (Agent 5), `tests/test_delegated_routing.py` imports `tools/workflow_codex.py` (Agent 1) and `tools/round_evidence.py` (Agent 5), and `tests/test_falsifiable_card_contract.py` imports `references/finding_guard.py` (Agent 2); file ownership — Agent 7 owns `references/implementation-report-authorship.md` after Agents 1 and 5; dependency — IMPL-18 is blocked by IMPL-8, and IMPL-27 by IMPL-1 and IMPL-2
- **Agent 7 — Workstream G: Wave driver: close steps, retain, delegated routing and launch routes** — IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27 — files: `tools/wave_driver.py`, `tools/delegated_routing.py`, `start-impl/SKILL.md`, `references/implementation-report-authorship.md`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py` — complexity: XL — reasoning: standard
- **Agent 8 — Workstream H: Reading reachability at emission** — IMPL-28 — files: `tests/test_falsifiable_card_contract.py`, `references/review-lifecycle.md` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 6 | M | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 8 | XL | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 2 | 14 | XL | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`. The integration writer re-records the context figures once (two passes, `context_budget_rerecord.py apply --advance-provenance`) for IMPL-16's shrinking of `start-impl/SKILL.md` and IMPL-28's growth of `references/review-lifecycle.md`; if D2 is answered with a re-floor, the ceiling commit lands before IMPL-28's growth is integrated. Between wave 2's integration and IMPL-18's, the orchestrator passes no `--after-close` to `wave_driver.py close`. `CLAUDE.md`'s recorded context figures and its 16.3.0 `--no-install` mention are updated at the release step, after running `CLAUDE.md`'s readers.

## Handoff
- Source: `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md`, `docs/audits/pragmatic-review-report-v3.md`
- Scope: `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#{OP-01,OP-02,OP-03,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12,OP-13,OP-14,OP-15,OP-16,OP-17,OP-18,OP-19,OP-20,OP-22,OP-23,OP-24}`, `docs/audits/pragmatic-review-report-v3.md#{CR-01,CR-02,CR-03,CR-04,CR-05,CR-06}`
- State: `planned`
- Evidence: `uncommitted`; planned at `940afb63879af5459fbeb6bd4119c21b24c31e87` (its `tools/`, `references/` and `tests/` trees equal the first source's emission head `92b872b847414894b00dda05fe51372838d80d10`), with the second source's draft read byte-for-byte from `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/pragmatic-review/pragmatic-review-report-draft.md`, which the orchestrator commits as `docs/audits/pragmatic-review-report-v3.md` before this guide
- Next: `/start-impl docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md`
