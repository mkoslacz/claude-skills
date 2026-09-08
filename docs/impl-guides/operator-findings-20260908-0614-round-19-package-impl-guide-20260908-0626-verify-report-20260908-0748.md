*plumbrule v14.0.0*

# Implementation Verification Report — the round-19 package

**Delivery round:** 19 of 50
**Source:** `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md`, `none`

## Verification moment
- **Date:** 2026-09-08 07:48:25
- **Branch:** main
- **Commit:** `cc38c943104d9df048510d74e86a6d34556adf3b` — report: round 19 delivers 6 of 6 and gives the payload bound its room back
- **Impl guide:** docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md
- **Implementation report:** docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-6`
- **Source reports:** `docs/audits/operator-findings-20260908-0614-round-19-package.md`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`, `docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** verifier `independent verification` / `final`, tier `high`, start profile `default`, `claude-opus-5` / `xhigh`; the strongest implementing rung was Workstream A's `high` / `claude-opus-5` / `xhigh`, so the verifier rung is at least the final implementing rung and is never `economy` (`references/runtime-execution.md`).
- **Protected admission:** `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=cc38c943104d9df048510d74e86a6d34556adf3b`; `no_history_run_id=ad2fe2819688d4dec`; `execution_owner=verifier:ad2fe2819688d4dec`; `verdict_owner=verifier:ad2fe2819688d4dec`. Code-owned `issued_at` `2026-09-08T05:19:24.677Z` equals `admission_started_at`. Complete recomputed envelope — `task_class` independent verification; `route` Claude Code workflow subagent; `authority` protected verdict owner; `capability` accepted model and effort read from the launch record, not from a default; `reasoning_tier` high; `required_reasoning_tier` high (max of the `standard/promoted` floor and the final implementing rung); `start_profile` default; `workspace_mode` shared working directory, serialized — this verifier is the only global-gate runner on this checkout; `expected_base` `cc38c943104d9df048510d74e86a6d34556adf3b`; `started_head` `cc38c943104d9df048510d74e86a6d34556adf3b`; `recovered_head` `cc38c943104d9df048510d74e86a6d34556adf3b` (no recovery needed; started head equals expected base); `head` `cc38c943104d9df048510d74e86a6d34556adf3b`; `head_tree` `c091623919d3ccc83091c121d902ce736c42912c`; `index_tree` `c091623919d3ccc83091c121d902ce736c42912c`; `staged_paths` empty; `tracked_worktree_diff` empty; `untracked_paths` empty; `canonical_cwd` `/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir` `/Users/botmateusz/workspaces/claude/claude-skills/.git`; `no_history_run_id` `ad2fe2819688d4dec` (the fresh per-launch `agentId`, not the parent `sessionId` `85be2667-1d76-4647-8140-b1a71a5d8b88`); `no_history_semantic_inputs` the ordered guide and implementation-report paths of this package plus `references/untrusted-content.md` and the ban on implementation reasoning; `mechanical_launch_envelope` the Claude Code launch record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_cc63e687-508/agent-ad2fe2819688d4dec.jsonl`, whose first `assistant` record carries `message.model` `claude-opus-5` and top-level `effort` `xhigh` at `2026-09-08T05:19:24.677Z`; `writer_terminal_evidence` three `worker-terminal-receipt-v1` records, every one `complete` with `workspace_closeout` `clean`; `execution_owner` and `verdict_owner` both `verifier:ad2fe2819688d4dec`, disjoint from every writer owner; `fallback` none exercised; `escalation` none.
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md --wave 1 --capture <a1>/capture-writer.json --capture <a2>/capture-writer.json --capture <wave1c>/cap2.json --integration-path tests/test_skill_payload_budget.py --admitted-head cc38c943104d9df048510d74e86a6d34556adf3b` — exit 0 against admitted HEAD `cc38c943104d9df048510d74e86a6d34556adf3b`, re-run by this verifier from the round's own captures and byte-for-byte identical to the collection handed to admission. The same command without `--integration-path` exits 1 with `writer 'orchestrator:integration' changed outside guide ownership: ['tests/test_skill_payload_budget.py']`, so the declaration is load-bearing rather than decorative. `python3 tools/launch_preconditions.py --expected-base cc38c943104d9df048510d74e86a6d34556adf3b --admission-collection <wave1c>/collected2.json` exit 0. The published wave gate, re-derived here from that collection's own `manifest` and `terminal_records` plus `git diff --name-status --no-renames -z 26a9c53…cc38c94`, exits 0 and emits three canonical `worker-terminal-receipt-v1` records.
- **Routing receipt:** source — the guide's six cards and the three source reports named above; open set at admission 117 of 1145 (`finding_guard.py check`), the six subject refs all `not verified`. Route Claude Code workflow subagent, authority protected verdict owner, capability model/effort accepted by the launch call and read back from its record, rung `high`/`xhigh`. Expected base `cc38c943104d9df048510d74e86a6d34556adf3b`; started HEAD the same. Workspace: the primary checkout for read-only gates, one detached managed probe worktree per probe batch for every mutation. Execution owner and verdict owner both `verifier:ad2fe2819688d4dec` — a direct fresh protected verifier may execute. No fallback, no escalation.
- **Cost vector:** one verifier agent, no sub-launches; local counts — four managed probe batches (10 probe executions, 20 command actions, 11 measured baselines, 12 verified restorations), one whole-tree gate run, four per-card DoD unittest runs, five coverage floors, seven other gate commands. Prompt/context bytes: the two mandatory paths total 73,699 B (guide 57,720 B, implementation report 15,979 B); `impl-verify/SKILL.md` 36,438 B. Runtime token and spend totals are `unavailable` to this session; no coordination cost beyond the single launch.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 3221225472`, `--min-free-bytes 2147483648`, identical on all four batches. Conservative estimate 38,920,192 allocated / 35,472,228 logical bytes; method — `git ls-tree` blob sizes rounded to the 4,096-byte allocation unit plus directory and `.git` overhead, CRLF/`$Id$`/`working-tree-encoding` worst cases applied to 0 paths each, 0 declared checkout filters neutralized, sparse checkout disabled, 0 submodules. Batch 1 free bytes 11,131,625,472 before / 11,093,856,256 after; batch 2 11,128,709,120 before / 11,090,046,976 after. Live-owner concurrency 0 before each batch, 1 during, admitted every time; managed bytes 0 before the first batch and 0 after the last. No refusal of admission was exercised; one probe (`PROBE-07`) was refused by the runner after execution and is recorded in `## Probe results`.
- **Managed-probe owner closeout:** `verifier:round19-verify-20260908-0731`, `verifier:round19-verify-20260908-0745`, `verifier:round19-verify-20260908-0752` and `verifier:round19-verify-20260908-0759`, each `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** before the first probe and after the last — `git status --porcelain` 0 tracked changes (one untracked probe-spec file this verifier created and removed, named in `## Probe results`); tracked bytes 35,468,247 both times; `git write-tree` `c091623919d3ccc83091c121d902ce736c42912c` both times; 158 refs unchanged; 12 local config entries unchanged; 15 `.git` administration entries unchanged; HEAD `cc38c943104d9df048510d74e86a6d34556adf3b` both times. Host residue read at this commit: worktrees beyond the primary checkout **25**, `impl-save/*` tags **0**, `worktree-wf_*` branches **74**, uncommitted paths **0**.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` — exit 0, `allocated_bytes` 0, `logical_bytes` 0, `managed_path_count` 0, `managed_registered_count` 0, `violations` [], `private_object_stores` [], `duplicate_owners` [], `registry_path_divergence` [].

## Protected independent admission

