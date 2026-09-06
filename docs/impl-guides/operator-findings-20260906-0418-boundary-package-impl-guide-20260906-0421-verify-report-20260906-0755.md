*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** 7 of 50
**Source:** `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-impl-report-20260906-0718.md`, `none`

## Verification moment
- **Date:** 2026-09-06 07:55:00
- **Branch:** main
- **Commit:** `0a6600cc8d0ce0e26b9932f0dae0e1390562bc20` — chore: stage table records round 7 (the boundary package) as delivered and its verification as owed
- **Impl guide:** docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md
- **Implementation report:** docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-impl-report-20260906-0718.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-5`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-6`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-7`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-8`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-9`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-10`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-11`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-12`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-13`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-14`
- **Source reports:** `docs/audits/operator-findings-20260906-0418-boundary-package.md`, `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md`, `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`, `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md`, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md`, `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-verify-report-20260906-0040.md`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier `independent verification` / `final`, route `standard/promoted`, `claude-opus-5` at `xhigh`, read from this run's own native Claude record (`agentId` `a66cacfcacc04d648`); the strongest final implementing rung in the implementation report is `claude-opus-5` at `xhigh` (waves 2–4 and wave 1's three `high` agents; the two `standard` wave-1 agents ran `claude-sonnet-5` at `xhigh`), so the verifier rung is at least the judged rung and is never `economy` (`references/runtime-execution.md`).
- **Protected admission:** complete; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=0a6600cc8d0ce0e26b9932f0dae0e1390562bc20`; `no_history_run_id=a66cacfcacc04d648`; `execution_owner=verifier:a66cacfcacc04d648`; `verdict_owner=verifier:a66cacfcacc04d648`
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md --wave 4 --capture <round7/wave4c/a1/capture-writer.json> --capture <round7/report/capture-integration-head.json> --admitted-head 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20` — re-run by this verifier on the clean tree, exit status 0, byte-identical to the round's `collected-head.json`; admitted HEAD `0a6600cc8d0ce0e26b9932f0dae0e1390562bc20`. The pre-launch `python3 tools/round_evidence.py admitted-state --root . --collected <collected-head.json> --probe --head 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20` was re-run here: exit 0, output byte-identical to the round's `admitted-state-probe.json`. The record published below is the code-owned output of `python3 tools/protected_runtime_record.py --runtime claude --native <this run's own agent JSONL> --state <the `round_evidence.py admitted-state` output>`; no field of it is hand-authored. The probe's two refusal directions were re-measured: a stale `--head` (`61076aff…`) exits 1 naming `admitted head 61076aff… is not the checkout's HEAD 0a6600cc…`, and the wave-2 collection against HEAD exits 1 naming `admitted tree changed paths differ from terminal writer union`.
- **Routing receipt:** source `docs/audits/operator-findings-20260906-0418-boundary-package.md` and the nine further source reports the guide names; open set read with `python3 references/finding_guard.py open --root .` — 196 open of 1041. Route `standard/promoted`, authority `final`, capability independent verification of Python/Markdown lifecycle tooling, rung `claude-opus-5`/`xhigh`. Expected base `0a6600cc8d0ce0e26b9932f0dae0e1390562bc20`; started HEAD `0a6600cc8d0ce0e26b9932f0dae0e1390562bc20`; recovered HEAD identical, no fast-forward needed. Workspace: the primary checkout read-only for gates, two managed detached probe worktrees for mutation. Execution owner `verifier:a66cacfcacc04d648`; verdict owner `verifier:a66cacfcacc04d648`. Fallback: none taken. Escalation: none.
- **Cost vector:** tokens `unavailable` and money `unavailable` — this runtime exposes no per-session token or spend total to the running agent. Wall clock 36 min from the first record of this run (2026-09-06T05:19:59.640Z) to this report. Coordination: 0 sub-agent launches, 0 handoffs, 0 retries; 4 backgrounded local commands (one whole-tree run, two Node gate runs, one per-card command sweep) and 2 managed probe batches, each waited on once. Local counts: 1 whole-tree suite run (2944 tests), 5 coverage-floor reads, 8 repository gate commands, 12 card readings, 14 probe measurements across 2 batches, 12 per-card unittest commands, 6 Node gate commands. **Prompt/context bytes:** the launch brief for this verifier is 6,055 B; this run's own native record measured 1,144,327 B at the time this line was written.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 4000000000`, `--min-free-bytes 2000000000` on both batches. Conservative estimate batch 1 `allocated_bytes` 36,401,152 / `logical_bytes` 32,904,204 and batch 2 36,392,960 / 32,896,904, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; … 0 declared checkout filters neutralized per command (none) … sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096`. Observed managed allocated bytes 0 → 35,799,040 (batch 1) and 0 → 35,790,848 (batch 2); managed logical bytes 0 → 32,959,597 and 0 → 32,952,297; free bytes 8,338,956,288 → 8,302,456,832 and 8,314,961,920 → 8,278,851,584. Live-owner concurrency: `live_owners_before` empty in both batches, `live_owners_after` exactly the one owner of that batch. Result: both admitted, `refusal_reason` `null`; 14 probe groups started, 0 skipped, 0 fail-stop, 28 command actions, 14 restorations verified.
- **Managed-probe owner closeout:** `verifier:impl-verify-20260906-0730` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:impl-verify-20260906-0730-b` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** before the first probe `git status --porcelain` listed exactly one untracked path, this verifier's own probe spec; `git ls-files` 1,394 tracked, HEAD `0a6600cc…`. After both batches and every gate, and before this report was staged, `git status --porcelain` was empty with `git ls-files` at 1,394 and HEAD `0a6600cc…`; staging this report by its exact path is the only index change, taking `git ls-files` to 1,395 with that one addition and leaving zero untracked paths. This verifier wrote two probe specs under the tracked `.verify-probe-specs/` directory and, removing them, also removed its two tracked siblings (`verify-1818-impl23-control.json`, `verify-1818-round2.json`); both were restored from the index by exact path and `git status --porcelain` is clean, which is the byte-identity proof. No commit, stage, stash, branch, reset or checkout of any other path was made; local and shared Git configuration, refs and Git administration are untouched, and the probe children ran in detached managed worktrees outside the source.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` — exit 0, `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `logical_bytes` 0, no duplicate owners, no private object stores, no registry path divergence.

## Protected independent admission

```json
{"admission_started_at":"2026-09-06T05:20:02.020Z","admitted_writer_rows":[{"final_head":"fd33313a0b6b75466c99c5f0d0947ed77cef0cd4","joined_at":"2026-09-06T05:06:32.038870+00:00","owner":"a4415106691114144","terminal_receipt":{"actual_changed_paths":["start-impl/SKILL.md","tests/test_codex_wave.py","tools/codex_wave.py"],"cards":["IMPL-8"],"collector_status":"normal","expected_base":"c7c4b22c25254c854e0d3ab64f1c6d48829c029e","final_head":"fd33313a0b6b75466c99c5f0d0947ed77cef0cd4","owner":"a4415106691114144","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"0a6600cc8d0ce0e26b9932f0dae0e1390562bc20","joined_at":"2026-09-06T05:19:27.420368+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round7-wave4-agent1-workstream-H.md","docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-impl-report-20260906-0718.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"fd33313a0b6b75466c99c5f0d0947ed77cef0cd4","final_head":"0a6600cc8d0ce0e26b9932f0dae0e1390562bc20","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a4415106691114144","orchestrator:integration"],"execution_owner":"verifier:a66cacfcacc04d648","expected_base":"0a6600cc8d0ce0e26b9932f0dae0e1390562bc20","issued_at":"2026-09-06T05:20:02.020Z","no_history_run_id":"a66cacfcacc04d648","verdict_owner":"verifier:a66cacfcacc04d648"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 14 |
| ✅ Implemented | 12 (86%) |
| ⚠️ Partial | 2 (14%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 88 |
| DoD points met | 84 (95%) |
| Tests required | 14 |
| Tests existing | 12 (86%) |
| Tests passing | 13 / 14 |
| Falsifiability samples recorded | 14 of 14 walked cards |
| Branch coverage (changed files) | 93% / 85% / 88% / 87% / 98% against floors 91 / 83 / 83 / 85 / 95 |
| Mutation score (changed files) | N/A (no mutation-score tool configured; 14 managed revert probes recorded below) |
| New findings (holistic audit) | 0 |

## Completion score: 93%

Calculate: (12 * 1.0 + 2 * 0.5) / (14 - 0) * 100 = 92.86%, rounded to 93%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1` | verified | `0a6600cc…`; card reading re-run here `{'delegated_section_routes_probes_to_a_tier': True, 'resolver_names_a_probe_class': True, 'control_section_found': True}`; the round-5 `#IV-01` grants reading re-run with the shipped `grant_admits` gives `{'gpt-5.6-sol': True, 'gpt-5.6-luna': True, 'gpt-5.6-terra': True, 'gpt-6-astra': True}`; 16 codex grants, 4 routed models × 2 admitted sandboxes × 2 executables, each pinning its sandbox as the last token before `*`, no absolute path; `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_lightweight_contract tests.test_runtime_execution_contract` exit 0 (`Ran 395 tests`); `VPROBE-01B` match |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-2` | verified | `0a6600cc…`; card reading re-run `{'codex_high_row_names_a_promoted_rung': True, 'codex_high_row_names_astra': True, 'control_claude_row_names_two_rungs': True, 'control_row_found': True}`; `python3 -m unittest tests.test_launch_preconditions tests.test_round_evidence tests.test_runtime_execution_contract` exit 0 (`Ran 305 tests`); `VPROBE-02` match reddens both the resolver refusal test and the `declare` record test |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-3` | verified | `0a6600cc…`; card reading re-run `{'runner_prints_a_failing_record_block': True, 'quality_gates_say_diff_the_record_block': True, 'control_runner_read': True}`; the block printed by this verifier's own whole-tree run lists three modules with their sorted `FAIL:` records; `python3 -m unittest tests.test_concurrent_test_run` exit 0; `python3 -m coverage report --include='tools/*' --fail-under=83` exit 0 at 85%; `VPROBE-03` match |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-4` | verified | `0a6600cc…`; card reading re-run `{'impl_guide_names_the_socket_fixture_rule': True, 'scratch_workspace_documents_sun_path_under_the_contained_root': True, 'control_impl_guide_read': True}`; both source IV readings re-run under a 203-byte root — the `#IV-02` wave test `OK`, the `#IV-01` thread test `OK` and `OK` again with `HOME` set to the same long root; `grep -n "Path.home()"` and `grep -n "/tmp"` over both socket modules print nothing (exit 1); the managed probe whose command includes `tests.test_codex_wave.CodexWaveTests.test_two_agents_start_before_either_completes_and_keep_separate_artifacts` reports `baseline` `[]`; `VPROBE-04` mismatch with a non-empty measured red set |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-5` | verified | `0a6600cc…`; card reading re-run `{'generated_inputs_name_the_producing_commit_in_the_writer_workspace': True, 'collect_refusal_names_the_remedy': True, 'control_section_found': True}`; `python3 -m unittest tests.test_round_evidence tests.test_runtime_execution_contract` exit 0 (`Ran 258 tests`); `VPROBE-05` match |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-6` | verified | `0a6600cc…`; card reading re-run all four keys `True`; `admitted-state --probe` exit 0 over the round's head collection at HEAD and exit 1 with the named refusal in both stale directions; `python3 tools/skill_payload_budget.py` exit 0 with `start-impl` 43,814 B; `python3 -m unittest tests.test_round_evidence tests.test_lightweight_contract tests.test_lifecycle_gate_dispatch` exit 0 (`Ran 193 tests`); `VPROBE-06` match |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-7` | verified | `0a6600cc…`; card reading re-run `{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': True, 'control_adapter_read': True}` — the third key moved from `False`; `python3 -m unittest tests.test_runtime_execution_contract` exit 0 (`Ran 225 tests`); `VPROBE-07` match names the clause when the sentence is changed |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-8` | verified | `0a6600cc…`; card reading re-run `{'a_close_step_is_code': True, 'closing_names_cherry_pick': True, 'control_launcher_read': True}`; `CodexWaveCloseTests.test_a_two_writer_wave_closes_through_the_tool_end_to_end` asserts two producing commits, two cherry-picks that are new commits, one integration capture, three receipts and `wave_gate_exit` and `tier_honouring_exit` both 0; `python3 tools/skill_payload_budget.py` exit 0; `python3 -m unittest tests.test_codex_wave tests.test_round_evidence tests.test_worker_terminal_record` exit 0 (`Ran 86 tests`); `VPROBE-08B` match |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-9` | verified | `0a6600cc…`; re-measured by this verifier under Node v22.22.3 from `/usr/local/opt/node@22/bin`: `npm ci` exit 0, `node quality/check-npm-audit.js` exit 0 printing `npm audit policy accepted 1 advisory paths with 1 approved exceptions`, `npm run test` exit 0 (`# tests 379 # pass 374 # fail 0 # skipped 5`), `npm run test:coverage` exit 0 (`"status":"passed","tests":379`), `npm run format:check` exit 0, `npm run lint` exit 0; the recorded exception carries advisory `1164823`, package `stream-json`, owner `tooling-quality`, a reason and `expires` 2026-12-06 |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-10` | verified | `0a6600cc…`; the guard's own population re-derived here with `finding_dated()` prints `196 85` at HEAD, and all 85 refs emitted before 2026-09-01 appear in `docs/audits/open-threads-20260906-0451.md`, which states both figures; `python3 references/finding_guard.py check --root . --base HEAD` exit 0 with the snapshot committed; the card reading turns `1` |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-11` | verified | `0a6600cc…`; card reading re-run `{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': True, 'control_function_found': True}`; `python3 -m unittest tests.test_finding_guard` exit 0; `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` exit 0 at 93%; `finding_guard.py check` exit 0 on the committed tree, so the prospective scope holds; `VPROBE-09` mismatch with a non-empty measured red set |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-12` | partial | `0a6600cc…`; the second DoD bullet — `The implementation report records one live --list-threads exec run with this cycle's exec threads and their status` — does not hold: the report records the listing taken in-process through `AppServer.list_threads(["exec"])`, and states the delivered CLI mode refuses a guide-less launch context (`F-29`), so no `--list-threads exec` run exists. Everything else holds: card reading re-run `{'client_has_a_read_only_thread_listing_mode': True, 'listing_reads_status_notLoaded': True, 'control_client_read': True}`; `python3 -m unittest tests.test_codex_thread` exit 0; `VPROBE-10` mismatch with a non-empty measured red set |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-13` | verified | `0a6600cc…`; card reading re-run `{'discharge_admits_a_one_card_finding_whose_card_cannot_converge': True, 'rubric_names_the_sole_planning_card_case': True, 'control_function_found': True}`; `python3 -m unittest tests.test_finding_guard` exit 0; `finding_guard.py check --root . --base HEAD` exit 0 on the committed tree; `VPROBE-11` match reddens both the accepting and the refusing fixture |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-14` | partial | `0a6600cc…`; two DoD bullets fail at HEAD — `python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests exits 0` and `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour exits 0`: `test_every_card_of_this_rounds_own_guide_is_readable` fails `AssertionError: 0 not greater than 1` because its guide selector globs `…-impl-guide-*.md` and excludes only `verify-report`, so the round's own implementation report — which sorts first, `-` before `.` — is selected and yields zero card blocks. The card reading itself re-runs `{'impl_guide_forbids_a_dod_bullet_pinning_a_repository_global_count': True, 'reader_class_exists': True, 'control_files_read': True}`, `skill_payload_budget.py` exits 0, and `VPROBE-12` matches |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-impl-report-20260906-0718.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md`
- Attempted set: `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7`, `#IMPL-8`, `#IMPL-9`, `#IMPL-10`, `#IMPL-11`, `#IMPL-12`, `#IMPL-13`, `#IMPL-14`
- Re-measured set: the attempted set, all fourteen; there is no previous head, so no previously verified card can be added or abstained
- Cumulative verified set: `#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7`, `#IMPL-8`, `#IMPL-9`, `#IMPL-10`, `#IMPL-11`, `#IMPL-13`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1` | `tools/launch_preconditions.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlBST0JFX1RBU0tfQ0xBU1NfVElFUiA9IFwic3RhbmRhcmRcIiIsIm9sZCI6IlBST0JFX1RBU0tfQ0xBU1NfVElFUiA9IFwiZWNvbm9teVwiIiwidGFyZ2V0IjoidG9vbHMvbGF1bmNoX3ByZWNvbmRpdGlvbnMucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | refused | — |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-2` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiDihpIgQXN0cmEgYXQgaXRzIHN0cm9uZ2VzdCBhY2NlcHRlZCBlZmZvcnQgKGBwcm9tb3RlZGApIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9ydW50aW1lLWV4ZWN1dGlvbi5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_declare_records_a_promoted_high_launch_as_it_records_default`, `test_the_promoted_high_rung_refuses_by_name_without_astra` |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-3` | `tools/concurrent_test_run.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImxpbmVzID0gW1wiRmFpbGluZyByZWNvcmR6OlwiXSIsIm9sZCI6ImxpbmVzID0gW1wiRmFpbGluZyByZWNvcmRzOlwiXSIsInRhcmdldCI6InRvb2xzL2NvbmN1cnJlbnRfdGVzdF9ydW4ucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_green_run_prints_an_empty_failing_record_block_with_a_fixed_header`, `test_the_failing_record_block_lists_sorted_records_per_module` |
| `VPROBE-04` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-4` | `tools/codex_thread.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICB2YWx1ZSA9IE5vbmUiLCJvbGQiOiIgICAgdmFsdWUgPSBzb2NrZXRfb3ZlcnJpZGUob3ZlcnJpZGUpIiwidGFyZ2V0IjoidG9vbHMvY29kZXhfdGhyZWFkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | mismatch | `test_an_override_is_taken_as_given_and_a_relative_one_stays_relative`, `test_the_override_connects_to_the_relative_path_the_fixture_bound` |
| `VPROBE-05` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-5` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlwiIOKAlCBtYWtlIHRoZSBwcm9kdWNpbmcgY29tbWl0WiBpbiB0aGUgd3JpdGVyJ3Mgd29ya3NwYWNlIGZyb20gdGhlIFwiIiwib2xkIjoiXCIg4oCUIG1ha2UgdGhlIHByb2R1Y2luZyBjb21taXQgaW4gdGhlIHdyaXRlcidzIHdvcmtzcGFjZSBmcm9tIHRoZSBcIiIsInRhcmdldCI6InRvb2xzL3JvdW5kX2V2aWRlbmNlLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy` |
| `VPROBE-06` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-6` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCJhZG1pc3Npb25fa2luZFwiOiBcInByb2JlWlwiLCIsIm9sZCI6IiAgICAgICAgXCJhZG1pc3Npb25fa2luZFwiOiBcInByb2JlXCIsIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_probe_admits_the_collection_without_any_verifier_record` |
| `VPROBE-07` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-7` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJlYWQgYnkgbm8gcm91dGUgYXQgYWxsIGZyb20gdGhlIHJvb3QgdGhyZWFkLCBhbmQgYSBsYXVuY2ggd2hvc2UgY2hpbGRyZW4gY2Fubm90IGJlIHJlYWQgcmVmdXNlcyIsIm9sZCI6InJlYWQgYnkgYHBhcmVudFRocmVhZElkYCBmcm9tIHRoZSByb290IHRocmVhZCwgYW5kIGEgbGF1bmNoIHdob3NlIGNoaWxkcmVuIGNhbm5vdCBiZSByZWFkIHJlZnVzZXMiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3J1bnRpbWUtZXhlY3V0aW9uLm1kIn0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_child_thread_rollout_is_bound_to_a_writer_row` |
| `VPROBE-08` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-8` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImZcIkNPREVYX1dBVkVfQ0xPU0VfQkFTRVo6IHtlcnJvcn07IG5vdGhpbmcgbWF5IGxhbmQgb24gdGhlIHByaW1hcnkgXCIiLCJvbGQiOiJmXCJDT0RFWF9XQVZFX0NMT1NFX0JBU0U6IHtlcnJvcn07IG5vdGhpbmcgbWF5IGxhbmQgb24gdGhlIHByaW1hcnkgXCIiLCJ0YXJnZXQiOiJ0b29scy9jb2RleF93YXZlLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | refused | — |
| `VPROBE-09` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-11` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgbGVuKGNlbGxzKSA-IDQwOiIsIm9sZCI6IiAgICAgICAgaWYgbGVuKGNlbGxzKSA-IDQ6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | mismatch | `test_refuses_an_expected_effect_row_the_reader_does_not_split_into_four` |
| `VPROBE-10` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-12` | `tools/codex_thread.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGZvciByb3cgaW4gY2xpZW50Lmxpc3RfdGhyZWFkcyhraW5kcylbOjBdOiIsIm9sZCI6IiAgICAgICAgICAgIGZvciByb3cgaW4gY2xpZW50Lmxpc3RfdGhyZWFkcyhraW5kcyk6IiwidGFyZ2V0IjoidG9vbHMvY29kZXhfdGhyZWFkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | mismatch | `test_list_threads_follows_pagination_and_reports_an_empty_list`, `test_list_threads_prints_every_row_read_only_and_starts_no_turn` |
| `VPROBE-11` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-13` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiByZWNvcmRlZCAhPSB7XCJmYWlsZWRcIn06Iiwib2xkIjoiICAgIGlmIHJlY29yZGVkICE9IHtcInBhcnRpYWxcIn06IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5In0` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial`, `test_a_sole_planning_card_discharge_names_one_ref` |
| `VPROBE-12` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-14` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkEgRG9EIGJ1bGxldCBpcyB3cml0dGVuIGhvd2V2ZXIgdGhlIGNhcmQgYXV0aG9yIGxpa2VzIiwib2xkIjoiQSBEb0QgYnVsbGV0IG1lYXN1cmVzIHRoZSBjYXJkJ3Mgb3duIGZpbGVzIG9yIHN0YXRlcyBhIHJ1bGU7IGl0IG5ldmVyIHBpbnMgYSByZXBvc2l0b3J5LWdsb2JhbCBjb3VudCIsInRhcmdldCI6ImltcGwtZ3VpZGUvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730 --spec .verify-probe-specs/verify-20260906-0730.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_step_three_forbids_a_dod_bullet_pinning_a_repository_global_count` |
| `VPROBE-01B` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1` | `tools/launch_preconditions.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlBST0JFX1NBTkRCT1ggPSBcIndvcmtzcGFjZS13cml0ZVwiIiwib2xkIjoiUFJPQkVfU0FOREJPWCA9IFwicmVhZC1vbmx5XCIiLCJ0YXJnZXQiOiJ0b29scy9sYXVuY2hfcHJlY29uZGl0aW9ucy5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730-b --spec .verify-probe-specs/verify-20260906-0730-b.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_probe_coordinate_may_only_agree_with_the_resolver`, `test_the_probe_task_class_resolves_the_economy_row` |
| `VPROBE-08B` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-8` | `tools/codex_wave.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImZcIkNPREVYX1dBVkVfQ0xPU0VfQkFTRToge2Vycm9yfTsgbm90aGluZyBtYXkgZmFsbCBvbiB0aGUgcHJpbWFyeSBcIiIsIm9sZCI6ImZcIkNPREVYX1dBVkVfQ0xPU0VfQkFTRToge2Vycm9yfTsgbm90aGluZyBtYXkgbGFuZCBvbiB0aGUgcHJpbWFyeSBcIiIsInRhcmdldCI6InRvb2xzL2NvZGV4X3dhdmUucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 0a6600cc8d0ce0e26b9932f0dae0e1390562bc20 --owner verifier:impl-verify-20260906-0730-b --spec .verify-probe-specs/verify-20260906-0730-b.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_primary_checkout_past_the_wave_base_refuses_before_any_cherry_pick` |

Both `refused` rows are defects of this verifier's own first spec, not of the tests: `VPROBE-01`'s
mutation moved `PROBE_TASK_CLASS_TIER` from `economy` to `standard`, and the advisory table's two
rows resolve to the same pair (`gpt-5.6-luna`/`max`) over the fixture catalogue, so the payload
changed bytes without changing behaviour; `VPROBE-08` appended a suffix to a refusal code the test
reads with `assertIn`, which a superstring still satisfies. Both were re-run as `VPROBE-01B` and
`VPROBE-08B` with mutations that do move the assertion, and both match. Every group's measured
baseline red set is empty, including the group whose command carries
`tests.test_codex_wave.CodexWaveTests.test_two_agents_start_before_either_completes_and_keep_separate_artifacts`,
which is the reading `IMPL-4`'s fourth DoD bullet asks for.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1` | 36 | 6 of 36 at stride indices 0, 7, 14, 21, 28, 35 — `test_codex_thread::test_cli_probe_form_resolves_the_economy_pair_and_pins_read_only#1`, `test_codex_thread::test_cli_probe_form_resolves_the_economy_pair_and_pins_read_only#8`, `test_launch_preconditions::test_a_probe_coordinate_may_only_agree_with_the_resolver#1`, `test_launch_preconditions::test_a_probe_launch_completes_its_pair_from_the_live_catalogue#3`, `test_lightweight_contract::test_the_delegated_grants_pin_the_model_before_the_final_sandbox_token#2`, `test_runtime_execution_contract::test_a_probe_is_a_task_class_whose_pair_comes_from_the_resolver#2` | `tools/launch_preconditions.py` `PROBE_SANDBOX = "read-only"` → `PROBE_SANDBOX = "workspace-write"` (`VPROBE-01B`; the earlier `VPROBE-01` on `PROBE_TASK_CLASS_TIER` was refused as behaviour-inert) | `test_a_probe_coordinate_may_only_agree_with_the_resolver`, `test_the_probe_task_class_resolves_the_economy_row` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-2` | 6 | 3 of 6 at stride indices 0, 2, 5 — `test_launch_preconditions::test_the_promoted_high_rung_refuses_by_name_without_astra#1`, `test_launch_preconditions::test_the_promoted_high_rung_refuses_by_name_without_astra#3`, `test_round_evidence::test_declare_records_a_promoted_high_launch_as_it_records_default#3` | `references/runtime-execution.md` advisory `high` row: ` → Astra at its strongest accepted effort (\`promoted\`)` → deleted | `test_declare_records_a_promoted_high_launch_as_it_records_default`, `test_the_promoted_high_rung_refuses_by_name_without_astra` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-3` | 5 | 3 of 5 at stride indices 0, 2, 4 — `test_concurrent_test_run::__call__#1`, `test_concurrent_test_run::test_the_failing_record_block_lists_sorted_records_per_module#2`, `test_concurrent_test_run::test_a_green_run_prints_an_empty_failing_record_block_with_a_fixed_header#2` | `tools/concurrent_test_run.py` `lines = ["Failing records:"]` → `lines = ["Failing recordz:"]` | `test_a_green_run_prints_an_empty_failing_record_block_with_a_fixed_header`, `test_the_failing_record_block_lists_sorted_records_per_module` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-4` | 26 | 6 of 26 at stride indices 0, 5, 10, 15, 20, 25 — `test_codex_thread::setUp#1`, `test_codex_thread::test_with_no_override_the_codex_home_derivation_is_unchanged#1`, `test_codex_thread::test_an_override_is_taken_as_given_and_a_relative_one_stays_relative#2`, `test_codex_thread::test_the_recorded_argv_names_an_environment_supplied_socket_once#3`, `test_scratch_workspace_contract::test_the_profile_itself_is_unchanged_by_the_note#1`, `test_skill_behaviour::test_the_rule_is_read_from_step_three_and_not_from_a_later_step#1` | `tools/codex_thread.py` `    value = socket_override(override)` → `    value = None` | `test_an_override_is_taken_as_given_and_a_relative_one_stays_relative`, `test_the_override_connects_to_the_relative_path_the_fixture_bound` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-5` | 3 | 2 of 3 at stride indices 0, 2 — `test_round_evidence::test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy#1`, `test_round_evidence::test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy#3` | `tools/round_evidence.py` `" — make the producing commit in the writer's workspace from the "` → `" — make the producing commitZ in the writer's workspace from the "` | `test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-6` | 18 | 5 of 18 at stride indices 0, 4, 8, 13, 17 — `test_lightweight_contract::test_op_06_published_reading_names_the_probe_form_in_both_skills#1`, `test_round_evidence::test_probe_admits_the_collection_without_any_verifier_record#4`, `test_round_evidence::test_probe_admits_the_collection_without_any_verifier_record#8`, `test_round_evidence::test_a_stale_collection_or_a_head_that_is_not_the_checkouts_refuses#4`, `test_round_evidence::test_each_form_requires_only_its_own_arguments#4` | `tools/round_evidence.py` `        "admission_kind": "probe",` → `        "admission_kind": "probeZ",` | `test_probe_admits_the_collection_without_any_verifier_record` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-7` | 2 | 2 of 2 at stride indices 0, 1 — `test_runtime_execution_contract::test_a_child_thread_rollout_is_bound_to_a_writer_row#1`, `test_runtime_execution_contract::test_a_child_thread_rollout_is_bound_to_a_writer_row#2` | `references/runtime-execution.md` `read by \`parentThreadId\` from the root thread, …` → `read by no route at all from the root thread, …` | `test_a_child_thread_rollout_is_bound_to_a_writer_row` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-8` | 38 | 7 of 38 at stride indices 0, 6, 12, 18, 25, 31, 37 — `test_codex_wave::test_a_two_writer_wave_closes_through_the_tool_end_to_end#1`, `…#7`, `…#13`, `test_codex_wave::test_a_primary_checkout_past_the_wave_base_refuses_before_any_cherry_pick#4`, `test_codex_wave::test_a_commit_that_does_not_deliver_the_captured_bytes_refuses#4`, `test_codex_wave::test_the_integration_pass_refuses_a_dirty_primary_and_a_tier_mismatch#3`, `test_codex_wave::test_each_invocation_refuses_the_other_invocation_s_arguments#2` | `tools/codex_wave.py` `f"CODEX_WAVE_CLOSE_BASE: {error}; nothing may land on the primary "` → `… nothing may fall on the primary "` (`VPROBE-08B`; the earlier `VPROBE-08` suffixed the code, which `assertIn` still admits, and was refused) | `test_a_primary_checkout_past_the_wave_base_refuses_before_any_cherry_pick` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-9` | 0 | 0 — the card changes `package.json`, `package-lock.json` and `npm-audit-policy.json` only; no assertion was added or changed anywhere in `tests/`, and its whole DoD is the published Node gate block, which this verifier ran end to end | — | — | — |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-10` | 0 | 0 — the card adds one derived read-only snapshot (`docs/audits/open-threads-20260906-0451.md`) and changes no code and no test; nothing to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-11` | 6 | 3 of 6 at stride indices 0, 2, 5 — `test_finding_guard::effect_cell_count_tree#1`, `test_finding_guard::test_refuses_an_expected_effect_row_the_reader_does_not_split_into_four#2`, `test_finding_guard::test_the_scope_is_absence_from_head_and_not_the_callers_base#1` | `references/finding_guard.py` `        if len(cells) > 4:` → `        if len(cells) > 40:` | `test_refuses_an_expected_effect_row_the_reader_does_not_split_into_four` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-12` | 23 | 5 of 23 at stride indices 0, 6, 11, 16, 22 — `test_codex_thread::test_list_threads_prints_every_row_read_only_and_starts_no_turn#1`, `test_codex_thread::test_list_threads_follows_pagination_and_reports_an_empty_list#1`, `test_codex_thread::test_list_threads_refuses_a_daemon_that_will_not_initialize#2`, `test_codex_thread::test_list_threads_takes_no_prompt_and_refuses_a_second_sandbox#3`, `test_codex_thread::test_list_threads_names_a_daemon_that_is_not_running#4` | `tools/codex_thread.py` `            for row in client.list_threads(kinds):` → `            for row in client.list_threads(kinds)[:0]:` | `test_list_threads_follows_pagination_and_reports_an_empty_list`, `test_list_threads_prints_every_row_read_only_and_starts_no_turn` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-13` | 11 | 4 of 11 at stride indices 0, 3, 7, 10 — `test_finding_guard::test_a_discharge_naming_three_cards_is_refused#1`, `test_finding_guard::test_a_sole_planning_card_discharge_names_one_ref#2`, `test_finding_guard::test_a_one_ref_discharge_naming_no_defined_card_is_refused#1`, `test_finding_guard::test_a_one_ref_discharge_of_work_no_guide_plans_is_refused#2` | `references/finding_guard.py` `    if recorded != {"partial"}:` → `    if recorded != {"failed"}:` | `test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial`, `test_a_sole_planning_card_discharge_names_one_ref` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-14` | 12 | 4 of 12 at stride indices 0, 4, 7, 11 — `test_falsifiable_card_contract::card_blocks#1`, `test_falsifiable_card_contract::test_a_boolean_key_and_an_exit_status_pin_nothing#1`, `test_falsifiable_card_contract::test_every_card_of_this_rounds_own_guide_is_readable#1`, `test_falsifiable_card_contract::test_step_three_forbids_a_dod_bullet_pinning_a_repository_global_count#3` | `impl-guide/SKILL.md` `A DoD bullet measures the card's own files or states a rule; it never pins a repository-global count` → `A DoD bullet is written however the card author likes` | `test_step_three_forbids_a_dod_bullet_pinning_a_repository_global_count` | byte-identical, `restore_verified` true |

`A` is the count of new or changed assertion lines this round introduced in the card's own test
files, derived per card by attributing every added `self.assert*` / `self.fail` / bare `assert` line
of the card's producing commit to its enclosing function through the post-image AST; `S =
ceil(sqrt(A))` and the sample is taken at even stride over the ordered identity list, so the choice
is mechanical rather than chosen to succeed. Every card with `A > 0` carries one byte-exact product
mutation run through `references/scratch_workspace.py run-probes`, and every `Reddened` cell is this
run's measured set difference, never a prediction.

---

## Per-card verification

### IMPL-1 — A probe is a task class with a tier, and its pair comes from the resolver ✅

**Status:** The probe class exists in the contract, in the resolver and in both launch routes, and the grant matrix now admits a read-only launch of every routed model.

**DoD checklist:**
- [x] The card's own reading returns `delegated_section_routes_probes_to_a_tier: True` and `resolver_names_a_probe_class: True`, control unchanged — re-run here, all three keys `True`
- [x] A probe launched through `--task-class probe` without `--model` records the catalogue's Luna row at its strongest accepted effort — `tests/test_launch_preconditions.py::ManagedCodexLauncherTests::test_a_probe_launch_completes_its_pair_from_the_live_catalogue` and `tests/test_codex_thread.py::test_cli_probe_form_resolves_the_economy_pair_and_pins_read_only` assert it against the fake app-server, and `resolve_codex_pair('probe', 'default', seven_model_catalogue())` answers `('gpt-5.6-luna', 'max')` when read directly here
- [x] `grant_admits` returns `True` for `--sandbox read-only` on every routed model, and the round-5 `#IV-01` reading turns `True` for all four — re-run: `{'gpt-5.6-sol': True, 'gpt-5.6-luna': True, 'gpt-5.6-terra': True, 'gpt-6-astra': True}`
- [x] `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_lightweight_contract tests.test_runtime_execution_contract` exits 0 — `Ran 395 tests`, `OK`
- [x] Existing tests pass — the whole-tree run below
- [x] New tests cover the change — `VPROBE-01B` reddens two of the card's own tests from one byte-exact mutation
- [x] Linting / CI passes — `ruff format --check`, `ruff check`, `mypy`, `shellcheck` all exit 0

**Tests:** Unit ✅ six new tests across three modules, all passing. Integration ✅ the client's probe form against the fake app-server. E2E: N/A.

**Edge cases:**
- ✅ A catalogue without Luna refuses `DELEGATED_PAIR_UNRESOLVED` naming luna — `test_a_catalogue_without_the_economy_model_refuses_the_probe_by_name`
- ✅ A typed `--model` that disagrees with the resolver refuses `DELEGATED_PAIR_DISAGREES` — `test_a_probe_coordinate_may_only_agree_with_the_resolver`

**Architecture:** ✅ The routing rule sits in `references/runtime-execution.md` `## Delegated execution` beside the sandbox rule it completes; the resolver half is three named constants in `tools/launch_preconditions.py`, not a literal in a recipe. The grant matrix is the full product of 4 routed models × 2 admitted sandboxes × 2 executables (16 entries), each pinning its sandbox as the last token before `*` and carrying no absolute path. Security posture: the round only **added** the read-only arm; no `workspace-write` grant was widened.

**Notes:** The additional sources `…-2320.md#IV-01` and `…-2115.md#OP-01` are closed by this card's verification; the `#IV-01` reading was re-run here rather than copied.

---

### IMPL-2 — The Codex `high` row gains its promoted rung ✅

**Status:** The advisory `high` row carries `Sol … → Astra … (promoted)` in the standard row's arrow grammar and the resolver honours it.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True` with both controls unchanged — re-run, four keys `True`
- [x] `resolve_codex_pair('high', 'promoted', fixture)` returns `('gpt-6-astra', 'ultra')` and refuses by name where Astra is absent — `tests/test_launch_preconditions.py::CodexPairResolverTests::test_the_promoted_high_rung_refuses_by_name_without_astra` covers the refusal, and `VPROBE-02` reddens it when the arm is deleted from the table
- [x] `declare` writes the promoted resolution in `resolution_reason`, asserted in `tests/test_round_evidence.py` — the delivered string is `resolved: gpt-6-astra/ultra from high/promoted`, asserted at `tests/test_round_evidence.py:678`. This is the card's own step 2, "records `promoted` in `resolution_reason` exactly as it records `default`": `default` is written `resolved: {model}/{effort} from {tier}/{profile}`, so the literal `promoted:` prefix the DoD line quotes would have made promoted differ from default, contradicting the instruction the bullet is meant to check. The instruction is the authority and the bullet is met.
- [x] `python3 -m unittest tests.test_launch_preconditions tests.test_round_evidence tests.test_runtime_execution_contract` exits 0 — `Ran 305 tests`, `OK`
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-02` reddens both new tests
- [x] Linting / CI passes

**Tests:** Unit ✅ 2/2 new tests passing. Integration: N/A. E2E: N/A.

**Edge cases:**
- ✅ The `standard` row's arrows and Claude's cells are untouched; the resolver-to-table reader still passes (`tests.test_runtime_execution_contract` green)
- ✅ A catalogue exposing Sol but not Astra refuses `('high', 'promoted')` by name while `('high', 'default')` still resolves

**Architecture:** ✅ Table row, resolver arm and `declare` record; nothing else moved.

---

### IMPL-3 — The whole-tree runner ends with the failing record set ✅

**Status:** The runner prints a sorted `Failing records:` block per failing module and `CLAUDE.md` says to diff it.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [x] The fixture run's stdout carries the block with both modules' record names in sorted order — `tests/test_concurrent_test_run.py::RunTests::test_the_failing_record_block_lists_sorted_records_per_module`; independently, this verifier's own whole-tree run printed the block for three failing modules with their `FAIL:` records sorted inside each module
- [x] `python3 -m unittest tests.test_concurrent_test_run` exits 0; `python3 -m coverage report --include='tools/*' --fail-under=83` still exits 0 after the whole-tree run — `Ran 27 tests OK`; coverage 85%, exit 0
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-03` reddens both new tests
- [x] Linting / CI passes

**Tests:** Unit ✅ 2/2 new tests passing.

**Edge cases:**
- ✅ A green run prints an empty block with a fixed header — `test_a_green_run_prints_an_empty_failing_record_block_with_a_fixed_header`
- ✅ A module that produced no shard is still a refusal naming it; the block does not replace it

**Architecture:** ✅ One block appended after the `Ran N tests` line, no timing inside it, so it diffs cleanly.

**Notes:** The block is what made this verification's third failing module visible without hand-diffing two logs — see the regression section.

---

### IMPL-4 — A socket fixture binds inside the temporary root ✅

**Status:** The client takes an explicit socket override, both fixtures bind a one-byte relative name from a `chdir`-ed temporary directory, and the rule is written in `impl-guide/SKILL.md` Step 3 and beside the sandbox profile.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [x] `…-2320.md#IV-02`'s own reading — the named wave test ends `ok` under the long `TMPDIR`; `…-0342.md#IV-01`'s two readings both end `ok`, the second with `HOME` set to the long root as well — all three re-run here against a fresh 203-byte root: `Ran 1 test … OK` for the wave test (previously `AF_UNIX path too long`), and `… ok / OK` twice for the thread test (previously `ok` only because the fixture escaped into `$HOME`, and `skipped` once `HOME` was long)
- [x] `grep -n "Path.home()"` and `grep -n "/tmp"` over both socket modules print nothing — both exit 1 with no output
- [x] One managed probe over `tests.test_codex_wave.CodexWaveTests.test_two_agents_start_before_either_completes_and_keep_separate_artifacts` reports an empty baseline red set — `VPROBE-04`'s command carries that test and its measured `baseline` is `[]`
- [x] `python3 -m unittest tests.test_codex_thread tests.test_codex_wave tests.test_skill_behaviour tests.test_scratch_workspace_contract` exits 0 outside the sandbox — see the run below
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-04` reddens two of the card's own override tests
- [x] Linting / CI passes

**Tests:** Unit ✅ new override tests in `SocketOverrideTests` plus the repaired fixtures in both socket modules. Integration ✅ the wave test under a 203-byte root.

**Edge cases:**
- ✅ A test that changes the working directory restores it in `addCleanup`
- ✅ `IMPL-14` adds its own Step-3 sentence in the same agent and each has its own reader — both readers are green
- ✅ `IMPL-8` extended `tests/test_codex_wave.py` one wave later against this card's final text

**Architecture:** ✅ The override is read before the `CODEX_HOME` derivation and passed to `connect` as given; with no override the derivation is byte-identical, pinned by `test_with_no_override_the_codex_home_derivation_is_unchanged`.

**Notes:** The report's deviation 3 (the suffix measured 43 B, not the card's 46 B) is a measurement correcting the card, which is the right direction. Deviations 4 and 5 (`WaveServer.__init__` losing an unused parameter, two argv assertions expecting `--socket s`) are consequences of the delivered shape and are covered by the module's own tests.

---

### IMPL-5 — The contract says where the producing commit is made ✅

**Status:** `### Generated round inputs` names the writer's own workspace and `collect`'s closeout refusal carries the remedy.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [x] `python3 -m unittest tests.test_round_evidence tests.test_runtime_execution_contract` exits 0 — `Ran 258 tests`, `OK`
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-05` reddens the refusal test from one byte-exact mutation
- [x] Linting / CI passes

**Tests:** Unit ✅ 1/1 new refusal test plus the contract reader.

**Edge cases:**
- ✅ The refusal's first clause is byte-identical and only the remedy is appended — this verifier saw the full refusal live while re-running `collect` with an untracked file in the tree: `writer 'orchestrator:integration' workspace closeout is not clean — make the producing commit in the writer's workspace from the captured bytes, then re-capture`

**Architecture:** ✅ One contract sentence, one appended clause, one reader.

**Notes:** The additional source `…-2255.md#OP-01` is closed by this card's verification.

---

### IMPL-6 — `admitted-state --probe` needs no verifier record ✅

**Status:** The probe form exists, derives the collection half only, and both skills name it in a byte-identical sentence.

**DoD checklist:**
- [x] The card's own reading returns all three new keys `True`, control unchanged — re-run, four keys `True`
- [x] `admitted-state --probe … --head <HEAD>` exits 0 over this round's head collection, and exits non-zero with the named refusal over a stale head — re-run here: exit 0 with output byte-identical to the round's, and exit 1 twice, once naming `admitted head 61076aff… is not the checkout's HEAD 0a6600cc…` and once naming `admitted tree changed paths differ from terminal writer union`
- [x] `python3 tools/skill_payload_budget.py` exits 0 — exit 0, `start-impl` 43,814 B under the 43,900 B target
- [x] `python3 -m unittest tests.test_round_evidence tests.test_lightweight_contract tests.test_lifecycle_gate_dispatch` exits 0 — `Ran 193 tests`, `OK`
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-06` reddens the accepting test
- [x] Linting / CI passes

**Tests:** Unit ✅ 4/4 new tests in `tests/test_round_evidence.py` plus the amended sentence reader.

**Edge cases:**
- ✅ The probe state is refused by `protected_runtime_record.py --state` — re-run here, it prints `BLOCKED: admitted repository state is missing admission_started_at`, so a probe state can never stand in for a verifier's admission

**Architecture:** ✅ One subcommand flag, no new state store; the skills' sentence is identical in both files.

**Notes:** This card's form is what made this verification's own admission derivable before launch.

---

### IMPL-7 — The contract binds a child thread's rollout to a writer row ✅

**Status:** `## Delegated execution` now binds a `multi_agent` child's rollout to a writer row and names `DELEGATED_CHILDREN_UNREADABLE`.

**DoD checklist:**
- [x] The card's own reading returns `contract_binds_child_evidence: True`, the other three keys unchanged — re-run, `{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': True, 'control_adapter_read': True}`
- [x] `delegated_execution_defects` returns `[]` and names the file when the sentence is removed — `tests.test_runtime_execution_contract` green, and `VPROBE-07` reddens `test_a_child_thread_rollout_is_bound_to_a_writer_row` when the binding phrase is changed
- [x] `python3 -m unittest tests.test_runtime_execution_contract` exits 0 — `Ran 225 tests`, `OK`
- [x] Existing tests pass
- [x] New tests cover the change
- [x] Linting / CI passes

**Tests:** Unit ✅ 1/1 new clause reader.

**Edge cases:**
- ✅ The sentence sits inside `## Delegated execution`, within the 6,000-character window the card's reading scans — the reading returns `True`, which is that check

**Architecture:** ✅ One sentence and one more clause in an existing reader; no mechanism added.

**Notes:** `…-0410.md#EFF-01` measured this observable as class A; it has moved.

---

### IMPL-8 — Closing a wave is one tool ✅

**Status:** `tools/codex_wave.py close` and `close --integration` exist, refuse in order, and are driven end to end by a two-writer fixture test.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [x] A two-writer fixture round closes through the tool end to end in a test: two producing commits, two cherry-picks, one integration capture, `collect` with three receipts, wave gate exit 0 — `CodexWaveCloseTests.test_a_two_writer_wave_closes_through_the_tool_end_to_end` asserts each producing commit is not the base and each worktree is clean, that the cherry-pick is a new commit and never the writer's own, that exactly one integration capture joins the two writers, three receipts with terminal states, and `wave_gate_exit == 0` and `tier_honouring_exit == 0`
- [x] `python3 tools/skill_payload_budget.py` exits 0 — exit 0
- [x] `python3 -m unittest tests.test_codex_wave tests.test_round_evidence tests.test_worker_terminal_record` exits 0 — `Ran 86 tests`, `OK`
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-08B` reddens the base-refusal test
- [x] Linting / CI passes

**Tests:** Integration ✅ 8 new tests in `CodexWaveCloseTests`, all passing.

**Edge cases:**
- ✅ A primary checkout whose HEAD is not the wave base refuses before any cherry-pick — `test_a_primary_checkout_past_the_wave_base_refuses_before_any_cherry_pick`, and `VPROBE-08B` proves that assertion can be reddened
- ✅ A writer worktree already committed is accepted when its tree equals the captured bytes — `test_an_already_committed_worktree_is_accepted_when_its_tree_matches`

**Architecture:** ✅ The tool consumes the launcher's own layout and writes no state store. The report notes the tool could not close the wave that delivered it, which is a property of the round rather than of the card, and no DoD bullet asks for it.

---

### IMPL-9 — The published release gate is green on `npm audit` ✅

**Status:** The whole published Node block runs green under Node 22 with one reviewed, dated exception.

**DoD checklist:**
- [x] The published `npm audit` policy check exits 0 under Node 22 — re-measured here with `/usr/local/opt/node@22/bin` (v22.22.3): `node quality/check-npm-audit.js` exit 0, printing `npm audit policy accepted 1 advisory paths with 1 approved exceptions` (`npm audit --json` itself still exits 1, which is the input the checker reads and judges)
- [x] `npm run test`, `npm run test:coverage`, `npm run format:check`, `npm run lint` exit 0 under Node 22 — exit codes 0, 0, 0, 0; `# tests 379 # pass 374 # fail 0 # skipped 5`; `{"status":"passed","tests":379}`
- [x] If an exception was recorded, it carries the advisory id, the reason and a re-test date, and the report names it — `npm-audit-policy.json` carries `id` `1164823`, `package` `stream-json`, `owner` `tooling-quality`, `expires` `2026-12-06`, `reviewed_at` `2026-09-06` and a reason naming the exports-map breakage measured on v22.22.3; the implementation report names it
- [x] Existing tests pass
- [x] Linting / CI passes

**Tests:** Integration ✅ the published block end to end.

**Edge cases:**
- ✅ `npm audit fix --force` was not the route: the report records a deliberate dependency resolution plus one exception, and `npm ls uuid` still shows the `uuid@11.1.1` override in place

**Architecture:** ✅ Only manifest, lockfile and policy changed.

**Notes:** Three open findings named this subject (`…-1840.md#IV-01`, `…-0200.md#IV-02` and the guide's `OP-09`); this card's verification closes the two it cites.

---

### IMPL-10 — One measured triage snapshot ✅

**Status:** The snapshot exists, states its population and covers it completely.

**DoD checklist:**
- [x] The snapshot exists and covers 100% of the refs emitted before 2026-09-01, count stated and equal to the guard's — the snapshot states `196 85`; re-derived at HEAD with the guard's own `finding_dated()` the numbers are still `196 85`, and every one of the 85 refs appears in the snapshot (set difference empty)
- [x] Every row carries a re-run output or a named reason — the snapshot's 98 table rows carry per-ref re-runs or named reasons, and its scope section names the 16 undated refs it excludes by construction with the four artifacts that carry no filename stamp
- [x] `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the snapshot present — exit 0, `916 artifacts in scope, 916 Git-visible, 0 changed since the base`
- [x] Existing tests pass
- [x] Linting / CI passes

**Tests:** Manual ✅ the ref count against the guard's own filtered open set, re-derived here.

**Edge cases:**
- ✅ A `Read how` needing Node or a live daemon is reported with its reason rather than skipped silently

**Architecture:** ✅ One derived read-only report under `docs/audits/`; it closes nothing and mints no identity.

**Notes:** The wave-1 collection could not name this file (`F-27`), which is a round-mechanics defect the report records; the card's own DoD says nothing about the collection and is met.

---

### IMPL-11 — The guard refuses an effects row whose cell count is not four ✅

**Status:** `_parse_effects` records a cell count above four and the staged-role gate refuses a new report carrying such a row.

**DoD checklist:**
- [x] The card's own reading returns `parse_effects_refuses_a_row_whose_cell_count_is_not_four: True`, control unchanged — re-run, both keys as required
- [x] The fixture row is refused by name; the committed `…-1922.md` still passes `finding_guard.py check` — `test_refuses_an_expected_effect_row_the_reader_does_not_split_into_four` asserts the exact message including `splits into 8 cells, not four`, and `finding_guard.py check --root . --base HEAD` exits 0 on the committed tree
- [x] `python3 -m unittest tests.test_finding_guard` exits 0; `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` still exits 0 — `Ran 294 tests OK`; coverage 93%, exit 0
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-09` reddens the refusal test when the threshold is lifted
- [x] Linting / CI passes

**Tests:** Unit ✅ 3/3 new tests passing.

**Edge cases:**
- ✅ A bar inside a code span is still a column separator, and the reader counts rendered cells — the fixture keeps its backticks and is still refused

**Architecture:** ✅ The count travels to `guard_changes` rather than erroring in place, so committed immutable reports are read as they stand.

---

### IMPL-12 — The client lists threads read-only ⚠️

**Status:** The read-only listing mode is delivered and unit-covered, but the live reading its DoD names was not taken through that mode.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [ ] The implementation report records one live `--list-threads exec` run with this cycle's exec threads and their `status` — **MISSING**: the report records the listing taken **in-process** through `AppServer.list_threads(["exec"])` (28 rows, every one `status: notLoaded`, 39.1 s) and states why: `--list-threads` shares `record_launch`'s guide-wave requirement, so the CLI form refuses a guide-less launch context with `launch calls do not cover the guide wave exactly` (`F-29`). This verifier re-read that refusal in code — `tools/round_evidence.py:226` raises exactly that message, and `list_threads_mode` requires `--launch-context` before it — and could not take the live reading itself: the Codex account's usage limit (`F-25`) refuses every turn, and starting a session was outside this verification's mandate. The delivered mode has therefore never run end to end against a live daemon.
- [x] `python3 -m unittest tests.test_codex_thread` exits 0 outside the sandbox — `Ran 29 tests`, `OK`
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-10` reddens two of the five listing tests from one byte-exact mutation
- [x] Linting / CI passes

**Tests:** Unit ✅ 5/5 new listing tests passing against the fake app-server. Integration ⚠️ the live daemon path was exercised only below the CLI boundary.

**Edge cases:**
- ✅ The listing starts no thread — `test_list_threads_prints_every_row_read_only_and_starts_no_turn`
- ✅ A daemon that is not running refuses by name — `test_list_threads_names_a_daemon_that_is_not_running`

**Architecture:** ✅ The mode sits beside the other launch routes and records its launch context like every one of them; that recording is exactly what blocks the guide-less live run.

**Notes:** The substance round 4's `…-1330.md#IMPL-4` was owed — a real `initialize` → `initialized` → `thread/list {"sourceKinds":["exec"]}` with each row's `status` — **is** recorded, so the card is close. What is missing is the route the bullet names, and the gap is the whole of `F-29`. Repairing this card needs the guide-less launch form, which lives in `tools/round_evidence.py` and is outside this card's declared scope, so the repair is an operator decision at `/add-to-cycle` rather than a straight re-run.

---

### IMPL-13 — A one-card finding gets a closure the checker re-derives ✅

**Status:** `_one_card_discharge` admits a one-ref decision row exactly where the graph shows a sole planning card whose recorded outcome is `partial`.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [x] The fixture decision row is accepted; the two-card variant is refused by name; `finding_guard.py check --root . --base HEAD` still exits 0 on the committed tree — `test_a_sole_planning_card_discharge_names_one_ref` and `test_a_one_ref_discharge_is_refused_where_a_second_card_plans_the_finding` cover both directions and `check` exits 0
- [x] `python3 -m unittest tests.test_finding_guard` exits 0; `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` still exits 0 — `Ran 294 tests OK`; 93%, exit 0
- [x] Existing tests pass
- [x] New tests cover the change — `VPROBE-11` reddens both the accepting and the refusing fixture when `partial` is changed to `failed`
- [x] Linting / CI passes

**Tests:** Unit ✅ 6/6 new tests passing.

**Edge cases:**
- ✅ The sole card `failed` is refused — `test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial`
- ✅ A ref no active guide defines is refused — `test_a_one_ref_discharge_naming_no_defined_card_is_refused`

**Architecture:** ✅ Both preconditions are re-derived from the graph and neither is read from the row; the rubric sentence names the sole-planning-card case. The report's deviation 9 — "latest outcome" read as the recorded outcome set — is forced by the module carrying no ordering and is the conservative reading, since it requires the set to be exactly `{partial}`.

---

### IMPL-14 — A DoD bullet never pins a repository-global count ⚠️

**Status:** The rule and its reader are delivered and correct, but the reader module's own floor test selects the wrong artifact and is red at HEAD.

**DoD checklist:**
- [x] The card's own reading returns both new keys `True`, control unchanged — re-run, three keys `True`
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests` exits 0, with the two measured bullets flagged and the own-files bullet accepted — **MISSING**: exit 1, `Ran 6 tests`, `FAILED (failures=1)`. `test_every_card_of_this_rounds_own_guide_is_readable` fails with `AssertionError: 0 not greater than 1`.
- [x] `python3 tools/skill_payload_budget.py` exits 0 — exit 0
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` exits 0 — **MISSING**: exit 1, `Ran 377 tests`, `FAILED (failures=1)`, the same test
- [ ] Existing tests pass — **MISSING**: the whole-tree run reports a third failing module beyond the two operator-reserved ones, and it is this one
- [x] New tests cover the change — `VPROBE-12` reddens the Step-3 reader when the sentence is removed
- [x] Linting / CI passes

**Tests:** Unit ⚠️ 5 of 6 `DoDBulletScopeTests` pass; the sixth is red.

**Edge cases:**
- ✅ The reader is prospective and runs over staged guides, never over the committed guides of rounds 1–2
- ✅ `impl-guide/SKILL.md` is not near its payload target and `IMPL-4` added its sentence to the same Step in the same agent

**Architecture:** ⚠️ The rule, the sentence and the classifier are right. The defect is one selector inside the module's own floor test:

```python
guide = next(
    path
    for path in sorted(
        (ROOT / "docs" / "impl-guides").glob(
            "operator-findings-20260906-0418-boundary-package-impl-guide-*.md"
        )
    )
    if "verify-report" not in path.name
)
```

The glob matches the guide **and** every artifact whose name extends it. `-` sorts before `.`, so
`…-20260906-0421-impl-report-20260906-0718.md` sorts ahead of `…-20260906-0421.md`, and the only
exclusion is `verify-report`. At `61076af` — the commit the implementation report names for its
whole-tree figure — the round's own implementation report did not exist yet (`git ls-tree` at that
commit matches the guide alone), so the test was green and the report's `(2 failed)` was true when
it was measured. The report commit `56b9be8` added the second match, and from that commit onward the
test selects a report, `card_blocks` returns zero blocks, and the module is red. The verifier report
this file is will not add a third match, because `verify-report` is excluded — but the next
implementation report for this lineage will.

**Notes:** The repair is inside the card's own declared scope (`tests/test_falsifiable_card_contract.py`)
and is one line: exclude `-impl-report-` as well as `verify-report`, or select the guide by exact
path instead of by glob. This is an ordinary dirty card, not new finding lineage.

---

## Holistic audit

### Consistency across cards — ✅

Wave ordering held: `IMPL-1` (wave 1), `IMPL-12` (wave 2) and `IMPL-4` (wave 3) wrote
`tools/codex_thread.py` in that order and the file's final state carries all three changes;
`IMPL-4` and `IMPL-8` share `tests/test_codex_wave.py` across waves 3 and 4 and the module is green;
`IMPL-6` and `IMPL-8` share `start-impl/SKILL.md` across waves 2 and 4 and the payload gate is green
at 43,814 B. `IMPL-4` and `IMPL-14` shared `impl-guide/SKILL.md` inside one agent and both Step-3
sentences are present with their own readers. `IMPL-11` and `IMPL-13` shared
`references/finding_guard.py` inside one agent; both mechanisms are live and independently
falsifiable (`VPROBE-09`, `VPROBE-11`). No duplication and no cross-workstream conflict was found.

### Regressions — ⚠️

This verifier's own whole-tree reading at HEAD is `Ran 2944 tests in 440.2s across 59 modules (3
failed)`, `python3 tools/concurrent_test_run.py`, exit 1. The implementation report records `Ran 2944
tests in 442.6s across 59 modules (2 failed)` measured at `61076aff…`. The test count agrees exactly;
the failing-module count does not. The third module is `tests.test_falsifiable_card_contract`, and it
is red for the reason set out under `IMPL-14`: the round's own implementation report, committed at
`56b9be8` after the figure was measured at `61076af`, becomes the artifact that card's floor test
selects. The report's claim was true at the commit it names and false at HEAD, which is precisely why
the whole-tree reading is retaken here rather than copied.

Two further observations, neither of which is a new regression:

- The two operator-reserved modules `tests.test_report_content_contract` and
  `tests.test_gate_reader_scope_contract` are red, as their open operator decision expects. Nothing
  here widens or baselines either. `tests.test_gate_reader_scope_contract` names no round-7 artifact.
- Inside `tests.test_report_content_contract`, `ProbeRowPerDodNamedProbeTests` now lists this round's
  implementation report among its offenders, for `#IMPL-1` DoD bullet 2 and `#IMPL-4` DoD bullet 4
  ("names a probe with neither a `## Probe results` row nor a stated no-probe reason"). The report's
  `## Probe results` says "No card named a mutation probe", while its own `IMPL-4` card row records a
  managed probe that was run — the two disagree. The report is immutable, the module was already red
  under an open operator decision, and the class is prevented going forward by the existing report
  contract, so this is recorded rather than minted as new lineage. Its practical lesson is that this
  reader reads the **committed** corpus, so the staged-role gate the round ran over its own report
  (which passed, `markdown-report-reader` `Ran 217 tests … OK`) structurally could not see it.

Everything else is green: 56 of 59 modules `ok`, all five coverage floors exit 0 at 93 / 85 / 88 /
87 / 98 against 91 / 83 / 83 / 85 / 95, `finding_guard.py check` exit 0, `skill_payload_budget.py`
exit 0, `context_budget_rerecord.py check` `OK; 0 files changed`, `ruff format --check` and `ruff
check` and `mypy` and `shellcheck --severity=error` all exit 0, `./install.sh` exit 0 with `31
skill(s) linked` and `62 link(s) across 2 agent(s)`, and the whole Node block exit 0.

### Missed aspects — ✅

The source report `docs/audits/operator-findings-20260906-0418-boundary-package.md` carries fourteen
`OP-nn` rows, `OP-01` through `OP-14`, and every one is carded; the three open target IVs the guide
names are carried as additional sources of `IMPL-1` and `IMPL-4`, and the two round 1–2 `OP` refs and
round 4's `OP-04` are carried by `IMPL-1`, `IMPL-5` and `IMPL-12`. Nothing at or above the `medium`
floor was dropped. Round 4's `…-1330.md#IMPL-7` is deliberately not carded and its reason — an
operator decision at `/guide-me` — is recorded in the source report's `P2`.

### Implementation cleanliness — ✅

No `TODO`, `FIXME`, `breakpoint()`, `pdb` or debug print survives in any product file this round
changed (`tools/launch_preconditions.py`, `tools/codex_thread.py`, `tools/round_evidence.py`,
`tools/concurrent_test_run.py`, `tools/codex_wave.py`, `references/finding_guard.py`,
`references/scratch_workspace.py`); the single `XXX` match is inside a documented smudge-filter
fixture string in `references/scratch_workspace.py`. The tree is clean at `0a6600cc…`, no migration
is involved, and `CLAUDE.md`'s `## Quality gates` carries the record-set sentence `IMPL-3` owed.

### Quality metrics — ✅

One whole-suite run, not two: `python3 tools/concurrent_test_run.py` is the coverage run and the test
run at once, one process per module each under `coverage run --branch`, combined before the floors
read it; no substitution was made. Branch coverage on the round's changed files, read from that one
combined dataset: `references/finding_guard.py` 93% (floor 91), `tools/*` 85% (floor 83),
`references/scratch_workspace.py` 88% (floor 83), `references/review-cycle-phase-contract.py` 87%
(floor 85), `references/learning_report_guard.py` 98% (floor 95) — every one exit 0, and every one
identical to the figures the implementation report records. No mutation-score tool is configured;
the fourteen managed revert probes above are the falsifiability evidence in its place, and
`tools/worker_terminal_record.py` at 73% is the lowest single file inside the `tools/*` aggregate.

### Security & performance of new code — ✅

The grant change is a narrowing in posture, not a widening: sixteen delegated grants are the exact
product of four routed models, two admitted sandbox values and two executables, each pinning its
sandbox as the final token before `*` and carrying no absolute path, and the round only added the
`read-only` arm that was missing. The new probe route pins `--sandbox read-only` in code and refuses
a disagreeing typed coordinate by name. `--list-threads` starts no turn and takes no prompt. The new
socket override is passed to `connect` as given and is recorded in the launch context like every
other coordinate; it introduces no new filesystem search path, and the fixtures it serves now bind
inside a temporary directory instead of `$HOME`, which removes twelve per-run writes outside every
temporary root. `codex_wave.py close` refuses on the first failure, checks the primary checkout's
HEAD against the wave base once before any cherry-pick, and commits nothing it was not told to
commit. No new input reaches a shell, no new network call exists, and no loop added this round is
unbounded.

---

## Findings (sorted by severity)

No target `IV-nn` is emitted. Both dirty cards repair on this same guide: `IMPL-14`'s defect is one
selector inside its own declared scope, and `IMPL-12`'s missing reading is an unmet DoD bullet rather
than a new subject — `F-29`, the guide-less launch form it needs, is already recorded as new scope in
the implementation report's follow-up and belongs to the operator at `/add-to-cycle`, not to a
verifier's new lineage.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

## Expected effects

No finding is emitted, so this table has no rows and claims nothing.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Recommendation

- ⚠️ **Selective repair required** — exact repair set `IMPL-12,IMPL-14` remains on
  `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md`.
  Run `/start-impl docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md IMPL-12,IMPL-14 docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md`.
  `IMPL-14` is a one-line repair inside the card's own scope and is the one that restores a green
  whole-tree run. `IMPL-12` cannot converge without the guide-less launch form (`F-29`), which is
  outside its declared scope: take that to `/guide-me` or `/add-to-cycle` before the repair round, or
  the card will be measured `partial` again for the same reason.

## Suggested CLAUDE.md Updates

### Known Issues
- **ADD:** a test that selects "this round's guide" by globbing the guide stem must exclude
  `-impl-report-` as well as `-verify-report-`: `-` sorts before `.`, so the round's own
  implementation report sorts ahead of the guide and is selected the moment it is committed.
  Measured at `0a6600cc…` — `tests.test_falsifiable_card_contract` was green at `61076af` and red one
  commit later with `AssertionError: 0 not greater than 1`.

### Pattern Clarifications
- `## Quality gates`: the published block's own failing-module count is now diffable per module
  (`IMPL-3`), but the count still moves when the round's own artifacts land. Take the whole-tree
  reading at the commit the report will actually name, after the report and stage commits, not
  before them — this round's `(2 failed)` was true at its measurement commit and false at HEAD.

### New Patterns to Document
- A corpus reader scoped to committed reports cannot be satisfied by the staged-role gate: the gate
  ran `markdown-report-reader` green over this round's staged implementation report, and the same
  reader lists that report as an offender the moment it is committed. When a rule's subject is "the
  committed corpus", staging the artifact is not the reading.

## Suggested Memory Updates

- Verification preference: a probe mutation must move an assertion, not only bytes. Two of this
  run's fourteen probes were refused for reddening nothing — one changed a constant whose two
  candidate values resolve to the same pair, one appended a suffix to a refusal code the test reads
  with `assertIn`. Check the assertion the mutation is supposed to break before spending a probe.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-impl-report-20260906-0718.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-5`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-6`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-7`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-8`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-9`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-10`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-11`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-12`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-13`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-14`
- State: `partial`
- Evidence: `0a6600cc8d0ce0e26b9932f0dae0e1390562bc20`; `python3 tools/concurrent_test_run.py` → `Ran 2944 tests in 440.2s across 59 modules (3 failed)`, exit 1, the third failing module being `tests.test_falsifiable_card_contract`; five coverage floors 93 / 85 / 88 / 87 / 98 all exit 0; fourteen managed revert probes, twelve of them reddening a measured set
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md IMPL-12,IMPL-14 docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md`
