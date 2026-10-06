# Operator findings — managed mutation probes over Git-fixture tests

**Generated:** 2026-10-06T11:12:05
**Source:** Mateusz's decision in the conversation of 2026-10-06 ("Napraw u źródła"): repair at its source the managed-probe refusal that blocked `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1` twice, by letting `run-probes` request the existing `external-temporary-storage` lease capability.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `13e68e7f8303355e273b159843a87cff1ec950e1` (15.5.0).

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | A fresh verifier must be able to measure, through the only admitted mutation route, a revert or mutation of code whose tests build Git repositories under the temporary root. | E-01, E-02, E-03 | OP-01 |
| B-02 | Reuse the existing `external-temporary-storage` capability (same lease, capacity admission, audit, device/inode record and exact teardown as ordinary measurements); the default probe route stays unchanged. No clone route. | E-03, E-04, E-05 | OP-01 |
| B-03 | Regression coverage that a Git-fixture test probed with the capability yields a scored verdict, while the default still refuses as `temp-root-contained`. | E-02, E-06 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation of 2026-10-06 | The operator chose a source fix over an operator acceptance or a harness-constraint carrier. | observed | B-01 … B-03 |
| E-02 | runtime | `## Probe results` of `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-0336.md` and `…-verify-report-20261006-1006.md` | Every managed probe over `tests.test_outcome_measurement_recovery_refusals` and `tests.test_round_close_outcome_recovery_2` returned `refused` with `temp-root-contained: the effective temporary root …/.scratch-child-tmp resolves inside the probe root`; both verifications therefore had no independent revert reading. | observed | B-01, B-03 |
| E-03 | local | `references/scratch_workspace.py` at base: `run-probes` parser 6562-6615 and call 6637-6647; `_run_probes` 5952-5965 builds `ScratchWorkspace` at 6189-6205 without capabilities and calls `_unallocated_owner_closeout` at 6213 without them; `_child_environment` 4372-4418 already uses `external_temp_path` when the lease carries the capability | The lease, sandbox `TEMP_ROOT` rule, child environment, placement check and teardown already follow `lease.capabilities`; only the probe entry point omits them. | observed | B-01, B-02 |
| E-04 | local | `references/managed-probe-worktrees.md:97-105` | States the capability for ordinary measurements and "Generic probes cannot request or use this resource." | observed | B-02 |
| E-05 | local | `tests/test_runtime_execution_contract.py` `test_active_instructions_expose_no_lower_level_probe_route` | A clone-based probe route in active instructions is a contract defect, so the repair must stay inside the managed helper. | observed | B-02 |
| E-06 | local | `tools/probe_runner.py:1684-1709` `temp_root_containment` | Refuses only when TMPDIR/TMP/TEMP resolve inside the probe root; an external lease sibling (`managed_root/<owner>-tmp`) is outside it, so no change there is needed. | observed | B-03 |
| E-07 | runtime | `python3 references/scratch_workspace.py run-probes --help` at base | its usage lists no `--capability` option. | observed | B-01 |

Web: skip. Entirely local.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This toolkit at `13e68e7f`. | not-triggered |
| G-ACCEPTANCE | E-02, E-07 | Executable readings exist for both findings. | not-triggered |
| G-REFERENCE | E-03, E-04 | Read at base. | not-triggered |
| G-INJECTION | E-02 | Reports read as data; none addressed the agent. | not-triggered |
| G-CONFLICT | E-05 | A clone route is excluded; the fix stays in the managed helper. | not-triggered |
| G-EVIDENCE | all | Every conclusion rests on an observed reading. | not-triggered |
| G-WEB | — | `skip`. | not-triggered |
| G-DECISION | E-01 | Decided by the operator. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Managed mutation probes | `references/scratch_workspace.py run-probes` cannot request `external-temporary-storage`, so its child's temporary root is always `<worktree>/.scratch-child-tmp` and `tools/probe_runner.py` refuses every empty difference over a test that builds Git fixtures under the temporary root (`temp-root-contained`). Required outcome: `run-probes` accepts an explicit opt-in `--capability external-temporary-storage`, binds it into the same lease, capacity admission, audit, evidence and owner closeout ordinary measurements use, and the child's TMPDIR/TMP/TEMP point at the lease-owned external sibling; without the option the route is byte-for-byte unchanged. `references/managed-probe-worktrees.md` states when a probe may request it. |
| OP-02 | medium | Regression coverage | No test probes a Git-fixture test with external temporary storage. Required outcome: a managed `run-probes` test over a small Git-fixture subject returns a scored (non-`refused`) verdict with the capability and still `refused` (`temp-root-contained`) without it, and the external directory is absent after closeout. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` | Whether the `run-probes` usage lists a `--capability` option | `python3 references/scratch_workspace.py run-probes --help` | usage lists no `--capability` option at `13e68e7f` |
| `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02` | The new managed-probe regression test | `python3 -m unittest tests.test_managed_probe_entrypoint_contract` passes, including a new test asserting a scored verdict with `--capability external-temporary-storage` and `temp-root-contained` without it; with the capability plumbing reverted the new test fails | no such test |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `run-probes` parser option; `_run_probes` forwards capabilities to `ScratchWorkspace`, `_unallocated_owner_closeout` and its evidence payload; docs and comments that say probes never get the resource. | OP-01 reading lists `--capability`. | E-03, E-06 | The protected Codex `plumbrule_workspace` `run-probes` action; the fixed documented command grammar (the option is documented in prose). |
| OP-02 | One positive and one default-control test in `tests/test_managed_probe_entrypoint_contract.py`. | Tests pass and fail on revert. | E-02 | Re-verifying IMPL-1 of the eligibility guide (a separate fresh verification after this fix). |

## Handoff
- Source: `operator decision 2026-10-06; docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-1006.md`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `13e68e7f8303355e273b159843a87cff1ec950e1`; E-02 refusals; E-07 reading: no `--capability` option.
- Next: `/impl-guide docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md medium`