```json
{"admission_started_at":"2026-09-08T05:19:24.677Z","admitted_writer_rows":[{"final_head":"eb8c0e471f3b0e70be21b3a39f812b62ca8572e1","joined_at":"2026-09-08T05:08:35.799689+00:00","owner":"ab9883161c8092a5c","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","references/impl-guide-areas-01-09.md","references/review-lifecycle.md","start-impl/SKILL.md","tests/test_report_content_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py","tools/round_close.py"],"cards":["IMPL-1","IMPL-2","IMPL-3"],"collector_status":"normal","expected_base":"26a9c53bc468bf323c61d9c944058caab411581d","final_head":"eb8c0e471f3b0e70be21b3a39f812b62ca8572e1","owner":"ab9883161c8092a5c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"d2256d89e6dfd8ccbabb9b25e7af674429eecde1","joined_at":"2026-09-08T05:08:36.642647+00:00","owner":"ad1458358c59daa6d","terminal_receipt":{"actual_changed_paths":["tests/test_skill_behaviour.py","tools/context_budget_rerecord.py"],"cards":["IMPL-4","IMPL-5","IMPL-6"],"collector_status":"normal","expected_base":"26a9c53bc468bf323c61d9c944058caab411581d","final_head":"d2256d89e6dfd8ccbabb9b25e7af674429eecde1","owner":"ad1458358c59daa6d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"cc38c943104d9df048510d74e86a6d34556adf3b","joined_at":"2026-09-08T05:19:16.612864+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_skill_behaviour.py","tests/test_skill_payload_budget.py"],"cards":[],"collector_status":"normal","expected_base":"b68f8e63ab712eccabc9ee5ab334a3b158fe4b27","final_head":"cc38c943104d9df048510d74e86a6d34556adf3b","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["ab9883161c8092a5c","ad1458358c59daa6d","orchestrator:integration"],"execution_owner":"verifier:ad2fe2819688d4dec","expected_base":"cc38c943104d9df048510d74e86a6d34556adf3b","issued_at":"2026-09-08T05:19:24.677Z","no_history_run_id":"ad2fe2819688d4dec","verdict_owner":"verifier:ad2fe2819688d4dec"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 6 |
| ✅ Implemented | 6 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 30 |
| DoD points met | 26 (87%) — 3 not applicable on record-only cards, 1 gap (`IV-03`) |
| Tests required | 6 |
| Tests existing | 6 (100%) |
| Tests passing | 6 / 6 |
| Falsifiability samples recorded | 6 of 6 walked cards |
| Branch coverage (changed files) | 93% over the three changed `tools/` modules; all five published floors exit 0 |
| Mutation score (changed files) | N/A — no mutation tooling configured; ten revert probes recorded instead |
| New findings (holistic audit) | 3 |

## Completion score: 100%

Calculate: (6 * 1.0 + 0 * 0.5) / (6 - 0) * 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1` | verified | Card reading re-run by this verifier at `cc38c943104d9df048510d74e86a6d34556adf3b`: `{'cells_never_closed': {'20260908-0327.md': ['IMPL-2', 'IMPL-3', 'IMPL-4', 'IMPL-9'], '20260908-0521.md': ['IMPL-2']}, 'cells_closed': {'20260908-0327.md': 3, '20260908-0521.md': 4}, 'reader_errors_naming_the_unclosed': 5, 'fixture_dateless_cell_closed': 1, 'fixture_same_cell_truncated': 1, 'mapping_check_runs_for_an_unclosed_cell': {'tests/test_report_content_contract.py': [False, True], 'tools/round_close.py': [True, False]}}` — all three predicted movements present. `python3 -m unittest tests.test_report_content_contract tests.test_round_close` exit 0, `Ran 193 tests`. `PROBE-01` and `PROBE-02` match. |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2` | verified | Card reading re-run by this verifier at `cc38c943104d9df048510d74e86a6d34556adf3b`: `{'prohibition_required_paths': [], 'citation_required_paths': [], 'false_defects_reported': 0, 'true_positive_defects_reported': 2, 'subject_paths_tracked': 2}` — step 5's stated target exactly. `python3 -m unittest tests.test_runtime_execution_contract` exit 0, `Ran 284 tests`. `PROBE-03` and `PROBE-06` match; `PROBE-10` is a declared green control that measures the untested `CITATION_CONNECTIVE` branch reported as `IV-03`. |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-3` | verified | The ref's own `Read how` — the reading the DoD bullet names — re-run by this verifier at `cc38c943104d9df048510d74e86a6d34556adf3b`: `{'binding_skill': 'impl-guide', 'binding_bytes': 47412, 'target_bytes': 48000, 'headroom_bytes': 588, 'rule_target_from_live_max': 53000, 'rule_target_minus_hard_cap': 3000, 'module_symbols_present': ['derived_target', 'headroom_shortfall', 'measure']}` — headroom 6 B at emission to 588 B, above `D-42`'s 500 B floor, `TARGET_BYTES` unmoved. `python3 -m unittest tests.test_version_consistency` exit 0; `tools/skill_payload_budget.py` exit 0 with no `headroom:` line. `PROBE-04` match. |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4` | verified | Card reading re-run by this verifier at `cc38c943104d9df048510d74e86a6d34556adf3b`: `{'mutation': 'round-18 component arithmetic inverted: review-lifecycle 401 to 0, impl-guide 13 to 401', 'substitutions_applied': 2, 'tests_run': 271, 'tests_rejecting_the_mutation': ['test_the_newest_current_remeasure_entry_re_derives_clean'], 'failures_plus_errors': 1}` — 0 rejecting tests at emission, 1 now. `python3 -m unittest tests.test_skill_behaviour` exit 0, `Ran 271 tests`. `PROBE-05`, `PROBE-08` and `PROBE-09` match. |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-5` | verified | Record-only card, `#### Scope` `Files: none`. Card reading re-run by this verifier at `cc38c943104d9df048510d74e86a6d34556adf3b`: `{'effects_row_cells': 3, 'source_row_present': True}`, its value at emission, which is the card's own documented record-only case. Substance independently measured: the reader half of `R18-IV-01` is delivered by `IMPL-1` and `card_result_cell_termination_errors` now names all five historical unclosed cells. `python3 -m unittest tests.test_version_consistency` exit 0. The undelivered upstream half is `IV-01` below. |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-6` | verified | Record-only card, `#### Scope` `Files: none`. Card reading re-run by this verifier at `cc38c943104d9df048510d74e86a6d34556adf3b`: `{'effects_row_cells': 3, 'source_row_present': True}`, its value at emission. Substance independently measured: `current_remeasure_component_defects` and `narrative_component_defects` exist and return `[]` on the live fixture, and `PROBE-09` proves the comparison alive. `python3 -m unittest tests.test_version_consistency` exit 0. The recurrence this card does not cover is `IV-02` below. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md`
- Attempted set: `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-6`
- Re-measured set: the whole attempted set — this is the guide's first pass, so no card abstains and no previously verified card exists to re-measure by scope change
- Cumulative verified set: `IMPL-1`, `IMPL-2`, `IMPL-3`, `IMPL-4`, `IMPL-5`, `IMPL-6`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgb3Blbl9icmFjZSA9PSAtMSBvciBjbG9zZV9icmFjZSA8PSBvcGVuX2JyYWNlOlxuICAgICAgICAgICAgY29udGludWVcbiIsIm9sZCI6IiAgICAgICAgaWYgb3Blbl9icmFjZSA9PSAtMSBvciBjbG9zZV9icmFjZSA-IG9wZW5fYnJhY2U6XG4gICAgICAgICAgICBjb250aW51ZVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0731 --spec .iv-round19-probes.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_a_terminated_mapping_cell_is_unflagged`, `test_an_unterminated_mapping_cell_is_refused_naming_the_card`, `test_every_post_rule_report_terminates_its_mapping_literals` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6XG4iLCJvbGQiOiIgICAgICAgIGlmIG9wZW5fYnJhY2UgPiAtMSBhbmQgY2xvc2VfYnJhY2UgPD0gb3Blbl9icmFjZTpcbiIsInRhcmdldCI6InRvb2xzL3JvdW5kX2Nsb3NlLnB5In0` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0731 --spec .iv-round19-probes.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_evidence_quoting_an_unterminated_mapping_literal_refuses` |
| `PROBE-03` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlBPU1RfVkVSQl9ORUdBVElPTiA9IHJlLmNvbXBpbGUoXG4gICAgclwiXFxiKD86bm8gbG9uZ2VyfG5vfG5vdHxuZXZlcnxub3RoaW5nKVxcYlwiLCByZS5JR05PUkVDQVNFXG4pXG4iLCJvbGQiOiJQT1NUX1ZFUkJfTkVHQVRJT04gPSByZS5jb21waWxlKFxuICAgIHJcIl5cXFMrXFxzKyg_Om5vIGxvbmdlcnxub3xub3R8bmV2ZXJ8bm90aGluZylcXGJcIiwgcmUuSUdOT1JFQ0FTRVxuKVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0759 --spec .iv-round19-probes-4.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_a_negation_under_another_verb_is_still_a_change_obligation`, `test_each_boundary_skipped_guide_carries_its_recorded_defects`, `test_the_round_17_record_names_the_iv_01_pairs_and_the_creation_pairs` |
| `PROBE-04` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-3` | `tools/skill_payload_budget.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgYmluZGluZyBpcyBub3QgTm9uZTpcbiIsIm9sZCI6IiAgICAgICAgaWYgYmluZGluZyBpcyBub3QgTm9uZSBhbmQgaGVhZHJvb21fc2hvcnRmYWxsKG1lYXN1cmVtZW50cyk6XG4iLCJ0YXJnZXQiOiJ0b29scy9za2lsbF9wYXlsb2FkX2J1ZGdldC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0731 --spec .iv-round19-probes.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_main_reports_no_exemption_when_the_list_is_empty` |
| `PROBE-05` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4` | `tools/context_budget_rerecord.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBjbGFpbXMgPSBjb21wb25lbnRfY2xhaW1zKHN0cihidWRnZXQuZ2V0KENVUlJFTlRfUkVNRUFTVVJFKSBvciBcIlwiKSlcbiAgICByZXR1cm4gW11cbiAgICBkZWZlY3RzOiBsaXN0W3N0cl0gPSBbXVxuIiwib2xkIjoiICAgIGNsYWltcyA9IGNvbXBvbmVudF9jbGFpbXMoc3RyKGJ1ZGdldC5nZXQoQ1VSUkVOVF9SRU1FQVNVUkUpIG9yIFwiXCIpKVxuICAgIGRlZmVjdHM6IGxpc3Rbc3RyXSA9IFtdXG4iLCJ0YXJnZXQiOiJ0b29scy9jb250ZXh0X2J1ZGdldF9yZXJlY29yZC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0731 --spec .iv-round19-probes.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_a_credited_file_swapped_with_the_one_that_actually_moved_reddens` |
| `PROBE-06` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiAgICAgICAgcmV0dXJuIFwiZG8tbm90LXRvdWNoXCJcbiIsIm9sZCI6IiAgICBpZiBQT1NUX1ZFUkJfTkVHQVRJT04uc2VhcmNoKGxlYWQpOlxuICAgICAgICByZXR1cm4gXCJkby1ub3QtdG91Y2hcIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0745 --spec .iv-round19-probes-2.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_a_prohibition_after_the_verb_requires_no_change` |
| `PROBE-07` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiAgICAgICAgcmV0dXJuIFwiY2l0ZVwiXG4iLCJvbGQiOiIgICAgaWYgQ0lUQVRJT05fQ09OTkVDVElWRS5zZWFyY2gobGVhZCk6XG4gICAgICAgIHJldHVybiBcImNpdGVcIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0745 --spec .iv-round19-probes-2.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | refused | — |
| `PROBE-08` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4` | `tools/context_budget_rerecord.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZlwiYHtwYXRofWAge25vdyAtIHdhczorLH0gQiAoe3dhczosfSA9PiB7bm93Oix9KVwiXG4iLCJvbGQiOiIgICAgICAgIGZcImB7cGF0aH1gIHtub3cgLSB3YXM6Kyx9IEIgKHt3YXM6LH0gLT4ge25vdzosfSlcIlxuIiwidGFyZ2V0IjoidG9vbHMvY29udGV4dF9idWRnZXRfcmVyZWNvcmQucHkifQ` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0745 --spec .iv-round19-probes-2.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_component_clause_states_every_real_byte_change`, `test_regenerate_appends_only_once_head_matches_the_named_provenance` |
| `PROBE-09` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4` | `tools/context_budget_rerecord.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgKGNsYWltZWRfYmVmb3JlLCBjbGFpbWVkX2FmdGVyKSA9PSBtZWFzdXJlZDpcbiIsIm9sZCI6IiAgICAgICAgaWYgKGNsYWltZWRfYmVmb3JlLCBjbGFpbWVkX2FmdGVyKSAhPSBtZWFzdXJlZDpcbiIsInRhcmdldCI6InRvb2xzL2NvbnRleHRfYnVkZ2V0X3JlcmVjb3JkLnB5In0` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0759 --spec .iv-round19-probes-4.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_a_credited_file_swapped_with_the_one_that_actually_moved_reddens`, `test_the_newest_current_remeasure_entry_re_derives_clean` |
| `PROBE-10` | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiAgICAgICAgcmV0dXJuIFwiY2l0ZVwiXG4iLCJvbGQiOiIgICAgaWYgQ0lUQVRJT05fQ09OTkVDVElWRS5zZWFyY2gobGVhZCk6XG4gICAgICAgIHJldHVybiBcImNpdGVcIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref cc38c943104d9df048510d74e86a6d34556adf3b --owner verifier:round19-verify-20260908-0752 --spec .iv-round19-probes-3.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | green-control | — |

Every probe above was specified and executed by **this verifier**; the implementation report declared
no probe of its own, so none of its rows could be re-run. Four batches, all `singleton` mode with no
`evidence_plan`, so every probe was measured singly. Batch 1 (`.iv-round19-probes.json`): `C`=5,
`G`=4, `F`=0, 5 measured baselines, 5 mutation actions, 10 command actions, 5 verified restorations,
1 reset. Batch 2 (`.iv-round19-probes-2.json`): `C`=3, `G`=2, `F`=0, 3 measured baselines, 1
inherited, 4 mutation actions, 7 command actions, 4 verified restorations. Batch 3
(`.iv-round19-probes-3.json`): `C`=1, `G`=0, `F`=0, 1 baseline, 1 mutation, 2 command actions, 1
verified restoration. Batch 4 (`.iv-round19-probes-4.json`): `C`=2, `G`=2, `F`=0, 2 baselines, 2
mutations, 4 command actions, 2 verified restorations. All ten specs cleared `python3
tools/probe_runner.py --spec … --root . --validate-only` as `valid` before execution.

`PROBE-03` and `PROBE-09` are the **re-run** rows. Each first ran with a narrower predicted set, the
runner marked the overshoot `incomplete-prediction:` and named the extra members, the spec's
predicted set was corrected to the observed one and the probe re-run in batch 4; both then matched,
and only the re-run rows are carried here as `references/review-lifecycle.md` requires. `PROBE-03`'s
first run is what proves the point Workstream A's discarded implementation missed: searching the
whole lead for a negation also reddens `test_each_boundary_skipped_guide_carries_its_recorded_defects`
and `test_the_round_17_record_names_the_iv_01_pairs_and_the_creation_pairs`, the two committed-guide
defect counts, on top of the control.

`PROBE-07` is a genuine `refused`, not a failure of the round: mutating away `CITATION_CONNECTIVE`
changed the file and reddened nothing, and because the spec had not declared itself a green control
the runner refused rather than report a green it could not tell from a suppressed difference
(`temp-root-contained`; `tests/test_runtime_execution_contract.py` restored byte-for-byte). It was
re-specified as `PROBE-10`, a declared green control over the whole module, which confirms the
result: 284 tests, empty set difference. That is `IV-03`.

The four probe-spec files (`.iv-round19-probes.json`, `.iv-round19-probes-2.json`,
`.iv-round19-probes-3.json`, `.iv-round19-probes-4.json`) were untracked inputs this verifier created
at the repository root and removed after measurement; each probe's whole byte-exact payload is in its
own row above, so nothing in the evidence depends on those files still existing. Nothing else was
staged or written to the tree while the probes ran, and the source-integrity proof above brackets all
four batches.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1` | 9 | 3 — `S = ceil(sqrt(9)) = 3`; ordered identities `test_an_unterminated_mapping_cell_is_refused_naming_the_card` (`assertEqual(len(errors), 1)`), `test_every_post_rule_report_terminates_its_mapping_literals` (corpus-sweep `assertEqual`), `test_evidence_quoting_an_unterminated_mapping_literal_refuses` (`assertRaises(RoundCloseError)`) | `PROBE-01` `tests/test_report_content_contract.py:8272` `close_brace > open_brace` → `close_brace <= open_brace` in the new reader's skip; `PROBE-02` `tools/round_close.py:463` `if open_brace > -1 and close_brace <= open_brace:` → `if False:` | `test_a_terminated_mapping_cell_is_unflagged`, `test_an_unterminated_mapping_cell_is_refused_naming_the_card`, `test_every_post_rule_report_terminates_its_mapping_literals`, `test_evidence_quoting_an_unterminated_mapping_literal_refuses` — measured, `G`/`C`/`F` = 2/2/0 over the two probes, predicted equals observed for both | byte-identical, `restore_verified: true` on both |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2` | 7 | 3 — `S = ceil(sqrt(7)) = 3`; ordered identities `test_a_prohibition_after_the_verb_requires_no_change` (`assertEqual(required_modification_paths(...), [])`), `test_a_cited_path_requires_no_change` (`assertNotIn`), `test_a_negation_under_another_verb_is_still_a_change_obligation` (`assertEqual(..., ["tools/lifecycle_gate_dispatch.py"])`) | `PROBE-06` `POST_VERB_NEGATION.search(lead)` → `False`; `PROBE-03` `POST_VERB_NEGATION` anchored `^\S+\s+` → unanchored `\b`; `PROBE-07`/`PROBE-10` `CITATION_CONNECTIVE.search(lead)` → `False` | `test_a_prohibition_after_the_verb_requires_no_change`; and `test_a_negation_under_another_verb_is_still_a_change_obligation`, `test_each_boundary_skipped_guide_carries_its_recorded_defects`, `test_the_round_17_record_names_the_iv_01_pairs_and_the_creation_pairs` — both measured, `G`/`C`/`F` = 2/2/0 after the `PROBE-03` re-run. The third sampled identity does not discriminate its branch: with `CITATION_CONNECTIVE` deleted the whole module of 284 tests stays green (`PROBE-10`, declared green control), so the sample is complete and the gap is reported as `IV-03` rather than hidden | byte-identical, `restore_verified: true` on all four runs |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-3` | 2 | 2 — `S = ceil(sqrt(2)) = 2`; ordered identities, both in `test_main_reports_no_exemption_when_the_list_is_empty`, the assertion pair the integration writer rewrote because this card succeeded (`F-91`): `assertEqual(1 if shortfall else 0, len(headroom))` and the guarded `assertIn(f"{shortfall:,} B", headroom[0])` | `PROBE-04` `tools/skill_payload_budget.py:324` `if binding is not None and headroom_shortfall(measurements):` → `if binding is not None:`, so the warning line prints while the live shortfall is 0 | `test_main_reports_no_exemption_when_the_list_is_empty` — measured, `G`/`C`/`F` = 1/1/0. The second sampled identity is unreachable at this tree state by construction: it sits inside `if shortfall:` and the live shortfall is 0, which is exactly the state this card created; it will execute the first round headroom falls back under the floor. Recorded rather than claimed as exercised | byte-identical, `restore_verified: true` |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4` | 9 | 3 — `S = ceil(sqrt(9)) = 3`; ordered identities `test_the_newest_current_remeasure_entry_re_derives_clean` (`assertEqual(..., [])`), `test_a_credited_file_swapped_with_the_one_that_actually_moved_reddens` (`assertNotEqual(defects, [])`), `test_component_clause_states_every_real_byte_change` (`assertEqual(component_clause(...), ...)`) | `PROBE-05` `narrative_component_defects` made inert with an early `return []`; `PROBE-09` `if (claimed_before, claimed_after) != measured:` → `== measured:`; `PROBE-08` `component_clause`'s ` -> ` rendered as ` => ` | `test_a_credited_file_swapped_with_the_one_that_actually_moved_reddens`; `test_a_credited_file_swapped_with_the_one_that_actually_moved_reddens`, `test_the_newest_current_remeasure_entry_re_derives_clean`; `test_component_clause_states_every_real_byte_change`, `test_regenerate_appends_only_once_head_matches_the_named_provenance` — all measured, `G`/`C`/`F` = 3/3/0 after the `PROBE-09` re-run; every sampled identity reddened under at least one mutation | byte-identical, `restore_verified: true` on all three |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-5` | 0 | 0 — record-only card whose `#### Scope` is `Files: none`; the round changed no byte on its account, so there is no product to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-6` | 0 | 0 — record-only card whose `#### Scope` is `Files: none`; the round changed no byte on its account, so there is no product to mutate | — | — | — |

