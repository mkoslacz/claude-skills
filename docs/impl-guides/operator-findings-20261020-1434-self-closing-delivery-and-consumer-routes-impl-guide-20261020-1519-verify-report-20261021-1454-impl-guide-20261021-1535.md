# Implementation guide — repair the self-closing cycle's recovery, reading-exit and authorship-reference IVs

**Toolkit version:** 16.5.0
**Source:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md`
**Generated:** 2026-10-21T15:35:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261020-1437.md`
**Acceptance sweep:** none

## Subject history and triage

The direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-delivery-20261020-1437.md`, delivery attempt 3 of bound 5. Its verification head `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md` left no dirty card and three open target IVs: its own `IV-01` (critical, downgrading `IMPL-4` on `OP-23`/`OP-24`) and `IV-02` (medium, downgrading `IMPL-21` on `OP-05`/`A-03`), and the carried `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md#IV-03` (low, on `IMPL-17`'s file). The severity filter is `low`, so all three clear it and each becomes one card; nothing else enters. Nothing is proposed `rejected`, `discharged` or `landed`, and this guide writes no decision row: all three Reach cells are `production` or `reachable`.

Mateusz's standing direction for this cycle (2026-10-21) is "czysto, szybko, oszczednie i jakosciowo" and "Bez efektu produkcyjnego nie ma zmiany": each card's acceptance is its production effect measured live, the smallest fix wins, and code is deleted rather than added where possible. For `IV-01` that selects the mechanism the IV's own Recommendation leaves open (`OP-23`: "the mechanism is this round's to design"): a committed recovery is validated from repository bytes only — its committed proof's recorded bindings and digests plus the Git checks `_validate_report` already makes — and the live re-read stays only for an unpublished draft. That mechanism drops one behaviour `IMPL-4` chose for itself, not one `OP-23` or `OP-24` requires: a present host rollout that differs from the committed capture no longer refuses a committed recovery (the draft keeps refusing it). It is the same mechanism the orchestrator's queued next-round item and the draft `pragmatic-review-report-v5.md` `CR-03` describe.

