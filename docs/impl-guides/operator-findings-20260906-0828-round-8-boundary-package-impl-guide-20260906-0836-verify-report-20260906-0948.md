*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** 8 of 50
**Source:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-0919.md`, `none`

## Verification moment
- **Date:** 2026-09-06 09:48:00
- **Branch:** main
- **Commit:** `13ac96f69a52ba83c4bb532deaa9914e90ec2a6e` — chore: stage table records round 8 (the round-8 boundary package) as delivered and its verification as owed
- **Impl guide:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md
- **Implementation report:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-0919.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-5`
- **Source reports:** `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`, `docs/audits/operator-findings-20260906-0418-boundary-package.md`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier `independent verification` / `final`, route `standard/promoted`, `claude-opus-5` at `xhigh`, read from this run's own native Claude record (`agentId` `a8dde6a2544edf3b1`, the record's last `assistant` entry carrying `message.model` and top-level `effort`); the strongest final implementing rung in the implementation report is `claude-opus-5` at `xhigh` (Agent 2, `IMPL-3`, the one `high` card under `D-15`), the other two writers `claude-sonnet-5` at `xhigh`, so the verifier rung is at least the judged rung and is never `economy` (`references/runtime-execution.md`).
- **Protected admission:** complete; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=13ac96f69a52ba83c4bb532deaa9914e90ec2a6e`; `no_history_run_id=a8dde6a2544edf3b1`; `execution_owner=verifier:a8dde6a2544edf3b1`; `verdict_owner=verifier:a8dde6a2544edf3b1`
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md --wave 2 --capture <round8/wave2c/a1/capture-writer.json> --capture <round8/report/capture-integration-head.json> --admitted-head 13ac96f69a52ba83c4bb532deaa9914e90ec2a6e` — re-run by this verifier on the clean tree, exit status 0, byte-identical to the round's `collected-head.json` (`cmp` exit 0); admitted HEAD `13ac96f69a52ba83c4bb532deaa9914e90ec2a6e`. The pre-launch `python3 tools/round_evidence.py admitted-state --root . --collected <collected-head.json> --probe --head 13ac96f6…` was re-run here: exit 0, output byte-identical to the round's `admitted-state-probe.json`. The record published below is the code-owned output of `python3 tools/round_evidence.py admitted-state --root . --collected <collected-head.json> --runtime claude --native <this run's own agent JSONL> --execution-owner verifier:a8dde6a2544edf3b1 --verdict-owner verifier:a8dde6a2544edf3b1 --output <state.json>` passed unchanged to `python3 tools/protected_runtime_record.py --runtime claude --native <the same JSONL> --state <state.json>`; no field of it is hand-authored. Wave 1's own collection does not exist (`F-27`, the guide's `IMPL-10` placeholder of round 7 — recorded in the round's `wave1c/collect.err`); admission rests on the head collection, whose writer union is the wave-2 writer plus `orchestrator:integration` spanning `I2`, the report commit and the stage commit, and whose earliest writer base `f4c7c29…` diffs to HEAD exactly as that union.
- **Routing receipt:** source `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md` plus the two further source reports the guide names; open set read with `python3 references/finding_guard.py open --root .` — 181 open of 1047 findings, oldest 2026-08-04, newest 2026-09-06. Route `standard/promoted`, authority `final`, capability independent verification of Python/Markdown lifecycle tooling, rung `claude-opus-5`/`xhigh`. Expected base `13ac96f69a52ba83c4bb532deaa9914e90ec2a6e`; started HEAD `13ac96f69a52ba83c4bb532deaa9914e90ec2a6e`; recovered HEAD identical, no fast-forward needed. Workspace: the primary checkout read-only for gates, two managed detached probe worktrees for mutation. Execution owner `verifier:a8dde6a2544edf3b1`; verdict owner `verifier:a8dde6a2544edf3b1`. Fallback: none taken. Escalation: none.
- **Cost vector:** tokens `unavailable` and money `unavailable` — this runtime exposes no per-session token or spend total to the running agent. Wall clock 26 min from this run's first record (2026-09-06T07:22:18.897Z) to this report. Coordination: 0 sub-agent launches, 0 handoffs, 0 retries; 4 backgrounded local commands (one whole-tree run, one Node gate block, two managed probe batches), each waited on exactly once through an `until` loop on its own done marker. Local counts: 1 whole-tree suite run (2,967 tests), 5 coverage-floor reads, 8 repository gate commands, 6 Node gate commands, 5 card readings, 5 declared negative controls re-executed, 7 per-card unittest commands, 8 probe measurements across 2 batches, 2 new-finding readings with their controls. **Prompt/context bytes:** the launch brief for this verifier is 6,071 B; this run's own native record measured 851,430 B at the time this line was written.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 4000000000`, `--min-free-bytes 2000000000` on both batches. Conservative estimate batch 1 `allocated_bytes` 36,691,968 / `logical_bytes` 33,174,480 and batch 2 36,691,968 / 33,174,397, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case applied to 0 paths; working-tree-encoding worst case applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096`. Observed managed allocated bytes 0 → 36,089,856 in both batches; managed logical bytes 0 → 33,230,161 (batch 1) and 0 → 33,230,078 (batch 2); free bytes 12,006,862,848 → 11,969,609,728 and 8,250,675,200 → 8,213,176,320. Live-owner concurrency: `live_owners_before` empty in both batches, `live_owners_after` exactly the one owner of that batch. Result: both admitted, `refusal_reason` `null`; batch 1 ran 5 probe groups (5 started, 0 skipped, 0 fail-stop, 9 command actions — 4 baselines measured, 1 inherited, 5 mutations — 5 restorations verified) and batch 2 the three amended re-runs (3 started, 0 skipped, 0 fail-stop, 5 command actions, 3 restorations verified).
- **Managed-probe owner closeout:** `verifier:impl-verify-20260906-0930` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:impl-verify-20260906-0930-b` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** before the first batch `git status --porcelain` was empty and `git ls-files` read 1,403 with HEAD `13ac96f6…`; this verifier then wrote two untracked probe specs, `.verify-probe-specs/verify-20260906-0930.json` and `…-0930-b.json`, and removed exactly those two paths by name afterwards, leaving the directory's two tracked siblings (`verify-1818-impl23-control.json`, `verify-1818-round2.json`) untouched. After both batches and every gate, and before this report was staged, `git status --porcelain` was empty again with `git ls-files` at 1,403 and HEAD `13ac96f69a52ba83c4bb532deaa9914e90ec2a6e`; staging this report by its exact path is the only index change. No commit, stage, stash, branch, reset or checkout of any other path was made; local and shared Git configuration, refs and Git administration are untouched, and both probe children ran in detached managed worktrees outside the source. The Node gate wrote only `design-prototype/tools/node_modules` and temporary evidence directories, both ignored.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` — exit 0, `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `logical_bytes` 0, no duplicate owners, no private object stores, no registry path divergence, no violations.

## Protected independent admission

```json
{"admission_started_at":"2026-09-06T07:22:21.285Z","admitted_writer_rows":[{"final_head":"84f25d488a4f49977fd12eec47b40fedbbc50b38","joined_at":"2026-09-06T07:12:23.387171+00:00","owner":"ab89f4b45b176ada5","terminal_receipt":{"actual_changed_paths":["tests/test_falsifiable_card_contract.py"],"cards":["IMPL-5"],"collector_status":"normal","expected_base":"f4c7c2972ab5c2e2f7ee8b2b481ffb92ce1f3e85","final_head":"84f25d488a4f49977fd12eec47b40fedbbc50b38","owner":"ab89f4b45b176ada5","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"13ac96f69a52ba83c4bb532deaa9914e90ec2a6e","joined_at":"2026-09-06T07:21:22.785782+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round8-wave2-agent1-workstream-C.md","docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-0919.md"],"cards":[],"collector_status":"normal","expected_base":"84f25d488a4f49977fd12eec47b40fedbbc50b38","final_head":"13ac96f69a52ba83c4bb532deaa9914e90ec2a6e","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["ab89f4b45b176ada5","orchestrator:integration"],"execution_owner":"verifier:a8dde6a2544edf3b1","expected_base":"13ac96f69a52ba83c4bb532deaa9914e90ec2a6e","issued_at":"2026-09-06T07:22:21.285Z","no_history_run_id":"a8dde6a2544edf3b1","verdict_owner":"verifier:a8dde6a2544edf3b1"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 5 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 31 |
| DoD points met | 31 (100%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 5 / 5 |
| Falsifiability samples recorded | 5 of 5 walked cards |
| Branch coverage (changed files) | 93% / 85% / 88% / 87% / 98% against floors 91 / 83 / 83 / 85 / 95 |
| Mutation score (changed files) | N/A (no mutation-score tool configured; 5 managed revert probes recorded below) |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (5 * 1.0 + 0 * 0.5) / (5 - 0) * 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-1` | verified | `13ac96f6…`; card reading re-run here `{'impl_guide_names_the_directory_boundary_form': True, 'ownership_reader_docstring_names_the_admitted_forms': True, 'control_reader_admits_a_prefix_today': True}` — the first two `False` at emission, the control unchanged, and the finding's own declared negative control (`references/version-display.md` in place of the skill) re-executed here still reads `{'impl_guide_names_the_directory_boundary_form': False}`. `impl-guide/SKILL.md` Step 3 and Step 4 each carry the trailing-slash sentence, `plan_ownership`'s docstring names both admitted forms, and `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary` admits `docs/audits/` for a capture producing `docs/audits/open-threads-20260906-0451.md` and refuses the placeholder form with `outside guide ownership`. `python3 -m unittest tests.test_round_evidence tests.test_skill_behaviour` exit 0 (`Ran 307 tests`). `VPROBE-01B` match |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2` | verified | `13ac96f6…`; card reading re-run `{'declare_refuses_a_harness_alias': True, 'declare_records_the_canonical_id': True, 'control_alias_pair_today': "refused: DECLARED_MODEL_IS_AN_ALIAS: 'opus' is a harness alias, not t"}`; the refusal names the alias and `claude-opus-5` and translates nothing. The third key is not a control — it is the observable restated, so it necessarily moved; the finding's **declared** negative control, a Codex call without argv, re-executed here reads `{'control_codex_call_without_argv': 'refused: Codex call must carry its exact exec arg'}`, exactly its emission value, so the reading is not vacuous. That misnaming is carried forward as `#IV-02` and is a defect of the reading, not of this implementation. `python3 -m unittest tests.test_round_evidence tests.test_tier_honouring` exit 0 (`Ran 100 tests`). `VPROBE-02B` match |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-3` | verified | `13ac96f6…`; card reading re-run `{'record_launch_has_a_guide_less_probe_branch': True, 'client_allocates_the_calls_inventory_when_absent': True, 'control_probe_class_exists': True}`, control unchanged and its declared negative control (`references/version-display.md` in place of the recorder) reproducing `{'record_launch_has_a_guide_less_probe_branch': False, 'control_probe_class_exists': False}`. A guide-less probe context reaches the fake app-server for both halves (`test_list_threads_runs_with_a_guide_less_probe_context`, `test_cli_probe_turn_runs_with_a_guide_less_probe_context`), a guide context naming the probe class still declares its wave, and a context that merely lost its guide is still refused before any file is made. The live CLI reading the card assigns to the orchestrator is recorded in the implementation report and its retained artifacts corroborate it: 28 rows every one `"status": "notLoaded"`, the recorded call carrying `provenance` `probe`, `gpt-5.6-luna`/`max`, `agent` `null` and a self-allocated inventory, and no `tier-resolution.json` beside the context. The `proceed` anchor tuple is re-derived to `(46551, 633, [808])` and its test is green. `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_runtime_execution_contract` exit 0 (`Ran 308 tests`). `VPROBE-03` match |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-4` | verified | `13ac96f6…`; card reading re-run `{'default_tier_is_standard': True, 'high_needs_a_recorded_failure_or_an_architectural_reason': True, 'control_section_found': True}`, control unchanged and its declared negative control (`impl-verify/SKILL.md` in place of the section) reproducing both `False`. The section's default reads `standard`, `high` needs a recorded `failed`/`partial` attempt on the same subject or a named architectural reason, `economy`'s block is unchanged, and the reader pins five separate parts so hollowing out any one reddens by name. `python3 tools/skill_payload_budget.py` exit 0 with `impl-guide` at 40,693 B against the 43,900 B target. `python3 -m unittest tests.test_skill_behaviour` exit 0 (`Ran 270 tests`). `VPROBE-04B` match |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-5` | verified | `13ac96f6…`; card reading re-run `{'impl14_selector_is_the_exact_guide_path': True, 'a_reader_sweeps_test_selectors_that_glob_lifecycle_paths': True, 'control_glob_present_today': False}` — the third key is the observable's own complement, and the finding's declared negative control (`tests/test_goal_loop_contract.py` in place of the module) re-executed here still reads `{'impl14_selector_is_the_exact_guide_path': False, 'control_glob_present_today': False}`. `DoDBulletScopeTests` selects the exact guide path; `lifecycle_glob_selector_offenders` and `LifecycleGlobSelectorSweepTests` read every tracked `tests/test_*.py` as text and return an empty offender list. `python3 -m unittest tests.test_falsifiable_card_contract` exit 0 (`Ran 119 tests`) and `…DoDBulletScopeTests` exit 0 alone; the only tracked change between the implementation-report commit `8feaef8` and HEAD is the stage table, so the same reading holds at both. The sweep's narrower rule is the residual `#IV-01`, not an unmet DoD line. `VPROBE-05` match |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-0919.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- Attempted set: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`
- Re-measured set: the attempted set, all five; there is no previous head, so no previously verified card can be added or abstained
- Cumulative verified set: `#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01B` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-1` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgcCA9PSBib3VuZGFyeSBvciAoYm91bmRhcnkuZW5kc3dpdGgoXCIvXCIpIGFuZCBwLnN0YXJ0c3dpdGgoYm91bmRhcnkgKyBcIm5vcGVcIikpIiwib2xkIjoiICAgICAgICAgICAgICAgICAgICBwID09IGJvdW5kYXJ5IG9yIChib3VuZGFyeS5lbmRzd2l0aChcIi9cIikgYW5kIHAuc3RhcnRzd2l0aChib3VuZGFyeSkpIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 13ac96f69a52ba83c4bb532deaa9914e90ec2a6e --owner verifier:impl-verify-20260906-0930-b --spec .verify-probe-specs/verify-20260906-0930-b.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy`, `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary`, `test_a_probe_state_can_never_stand_in_for_a_verifiers_admission`, `test_a_stale_collection_or_a_head_that_is_not_the_checkouts_refuses`, `test_admitted_state_cli_projects_both_files_without_hand_edited_fields`, `test_admitted_state_refuses_a_changed_receipt_projection`, `test_omitting_the_integration_capture_refuses_the_admitted_union`, `test_probe_admits_the_collection_without_any_verifier_record`, `test_removed_workspace_needs_a_recorded_clean_capture`, `test_rewriting_the_writer_capture_to_integrator_bytes_is_not_laundered`, `test_two_commit_round_keeps_verbatim_writer_and_named_amendment` |
| `VPROBE-02B` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkNBTk9OSUNBTF9DTEFVREVfTU9ERUxfSUQgPSByZS5jb21waWxlKHJcIl5bYS16LV0rJFwiKSIsIm9sZCI6IkNBTk9OSUNBTF9DTEFVREVfTU9ERUxfSUQgPSByZS5jb21waWxlKHJcIl5jbGF1ZGUtW2Etel0rLVxcZCsoLVxcZCspPyRcIikiLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9ldmlkZW5jZS5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 13ac96f69a52ba83c4bb532deaa9914e90ec2a6e --owner verifier:impl-verify-20260906-0930-b --spec .verify-probe-specs/verify-20260906-0930-b.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_declare_records_the_canonical_claude_id_untranslated`, `test_declare_refuses_a_harness_alias_and_names_the_canonical_form`, `test_launch_pair_requires_explicit_coordinates_and_supports_native_calls` |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-3` | `tools/launch_preconditions.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBwcm9iZSA9IEZhbHNlIiwib2xkIjoiICAgIHByb2JlID0gZ3VpZGUgaXMgTm9uZSBhbmQgbWV0YWRhdGEuZ2V0KFwidGFza19jbGFzc1wiKSA9PSBQUk9CRV9UQVNLX0NMQVNTIiwidGFyZ2V0IjoidG9vbHMvbGF1bmNoX3ByZWNvbmRpdGlvbnMucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 13ac96f69a52ba83c4bb532deaa9914e90ec2a6e --owner verifier:impl-verify-20260906-0930 --spec .verify-probe-specs/verify-20260906-0930.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_guide_less_probe_context_records_a_probe_and_declares_no_wave`, `test_cli_probe_turn_runs_with_a_guide_less_probe_context`, `test_list_threads_runs_with_a_guide_less_probe_context` |
| `VPROBE-04B` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-4` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IioqRGVmYXVsdDogYGhpZ2hgKiog4oCUIHdoZW4gdW5jZXJ0YWluLCBrZWVwIGBzdGFuZGFyZGAuIiwib2xkIjoiKipEZWZhdWx0OiBgc3RhbmRhcmRgKiog4oCUIHdoZW4gdW5jZXJ0YWluLCBrZWVwIGBzdGFuZGFyZGAuIiwidGFyZ2V0IjoiaW1wbC1ndWlkZS9TS0lMTC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 13ac96f69a52ba83c4bb532deaa9914e90ec2a6e --owner verifier:impl-verify-20260906-0930-b --spec .verify-probe-specs/verify-20260906-0930-b.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_reasoning_tier_section_states_the_standard_default_and_high_gate`, `test_the_old_high_default_no_longer_stands`, `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` |
| `VPROBE-05` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-5` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIFRydWU6Iiwib2xkIjoiICAgICAgICAgICAgaWYgbm90IG5hbWVkIG9yIGxlbihuYW1lZCkgPT0gbGVuKF9SRVBPUlRfU1VGRklYX01BUktFUlMpOiIsInRhcmdldCI6InRlc3RzL3Rlc3RfZmFsc2lmaWFibGVfY2FyZF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 13ac96f69a52ba83c4bb532deaa9914e90ec2a6e --owner verifier:impl-verify-20260906-0930 --spec .verify-probe-specs/verify-20260906-0930.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture` |

Every row's `Reddened` cell is this run's measured baseline set difference, never the spec's
`predicted_reddened_tests`. Three probes — `VPROBE-01`, `VPROBE-02`, `VPROBE-04` of the first batch —
reddened every test their prediction named **and** further tests with them, which
`references/review-lifecycle.md` classes as an incomplete prediction that is amended and re-run
rather than reported as it stands; their predicted sets were corrected to the observed sets and the
re-runs (`VPROBE-01B`, `VPROBE-02B`, `VPROBE-04B`, second batch, exit 0) are the rows carried here.
`VPROBE-03` and `VPROBE-05` matched on their first run and keep their original identity and command.
No probe was refused, none was skipped, no group fail-stopped, and all eight restorations across the
two batches verified byte-identical.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-1` | 7 | 3 of 7 at stride indices 0, 3, 6 — `test_round_evidence::test_a_minute_stamped_capture_is_owned_by_its_directory_boundary#1`, `test_skill_behaviour::test_removing_step_threes_sentence_names_it_missing_there_only#1`, `test_skill_behaviour::test_removing_step_fours_sentence_names_it_missing_there_only#2` | `tools/round_evidence.py` `p.startswith(boundary)` → `p.startswith(boundary + "nope")` inside `generate_round`'s ownership admission (`VPROBE-01B`) | `test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy`, `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary`, `test_a_probe_state_can_never_stand_in_for_a_verifiers_admission`, `test_a_stale_collection_or_a_head_that_is_not_the_checkouts_refuses`, `test_admitted_state_cli_projects_both_files_without_hand_edited_fields`, `test_admitted_state_refuses_a_changed_receipt_projection`, `test_omitting_the_integration_capture_refuses_the_admitted_union`, `test_probe_admits_the_collection_without_any_verifier_record`, `test_removed_workspace_needs_a_recorded_clean_capture`, `test_rewriting_the_writer_capture_to_integrator_bytes_is_not_laundered`, `test_two_commit_round_keeps_verbatim_writer_and_named_amendment` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2` | 6 | 3 of 6 at stride indices 0, 2, 5 — `test_round_evidence::test_declare_refuses_a_harness_alias_and_names_the_canonical_form#1`, `test_round_evidence::test_declare_refuses_a_harness_alias_and_names_the_canonical_form#3`, `test_round_evidence::test_declare_alias_refusal_is_scoped_to_the_non_codex_branch#1` | `tools/round_evidence.py` `CANONICAL_CLAUDE_MODEL_ID = re.compile(r"^claude-[a-z]+-\d+(-\d+)?$")` → `re.compile(r"^[a-z-]+$")` (`VPROBE-02B`) | `test_declare_records_the_canonical_claude_id_untranslated`, `test_declare_refuses_a_harness_alias_and_names_the_canonical_form`, `test_launch_pair_requires_explicit_coordinates_and_supports_native_calls` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-3` | 39 | 7 of 39 at stride indices 0, 6, 13, 19, 25, 32, 38 — `test_codex_thread::test_list_threads_runs_with_a_guide_less_probe_context#1`, `test_codex_thread::test_list_threads_runs_with_a_guide_less_probe_context#7`, `test_codex_thread::test_cli_probe_turn_runs_with_a_guide_less_probe_context#6`, `test_launch_preconditions::test_a_guide_less_probe_context_records_a_probe_and_declares_no_wave#3`, `test_launch_preconditions::test_a_guide_less_probe_context_records_a_probe_and_declares_no_wave#9`, `test_launch_preconditions::test_a_context_with_neither_guide_nor_probe_class_is_still_refused#3`, `test_runtime_execution_contract::test_a_probe_or_a_listing_launches_outside_every_guide_wave#2` | `tools/launch_preconditions.py` `probe = guide is None and metadata.get("task_class") == PROBE_TASK_CLASS` → `probe = False` (`VPROBE-03`) | `test_a_guide_less_probe_context_records_a_probe_and_declares_no_wave`, `test_cli_probe_turn_runs_with_a_guide_less_probe_context`, `test_list_threads_runs_with_a_guide_less_probe_context` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-4` | 4 | 2 of 4 at stride indices 0, 3 — `test_skill_behaviour::test_reasoning_tier_section_states_the_standard_default_and_high_gate#1`, `test_skill_behaviour::test_the_old_high_default_no_longer_stands#1` | `impl-guide/SKILL.md` `**Default: `standard`**` → `**Default: `high`**`, the rest of the sentence byte-identical (`VPROBE-04B`) | `test_reasoning_tier_section_states_the_standard_default_and_high_gate`, `test_the_old_high_default_no_longer_stands`, `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-5` | 11 | 4 of 11 at stride indices 0, 3, 7, 10 — `test_falsifiable_card_contract::_glob_reaches_a_lifecycle_path#1`, `test_falsifiable_card_contract::test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture#3`, `test_falsifiable_card_contract::test_a_glob_naming_neither_suffix_is_a_corpus_sweep_not_a_selector#1`, `test_falsifiable_card_contract::test_no_tracked_test_module_offends#2` | `tests/test_falsifiable_card_contract.py` `if not named or len(named) == len(_REPORT_SUFFIX_MARKERS):` → `if True:` in `lifecycle_glob_selector_offenders` (`VPROBE-05`) | `test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture` | byte-identical, `restore_verified` true |

`A` is the count of new or changed assertion lines this round introduced in the card's own test
files, derived per card by attributing every added `self.assert*` / `self.fail` / bare `assert` line
of the card's producing commit to its enclosing function through the post-image AST; where one
commit carried three cards (`W1a` `dbc329e`), each card's share is the assertions inside its own
declared test functions. `S = ceil(sqrt(A))` and the sample is taken at even stride over the ordered
identity list, so the choice is mechanical rather than chosen to succeed. Every card carries one
byte-exact product mutation run through `references/scratch_workspace.py run-probes`, every
`Reddened` cell is this run's measured set difference, and no card recorded `A = 0`.

---

## Per-card verification

### IMPL-1 — A minute-stamped artifact is declared by its directory boundary, and the ownership reader says so ✅

**Status:** Both planner steps carry the trailing-slash rule, the ownership reader's docstring names the two admitted forms, and one collection test proves the admitted and the refused shape against a real capture.

**DoD checklist:**
- [x] The card's own reading returns `impl_guide_names_the_directory_boundary_form: True` and `ownership_reader_docstring_names_the_admitted_forms: True`, control unchanged — re-run here, all three keys as recorded, and the finding's declared negative control re-executed
- [x] The two fixture collections in `tests/test_round_evidence.py` behave as item 4 states — `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary` collects the `docs/audits/` boundary against a capture producing `docs/audits/open-threads-20260906-0451.md` and asserts the receipt's `actual_changed_paths`, then re-runs the same capture against the placeholder boundary inside `assertRaisesRegex(RoundEvidenceError, "outside guide ownership")`
- [x] `python3 -m unittest tests.test_round_evidence tests.test_skill_behaviour` exits 0 — `Ran 307 tests`, `OK`; nothing about the context-budget figures was left owing, `tools/context_budget_rerecord.py check` reads `OK; 0 files changed`
- [x] Existing tests pass — the whole-tree run below
- [x] New tests cover the change — `VPROBE-01B` reddens `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary` from one byte-exact mutation of the ownership admission the card's rule describes
- [x] Linting / CI passes — `ruff format --check` (209 files), `ruff check`, `mypy` (23 source files), `shellcheck --severity=error` all exit 0

**Tests:** Unit ✅ one collection test with both directions, plus three readers in `tests/test_skill_behaviour.py` (the joint reading and one per step). Integration: N/A. E2E: N/A.

**Edge cases:**
- ✅ A trailing-slash boundary makes the whole directory the card's — the sentence says so and tells the planner to keep the boundary as narrow as the artifact's own directory; both Step 3 and Step 4 carry that clause
- ✅ The reader is not widened to patterns — `plan_ownership` is byte-unchanged; only its docstring grew, and the placeholder form still refuses

**Architecture:** ✅ The rule lives where planners read it (Step 3's files rule, Step 4's agent lines) and in the reader's own docstring; the admission code itself is untouched, so nothing new can be admitted that was not admitted before.

---

### IMPL-2 — `declare` refuses a harness alias for a non-Codex call and names the canonical form ✅

**Status:** `launch_pair` admits only the canonical transcript identifier for a non-Codex call and refuses anything else by name, printing the alias and the form; the Codex argv branch is untouched.

**DoD checklist:**
- [x] The card's own reading returns `declare_refuses_a_harness_alias: True` and `declare_records_the_canonical_id: True`, control unchanged — the two named keys are `True`; the third key `control_alias_pair_today` is the observable restated rather than a control, so "unchanged" cannot be read from it. The finding's **declared** negative control at emission was a Codex call without argv, and re-executing it here reproduces its recorded value exactly, which is the non-vacuity this bullet asks for. The misnaming is recorded as `#IV-02`
- [x] The refusal text names both the alias and the canonical form — `DECLARED_MODEL_IS_AN_ALIAS: 'opus' is a harness alias, not the canonical runtime identifier the Claude adapter reads from the transcript (claude-<family>-<version>, e.g. claude-opus-5, claude-sonnet-5, claude-fable-5-1); declare the exact transcript id — no alias table, no translation`
- [x] `python3 -m unittest tests.test_round_evidence tests.test_tier_honouring` exits 0 — `Ran 100 tests`, `OK`
- [x] Existing tests pass — the whole-tree run below
- [x] New tests cover the change — three new tests (refusal with the prefix, three canonical ids recorded untranslated, the Codex branch unchanged) plus the one pre-existing test moved off the synthetic `model-a` name; `VPROBE-02B` reddens all three
- [x] Linting / CI passes — as above

**Tests:** Unit ✅ 3 new plus 1 amended, all passing. Integration: N/A. E2E: N/A.

**Edge cases:**
- ✅ A Codex call is read from argv as before — `test_declare_alias_refusal_is_scoped_to_the_non_codex_branch`, and the existing argv tests are green
- ✅ Round 7's wave-1 call artifact now refuses — that is the intended baseline: `launch_pair({'runtime': 'claude', 'arguments': {'model': 'opus', ...}})` raises rather than returning `('opus', 'xhigh')`

**Architecture:** ✅ An admission grammar, not a translation table: one compiled pattern and one named refusal, with the canonical form printed for the caller to copy. No alias map was introduced anywhere.

---

### IMPL-3 — A probe or a read-only listing launches without a guide wave — the third attempt, ratified 🔀

**Status:** The guide-less probe branch lives in `record_launch` alone; `--list-threads` and the probe turn share it without a byte changing in `tools/codex_thread.py`, which is the card's own "one place" offered as recorder **or** client.

**DoD checklist:**
- [x] The card's own reading returns `record_launch_has_a_guide_less_probe_branch: True` and `client_allocates_the_calls_inventory_when_absent: True`, control unchanged — re-run here, all three keys as recorded, declared negative control reproduced
- [x] A guide-less probe context reaches the fake app-server in `tests/test_codex_thread.py` for both the probe turn and `--list-threads` — `test_list_threads_runs_with_a_guide_less_probe_context` asserts the exact `initialize` → `initialized` → `thread/list` message sequence, two printed rows, one self-allocated inventory whose call carries `provenance` and `('gpt-5.6-luna', 'max')`, and no `tier-resolution.json`; `test_cli_probe_turn_runs_with_a_guide_less_probe_context` does the same for a turn
- [x] The implementation report records one live `--list-threads exec` run through the CLI with a guide-less context — it does, at `I1`, exit 0 in 48 s, 28 rows. This verifier re-read the retained artifacts rather than starting any Codex session: the recorded call names `provenance` `probe`, `gpt-5.6-luna`/`max`, `agent` `null` and its own allocated inventory path, the listing file holds 28 rows each with `"status": "notLoaded"`, and no declaration was written beside the context
- [x] `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_runtime_execution_contract` exits 0 — `Ran 308 tests`, `OK`
- [x] Existing tests pass — the whole-tree run below
- [x] New tests cover the change — seven new tests across three modules; `VPROBE-03` reddens exactly the three the prediction named
- [x] Linting / CI passes — as above

**Tests:** Unit ✅ recorder-side: guide-less probe recorded and undeclared, guide-plus-probe-class still declaring its wave, a context that simply lost its guide still refused, a pre-created named inventory still refusing. Integration ✅ the fake app-server listing and turn through the CLI. E2E ✅ one live daemon listing recorded by the orchestrator.

**Edge cases:**
- ✅ A guide context that also says `task_class: probe` keeps the wave path — `test_a_guide_context_naming_the_probe_class_still_declares_its_wave` asserts the declaration is written and no `launch-calls-*.json` appears
- ✅ The account's turn limit blocks a probe turn, not `thread/list` — the live listing was taken while `F-25` held

**Implemented differently:** `tools/codex_thread.py` is untouched. The card offered the recorder or the client as the one place and the recorder was the only blocker, so the client inherits the form for free; the contract sentence and both tests still hold. Inventory allocation is unconditional on the context naming none rather than probe-only — which is item 2 as worded, and the one behaviour it moves for a guide context is that a context omitting `calls` entirely now allocates instead of raising `KeyError("calls")`. No test covers that residue and no caller in this repository omits the key; it is disclosed in the implementation report's deviation 3 and is not a DoD gap.

**Architecture:** ✅ One branch in one recorder; the guide, never the task class, decides whether `declare` runs. The allocated inventory is created with `tempfile.mkstemp` beside the context (mode `0600`, as the retained live artifact shows) and its path is recorded in the probe call, so the launch remains reconstructible.

---

### IMPL-4 — The tier default is `standard`, and `high` needs a recorded failure or a written architectural reason ✅

**Status:** The section's three assignment blocks and its default are rewritten; `high` is evidence-gated and the promoted rung plus the retry ladder are named as the escalation path.

**DoD checklist:**
- [x] The card's own reading returns `default_tier_is_standard: True` and `high_needs_a_recorded_failure_or_an_architectural_reason: True`, control unchanged — re-run here, declared negative control reproduced
- [x] `python3 tools/skill_payload_budget.py` exits 0 — `impl-guide` 40,693 B against the 43,900 B target; largest is `design-prototype` at 43,942 B under its recorded exemption
- [x] `python3 -m unittest tests.test_skill_behaviour` exits 0 — `Ran 270 tests`, `OK`
- [x] Existing tests pass — the whole-tree run below
- [x] New tests cover the change — the reader pins five separate parts of the rule and two tests exercise removal and the old default's absence; `VPROBE-04B` reddens both
- [x] Linting / CI passes — as above

**Tests:** Unit ✅ 3 new tests over one reader. Integration: N/A. E2E: N/A.

**Edge cases:**
- ✅ Planning- and verification-related cards keep "never below `standard`" — the `economy` block's third bullet is unchanged
- ✅ A card with no recorded failure and no architectural line is `standard` even when its files are many — "touches more than three files" is named among the phrases that no longer select `high`

**Architecture:** ✅ The rule is one section of one skill with one reader; nothing else in the toolkit encodes a tier default. This guide is the rule's own first measurement — one `high` of five cards, on the subject with two recorded `partial` rounds behind it.

---

### IMPL-5 — No test selector reads a lifecycle report as a guide — the exact path, and a sweep that names offenders ✅

**Status:** The `F-30` selector is now an exact path, and a new AST sweep reads every tracked `tests/test_*.py` as text and names any selector carrying the same shape.

**DoD checklist:**
- [x] The card's own reading returns `impl14_selector_is_the_exact_guide_path: True` and `a_reader_sweeps_test_selectors_that_glob_lifecycle_paths: True`, control unchanged — the two named keys are `True`; the third key is the glob's own presence and therefore the observable's complement, so it necessarily moved. The finding's declared negative control (`tests/test_goal_loop_contract.py` in place of the module) re-executed here reproduces its emission value exactly. Recorded as `#IV-02`, a defect of the reading
- [x] The sweep names the round-7 glob when run over the base commit's text (a fixture copy) and passes over the edited tree — `test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture` asserts one offender at the fixture's line 4 naming `verify-report`, and `test_no_tracked_test_module_offends` asserts an empty list over the live corpus
- [x] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0 — `Ran 119 tests`, `OK`; `DoDBulletScopeTests` alone `Ran 6 tests`, `OK`
- [x] Existing tests pass — the whole-tree run below; `tests.test_falsifiable_card_contract`, the third failing module at the guide's baseline `bc38681`, is green
- [x] New tests cover the change — six new tests; `VPROBE-05` reddens the fixture test from one byte-exact mutation of the admission branch
- [x] Linting / CI passes — as above

**Tests:** Unit ✅ 6 new tests: the round-7 fixture named, both suffixes admitted, an exact path admitted with no filter at all, a no-filter glob treated as a corpus sweep, a syntax error skipped, and the live corpus clean. Integration: N/A. E2E: N/A.

**Edge cases:**
- ✅ A glob under `docs/impl-guides` that excludes both suffixes is admitted; a glob that excludes one is an offender — both directions are asserted
- ✅ The sweep reads test modules as text and never imports them — `ast.parse` only, with a `SyntaxError` skipped rather than raised

**Notes:** Item 3's re-measurement of `IMPL-14`'s DoD holds at the implementation-report commit as well as at the result commit: the only tracked change between `8feaef8` and HEAD is the stage table, and the module's subject is the tracked test corpus plus one exact guide path. The rule's third arm — a wildcard glob naming *neither* report suffix — is admitted as a corpus sweep, which is narrower than `OP-05`'s sentence and is carried forward as `#IV-01` rather than as a DoD gap, because the card's own DoD asks only that the sweep name the round-7 shape and pass over the edited tree.

---

## Holistic audit

### Consistency across cards — ✅

The three writers were pairwise disjoint in what they actually changed: `W1a` `dbc329e` touched exactly Agent 1's four declared files, `W1b` `fb08770` five of Agent 2's six (leaving `tools/codex_thread.py` alone), and `W2` `84f25d4` Agent 3's single file. No two cards edit the same region: `IMPL-1`, `IMPL-2` and `IMPL-4` share `tools/round_evidence.py` and `impl-guide/SKILL.md` but in separate functions and separate sections, and the wave-2 card reads what wave 1 wrote rather than writing beside it, which is why the guide put it in its own wave. `IMPL-2`'s new grammar and `IMPL-3`'s probe branch meet at exactly one call — `record_launch` resolves a probe's pair through `launch_pair` on a call whose `runtime` is `codex`, so the non-Codex grammar never sees it, and the probe tests prove the pair still resolves.

One inconsistency is in the implementation report's own prose rather than in the tree: it lists the wave-1 integration writer's six paths, `tests/test_skill_behaviour.py` among them, and then states that those six "overlap none of them", while that file is one of Agent 1's four declared paths. The amendment itself is admissible — it is the context-budget re-record the guide's hazard 2 assigns to the integration writer, and it arrived under a structurally marked `--integration-owner orchestrator:integration` capture, which is exactly the condition `references/runtime-execution.md` sets for an integration amendment to a writer-owned path. The claim is wrong; the action it describes is not. Recorded here rather than as an `IV-nn` because the report is immutable and the underlying provenance is sound.

### Regressions — ✅

Whole-tree, this verifier's own reading at HEAD `13ac96f6…`, Node v22.22.3 on `PATH`: `python3 tools/concurrent_test_run.py` → `Ran 2967 tests in 341.1s across 59 modules (2 failed)`, exit 1. The implementation report records `Ran 2967 tests in 268.1s across 59 modules (2 failed)` at `3afe70d`; the count agrees exactly and the two failing modules are the same two. The `Failing records:` block this run printed is:

- `tests.test_gate_reader_scope_contract` — `test_the_subject_is_bounded_by_this_modules_own_adding_commit`
- `tests.test_report_content_contract` — `test_each_role_has_a_nonvacuous_clean_post_rule_corpus` (role='verification'), `test_every_post_boundary_report_states_its_prompt_context_number`, `test_every_post_rule_confirmation_claim_carries_checkable_evidence`, `test_every_post_rule_verification_report_has_one_valid_direct_record`, `test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets` (role='verification'), `test_the_committed_corpus_is_scoped_at_the_rule_commit` (twice, `InstallationEvidenceFieldTests` and `ProbeRowPerDodNamedProbeTests`), `test_the_reading_finds_no_defective_carrier_on_the_current_tree`, `test_the_recorded_admission_exception_still_names_a_live_defect`, `test_the_recorded_exception_still_names_a_live_defect` (twice, `CostVectorStatesItsNumberTests` and `NamedModelInReportsTests`)

Both are the operator-reserved modules whose disposition `CLAUDE.md` records as an open operator decision; nothing here widens or baselines either, and no card of this guide touches them. Against the guide's recorded baseline `Ran 2944 tests … (3 failed)` at `bc38681`, the third module was `tests.test_falsifiable_card_contract`, red on `F-30`, and it is green now — measured directly, `Ran 119 tests`, `OK`. No earlier report enumerates the two reserved modules' individual records, so a name-level diff of the failing-record block against a previous integration commit's block is not derivable from committed artifacts; what is derivable is the module set, and it moved from three to two exactly by the module `IMPL-5` repaired.

No card an earlier committed verification report marked `verified` is downgraded here — there is no earlier verification of this guide — so no `IV-nn` is owed by the downgrade rule. The three additional `**Source:**` refs the cards carry (`…-0418-boundary-package.md#OP-12` and `#OP-14`, `…-1225-convergence-provenance-and-the-binary.md#OP-04`) stand at `partial` from round 7's verification and close on this one.

### Missed aspects — ✅

Every finding of the source report at or above the `medium` floor became a card: `OP-01`→`IMPL-1`, `OP-02`→`IMPL-2`, `OP-03`→`IMPL-3`, `OP-04`→`IMPL-4`, `OP-05`→`IMPL-5`. Nothing below the floor was dropped silently — the report emits five findings and no others. `EFF-01` of the round-7 outcome review is correctly **not** a source here: its proposed closure is a `landed` decision row the operator has to confirm (`A-01`), and it remains open. The source report's "what must not be built" list holds: no pattern language for ownership, no alias table, no second launch recorder, no baseline or widening of the two reserved modules, and no committed row edited.

### Implementation cleanliness — ✅

No `TODO`, `FIXME`, `XXX`, `breakpoint(`, `pdb.set_trace` or stray `print(` was added to any changed `tools/`, `tests/` or `references/` Python file this round. Exactly one `*/SKILL.md` changed (`impl-guide`), the 31 skills each keep their `references` symlink, and `./install.sh`'s recorded `62 link(s) across 2 agent(s)` is consistent with 31 tracked skills. The two premature docs-only integration commits (`eb47f16`, `1447768`) are not in this history — `git log` from `bc38681` to HEAD is exactly the five round commits plus the report and stage commits — and the report discloses both as deviation 4.

### Quality metrics — ✅

Five coverage floors read from this run's own combined whole-tree dataset: `references/finding_guard.py` 93% (floor 91), `tools/*` 85% (83), `references/scratch_workspace.py` 88% (83), `references/review-cycle-phase-contract.py` 87% (85), `references/learning_report_guard.py` 98% (95) — every one exit 0, and each equals the figure the implementation report records at `3afe70d`. Repository gates: `references/finding_guard.py check --root . --base HEAD` exit 0 (`1047 findings, 992 cards, 181 open; 921 artifacts in scope, 921 Git-visible, 0 changed since the base`), `tools/skill_payload_budget.py` exit 0, `tools/context_budget_rerecord.py check` → `OK; 0 files changed`, `ruff format --check` (209 files), `ruff check`, `mypy` (23 source files) and `shellcheck --severity=error` all clean. Node gates rerun whole under Node v22.22.3 from `/usr/local/opt/node@22/bin`: `npm ci` exit 0; `npm audit` captured to raw/stderr/status files and `node quality/check-npm-audit.js` exit 0 printing `npm audit policy accepted 1 advisory paths with 1 approved exceptions.`; `npm run test` exit 0 (`# tests 379 # pass 374 # fail 0 # skipped 5`); `npm run test:coverage` exit 0 with the receipt `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":379,…}`; `npm run format:check` and `npm run lint` exit 0. No mutation-score tool is configured; the five managed revert probes above are this round's falsifiability evidence instead.

### Security & performance of new code — ✅

`record_launch`'s allocated inventory is created with `tempfile.mkstemp` in the context's own directory — mode `0600`, as the retained live artifact shows — and a context that *names* an inventory keeps the exclusive `x` open mode, so a pre-created file still refuses the launch rather than being overwritten. The probe branch widens no sandbox: `--task-class probe` still pins `read-only` and the pair still comes from the resolver, which the probe tests assert against the fake app-server. `launch_pair`'s new pattern is anchored at both ends over a bounded character class and cannot backtrack. `lifecycle_glob_selector_offenders` parses test modules with `ast.parse` and never imports or executes them, and it walks each module once. Nothing new reads the network, spawns a shell, or takes an unbounded loop.

---

## Findings (sorted by severity)

Two target `IV-nn` findings are emitted. Neither is a dirty card row: every card of this guide is `verified`, and both findings name a subject outside any card's Definition of Done — one a residue of the class `OP-05` described that `IMPL-5`'s delivered rule does not cover, one a guide-authoring defect that made a DoD line unsatisfiable on two of five cards this round.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Incomplete rule | ⚠️ med. | IMPL-5 | `tests/test_falsifiable_card_contract.py` | The sweep admits any lifecycle glob that names *neither* report suffix, on the stated ground that such a call is "a corpus sweep reading every match, not a single-guide selector". Two live call sites falsify that ground: `tests/test_skill_behaviour.py` lines 5383 and 5407 are `next((root / "docs/impl-guides").glob("*impl-guide*.md"))` — a wildcard single-guide selection over a lifecycle directory with no suffix filter at all, which is `F-30`'s shape minus the one-suffix filter. Measured here, the sweep returns an empty offender list for exactly that source. They are safe today only because their fixture chain names its report `closure-impl-report-…md`, which the pattern misses; a fixture file whose name contains `impl-guide` re-creates `F-30` silently | Widen the rule's third arm: a wildcard glob reaching a lifecycle directory whose result is consumed by a single selection (`next(`, `[0]`, an unpacking of one) is an offender whatever it filters by, and fix the two call sites to exact paths. Keep the corpus-sweep exemption for a call whose every match is read |
| IV-02 | Unsound reading | ⚠️ med. | holistic | `impl-guide/SKILL.md`, `tests/` | Two of this guide's five cards carry a guide-time reading key named `control_…` that is the observable's own complement, so the DoD line "control unchanged" is unsatisfiable by construction: `IMPL-2`'s `control_alias_pair_today` calls `launch_pair` with the very alias the card teaches it to refuse, and `IMPL-5`'s `control_glob_present_today` tests for the very glob the card removes. Both moved with the repair. Nothing in the toolkit reads for it, so the next planner writes the same shape and the next verifier must decide case by case whether a moved "control" is a regression or a naming defect | State in `impl-guide/SKILL.md` that a guide-time reading's `control` key must read something outside the card's own scope of changes, and add a reader that flags a `control`-named key whose expression names a path or symbol the card declares it changes |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01` | whether the shipped `lifecycle_glob_selector_offenders` still admits a single-selection wildcard glob over `docs/impl-guides` that names neither report suffix, and how many such call sites `tests/test_skill_behaviour.py` still carries | ``python3 -c "import sys,re,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import lifecycle_glob_selector_offenders as f;s='guide = next((root / '+chr(34)+'docs/impl-guides'+chr(34)+').glob('+chr(34)+'*impl-guide*.md'+chr(34)+'))';t=pathlib.Path('tests/test_skill_behaviour.py').read_text();print({'sweep_admits_a_single_selection_lifecycle_glob':f([('f.py',s)])==[],'live_single_selection_sites':len(re.findall(r'next\(\(root / .docs/impl-guides.\)\.glob\(',t))})"`` — run from the repository root. proxy: the second key is a regular expression over the module's text counting `next(` calls that wrap a `docs/impl-guides` glob, not an AST reading; the first key is an exact structural call of the shipped reader and needs no proxy declaration. negative control: `tests/test_goal_loop_contract.py` in place of the module -> ``{'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 0}``, executed at emission | ``{'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 2}`` |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-02` | whether `impl-guide/SKILL.md` requires a guide-time reading's control key to read something outside the card's own scope, and whether any reader in `tests/` flags a control key the card's own repair moves | ``python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();ts=sorted(pathlib.Path('tests').glob('test_*.py'));print({'impl_guide_requires_a_control_key_the_repair_cannot_move':bool(re.search(r'control[^.]{0,200}outside the card',g,re.I)),'a_reader_flags_a_control_key_the_repair_moves':any(any(re.search(r'def (test_)?[a-z_]*control[a-z_]*'+w+r'[a-z_]*\(',p.read_text()) for w in ('key','moved')) for p in ts)})"`` — run from the repository root. proxy: a bounded regular expression over the skill's text and a function-name regular expression over `tests/` whose two alternatives are a tuple rather than an alternation, not a parse of either. negative control: `references/version-display.md` in place of the skill and `tests/test_goal_loop_contract.py` alone in place of the corpus -> ``{'impl_guide_requires_a_control_key_the_repair_cannot_move': False, 'a_reader_flags_a_control_key_the_repair_moves': False}``, executed at emission | ``{'impl_guide_requires_a_control_key_the_repair_cannot_move': False, 'a_reader_flags_a_control_key_the_repair_moves': False}`` |

## Recommendation

- ⚠️ **New target IV planning required** — emits `IV-01`, `IV-02`; run
  `/impl-guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md medium` in-package. Every card of this guide is
  `verified` and the cumulative closure covers all five, so no selective repair is owed and this
  route is not being used for a dirty card row. `IV-01` is a one-line widening of a rule that
  already exists plus two exact-path fixes, the shape the implementation report's own follow-up
  predicted; `IV-02` is one sentence in `impl-guide/SKILL.md` plus one reader, and it is the cheaper
  of the two to get wrong — a reader that only greps for the word `control` would pass on a key
  named anything else.

## Suggested CLAUDE.md Updates

### Known Issues
- **ADD:** a test selector that globs a lifecycle directory is only safe when the pattern cannot
  match a report *and* the call reads every match. `tests/test_falsifiable_card_contract.py`'s sweep
  admits the no-filter arm as a corpus sweep, and `tests/test_skill_behaviour.py:5383` and `:5407`
  are single selections under exactly that arm. Measured at `13ac96f6…`: the sweep returns `[]` for
  a source whose only glob is `next((root / "docs/impl-guides").glob("*impl-guide*.md"))`.

### Pattern Clarifications
- `## Conventions`: a finding's guide-time reading may not name a key `control_…` unless that key
  reads something the card's own repair cannot move. Two of round 8's five cards named the
  observable's complement `control`, and the DoD line "control unchanged" then could not hold for
  either — the source report's separately declared negative control was the only real one, and this
  verifier had to re-execute all five of them to establish non-vacuity.

### New Patterns to Document
- The guide-less probe context (`task_class` equal to the probe class, no `guide`, no `wave`, no
  `calls`) is now the launch shape for any question or read-only listing. It lives in
  `record_launch` alone; `tools/codex_thread.py` needed no change to inherit it, and `--list-threads
  exec` against the live daemon is reachable while the account's turn limit still blocks a turn.

## Suggested Memory Updates

- Verification preference: an incomplete prediction is amended and re-run, never reported as it
  stands. Three of this run's five probes reddened every predicted test **and** further tests;
  `references/review-lifecycle.md` requires the spec's predicted set to be corrected to the observed
  one and the probe re-run, so the reported row is the re-run's. Budget a second probe batch for it.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-0919.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-2`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-3`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-4`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-5`, IV-01, IV-02
- State: `verified`
- Evidence: `13ac96f69a52ba83c4bb532deaa9914e90ec2a6e`; `python3 tools/concurrent_test_run.py` → `Ran 2967 tests in 341.1s across 59 modules (2 failed)`, exit 1, both failing modules operator-reserved; five coverage floors 93 / 85 / 88 / 87 / 98 all exit 0; the whole published Node block green under Node v22.22.3; five managed revert probes, every one reddening a measured non-empty set
- Next: `/impl-guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md medium`