Raw `A` is the count of assertion lines the round added or changed inside each card's own declared
scope, read from `git diff 26a9c53 4c5db73` per file: `IMPL-1` 6 in `tests/test_report_content_contract.py`
plus 3 in `tests/test_round_close.py`; `IMPL-2` 7 in `tests/test_runtime_execution_contract.py`;
`IMPL-3` the 2 the integration writer changed in `tests/test_skill_payload_budget.py` on this card's
account; `IMPL-4` 9 in `tests/test_skill_behaviour.py`. One serial owner ran each batch; no pilot was
declared, no baseline was inherited across a spec boundary except the one batch-2 pair that shares a
command and target, and no batch fail-stopped.

---

## Per-card verification

### IMPL-1 — An Evidence cell that opens a mapping literal and never closes it ✅

**Status:** Delivered as planned; the two shipped brace readers now refuse an unterminated cell, each pinned by its own test, from a prospective boundary that leaves the five already-committed cells uncondemned.

**DoD checklist:**
- [x] The card's own reading returns its target — re-run at `cc38c94`, all three predicted movements present: `reader_errors_naming_the_unclosed` 0 → 5, `fixture_same_cell_truncated` 0 → 1, and `mapping_check_runs_for_an_unclosed_cell` gained a `True` for `tools/round_close.py`. The two keys the card said must not move (`cells_never_closed`, `cells_closed`) did not.
- [x] `python3 -m unittest tests.test_report_content_contract tests.test_round_close` exit 0 — `Ran 193 tests in 75.413s`
- [x] Existing tests pass — whole tree `Ran 3271 tests in 261.2s across 56 modules (0 failed)`, exit 0
- [x] New tests cover the change — `CardResultCellTerminationTests` (3 fixture tests), `CardResultCellTerminationBindingTests` (1 corpus sweep), `test_evidence_quoting_an_unterminated_mapping_literal_refuses` in `tests/test_round_close.py`; `PROBE-01` and `PROBE-02` both match
- [x] Linting passes — `ruff format --check`, `ruff check`, `mypy`, `shellcheck` all exit 0. CI is not a per-card fact on this repository: every recorded `tests.yml` run concludes `failure` in the same second it started with zero jobs, a condition `CLAUDE.md` records as open and independent of this round.