Attempted cycles, derived per subject (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| IV-01 a committed not-read recovery depends on host evidence | 16.3.2 `docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424.md#IMPL-1`, `#IMPL-2` (`.jsonl.zst` fallback, retained toolkit route) | `verified` in `…-impl-guide-20261019-1424-verify-report-20261019-2118.md`; that cycle closed what it named (converged) | 0 |
| | 16.5.0 `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-4` (captured evidence for absent rollouts) | `verified` at `…-verify-report-20261021-0254.md`, `partial` at `…-verify-report-20261021-1454.md` (IV-01): the same `OP-24` acceptance fails again once the host empties `$TMPDIR/protected-verifier-k3aeaxnw` | 1 |
| IV-02 a reading's exit status in its row | 16.4.0 `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-14` (one required reading per shared command) | `verified` in round 2; a different requirement (converged) | 0 |
| | 16.5.0 `…-impl-guide-20261020-1519.md#IMPL-21` | `verified` at `…-0254.md`, `partial` at `…-1454.md` (IV-02): `IMPL-27`'s repair `be6a3db1` removed the row's `exit` | 1 |
| IV-03 round-specific test lists in the authorship reference | `…-0254.md#IV-03`, carried unplanned by `…-1454.md` | never carded | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so no operator gate fires. Every listed cycle changed tool and test files, so no subject has a paperwork cycle (paperwork cycles: 0 for each).

Tiers: `IMPL-1` and `IMPL-2` repeat `IMPL-4` and `IMPL-21`, which recorded `partial` in round 2, so `impl-guide`'s tier rule gives them `high`; `IMPL-3` is a new subject and would take `standard`. Under the executor act `docs/audits/operator-decisions-20261020-0935-codex-delegation.md#X-03` (economy and standard on Codex, `high` stays with Claude), `IMPL-1` and `IMPL-2` run natively on Claude. `IMPL-3` (a two-paragraph deletion) joins `IMPL-2`'s agent and pays its `high` uplift instead of starting a separate delegated Codex pipeline (launcher, executor, integrator) for one Markdown deletion; the split would cost no extra guide-execution-wave boundary, only that pipeline.

Context budget: none of the scoped files is on a mandatory path. The CLAUDE.md Gotchas one-liner, run at the guide base for `references/implementation-report-authorship.md`, `references/outcome-measurement-recovery.md` and `tools/wave_driver.py`, finds no family whose invocation reaches any of them, and no fixture under `tests/fixtures/` records either reference's bytes. No context-budget re-record is owed; `IMPL-3` only shrinks an on-demand reference.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-01` | `finding_guard.py check` → `_validate_recovery_artifacts` → `outcome_measurement_recovery.validate_report`, and `round_close.py resume` → `_replay_not_read_recovery` → the same; IMPL-1, Agent 1 | IV-01's reading over a fresh clone of asystent-2 at `3f64ad9`; OP-23's and OP-24's readings; IMPL-1's named tests | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-02` | `wave_driver.py close-round --final` → the `readings` step → `required-readings.json` → `launch-verify` and `report_preflight.required_readings_errors`; IMPL-2, Agent 2 | IV-02's reading; IMPL-2's named test; this round's own final close | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md#IV-03` | `references/implementation-report-authorship.md`, read by every report drafter and signer through `round_close.py report-kit` briefs; IMPL-3, Agent 2 | IV-03's reading | Orchestrator integrator |

## Cards

### IMPL-1: A committed not-read recovery validates from repository bytes only

**Source:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-01`
**Severity/Priority:** critical
**Workstream:** A — Not-read recovery evidence
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5625 tests in 2382.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `be6a3db1366ae3266e1ce44bdae048e0b489e234` (log SHA-256 `6b30016170e195343f482a4f870f826e654d45f080ef39077ba6bd4f8e39fd16`); the guide's base `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99` differs from it only under `docs/`; modules: tests.test_recovery_committed_evidence 173.6 s, tests.test_outcome_measurement_recovery 847.2 s, tests.test_outcome_measurement_recovery_refusals 291.9 s, tests.test_round_close_outcome_recovery_3 89.5 s, tests.test_protected_runtime_record 25.8 s, tests.test_falsifiable_card_contract 20.3 s, tests.test_finding_guard 287.9 s, tests.test_gate_reader_scope_contract 10.7 s, tests.test_goal_loop_contract 106.9 s, tests.test_lightweight_contract 42.5 s, tests.test_report_content_contract 380.3 s, tests.test_report_content_contract_2 514.6 s, tests.test_review_cycle_change_brief_contract 1.5 s, tests.test_runtime_execution_contract 164.4 s

#### Context

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-4` was verified `partial` by the 1454 report: `_validate_report` in `tools/outcome_measurement_recovery.py` still re-reads host files for a recovery that is committed and unchanged since its first write. `_original_failure` calls `_retained_admission`, which reads the retained `calls` through `round_evidence.read_calls` and opens its `catalogue` under `$TMPDIR/protected-verifier-k3aeaxnw`, which the host emptied on 2026-10-21 at 03:36; further down the committed branch it also reads the original and fresh `context`, `record`, the `--log` transport, the `evidence_directory`'s `admission.json`, and the claim and `.consumed.json` files. The `recorded_capture`/`recorded_proof`/`_native_rollout_present` branches IMPL-4 added cover only absent rollouts. So asystent-2's committed recovery `docs/plumbrule/audits/outcome-review-alpha-acceptance-not-read-recovery-20261005-2252.md` is refused again (reading below), plus the cascaded Handoff Scope error for its `EFF-01`. The planner's read-only probe (second reading below) shows every repository-bytes check already admits that recovery: the subject, the rendered report's byte equality, the admission record, the envelope and request bindings. This card repeats a `partial` card, so it runs at `high`. The IV's Location also names `round_evidence.read_calls`, which this card stops calling on the committed path and does not change; `_validate_recovery_artifacts` stays the one guard caller, unchanged. The call-site census test is scoped because it names this module's call sites; it changes only if a pinned site moves.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-01` — From the toolkit repository root: `sh /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/verify-a2/launch/verifier/readings/iv_recovery_host_evidence.sh` (a fresh `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` at `3f64ad9` in a temporary directory, removed afterwards); proxy: the count of output lines containing `not-read recovery:` and the first such line clipped to 110 characters; negative control: the same script over the SPA docs clone, which holds no not-read recovery (`sh <that file> 4b3488827aba578f8503efcdb96d50acfc8709f3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/clones/spa-b5`) → `exit=0; not-read-recovery errors=0; first=`

Value at emission: `exit=1; not-read-recovery errors=1; first=[Errno 2] No such file or directory: '/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verif`

Re-run by the planner at the guide base `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99` (clone under the planning directory, `TMPDIR` pointed there): the same value, and `references/finding_guard.py check --root <that clone> --base HEAD` exits 1 with the `not-read recovery: [Errno 2] … protected-verifier-k3aeaxnw/catalogue.json` error and the Handoff Scope error for `EFF-01`. The reading drives `references/finding_guard.py` and, through `_validate_recovery_artifacts`, `tools/outcome_measurement_recovery.py`.

Planner probe (read-only evidence, not a lifecycle source): from the toolkit root, `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/iv-guide/readings/probe_committed_repo_bytes.py <asystent-2 clone at 3f64ad9>` printed at the guide base `{'source_subject': 'ok', 'render_equal': True, 'validate_record_errors': [], 'envelope_bound': True, 'request_binds_subject': True, 'measurement_valid': True, 'achieved': []}`.

Structural reading of the committed-only symbols (from the draft `next-round-c/pragmatic-review-report-v5.md` `CR-03`, an exact AST reading): `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('tools/outcome_measurement_recovery.py').read_text());n={'_native_rollout_present','recorded_capture','recorded_proof'};print(sum(1 for x in ast.walk(t) if (isinstance(x,ast.Name) and x.id in n) or (isinstance(x,ast.arg) and x.arg in n) or (isinstance(x,ast.FunctionDef) and x.name in n) or (isinstance(x,ast.keyword) and x.arg in n)),pathlib.Path('tests/test_recovery_committed_evidence.py').exists())"` printed `17 True` at the guide base.

#### What to do

1. In `tools/outcome_measurement_recovery.py`, give `_validate_report` one committed path: once the existing Git checks prove the report is active at HEAD and byte-identical to its first write (the `entry` branch, `publication_commit` set), validate only what the repository holds — `_source_subject(root, spec, live=False)`, the request's binding to that subject (inventory, instruction, spec), the envelope and instruction digests in the admission's `dispatch_payload_binding`, `runtime.validate_record` of the committed admission, the claim's subject/owner/authority digests and adjudication flags, the owner-reuse check, the measurement's command, base and source, and `render_report(root, path, proof) == text` — and build the `RecoveryProof` from the committed proof (identity from its admission receipt, achieved rows only for a valid measurement, its duration and digest). Open no host path on that path: no original or fresh `context`, `record`, `calls`/catalogue, `--log` transport, `evidence_directory`, claim or `.consumed.json` file, rollout or retained toolkit. The only Git read outside the product repository that stays is `_source_subject`'s existing `live=False` check of the repair commit's pinned blobs (`_repair`), which the refusal tests' `test_wrong_refs_stale_conformance_and_repair_provenance_refuse` pins at `live=False` and which reads immutable Git objects, not host scratch evidence.
2. Keep the unpublished draft path exactly as it is today: every live native read and refusal stays.
3. Delete what only served the committed path: `_native_rollout_present`, the `recorded_capture` parameter of `_original_failure`, the `recorded_proof` parameter of `_completed`, the `check_native_rollout` parameter and the committed-only `captured_event` branches. Keep `_retained_admission` as the function that calls `runtime.produce_record`: `tests/test_protected_runtime_record.py`'s call-site census pins `tools/outcome_measurement_recovery.py::_retained_admission` and `::collect` as replay sites.
4. In `references/outcome-measurement-recovery.md` `## Result and publication`, reword the sentence "Keep the native originals available: embedded copies aid review but cannot authenticate themselves; missing or changed native proof makes validation refuse." so it says the native originals authenticate the draft before publication, and a published report unchanged since its first write validates from its committed bytes alone. Update the module docstring of `tools/outcome_measurement_recovery.py` to the same rule.
5. In `tests/test_recovery_committed_evidence.py`, keep `test_validate_report_uses_captured_evidence_for_pruned_rollouts`, `test_finding_guard_admits_all_three_published_rollout_variants` and `test_unpublished_draft_still_refuses_a_missing_original_rollout`; rewrite `test_present_consent_rollout_mismatch_still_refuses` as `test_a_present_changed_consent_rollout_refuses_an_unpublished_draft`; add `test_a_published_recovery_validates_with_every_host_path_removed` (move aside every absolute path the committed proof names outside the fixture's repository — the records directory, the evidence directory and every rollout — then `validate_report` returns the proof and `finding_guard.analyze` reports no error and the accepted closure) and `test_a_published_recovery_rewritten_after_its_first_write_refuses` (a later commit changing the report's bytes is refused `published recovery was modified`).
6. In `tests/test_outcome_measurement_recovery.py`, rewrite `test_published_recovery_reads_zst_only_consent_and_detects_activity_change` as `test_zst_only_consent_validates_and_a_changed_activity_refuses_only_the_draft`, and `test_recovery_scope_cascade_requires_both_rollout_and_retained_toolkit_fixes` as `test_a_published_recovery_needs_neither_rollout_reader_nor_retained_toolkit` (the published recovery validates with the plain-only rollout reader and the running-checkout-only `read_calls` patched in, and an unpublished draft refused under the same patches still carries the derived Handoff Scope error for its effect).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. No test method is deleted without its named replacement. Neither asystent-2 nor the SPA clone is changed; every consumer reading runs on a fresh `git clone --shared`. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: `CLAUDE.md` is updated at the release step.

#### Scope
- Files: `tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, `tests/test_recovery_committed_evidence.py`, `tests/test_outcome_measurement_recovery.py`, `tests/test_protected_runtime_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading prints `exit=0; not-read-recovery errors=0; first=` at the round's result commit, while `$TMPDIR/protected-verifier-k3aeaxnw/catalogue.json` stays absent (live consumer acceptance: `finding_guard.py check --root <fresh shared clone of asystent-2 at 3f64ad9> --base HEAD` exits 0, its Handoff Scope `EFF-01` error gone with the refusal).
- [ ] OP-24's reading (`sh /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b8b_asystent_guard_check.sh` from the repository root) prints `exit=0; DELEGATED_CHILDREN_UNREADABLE lines=0`, and OP-23's reading (`python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/readings/b8_recovery_pruned_rollout.py`) prints `intact: errors=0 …`, `original-pruned: errors=0 recovery-refusal=False` and `consent-pruned: errors=0 recovery-refusal=False`, at the round's result commit.
- [ ] The structural reading above prints `0 True` at the round's result commit (it printed `17 True` at the guide base).
- [ ] `tests.test_recovery_committed_evidence.RecoveryCommittedEvidenceTests.test_a_published_recovery_validates_with_every_host_path_removed` and `tests.test_outcome_measurement_recovery.OutcomeMeasurementRecoveryTests.test_a_published_recovery_needs_neither_rollout_reader_nor_retained_toolkit` pass and each fails against the code at the guide base; `…test_a_present_changed_consent_rollout_refuses_an_unpublished_draft`, `…test_a_published_recovery_rewritten_after_its_first_write_refuses` and `…test_unpublished_draft_still_refuses_a_missing_original_rollout` pass.
- [ ] `tests/test_recovery_committed_evidence.py` and `tests/test_outcome_measurement_recovery.py` together define at least as many test methods as at the guide base (4 and 13 collected), and `tests.test_outcome_measurement_recovery_refusals`, `tests.test_round_close_outcome_recovery_3` and `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, and the whole-tree count is not below the guide base's 5625.

#### Edge cases
- An unpublished draft whose recorded root rollout is absent is still refused `DELEGATED_CHILDREN_UNREADABLE`.
- An unpublished draft whose present consent rollout differs from its prepared capture is still refused `original failure or operator input changed`.
- A committed recovery whose bytes a later commit changed is refused `published recovery was modified`.
- A committed recovery whose host paths are all absent validates and keeps its accepted closure; a present host path that differs changes nothing for it.
- A committed recovery whose proof's measurement is invalid closes nothing (`achieved_refs` empty), as `test_zero_exit_requires_clean_closeout_and_the_executed_native_command` already pins for drafts.

#### Test scenarios
- **Unit:** `validate_report` over a published `RecoveryFixture` recovery returns its proof with every host path the proof names moved aside, and refuses the same report after a later commit rewrites it.
- **Integration:** `finding_guard.analyze` over that fixture repository reports zero errors with the plain-only rollout reader and the running-checkout-only `read_calls` patched in, and an unpublished draft under the same patches reports the `not-read recovery:` refusal together with the derived Handoff Scope error.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: A reading that prints and exits non-zero keeps its exit status in its row

**Source:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-02`
**Severity/Priority:** medium
**Workstream:** B — Close readings and the authorship reference
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5625 tests in 2382.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `be6a3db1366ae3266e1ce44bdae048e0b489e234` (log SHA-256 `6b30016170e195343f482a4f870f826e654d45f080ef39077ba6bd4f8e39fd16`); the guide's base `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99` differs from it only under `docs/`; modules: tests.test_wave_driver 510.8 s, tests.test_falsifiable_card_contract 20.3 s, tests.test_finding_guard 287.9 s, tests.test_gate_reader_scope_contract 10.7 s, tests.test_goal_loop_contract 106.9 s, tests.test_lightweight_contract 42.5 s, tests.test_report_content_contract 380.3 s, tests.test_report_content_contract_2 514.6 s, tests.test_review_cycle_change_brief_contract 1.5 s, tests.test_runtime_execution_contract 164.4 s

#### Context

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-21` was verified `partial` by the 1454 report: to meet G-24's three-key row (`card`, `command`, `result`, the shape `report_preflight.required_readings_errors` admits), `IMPL-27`'s repair `be6a3db1` dropped the row's `exit` in `close_round`'s `readings` step (`tools/wave_driver.py`) and keeps a non-zero exit in the row only as `(no stdout; exit N)` when stdout is empty. A reading that prints and exits non-zero writes the same row as one that exits 0 (reading below), against `OP-05` and `A-03` ("each reading's own exit is recorded in its row"); `tests/test_wave_driver.py`'s `test_close_round_final_records_nonzero_reading_output` was rewritten to assert the exit only in the close log. This card repeats a `partial` card, so it runs at `high`. Three other tracked test modules name the driver's path only as fixture data or inside another module's message text and read none of its bytes, so they stay out of Scope.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/verify-a2/launch/verifier/readings/iv_reading_exit_in_row.py` (drives the real `close_round` through `tests.test_wave_driver.CloseRoundTests`' stub toolkit in its own temporary root, with `run_guide_reading` returning each case's exit and stdout); proxy: `exit-in-row` is the case's exit digits as a substring of the row's non-`card`/`command` values, or an `exit` key; negative control: the `exit1-empty` case of the same run → `exit-in-row=True` (`(no stdout; exit 1)`), and the same script run from an export of `9b5a5506`, the pre-repair writer → `exit7-with-stdout: … keys=['card', 'command', 'exit', 'result'] … exit-in-row=True`

Value at emission: `exit7-with-stdout: close=0/ok keys=['card', 'command', 'result'] result='READING_OUTPUT' exit-in-row=False &#124; exit0-with-stdout: close=0/ok keys=['card', 'command', 'result'] result='READING_OUTPUT' exit-in-row=False &#124; exit1-empty: close=0/ok keys=['card', 'command', 'result'] result='(no stdout; exit 1)' exit-in-row=True`

Re-run by the planner at the guide base `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99` in a clone: the same three values. The reading drives `close_round` in `tools/wave_driver.py`.

#### What to do

1. In `tools/wave_driver.py`, in `close_round`'s `readings` step, keep the three-key row and carry every non-zero exit inside `result`: a reading that exits non-zero and prints stdout records its stripped stdout followed by ` (exit N)`; an empty stdout keeps `(no stdout; exit N)`; an exit-0 reading keeps its stdout unchanged.
2. In `tests/test_wave_driver.py`, restore an exit-in-row assertion in `CloseRoundTests.test_close_round_final_records_nonzero_reading_output`: its row's `result` is `READING_OUTPUT (exit 7)` and its keys stay `card`, `command`, `result`.

Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-02's reading prints `exit7-with-stdout: close=0/ok keys=['card', 'command', 'result'] result='READING_OUTPUT (exit 7)' exit-in-row=True`, `exit0-with-stdout: close=0/ok keys=['card', 'command', 'result'] result='READING_OUTPUT' exit-in-row=False` and `exit1-empty: close=0/ok keys=['card', 'command', 'result'] result='(no stdout; exit 1)' exit-in-row=True` at the round's result commit.
- [ ] `tests.test_wave_driver.CloseRoundTests.test_close_round_final_records_nonzero_reading_output` passes and fails against the code at the guide base; `…test_close_round_final_records_empty_reading_and_continues` and `…test_close_round_final_runs_shell_readings_from_the_final_clone` pass unchanged.
- [ ] Live: this round's own `wave_driver.py close-round --final` writes `required-readings.json` rows of exactly `card`, `command` and `result`, and the orchestrator's `wave_driver.py launch-verify` over that file exits 0 at its readiness step.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A reading that exits 0 with stdout records exactly its stripped stdout, with no suffix.
- A reading that exits non-zero with an empty stdout records `(no stdout; exit N)`, as today.
- A reading that times out still fails the `readings` step with `TimeoutExpired` (`test_close_round_final_records_reading_timeout`).
- Every row keeps exactly the keys `card`, `command` and `result`.

#### Test scenarios
- **Unit:** `close_round("--final")` with `run_guide_reading` returning exit 7 and stdout `READING_OUTPUT\n` writes one row whose `result` is `READING_OUTPUT (exit 7)`; under the guide base's writer the same test fails on `READING_OUTPUT`.
- **Integration:** the round's final close hands its `required-readings.json` to `launch-verify`, whose readiness accepts the three-key rows.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The authorship reference keeps rule text only

**Source:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md#IV-03`
**Severity/Priority:** low
**Workstream:** B — Close readings and the authorship reference
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5625 tests in 2382.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `be6a3db1366ae3266e1ce44bdae048e0b489e234` (log SHA-256 `6b30016170e195343f482a4f870f826e654d45f080ef39077ba6bd4f8e39fd16`); the guide's base `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99` differs from it only under `docs/`; modules: tests.test_runtime_execution_contract 164.4 s, tests.test_falsifiable_card_contract 20.3 s, tests.test_finding_guard 287.9 s, tests.test_gate_reader_scope_contract 10.7 s, tests.test_goal_loop_contract 106.9 s, tests.test_lightweight_contract 42.5 s, tests.test_report_content_contract 380.3 s, tests.test_report_content_contract_2 514.6 s, tests.test_review_cycle_change_brief_contract 1.5 s

#### Context

Round 1's `abf8afad` (`IMPL-17`) and its siblings grew `references/implementation-report-authorship.md` from 18,558 B at the first guide's base to 21,412 B, mostly with two paragraphs under `### Single-pass wave close` naming 37 test methods of that round ("The close-step subtraction replacements are …" and "The reading replacement …"). That provenance already sits in the round's implementation report; the reference is read by every later report drafter and signer. This card is a new subject (`standard` on its own); it joins Agent 2 and runs at that agent's `high`, paying the uplift. No test pins either paragraph: `tests/test_runtime_execution_contract.py` reads other sentences of this file, which is why it is scoped (as a gate reader that needs no change).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md#IV-03` — From the repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-b/verify/launch-3/verifier/readings/iv03_authorship_test_lists.py`; proxy: distinct `test_*` identifiers inside code spans; negative control: the reference at the guide base (pass `940afb63879af5459fbeb6bd4119c21b24c31e87` as the argument) → `test identifiers named: 0; bytes: 18558`

Value at emission: `test identifiers named: 37; bytes: 21412`

Re-run by the planner at this guide's base `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99`: the same value. The script reads `references/implementation-report-authorship.md`.

#### What to do

1. In `references/implementation-report-authorship.md`, delete the two round-specific paragraphs under `### Single-pass wave close` that list replaced and added test methods (the one opening "The close-step subtraction replacements are" and the one opening "The reading replacement"). Change no other sentence; the rule text of that section stays.

Before deleting, run `grep -rn` for each paragraph's opening words under `tests/`; at the guide base none matches. A changed gate reader must stay green over every committed artifact.

#### Scope
- Files: `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-03's reading prints `test identifiers named: 0` at the round's result commit, with a byte count below 21412.
- [ ] `git diff` of `references/implementation-report-authorship.md` between the guide base and the result commit removes only those two paragraphs and their blank separator lines.
- [ ] `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_delegated_codex_calibration_carries_seven_models_and_no_single_model`, `…test_the_codex_calibration_names_no_accepted_effort_list`, `…test_on_demand_reference_carries_authorship_and_workflow_details` and `tests.test_runtime_execution_contract.ReportReadingsInstructionTests.test_the_report_template_and_authorship_route_require_per_card_readings` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Every sentence of the reference that a test under `tests/` pins is byte-identical after the change.
- The `### Single-pass wave close` section still states the close steps, the options and the writer-loss rule.

#### Test scenarios
- **Unit:** not testable by a new test, and why: the change only deletes provenance prose no reader consumes; IV-03's reading and the four named reference readers are the check.
- **Integration:** none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Both agents are `high` and run natively on Claude: the executor act `docs/audits/operator-decisions-20261020-0935-codex-delegation.md#X-03` delegates only economy and standard work to Codex. Within Agent 2, IMPL-2 runs before IMPL-3.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Not-read recovery evidence** — IMPL-1 — files: `tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, `tests/test_recovery_committed_evidence.py`, `tests/test_outcome_measurement_recovery.py`, `tests/test_protected_runtime_record.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: Close readings and the authorship reference** — IMPL-2, IMPL-3 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: high (resolved from high+standard; IMPL-3 pays the uplift)
- Mixed bundle: Agent 2 resolves to `high`; IMPL-3 pays the uplift. A separate standard agent would cost no extra guide-execution-wave boundary (the launch call has per-agent selectors), but a whole delegated Codex pipeline under X-03 for a two-paragraph deletion.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 3 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of the test methods its Definition of Done names (Agent 1: `tests.test_recovery_committed_evidence`, the two named `tests.test_outcome_measurement_recovery.OutcomeMeasurementRecoveryTests` methods, `tests.test_outcome_measurement_recovery_refusals`, `tests.test_round_close_outcome_recovery_3` and the named `tests.test_protected_runtime_record` method; Agent 2: `tests.test_wave_driver.CloseRoundTests` and the four named `tests.test_runtime_execution_contract` methods). Every consumer reading runs over a fresh `git clone --shared`, never inside `/Users/botmateusz/workspaces/asystent-2`. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`. No context-budget re-record is owed: no scoped file is on a mandatory path. `CLAUDE.md`'s Known Issues and current-state lines for IV-01 and IV-02 are updated at the release step, after running `CLAUDE.md`'s readers.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md`
- Scope: `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-01`, `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454.md#IV-02`, `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md#IV-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `04f0915f83ec55fe3bbdb1c00c6b19ef7fe27c99`; each reading re-run there reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md`