**Tests:** Unit ✅ 5/5 exist, passing. Integration ✅ the corpus sweep runs over the live tracked report set. E2E N/A.

**Edge cases:**
- ✅ A cell with no brace at all stays unchecked — `test_a_cell_with_no_mapping_literal_is_still_unchecked` and, on the tool side, `test_evidence_naming_no_scope_claim_is_unchecked` with its braceless `"a commit"` is still green.
- ✅ The immutable round-17 and round-18 reports are untouched; the new reader names their five cells when called directly but the corpus sweep starts after them.
- ✅ `CARD_READING_RULE_COMMIT` still reads `020a5f3` and did not move.

**Architecture:** ✅ The new reader is module-level in the same file as its eight siblings, name ends `_errors`, first parameter `text` — the three properties the card called load-bearing, all verified by direct introspection.

**Notes:** Measured disagreement with the implementation report and with the guide's own triage note, on a fact neither of them checked. `CARD_CELL_TERMINATION_RULE_COMMIT` is `26a9c53`, and `git log --diff-filter=A` puts the guide's adding commit at exactly `26a9c53`; the guide's Triage notes say the boundary "is **not** this guide's own adding commit", the implementation report's `## Architectural changes` (a) repeats it, and the constant's own comment calls `26a9c53` "round 19's own base" when the guide header's `**Base commit:**` is `7e6b903`. **The effect is nevertheless right, and round 18's `F-86` does not bite here.** Measured both ways: `tracked_report_corpus(role=IMPLEMENTATION_REPORT_ROLE)` returns the identical post-boundary set for `26a9c53` and for `7e6b903` — exactly one report, this round's own — so the boundary does reach the first artifact it could help, which is what `F-86` asks. The five already-committed unclosed cells make a prospective boundary the right choice, and either candidate commit implements it identically. What is wrong is only the label, in three places, in the round whose own subject is a claim written from memory rather than read out of the tree; it is recorded here rather than as a finding because no admissible observable separates a mislabelled-but-correct boundary from a correct one.

### IMPL-2 — The modification reader derives change targets from the verb, not the path ✅

**Status:** Delivered; `modification_relation` reads the clause between the verb and the path and returns `change`, `do-not-touch` or `cite`, with the four pre-verb lookbehinds kept.

**DoD checklist:**
- [x] The card's own reading returns its target — re-run at `cc38c94`: both path keys empty, `false_defects_reported` 0, `true_positive_defects_reported` still 2, `subject_paths_tracked` 2
- [x] `python3 -m unittest tests.test_runtime_execution_contract` exit 0 — `Ran 284 tests in 12.583s`
- [x] Existing tests pass — the three pinned figures survive: `BoundarySkippedGuideTests` still records its round-17 and round-18 counts and the round-16 guide still carries four defects, all green in the same run
- [ ] New tests cover the change — **partially met.** `ModificationRelationTests` covers the post-verb negation (`PROBE-06` match) and the true-positive control (`PROBE-03` match), and `test_a_cited_path_requires_no_change` covers the `CITED_SPAN_OF` half. The `CITATION_CONNECTIVE` half — seven alternations added by this card — is covered by nothing: instrumenting the real object across the module's own 284 tests gives 70 calls and **0 matches**, while its two siblings match 2 and 1 in the same run, and deleting the branch outright reddens the empty set (`PROBE-10`). Reported as `IV-03`.
- [x] Linting passes — as for `IMPL-1`
- [x] The `+6 B` bound the card set itself is met by a wide margin: `impl-guide/SKILL.md` is 47,412 B, 582 B *below* its pre-round 47,994 B, because `IMPL-3` moved content out of the same file in the same agent. `python3 tools/skill_payload_budget.py` exit 0.
- [x] `SCOPE_MODIFICATION_CLAUSES` is byte-unchanged — the card's other hard constraint; the diff `26a9c53..4c5db73` touches no line of it.

**Tests:** Unit ✅ 4 new tests exist, passing; one of the three relations is untested — see the unmet DoD point.

**Edge cases:**
- ✅ "Add no entry to `X`" (post-verb negation) derives no required path.
- ✅ "the floor cited verbatim to `D-42` of `docs/audits/…md`" derives no required path — but by `CITED_SPAN_OF`, not by `CITATION_CONNECTIVE`: measured directly, `CITATION_CONNECTIVE.search(lead)` is `False` for that exact lead because the connective must sit immediately before the path and here it sits before `` `D-42` ``.
- ✅ Round 17's `IMPL-8` control — "Amend the writer-facing contract so the refusal is not a surprise: `…`" — is still a change obligation, and `PROBE-03` proves the assertion alive: restoring the whole-lead search reddens it.
- ✅ The out-of-scope `CREATION_TARGET` twin the card named is still out of scope and still counted; no pinned figure moved.

**Architecture:** ✅ The span test lives in `required_modification_paths` over `match.group(0)`, with each rejection a named module-level object, exactly as the card asked — not a further-grown regex.

**Notes:** The discarded first implementation is real and its lesson is measurable rather than anecdotal. `PROBE-03` restores it byte-for-byte and reddens three tests, two of them the committed-guide defect counts the card's own step 3 said must not move.

### IMPL-3 — Card of R18-EFF-01, the payload bound gets its room back ✅

**Status:** Delivered as a content move: three contiguous optional-argument checklists left `impl-guide/SKILL.md` for the new on-demand `references/impl-guide-areas-01-09.md`, and `TARGET_BYTES` did not move.

**DoD checklist:**
- [x] The card's own reading returns its target — with an explicit reservation, below.
- [x] `python3 -m unittest tests.test_version_consistency` exit 0 — `Ran 32 tests`
- [x] Existing tests pass — whole tree green; the one assertion the move broke was repaired at integration and registered as `F-91`
- [~] New tests cover the change — not applicable as the card wrote it ("`IMPL-3` added no reader, as its card asked"). The change is covered by the pre-existing payload gate, and `PROBE-04` proves that gate's assertion alive.
- [x] Linting passes — as for `IMPL-1`

**The reading, and why I agree the card's own cell was inadmissible for its subject.** The guide's
`#### Reading at guide time` for this card is a structural probe of a row in
`docs/audits/outcome-review-…-20260908-0608.md` — does the `EFF-01` row exist and does it have three
cells. Re-run at `cc38c94` it returns `{'effects_row_cells': 3, 'source_row_present': True}`,
identical to its value at emission, and it **cannot** return anything else: the row lives in an
immutable committed artifact the card is forbidden to edit, so the reading has no state in which it
moves. A reading whose two possible values are "the row is there" and "someone deleted a committed
report" measures the artifact's existence, not the finding's effect. The implementation report says
this itself and scores the card 3/5 for it, which is the honest thing to have done. I agree the cell
was inadmissible for its subject, and I do not treat the unmoved value as the card's evidence.

What I verified instead is the reading the DoD bullet actually names — "the ref's `Read how` cell,
re-read". `EFF-01`'s own `Read how` in the outcome-review report is an executable live reading of
`tools/skill_payload_budget.py` over the current tree, and it moved decisively: `headroom_bytes` 6 →
**588**, above `D-42`'s own 500 B floor, with `binding_bytes` 47,994 → 47,412, `target_bytes`
unchanged at 48,000, and `rule_target_from_live_max` still 53,000 against the 50,000 hard cap. The
same tree reads `python3 tools/skill_payload_budget.py` exit 0 with `largest: impl-guide (47412 B)`
and **no `headroom:` line at all** — the absence the round claims as the discharge.

The move also passes the test the card set for itself, that the cost not simply relocate:
`references/impl-guide-areas-01-09.md` (1,770 B) is reached by **no** skill on **any** family's
mandatory invocation path, derived live from `invocation_files()` over the five families rather than
asserted. And the four family maxima recorded in the fixture equal the live maxima exactly
(review 174,692, delivery 211,425, experience 140,463, memory 96,104), every one clearing its
ceiling's `x1.10` floor.

**Edge cases:** ✅ `TARGET_BYTES` untouched. ✅ The new reference is cited conditionally from `## INPUT`, with the one rule the skill kept inline. ✅ No `TARGET_EXEMPTIONS` entry was invented.

**Architecture:** ✅ Contiguous checklist detail in `references/{skill}-areas-{NN}-{NN}.md`, the exact shape `CLAUDE.md` names.

### IMPL-4 — Nothing re-derives a `current_remeasure` entry's per-file arithmetic ✅

**Status:** Delivered on both halves: `component_claims` and `narrative_component_defects` re-derive the newest entry's claims against real bytes at the commit its provenance names, and `apply()` regenerates the clause from `Measurement.paths` instead of from prose.

**DoD checklist:**
- [x] The card's own reading returns its target — re-run at `cc38c94`: `tests_run` 271, `tests_rejecting_the_mutation` `['test_the_newest_current_remeasure_entry_re_derives_clean']`, `failures_plus_errors` 1, against `[]` and 0 at emission. `substitutions_applied` is still 2, so no anchor was silently missed.
- [x] `python3 -m unittest tests.test_skill_behaviour` exit 0 — `Ran 271 tests in 16.422s`
- [x] Existing tests pass — whole tree green; `python3 tools/context_budget_rerecord.py check` OK, 0 files changed
- [x] New tests cover the change — four new tests, and `PROBE-05`, `PROBE-08`, `PROBE-09` each redden a measured set
- [x] Linting passes — as for `IMPL-1`

**Tests:** Unit ✅ 4/4 exist, passing, all three sampled identities reddened under mutation.

**Edge cases:**
- ✅ `narrative_component_defects` is called from `check()` beside `policy_defects`, not from inside it — verified by reading the call site, which is what the card said would otherwise refuse every `apply`.
- ✅ The live fixture passes the new reader without any figure being edited (`current_remeasure_component_defects(...)` → `[]`).
- ✅ `tests/fixtures/skill-behaviour/context-budget.json` moved only through `apply`; no hand-edited maximum.
- ✅ The second half — a mandatory-path file with a non-zero measured delta that the entry names nowhere — is implemented and is what `PROBE-05` renders inert.

**Architecture:** ✅ The byte derivation stays in `tools/context_budget_rerecord.py`; the test-owned reader delegates rather than copying the arithmetic.

**Notes:** The writer half is real but conditional by design: `regenerate_current_remeasure` appends only when repository HEAD equals the SHA `measured_at_commit` names. In this round it did not, so no new entry was appended — which is how the fixture ends the round recording round-19 maxima under a round-18 provenance line. That state is `IV-02`; it is not a defect of this card's DoD, which the card met.

### IMPL-5 — Card of R18-IV-01, the truncated Evidence cell ✅

**Status:** Record-only card with `#### Scope` `Files: none`; the row's reader half is delivered by `IMPL-1` in the same wave.

**DoD checklist:**
- [x] The card's own reading returns its target — `{'effects_row_cells': 3, 'source_row_present': True}`, its value at emission, which the card's own edge case names as the record-only case
- [x] `python3 -m unittest tests.test_version_consistency` exit 0
- [x] Existing tests pass — whole tree green
- [~] New tests cover the change — not applicable; the card changes no byte
- [x] Linting passes — as for `IMPL-1`

**What I measured beyond the card.** `R18-IV-01`'s own `Read how` re-run at `cc38c94` returns
`{'report': '…-0521.md', 'card_result_rows': 6, 'cells_opening_a_mapping_that_never_closes': ['IMPL-2'], 'unbalanced_cells_named_by_a_shipped_reader': []}` —
byte-identical to its value at emission. That is not evidence the repair failed; it is a property of
the row's own reading, which calls `card_result_reading_errors` and nothing else, while the repair
deliberately added a **separate** reader because widening that function would have turned its corpus
sweep permanently red. Calling the reader that was actually built,
`card_result_cell_termination_errors` names all five historical unclosed cells by card ref (round
17's `IMPL-2`, `IMPL-3`, `IMPL-4`, `IMPL-9`; round 18's `IMPL-2`) and returns 0 for the round-19
report. The row's substance is therefore delivered; its observable simply cannot see it, which is
`outcome-review`'s business and not a downgrade here.

**What is not delivered** is `R18-IV-01`'s second recommendation half — "stop the upstream
truncation" — which the guide's own step 8 named as out of scope. It is still live: this round's own
implementation report ships an `IMPL-1` Evidence cell cut mid-sentence at `— all`, and because that
cell's mapping literal happens to close, no shipped reader names it. That is `IV-01`.

### IMPL-6 — Card of R18-IV-02, the provenance narrative ✅

**Status:** Record-only card with `#### Scope` `Files: none`; the row's live-reader half is delivered by `IMPL-4` in the same wave.

**DoD checklist:**
- [x] The card's own reading returns its target — `{'effects_row_cells': 3, 'source_row_present': True}`, its value at emission
- [x] `python3 -m unittest tests.test_version_consistency` exit 0
- [x] Existing tests pass — whole tree green
- [~] New tests cover the change — not applicable; the card changes no byte
- [x] Linting passes — as for `IMPL-1`

**What I measured beyond the card.** `R18-IV-02`'s own `Read how` re-run at `cc38c94` returns
`{'families_named': [], 'narrative_to_figures': {}, 'recorded_measured_max_bytes': {}, 'live_measured_max_bytes': {}, 'families_whose_narrative_figure_disagrees_with_the_recorded_maximum': []}`.
The last key reaches its target `[]`, but **vacuously**: the corrected entry states single figures
where it once stated `from -> to` pairs, so the row's regular expression matches nothing and the
disagreement set is empty because the compared set is empty, not because the figures agree. Recorded
plainly rather than counted as movement.

The substantive state is worse than the vacuous `[]` suggests and is new to this round: the newest
`current_remeasure` entry and `measured_at_commit` both name `9a05b21`, round 18's wave head, while
all four recorded `measured_max_bytes` were re-recorded by this round's own `apply` and differ from
what that commit's fixture carried (174,692 / 211,425 / 140,463 / 96,104 against 174,394 / 210,943 /
140,165 / 95,806). Both live readers return `[]`. Measured at the round's base commit `26a9c53` the
same reading returns an empty divergence set, so round 19 introduced it. That is `IV-02` — the exact
shape `R18-IV-02` named, recurring in the commit that closes it.

---

## Holistic audit

### Consistency across cards — ⚠️

The two workstreams' file sets are disjoint and every changed path sits inside its owning agent's
line; the published wave gate re-derived here exits 0 over the round's own manifest and inventory.
`impl-guide/SKILL.md` is touched by `IMPL-2` and `IMPL-3` in the same agent and the same commit,
which is what let `IMPL-2`'s 6 B bound be met with 582 B to spare.

Two narrative defects in the implementation report, both checkable and both wrong, neither of them
touching the authoritative `## Card results` table:

1. `## Card walk` row 5 attributes `tests.test_skill_behaviour` and "nothing re-derived a provenance
   entry's component arithmetic" to `IMPL-5`, whose `#### Definition of Done` names
   `tests.test_version_consistency` and whose `#### Scope` is `Files: none`; that work is `IMPL-4`'s.
   Row 4 groups `IMPL-4` with `IMPL-6` as "nothing — round 18's two `IV` rows re-carded", when
   `IMPL-4` changed two files. The two `IV` rows are `IMPL-5` and `IMPL-6`.
2. The Summary's `Cards merged` line says "`IMPL-1`, `IMPL-2` and `IMPL-5` close the three failure
   rows this session had left". The guide's own card contexts map `F-88` to `IMPL-1`, `F-87` to
   `IMPL-2` and `F-89` to `IMPL-4`; `IMPL-5` is one of the two re-carded `IV` rows.

Neither is emitted as an `IV`. I could not state an observable that separates this mis-attribution
from the legitimate shape it resembles — a record-only card's walk row naming the module its sibling
exercised, which rounds 16 and 18 also do — and a finding with no admissible expected effect is a
defect of the finding. They are recorded here with their exact cells instead.

### Regressions — ✅

Whole tree at `cc38c943104d9df048510d74e86a6d34556adf3b`, measured by this verifier:
`Ran 3271 tests in 261.2s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, exit
0. The implementation report records `Ran 3271 tests in 237.1s across 56 modules (0 failed)` at the
same commit — test count and module count agree exactly; only wall clock differs, as it must between
hosts and moments. Test count moved 3258 → 3271 (+13) against the baseline the guide recorded at
`c5fe8f5`. `tools/concurrent_test_run.py` is byte-unchanged since round 18's integration commit
`523a96f`, and its failing-record-set block is empty in this run as it was in that one — diffed, not
assumed.

No card an earlier committed report marked `verified` is downgraded here; this is the guide's first
verification and no `IV-nn` is owed under the downgrade rule. The three `IV` rows below are new
findings, not regressions.

Five published coverage floors, all from the one combined dataset, all exit 0:
`references/finding_guard.py` 93% (floor 91), `tools/*` 86% (floor 83),
`references/scratch_workspace.py` 88% (floor 83), `references/review-cycle-phase-contract.py` 87%
(floor 85), `references/learning_report_guard.py` 98% (floor 95).

`python3 references/finding_guard.py check --root . --base HEAD` exit 0 — 1145 findings, 1214 cards,
117 open, 978 artifacts in scope, 978 Git-visible, 0 changed since the base.

### Missed aspects — ⚠️

Every ref in the guide's Handoff Scope has a card and every card has a verification row; the severity
filter admitted all six and none was dropped. Three things the round declared and did not do, all of
them named rather than silent:

- The guide's step 8 for `IMPL-1` puts the upstream truncation out of scope. It is still producing
  cut cells, in this round's own report — `IV-01`.
- `R18-IV-02`'s literal recommendation ("require each `to` to equal that family's own
  `measured_max_bytes`") was not built; `IMPL-4` built a per-file re-derivation instead, which is the
  coherent reading of `OP-03` but leaves the maxima half unguarded — `IV-02`.
- The integration step the execution plan lists — "retain this round's generated inputs under
  `docs/cycle-state/evidence/round-19/`" — has not run: that directory does not exist. Round 18's
  retention is a single `open-refs-18.json`, so this is a standing pattern rather than a new lapse,
  and `retain` is a `round_close.py` step that still sits ahead of the orchestrator along with
  `stage-row` and `observe`. Not a card defect and not emitted as a finding; named so the
  orchestrator does not lose it.

### Implementation cleanliness — ⚠️

No debug code, no commented-out blocks, no untracked residue: `git status --porcelain` is empty at
this commit and the tree carries no WIP marker from the round. `./install.sh`'s claim is
independently true — 30 `*/SKILL.md` and 30 skill directories each carrying the `references ->
../references` symlink. `CLAUDE.md`'s two family figures were rewritten by the tool, not by hand, and
match the fixture. The failure register gained exactly one row, `F-91`, and it is accurate.

The ⚠️ is the two narrative mis-attributions above plus one dead-on-arrival branch: `IMPL-3`'s second
sampled assertion, `assertIn(f"{shortfall:,} B", headroom[0])`, cannot execute while headroom is
healthy. That is deliberate and correct — it asserts the figure when there is one — but it means half
of the `F-91` repair is unexercised today, and the sample row says so rather than implying otherwise.

### Quality metrics — ✅

`references/quality-feedback-loop.md`'s ladder resolves to coverage only; no mutation tooling is
configured, so the ten revert probes above are this round's mutation evidence. One whole-suite run,
not two: `python3 tools/concurrent_test_run.py` is itself the coverage command — each module runs
under `coverage run --branch` writing its own named shard, unioned by `coverage combine` before the
floors read it — so there is no substitution to declare. Branch coverage on the three changed
`tools/` modules: `tools/context_budget_rerecord.py` 92%, `tools/round_close.py` 92%,
`tools/skill_payload_budget.py` 96%, 93% together. The implementation report's claim that the floors
were read from the combined whole-tree dataset at the result commit is reproduced here from my own
run.

`python3 tools/skill_payload_budget.py` exit 0, largest `impl-guide` 47,412 B against the 48,000 B
target and the 50,000 B hard cap. `python3 tools/context_budget_rerecord.py check` OK.
`python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and
`shellcheck --severity=error` over every tracked `*.sh` all exit 0.

### Security & performance of new code — ✅

Nothing in the round adds an input, an endpoint, a query or a retry. The three new readers are pure
functions over text and Git objects; `narrative_component_defects` shells out only to `git log` and
`git show` through the module's existing helper, with the commit taken from the fixture's own
provenance field rather than from an argument. `component_claims` parses with a bounded regular
expression over one field. No loop in the round is unbounded and no new subprocess reaches a shell.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Guard gap | ⚠️ med. | holistic | `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md`, `tools/round_close.py`, `tests/test_report_content_contract.py` | The round that made an **unterminated** Evidence cell a refusal shipped a **terminated but truncated** one in its own report, and no shipped reader names it. `IMPL-1`'s `## Card results` Evidence cell is 605 characters and ends `…'tools/round_close.py': [True, False]}}` — all`, cut mid-sentence after the mapping literal closed. `card_result_cell_termination_errors` returns 0 for the report because the braces balance; `card_result_reading_errors` is satisfied because the cell names the result commit. The cut is the residue of a fixed-budget elision upstream of the renderer, exactly the half `R18-IV-01`'s recommendation named second ("stop the upstream truncation: the facts file should carry the whole reading or say explicitly that it was elided") and exactly the half the guide's `IMPL-1` step 8 put out of scope. `IMPL-5` closes `R18-IV-01` on the reader half alone, so without this row the class leaves the open set while it is still producing cells. It is recurrent, not incidental: rounds 15, 16 and 17 each carry one or two of the same shape. | Refuse a `## Card results` Evidence cell that ends in the residue of a cut — the tell is exact and already in the bytes, two or more spaces before the row's closing pipe where a completed cell has one — in `tools/round_close.py::render_report` and in a reader beside `card_result_cell_termination_errors`, prospective from its own boundary so the four committed reports that carry the shape are not condemned. Then fix the producer: the facts file writes the whole reading or writes the elision as an elision, rather than cutting at a character budget. |
| IV-02 | Provenance | ⚠️ med. | holistic | `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py` | This round's own `context_budget_rerecord.py apply` moved all four `measured_max_bytes` — review 174,394 → 174,692, delivery 210,943 → 211,425, experience 140,165 → 140,463, memory 95,806 → 96,104 — and left `measured_at_commit` and the newest `current_remeasure` entry both naming `9a05b21`, round 18's wave head, whose own fixture carries the older four. The entry's sentence "each the fixture's own recorded maximum at this commit" is now false of the fixture it sits in. `fixture_provenance_defects` cannot see it: it couples the provenance line to **ceilings** only, and no ceiling moved. `current_remeasure_component_defects`, added this round, re-derives per-file byte claims at the commit the entry names and is likewise blind to the maxima. Both return `[]`. This is the shape `R18-IV-02` named — an entry stating maxima the same file's own `measured_max_bytes` contradicts — recurring in the commit that closes `R18-IV-02`, because `IMPL-6` re-carded that row as record-only and `IMPL-4` built the per-file half instead of the maxima half the recommendation asked for. The same reading at the round's base commit `26a9c53` finds no divergence, so round 19 introduced it. | Extend the coupling in `fixture_provenance_defects` from ceilings to maxima: a `measured_max_bytes` that differs from the value the fixture carried at the commit `measured_at_commit` names must either refresh the provenance line or be refused. Since `regenerate_current_remeasure` deliberately appends only when HEAD equals that commit, `apply` must also update `measured_at_commit` whenever it moves a maximum — otherwise the two fields drift by construction on every round that grows a mandatory-path file without moving a ceiling. |
| IV-03 | Missing test | ⚠️ med. | IMPL-2 | `tests/test_runtime_execution_contract.py` | `CITATION_CONNECTIVE`, one of the two rejections `IMPL-2` added to `modification_relation`, is exercised by no test in its own module. Instrumented across the module's own 284 tests, `CITATION_CONNECTIVE.search` is called 70 times and matches **0**, while the two branches added beside it match 2 (`POST_VERB_NEGATION`) and 1 (`CITED_SPAN_OF`) in the same run. Deleting the branch outright and running the whole module gives an empty set difference — a declared green control, `PROBE-10`. The cause is precise: the only citation step in the suite is `test_a_cited_path_requires_no_change`'s, "the floor cited verbatim to `D-42` of `docs/audits/…md`", and the connective must sit immediately before the path, so that step is decided by `CITED_SPAN_OF` and the connective never fires. Seven alternations — `cited to`, `cited verbatim to`, `recorded in`, `stated in`, `named in`, `sourced to`, `per` — ship with nothing distinguishing them from an empty pattern, and `per` in particular is broad enough that its blast radius is worth a test rather than a hope. | Add one test per admitted connective shape to `ModificationRelationTests`, using the same `MODIFICATION_PATH_GUIDE_TEMPLATE` frame, so each alternation derives `cite` on its own; the `per` case should also assert it does not swallow a genuine change step whose prose happens to contain the word. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-01` | the `## Card results` Evidence cells of the round-19 implementation report that are cut mid-token, and whether any shipped reader in `tests/test_report_content_contract.py` names them | ``python3 -c "import sys,re,inspect,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as M;R=[f for n,f in vars(M).items() if n.endswith('_errors') and inspect.isfunction(f) and f.__module__==M.__name__ and list(inspect.signature(f).parameters)[:1]==['text']];p=pathlib.Path(sys.argv[1]);t=p.read_text(encoding='utf-8');rows=[l for l in M._visible_section_lines(t,M.CARD_RESULTS_HEADING) if M.CARD_RESULTS_ROW.match(l)];cut=sorted(M.table_row_cells(l)[0].strip(chr(96)+' ').rpartition('#')[2] for l in rows if re.search(r'\S {2,}$',l.split(chr(124))[-2]));errs=[e for f in R for e in f(t)];print({'report':p.name,'card_result_rows':len(rows),'cells_cut_mid_token':cut,'cells_named_by_a_shipped_reader':sorted(c for c in cut if any(c in e for e in errs))})" docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md`` — run from the repository root. proxy: a cut cell is matched by two or more spaces at the end of the raw table cell, the residue a fixed-budget cut leaves inside a run of text where a completed cell ends with exactly one separator space; the row set, the card ids and the reader set are exact — the module's own `_visible_section_lines`, `CARD_RESULTS_ROW` and `table_row_cells` over the real committed bytes, and every module-level reader whose name ends `_errors` and whose first parameter is `text`; negative control: the same command against `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-impl-report-20260908-0521.md` → `{'card_result_rows': 6, 'cells_cut_mid_token': [], 'cells_named_by_a_shipped_reader': []}`, executed at emission, so the reading does not fire on a report whose cells all end cleanly even though that report carries an unclosed cell of the other kind. | ``{'report': 'operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md', 'card_result_rows': 6, 'cells_cut_mid_token': ['IMPL-1'], 'cells_named_by_a_shipped_reader': []}`` |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-02` | the four `measured_max_bytes` the fixture records now, against the values the same file carried at the commit its own `measured_at_commit` names, and what the two live readers say about the pair | ``python3 -c "import sys,json,subprocess;sys.path.insert(0,'.');import tests.test_skill_behaviour as B;F='tests/fixtures/skill-behaviour/context-budget.json';live=json.load(open(F));c=sorted(set(B.PROVENANCE_COMMIT.findall(str(live.get('measured_at_commit') or ''))))[0];at=json.loads(subprocess.run(['git','show',c+':'+F],capture_output=True,text=True,check=True).stdout);print({'provenance_commit':c[:7],'recorded_now':{k:v['measured_max_bytes'] for k,v in sorted(live['families'].items())},'recorded_at_that_commit':{k:v['measured_max_bytes'] for k,v in sorted(at['families'].items())},'families_whose_recorded_maximum_was_not_measured_at_that_commit':sorted(k for k,v in live['families'].items() if at['families'][k]['measured_max_bytes']!=v['measured_max_bytes']),'defects_reported_by_the_two_live_readers':B.fixture_provenance_defects(live)+B.current_remeasure_component_defects(live)})"`` — run from the repository root. exact: both sides are structural reads of the same JSON field on two committed blobs, resolved through the shipped reader's own `PROVENANCE_COMMIT` and `git show`, and the defect list is the two live readers' real return values — no substring match, no ordinal occurrence, no regular expression written by the reading. Named control, executed at emission: the same reading against the round's base commit `26a9c53`'s copy of the fixture → `families_whose_recorded_maximum_was_not_measured_at_that_commit: []`. | ``{'provenance_commit': '9a05b21', 'recorded_now': {'delivery': 211425, 'experience': 140463, 'memory': 96104, 'review': 174692}, 'recorded_at_that_commit': {'delivery': 210943, 'experience': 140165, 'memory': 95806, 'review': 174394}, 'families_whose_recorded_maximum_was_not_measured_at_that_commit': ['delivery', 'experience', 'memory', 'review'], 'defects_reported_by_the_two_live_readers': []}`` |
| `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md#IV-03` | how many times each of the three relation branches `modification_relation` consults actually matches while `tests.test_runtime_execution_contract` runs its own tests | ``python3 -c "import sys,io,types,unittest;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as M;R=lambda:unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(M));W=lambda p,b:types.SimpleNamespace(search=lambda t:(b.__setitem__('calls',b['calls']+1),b.__setitem__('matches',b['matches']+(p.search(t) is not None)),p.search(t))[2]);one=lambda n:(lambda real,b:(setattr(M,n,W(real,b)),(lambda r:(setattr(M,n,real),(n,b,r.testsRun,len(r.failures)+len(r.errors))))(R())[1])[1])(getattr(M,n),{'calls':0,'matches':0});rows=[one(n) for n in ('CITATION_CONNECTIVE','POST_VERB_NEGATION','CITED_SPAN_OF')];print({'module':'tests.test_runtime_execution_contract','tests_run':rows[0][2],'failures_plus_errors':rows[0][3],'branch_matches':{n:b for n,b,_,_ in rows}})"`` — run from the repository root. exact: the module's own compiled pattern objects are wrapped and driven by a real `unittest` run over every test `loadTestsFromModule` discovers, so the count is what the suite executes rather than what any list of test names claims; the reading mutates no file and restores each attribute in the same loop iteration. Its own internal control is the two sibling branches, which must stay non-zero for the zero on `CITATION_CONNECTIVE` to mean anything. | ``{'module': 'tests.test_runtime_execution_contract', 'tests_run': 284, 'failures_plus_errors': 0, 'branch_matches': {'CITATION_CONNECTIVE': {'calls': 70, 'matches': 0}, 'POST_VERB_NEGATION': {'calls': 72, 'matches': 2}, 'CITED_SPAN_OF': {'calls': 70, 'matches': 1}}}`` |

## Recommendation

- ⚠️ **New target IV planning required** — every one of the six cards is `verified`, cumulative
  closure covers the whole attempted set, and all global checks are green, so there is no repair set
  and no `/start-impl` to run. What remains is new lineage: `IV-01`, `IV-02`, `IV-03`. Run
  `/impl-guide docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md medium` in-package.

## Suggested CLAUDE.md Updates

### Pattern Clarifications

- `## Conventions` — the `SKILL.md` target paragraph still derives 48,000 B from "the largest
  surviving skill, `start-impl/SKILL.md` at 43,350 B". Both halves are stale on this tree:
  `start-impl` is 45,358 B and the largest skill is now `impl-guide` at 47,412 B. `TARGET_BYTES` and
  `tests.test_version_consistency` are unaffected, so nothing is broken — but the recorded derivation
  no longer reproduces from the figures it names, which is the same class as `IV-02`. Re-derive or
  date it.

### New Patterns to Document

- **A record-only card closes on its own reading, not on its source row's `Read how`.** Rounds 18 and
  19 have now produced three cards (`IMPL-3`, `IMPL-5`, `IMPL-6`) whose guide reading is a structural
  probe of an immutable committed row and therefore cannot move, while the row's own `Read how`
  either moved decisively (`EFF-01`: 6 B → 588 B), could not see the repair that was actually built
  (`IV-01`), or reached its target vacuously (`IV-02`). A guide that re-cards a row should copy the
  row's `Read how` into the card, not substitute a row-existence probe — and where it cannot, the
  card should say which reading its DoD means.

## Suggested Memory Updates

- Verify a record-only card against the **source row's own `Read how`**, then ask separately whether
  that reading can still see the repair that was built. Three of this round's six cards had a card
  reading that could not move by construction.
- When a repair deliberately adds a **new** reader rather than widening an existing one, the
  originating finding's observable usually still points at the old one. Re-run both before calling
  the row unmoved.
- A `current_remeasure`-style provenance pair drifts the moment one half is written by a tool and the
  other by a condition the tool declines to meet. Check the pair, not each field.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md#IMPL-6`, IV-01, IV-02, IV-03
- State: `verified`
- Evidence: verified commit `cc38c943104d9df048510d74e86a6d34556adf3b`; `python3 tools/concurrent_test_run.py` → `Ran 3271 tests in 261.2s across 56 modules (0 failed)`, exit 0; five coverage floors exit 0; `finding_guard.py check` exit 0 (1145 findings, 1214 cards, 117 open); wave gate re-derived exit 0; ten managed revert probes, nine matching or green-control, all restored byte-identically
- Next: `/impl-guide docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md medium`
