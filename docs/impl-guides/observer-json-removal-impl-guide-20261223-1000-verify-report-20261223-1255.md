# Implementation Verification Report

**Delivery round:** 1 of 3
**Source:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`, `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md`, `none`

## Verification moment

- **Date:** 2026-12-23 12:55:07 CET
- **Branch:** claude/observer-removal-20261223
- **Commit:** `45a2e902c8dbc7b0f9888d651099731cd9767d1c` — docs: report the observer-json-removal implementation round [IMPL-1]
- **Impl guide:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`
- **Implementation report:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md`
- **Goal doc:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md`
- **First guide:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-1000.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1`
- **Source reports:** `docs/audits/pragmatic-review-report-v183.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.13.9
- **Reasoning tier applied:** verifier standard/promoted, `claude-opus-5-6` / `high`; final implementing rung standard/default, `claude-sonnet-5-6` / `high`, from the implementation report.
- **Protected admission:** `resolved_model=claude-opus-5-6`; `resolved_effort=high`; `expected_base=45a2e902c8dbc7b0f9888d651099731cd9767d1c`; `no_history_run_id=a83ff66784b7b3f40`; `execution_owner=verifier:obs-verify-r1-1798023736`; `verdict_owner=verdict:obs-verify-r1-1798023736`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/observer-removal/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/observer-removal --guide docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md --wave 1 --admitted-head 45a2e902c8dbc7b0f9888d651099731cd9767d1c --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/obs-r1-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1 --integration-path references/optimization-shadow-contract.md --integration-path tests/test_runtime_execution_contract.py --integration-path tests/test_lifecycle_gate_dispatch.py --integration-path CLAUDE.md --integration-path tests/fixtures/skill-behaviour/context-budget.json --integration-path tests/test_skill_behaviour.py --integration-repair 'references/optimization-shadow-contract.md=drop the sentence about the two deleted output streams' --integration-repair 'tests/test_runtime_execution_contract.py=stop pinning that sentence' --integration-repair 'tests/test_lifecycle_gate_dispatch.py=delete two uncalled helpers that name deleted symbols, as the guide lists' --integration-repair 'CLAUDE.md=context_budget_rerecord.py apply --advance-provenance' --integration-repair 'tests/fixtures/skill-behaviour/context-budget.json=context_budget_rerecord.py apply --advance-provenance' --integration-repair 'tests/test_skill_behaviour.py=context_budget_rerecord.py apply --advance-provenance'`, exit 0 (launch step `02-collect`), admitted HEAD `45a2e902c8dbc7b0f9888d651099731cd9767d1c`; merged with the wave collection `.plumbrule/tmp.noindex/waves/obs-r1-w1/collect.json`. I ran `round_evidence.py admitted-state` over both collections with my own native record (exit 0, three writer rows) and `protected_runtime_record.py` with that state, the dispatch calls and the launch context (exit 0); `--validate` on the record printed `valid`.
- **Routing receipt:** Source/open set: `docs/audits/pragmatic-review-report-v183.md#CR-01`, no prior verification and no target IV. Route `Workflow agent(prompt, {label, phase, model, effort})`, authority final, capability independent verification, rung standard/promoted `claude-opus-5-6` high. Expected base and started HEAD `45a2e902c8dbc7b0f9888d651099731cd9767d1c`. Workspace: the dedicated clean checkout `.plumbrule/tmp.noindex/waves/obs-r1-w1/verify-target`, read-only for this verifier. Gates, probes, readings and comparisons ran in clean clones at `45a2e902c8dbc7b0f9888d651099731cd9767d1c` under `verifier_scratch`, with a clone at `5c3c34feb1472aa9a11470e5eda61131fa9253fb` as the before side. Execution owner `verifier:obs-verify-r1-1798023736`, verdict owner `verdict:obs-verify-r1-1798023736`. Fallback none; escalation none.
- **Cost vector:** prompt/context bytes: 111607 B (the 37725 B bound payload plus the three bound originals, 10826 B, 55553 B and 7503 B, each read once in full through `context_packet.py read-source`). Wall clock from native admission `2026-12-23T11:05:14.750Z` to this draft about 2992 s, of which 2,002 s waited for the host gate lock. One fresh launch, no children, no retry of the launch. Runtime tokens and spend: unavailable (not exposed to this run). No runtime cost receipt is embedded because not every attempt's local values are measured here.
- **Managed-probe capacity evidence:** Limits `--max-live-owners 2`, `--max-managed-bytes 2000000000`, `--min-free-bytes 10000000000`. Conservative estimate 125128704 B allocated for batch a and 125132800 B for batch b, by `git ls-tree` blob sizes rounded to the 4096 B allocation unit plus directory and `.git` overhead. Managed allocated bytes 0 before each batch, 124395520 B and 124395520 B after allocation; one live owner at a time. One earlier batch b call was refused before capacity admission (`external temporary placement resolves inside a Git checkout or repository`), because my scratch directory lies inside this repository; nothing ran in it. It was repeated with the host's ordinary temporary root and admitted.
- **Managed-probe owner closeout:** `verifier:obs-verify-r1-1798023736`, both admitted batches: `clean` true, `lease_absent` true, `path_absent` true, `registration_absent` true, `resource_path_absent` true, `proof_error` null; 7 of 7 mutations restored and verified.
- **Source-integrity evidence:** The target checkout read the same before the first probe and after the last gate (SHA-256 prefixes): head 45a2e902c8dbc7b0f9888d651099731cd9767d1c tree 47d86335baf8810494554171b22320d3606aaf3c index 47d86335baf8810494554171b22320d3606aaf3c; status 0 ignored 0; refs 615 bdd0de20f7307dcd; config 57296cbafddbc4cb; worktrees 8d7a2ea49c9cd37d; tracked f27bf843e80c6d72. `diff` of the two snapshots printed nothing. The gate clone and the probe clone each had 0 porcelain lines at the end.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/observer-removal/references/scratch_workspace.py audit --repo verifier/read-clone --assert-clean --json` exit 0 after the last batch: `managed_path_count` 0, `managed_registered_count` 0, `logical_bytes` 0, `allocated_bytes` 0, `rows` [], `duplicate_owners` [], `registry_path_divergence` [], `private_object_stores` [].

## Protected independent admission

```json
{"admission_started_at":"2026-12-23T11:05:14.750Z","admitted_writer_rows":[{"final_head":"bb7ec05b0d39e9fca735b9b7d885a78773cd60b1","joined_at":"2026-12-23T09:20:28.871410+00:00","owner":"a3d0c97ad29302b60","terminal_receipt":{"actual_changed_paths":["references/finding_guard.py","references/optimization-shadow-contract.md","references/review-lifecycle.md","tests/test_finding_guard.py","tests/test_foreign_repo_gate.py","tests/test_lifecycle_gate_dispatch.py","tests/test_runtime_execution_contract.py","tools/lifecycle_gate_dispatch.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"5c3c34feb1472aa9a11470e5eda61131fa9253fb","final_head":"bb7ec05b0d39e9fca735b9b7d885a78773cd60b1","owner":"a3d0c97ad29302b60","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"45a2e902c8dbc7b0f9888d651099731cd9767d1c","joined_at":"2026-12-23T11:02:17.405127+00:00","owner":"orchestrator:integration-final-45a2e902c8db","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261223-1000-stages-20261223-0950.md","docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md"],"cards":[],"collector_status":"normal","expected_base":"22601b37cc0b34332a993f091df0fc38520fb56f","final_head":"45a2e902c8dbc7b0f9888d651099731cd9767d1c","owner":"orchestrator:integration-final-45a2e902c8db","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"22601b37cc0b34332a993f091df0fc38520fb56f","joined_at":"2026-12-23T09:21:58.687305+00:00","owner":"orchestrator:integration-w1-22601b37cc0b","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","references/finding_guard.py","references/optimization-shadow-contract.md","references/review-lifecycle.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_finding_guard.py","tests/test_foreign_repo_gate.py","tests/test_lifecycle_gate_dispatch.py","tests/test_runtime_execution_contract.py","tests/test_skill_behaviour.py","tools/lifecycle_gate_dispatch.py"],"cards":[],"collector_status":"normal","expected_base":"5c3c34feb1472aa9a11470e5eda61131fa9253fb","final_head":"22601b37cc0b34332a993f091df0fc38520fb56f","owner":"orchestrator:integration-w1-22601b37cc0b","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-6","admitted_writer_owners":["a3d0c97ad29302b60","orchestrator:integration-final-45a2e902c8db","orchestrator:integration-w1-22601b37cc0b"],"execution_owner":"verifier:obs-verify-r1-1798023736","expected_base":"45a2e902c8dbc7b0f9888d651099731cd9767d1c","issued_at":"2026-12-23T11:05:14.750Z","no_history_run_id":"a83ff66784b7b3f40","verdict_owner":"verdict:obs-verify-r1-1798023736"},"dispatch_payload_binding":{"envelope_sha256":"7381f771f6c899eebe124ca0303cfc84c3ea4ef348eb5023659f32b726a7eec7","expected_base":"45a2e902c8dbc7b0f9888d651099731cd9767d1c","instruction_sha256":"f9bee4ff572eb3e264acc1d035f69ef0dc325ed726fe284e7394a7cc797117f0","native_message":"opaque","payload_bytes":37725,"payload_encoding":"plaintext-utf8","payload_sha256":"f6d81570bf36e06bd3ae4451151e7f7bbdfca7e70fce65c8c02c087c5218fba4","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":10826,"path":"docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md","sha256":"2a1bdb8a3c76513aa8673d10d0af83424637d34bc329b199e86342320b3e5728"},{"bytes":55553,"path":"docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md","sha256":"6ac12352d9518e08ad165fd16db3d877b621cc6073d8876f716965877481eae2"},{"bytes":7503,"path":"docs/audits/pragmatic-review-report-v183.md","sha256":"fefa3afcdb94a2adf3fb4e324609c1c8d22b5c5bc632f052443bdcc22653e020"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/observer-removal"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-6"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7634/7634; `45a2e902c8dbc7b0f9888d651099731cd9767d1c`. Run by this verifier in the clean clone `verifier/gate-clone`; log `verifier/full-block.log` 27106 B SHA-256 `78f025eaec4245c9fd66c5c124cb7961f7c31b8ac590b6ee3bb3e16b7d232621`. Reuse of the integration run was refused by `gate-reuse` (gate input changed: the stage table, committed after the integration head). |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/obs-r1-w1/close-round/quality-gates.sh` (the eleven gates of the published block, read before use) exit 0; stages 11/11; `45a2e902c8dbc7b0f9888d651099731cd9767d1c`. Run by this verifier in the same clone and the same lock hold, after the full run; same log. Reuse refused for the same reason. |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `45a2e902c8dbc7b0f9888d651099731cd9767d1c` |

`round_evidence.py gate-reuse --measured 22601b37cc0b34332a993f091df0fc38520fb56f` with the implementation report, each gate's name and command, and the launch environment `gate-environment.json` (SHA-256 `b8cf76d8e7cf72630a40bf7870a6bd7b79e2b09947b43c9696be27f1b4ee0784`) exited 1 for both gates: `gate input changed: docs/cycle-state/review-cycle-delivery-20261223-1000-stages-20261223-0950.md (no committed boundary .plumbrule/full-gate-boundary.json declares it unread)`. The implementation report itself was admitted as receipted. Both gates therefore ran as one block, `/bin/sh verifier/full-block.sh`, under one `round_evidence.py gate-run` (2026-12-23T11:40:43Z to 2026-12-23T11:54:52Z, exit 0). It printed `Ran 7634 tests in 626.8s across 197 modules (0 failed)`, an empty `Failing records:` set, `LANE modules=11 differential=0 held=0 stale=0 flaky=0` and `QUALITY GATES OK`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 7 |
| DoD points met | 7 (100%) |
| Tests required | 4 named scenarios (one unit, three integration) |
| Tests existing | 4 (100%) |
| Tests passing | 7634 / 7634 |
| Falsifiability samples recorded | 1 of 1 walked cards; 7 managed mutations, 7 reddened |
| Branch coverage (changed files) | whole-file, from my run: `references/finding_guard.py` 94%, `tools/lifecycle_gate_dispatch.py` 83% |
| Mutation score (changed files) | N/A — no mutation tool is configured |
| New findings (holistic audit) | 0 |

## Completion score: 100%

One verified card out of one.

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1` | verified | `45a2e902c8dbc7b0f9888d651099731cd9767d1c` — the source reading prints nothing with exit 1 (seven files at `5c3c34feb1472aa9a11470e5eda61131fa9253fb`); every named symbol has 0 matches; exactly the nine named tests left; the before/after comparison of 390 cases on 13 repository copies has 0 differences; my full run passed 7634/7634; seven managed mutations of kept behaviour each reddened their test. |

## Verification chain

- Report under test: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-verify-report-20261223-1255.md`
- Attempted set: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1`
- Re-measured set: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No Definition of Done bullet of the guide names a probe, so this table carries no row; the managed mutations below are the falsifiability sample.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1` | 4 | 3 of 4, above S=ceil(sqrt(4))=2 — ordered A: `T1` the changed contract fragment, `T2` the renamed test's assertion, `T3` and `T4` the two assertions of the moved test; sampled `T1` (VPROBE-01), `T2` (VPROBE-02), `T4` (VPROBE-03). Outside A, four kept tests that lost only an observer or digest assertion: `K1` (VPROBE-04), `K2` (VPROBE-05), `K3` (VPROBE-06), `K4` (VPROBE-07). Singleton mode, no evidence plan; 7 baselines and 7 mutations | VPROBE-01 `references/optimization-shadow-contract.md` `a digest of the normalized stdout plus normalized stderr.` → `a digest of whatever each arm printed.` • VPROBE-02 same file `the value is re-extracted from the closed producer output` → `the value is taken as the caller gave it` • VPROBE-03 `references/finding_guard.py` `and "\t" not in cell` → removed • VPROBE-04 `_parse_corpus` pool input `arguments,` → `arguments[:-1],` • VPROBE-05 `tools/lifecycle_gate_dispatch.py` `print(_plan_json(plan), flush=True)` → removed • VPROBE-06 `_reader_batch_key` `return (command.argv[0], command.workdir, command.env)` → `return None` • VPROBE-07 `commands_for_gate_ids` gains `argv = argv + (subject,)` | VPROBE-01 `test_the_surviving_b0_procedure_is_closed` • VPROBE-02 `test_producer_evidence_cannot_be_hidden_or_self_authored` • VPROBE-03 `test_naming_mentions_matches_reader_visible_on_commonmark_edge_cells` • VPROBE-04 `test_the_pool_route_and_the_serial_route_return_the_same_parse` • VPROBE-05 `test_successful_dispatch_commits_exactly_its_artifact_and_prints_sha` • VPROBE-06 `test_one_process_runs_every_staged_reader_in_gate_order` • VPROBE-07 `test_the_staged_subject_binding_leaves_the_executed_transcript_unchanged` | byte-identical, 7/7 restorations verified |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/pragmatic-review-report-v183.md#CR-01` | `git grep -ciE -e 'optimization.observer' -e 'observer.json' -e 'read_?observer' -e '_observed_reader' -e 'gate_?transcript' -e 'gate_observer' -- tools references tests` from the toolkit root — proxy: a line holding one of the mechanism's names; negative control: a planted `tools/zz_probe.py` line `OBSERVERS = "process observer"` -> not printed | prints nothing, exit 1 | `45a2e902c8dbc7b0f9888d651099731cd9767d1c` |

The command ran verbatim from the root of a clean clone. At `5c3c34feb1472aa9a11470e5eda61131fa9253fb` it printed the seven files and counts the source records. The declared negative control, a planted `tools/zz_probe.py` holding `OBSERVERS = "process observer"`, was not printed (exit 1). The same file holding `# --observer-json` was printed as `tools/zz_probe.py:1`, so the reading can still find the mechanism.

---

## Per-card verification

### IMPL-1 — delete the --observer-json line and everything that serves only it ✅

**Status:** Both flags and everything that existed only for them are gone, and no live behaviour changed in any case I measured.

**DoD checklist:**
- [x] The reading ran verbatim at `45a2e902c8dbc7b0f9888d651099731cd9767d1c`.
- [x] It prints nothing and exits 1.
- [x] Every symbol named in steps 1 and 2, the `canonical_parser_calls` field and the three `role_fixture_*` helpers has 0 matches in `tools/`, `references/` and `tests/`; `ruff check`, `ruff format --check` and `mypy` exit 0 in my quality gates.
- [x] No verdict, refusal, exit status or ordinary output changes. I compared `main` in both files statement by statement after unparsing: the only differences are the option, its refusal, its two terms in the dispatcher's option conflicts, the observer globals and the observer output. The before/after comparison covers `check`, `open`, `closed`, `cards`, `gate-plan` and the dispatcher on clean, staged, rewritten, deleted and malformed input: 390 cases on 13 repository copies, `5c3c34feb1472aa9a11470e5eda61131fa9253fb` against `45a2e902c8dbc7b0f9888d651099731cd9767d1c`, 0 different, 149 of them refusals. A second run on `perfect-anything` with the full reader gates had 34 cases, 0 different.
- [x] Exactly nine tests left, the ones step 4 names, by an AST comparison of test names in the four modules. One test was renamed and one moved. Both are listed under Tests.
- [x] Nothing was added in place of the mechanism: no new function or class in either product file. `references/finding_guard.py` 249065 → 242403 B and 2489 → 2413 statements; `tools/lifecycle_gate_dispatch.py` 96661 → 87187 B and 1001 → 887 statements.
- [x] The eight named modules pass inside my whole-tree run.

**Tests:**
- Unit: ✅ `test_naming_mentions_matches_reader_visible_on_commonmark_edge_cells` is AST-identical in its new class `NamingMentionsEdgeCellTests` (VPROBE-03).
- Integration: ✅ `CorpusParseFanOutTests` (VPROBE-04), `ReaderBatchTests` (VPROBE-06) and the dispatcher's commit test (VPROBE-05) pass without their observer assertions and still fail when the behaviour breaks.
- Renamed: `test_producer_observer_lines_cannot_be_hidden_or_malformed` is now `test_producer_evidence_cannot_be_hidden_or_self_authored`. It lost the one case whose sentence step 3 deletes; its three other cases are unchanged (VPROBE-02).

**Edge cases:**
- ✅ A corpus large enough for the worker pool returns the same artifacts and errors as the serial route: the pool test, and equal `check` output on this repository's own history before and after.
- ✅ `check` without a Git HEAD prints the same warning before and after, and still refuses a report whose attempted-card subset disagrees with its Card results (exit 1 on both sides, output byte-equal).
- ✅ `--execute --then-commit` still prints the plan first and the commit last (VPROBE-05).

**Architecture:** ✅ A deletion inside the existing modules. `_ParsedArtifact` stays, as the guide settles.

**Convention fit:** ✅ The card adds no symbol except the test class `NamingMentionsEdgeCellTests`; `search` → none.

---

## Holistic audit

### Consistency across cards — ✅

There is one card. The code, both reference texts and the tests agree: no reference describes an output the code no longer prints. The rule about a producer-owned raw stream stays in `references/optimization-shadow-contract.md`, as step 3 asks.

### Regressions — ✅

My full run at `45a2e902c8dbc7b0f9888d651099731cd9767d1c` ran 7634 tests across 197 modules with no failing record. That is the guide's expected 7,634: 7,643 less the nine named tests. The comparison harness is the delivery's own script, which I read first and ran from my own copy with this repository added to its list. As its control, a dispatcher I altered on purpose gave 10 differences in 30 cases. No earlier verification exists for this guide, so no downgrade is possible.

### Missed aspects — ✅

`CR-01` is the source's only finding. No line in `~/.claude` settings, hooks, commands, agents or workflows, `~/.codex` configuration and hooks, `~/.local/bin` or `~/.config/plumbrule` names the flag. Both commands now answer `--observer-json` with `unrecognized arguments` and exit 2. Orchestration code fell from 4412141 B to 4396005 B, 16136 B less. The items the source priced and kept, `--reader-route` among them, are unchanged.

### Implementation cleanliness — ✅

No debug output, TODO or commented code in the diff, and no edit to `version.txt`, `CHANGELOG.md` or any `SKILL.md`. `CLAUDE.md` changed only in the two re-recorded context figures. Advisory, no finding: `test_the_staged_subject_binding_leaves_the_executed_transcript_unchanged` and `test_the_plants_change_neither_the_resolved_argv_nor_its_hash` still name a transcript and a hash that no longer exist. Their assertions are correct, and the implementation report discloses the names. `NamingMentionsEdgeCellTests` keeps the end-to-end level of the class it left although it runs in process.

### Quality metrics — ✅

Quality gates from my run, in published order: `references/finding_guard.py` 94% (floor 91), `tools/*` 88% (83), `references/scratch_workspace.py` 88% (83), `references/review-cycle-phase-contract.py` 88% (85), `references/learning_report_guard.py` 98% (95); `finding guard: ok (2184 findings, 1961 cards, 81 open); 2394 artifacts in scope, 2394 Git-visible, 0 changed since the base`; orchestration code 4396005 B under 4420000 B; ruff format, ruff check, mypy and shellcheck exit 0. No mutation tool is configured. Changed-line branch coverage was not measured; the full run is the coverage run.

### Security & performance of new code — ✅

No new code path, input or loop. The guard no longer wraps every Markdown read in a counter.

---

## Findings (sorted by severity)

No new target IV, no earlier target IV to carry or resolve, and no new finding requiring planning.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"The one live test inside the deleted class was kept: its body is AST-identical in its new class, and managed mutation VPROBE-03 of _naming_mentions reddened it there. The commands_for_gate_ids docstring no longer names a deleted digest.","rule":"Think Before Coding","subject":"tests/test_finding_guard.py NamingMentionsEdgeCellTests"},{"decision":"pass","evidence":"The before/after AST comparison finds no added function or class in either product file. finding_guard.py falls from 2489 to 2413 statements and lifecycle_gate_dispatch.py from 1001 to 887; no alias, flag tolerance or absence test was added.","rule":"Simplicity First","subject":"references/finding_guard.py _parse_one, _parse_corpus, main"},{"decision":"pass","evidence":"Unparsed statement by statement, main in both files differs only by the option, its refusal, its two terms in the option conflicts, the observer globals and the observer output. The diff touches the eight card files plus the three context re-record outputs and round documents.","rule":"Surgical Changes","subject":"tools/lifecycle_gate_dispatch.py main"},{"decision":"pass","evidence":"The source reading prints nothing with exit 1 at 45a2e902 and seven files at 5c3c34fe. Seven managed mutations of live behaviour, VPROBE-01 to VPROBE-07, each reddened the kept test that pins it.","rule":"Goal-Driven Execution","subject":"tests/test_lifecycle_gate_dispatch.py, tests/test_runtime_execution_contract.py"}],"measurement":{"base":"5c3c34feb1472aa9a11470e5eda61131fa9253fb","changed_paths":[{"base":{"blob_oid":"44822e1020fa949a541834fffead206e58200539","bytes":87972,"sha256":"1a693a235920c81bde42504ac03fd0d5cdd42c10b72462c4d6215eff56d7168a"},"head":{"blob_oid":"03813096c347e9b803b0ebaea67ca160288b6762","bytes":87972,"sha256":"f486aa95afcfeeae57bc3e71eb4d9e0c43a58c42de05b4c0fe6e370f6810c441"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":{"blob_oid":"8f4d192707fe9fab68d8ea59f6e11183f2898a29","bytes":603,"sha256":"17fa9c85bfe8b9f892f23579efbd5d089b63707923af8e2732eed2c77e2c6ef1"},"head":{"blob_oid":"db2de7eab836bec5626a6fb5c50205b869aa5b25","bytes":869,"sha256":"03f97b83a071167b22c9583016c338f2c828d2b154dfd6404c09d4dfbe9ac76e"},"old_path":"docs/cycle-state/review-cycle-delivery-20261223-1000-stages-20261223-0950.md","path":"docs/cycle-state/review-cycle-delivery-20261223-1000-stages-20261223-0950.md","status":"M"},{"base":null,"head":{"blob_oid":"0a67d7580f1aa8aeedadb90d6d5576055a92726a","bytes":55553,"sha256":"6ac12352d9518e08ad165fd16db3d877b621cc6073d8876f716965877481eae2"},"old_path":null,"path":"docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md","status":"A"},{"base":{"blob_oid":"1593a6689a2b3844435d64928b969db7cd150c37","bytes":249065,"sha256":"d5827c521142ee7c0a990a208330a046b2bf0fe67974f8baa43247021e6c66ba"},"head":{"blob_oid":"93210b4f0fecf243de05467d14b12c38b422b84b","bytes":242403,"sha256":"768504c4cc1a40eaa4d42fee2ca92d02341cbeee7352521f25e885672fe495b0"},"old_path":"references/finding_guard.py","path":"references/finding_guard.py","status":"M"},{"base":{"blob_oid":"0f73d36260402d66873b6430b6d5e0376426a578","bytes":10215,"sha256":"010580d55e3832a58bf1251a84f12ab46a3783a1b573516e6e941e2400772277"},"head":{"blob_oid":"d38828a81ab95116d8c78df62a9fe7c7c725fe1c","bytes":9699,"sha256":"8784694459de73091f188312ff775c69ad316901093cea5cae17459c5d4863c1"},"old_path":"references/optimization-shadow-contract.md","path":"references/optimization-shadow-contract.md","status":"M"},{"base":{"blob_oid":"c786c5907d158ec01689322fdf4cea9cc8116ebb","bytes":41946,"sha256":"09d9a4930fc19bd10cbbf27f84cec6d311b7fdc8c5d35e485244f865faa0c459"},"head":{"blob_oid":"015f65d8fb20a9549767f8cff62b2b3746866736","bytes":41092,"sha256":"7b0241c305fb61e86f825fd95bb939675eadb565346b6ad289fe2a3b18bec431"},"old_path":"references/review-lifecycle.md","path":"references/review-lifecycle.md","status":"M"},{"base":{"blob_oid":"dd3dc4bbb85bbe49ea78ecc145faed686ef212de","bytes":125079,"sha256":"c06ac92a822347b33806e2e6bd20fcfff5ec9626c2b46599b10a7e874a62a992"},"head":{"blob_oid":"42d1498567f2e8b7c2c2847c89b3f4e130fc92f3","bytes":125278,"sha256":"a90a402f6c6da1852a02ec8fae41311cfd908c6c1921643b94e679fc03e1f8a4"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"},{"base":{"blob_oid":"83fcfca7af98e293019a06c186bee347193f5dbd","bytes":417358,"sha256":"d066b1e03fe17e56fae43c44a64b2afe2ae4177cec242c00ce79f35afd6bc6a0"},"head":{"blob_oid":"eb3dcd94e5155df2dddaede2f6a4f18959a9db23","bytes":410965,"sha256":"d36d68233bc20acc08dd4147d78c52ef54a02c76ccc72bc2a9ee4d3c6d783e79"},"old_path":"tests/test_finding_guard.py","path":"tests/test_finding_guard.py","status":"M"},{"base":{"blob_oid":"6c0d83eac3849a599443c6262799a4fd4a97e250","bytes":100542,"sha256":"97fb9b371b63302cdd3e5849bf269921554b986964c079288342df9972ab6e3a"},"head":{"blob_oid":"a20a1f4421f6ffd4c33a08a2e62c08285acdbccf","bytes":100428,"sha256":"ddc9054e7f8ffe12e38677f66df8ce4f6612438eede1921be4aa6e550c36c0d5"},"old_path":"tests/test_foreign_repo_gate.py","path":"tests/test_foreign_repo_gate.py","status":"M"},{"base":{"blob_oid":"d77bd69b0e1d83cb2beb64f8b86460dcdcceb710","bytes":226122,"sha256":"96f6ae8b2626c8cee1186b82aae599a718faf77aaf5d884ef5002d623819cea3"},"head":{"blob_oid":"7a1aa0b9b88750bc16e5480d29612f350787f7a0","bytes":217619,"sha256":"8c54638f06b8894fc955afaabf5f6e61acd9f079c160895015c0efb0dc98fcf2"},"old_path":"tests/test_lifecycle_gate_dispatch.py","path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"base":{"blob_oid":"a6ab54088bf97c61af5e0673c2427984a0ec3ae4","bytes":649207,"sha256":"3226a7e357f8c3acea5147f56e886b201b099c72c1f75b16ca86afc7ead83427"},"head":{"blob_oid":"e0937051b022cba341b511808f5d80c54c40d2c1","bytes":647797,"sha256":"ba14a541c9311894472a8f75dc1f33a1510e7e3845777178ddd5384690e31a39"},"old_path":"tests/test_runtime_execution_contract.py","path":"tests/test_runtime_execution_contract.py","status":"M"},{"base":{"blob_oid":"e14176fc6e237d5b4df79f16915207b196ed4c55","bytes":499669,"sha256":"4496411300d737686fd94c066734a13c9716f1d9624ec4baf4453e04f0bb0f80"},"head":{"blob_oid":"d4f1022a82c762caf46bcdc087edc77b8bf7b26b","bytes":499669,"sha256":"38d92582df59bc9c809c9dd1d50803030a3812cac450edd8d7ffeb0b9f4eed51"},"old_path":"tests/test_skill_behaviour.py","path":"tests/test_skill_behaviour.py","status":"M"},{"base":{"blob_oid":"fc56ea39369a7b7947f08122a342ba69b5c77c2b","bytes":96661,"sha256":"471d4d8f9a958949f680c1fbda074382301e8f8eb1dbbba99b50062e67cf7206"},"head":{"blob_oid":"3ab7c217cf4a1d0db121cb6b6411a9dc9741b10b","bytes":87187,"sha256":"d3f17acaf6f2d79c8498341b99a5b652ba00710ad7db0f34af9ba9d9eb463e91"},"old_path":"tools/lifecycle_gate_dispatch.py","path":"tools/lifecycle_gate_dispatch.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"93210b4f0fecf243de05467d14b12c38b422b84b","bytes":242403,"sha256":"768504c4cc1a40eaa4d42fee2ca92d02341cbeee7352521f25e885672fe495b0"},"metrics":{"code_lines":4745,"comment_lines":341,"comment_to_code":"341/4745","longest_comment_block":{"end":3250,"lines":16,"start":3235},"parser":"python-tokenize"},"path":"references/finding_guard.py","status":"M"},{"head":{"blob_oid":"eb3dcd94e5155df2dddaede2f6a4f18959a9db23","bytes":410965,"sha256":"d36d68233bc20acc08dd4147d78c52ef54a02c76ccc72bc2a9ee4d3c6d783e79"},"metrics":{"code_lines":8844,"comment_lines":360,"comment_to_code":"360/8844","longest_comment_block":{"end":1479,"lines":18,"start":1462},"parser":"python-tokenize"},"path":"tests/test_finding_guard.py","status":"M"},{"head":{"blob_oid":"a20a1f4421f6ffd4c33a08a2e62c08285acdbccf","bytes":100428,"sha256":"ddc9054e7f8ffe12e38677f66df8ce4f6612438eede1921be4aa6e550c36c0d5"},"metrics":{"code_lines":2166,"comment_lines":52,"comment_to_code":"52/2166","longest_comment_block":{"end":408,"lines":10,"start":399},"parser":"python-tokenize"},"path":"tests/test_foreign_repo_gate.py","status":"M"},{"head":{"blob_oid":"7a1aa0b9b88750bc16e5480d29612f350787f7a0","bytes":217619,"sha256":"8c54638f06b8894fc955afaabf5f6e61acd9f079c160895015c0efb0dc98fcf2"},"metrics":{"code_lines":4460,"comment_lines":275,"comment_to_code":"275/4460","longest_comment_block":{"end":3440,"lines":31,"start":3410},"parser":"python-tokenize"},"path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"head":{"blob_oid":"e0937051b022cba341b511808f5d80c54c40d2c1","bytes":647797,"sha256":"ba14a541c9311894472a8f75dc1f33a1510e7e3845777178ddd5384690e31a39"},"metrics":{"code_lines":12455,"comment_lines":957,"comment_to_code":"957/12455","longest_comment_block":{"end":2845,"lines":54,"start":2792},"parser":"python-tokenize"},"path":"tests/test_runtime_execution_contract.py","status":"M"},{"head":{"blob_oid":"d4f1022a82c762caf46bcdc087edc77b8bf7b26b","bytes":499669,"sha256":"38d92582df59bc9c809c9dd1d50803030a3812cac450edd8d7ffeb0b9f4eed51"},"metrics":{"code_lines":9989,"comment_lines":314,"comment_to_code":"314/9989","longest_comment_block":{"end":4076,"lines":13,"start":4064},"parser":"python-tokenize"},"path":"tests/test_skill_behaviour.py","status":"M"},{"head":{"blob_oid":"3ab7c217cf4a1d0db121cb6b6411a9dc9741b10b","bytes":87187,"sha256":"d3f17acaf6f2d79c8498341b99a5b652ba00710ad7db0f34af9ba9d9eb463e91"},"metrics":{"code_lines":1924,"comment_lines":134,"comment_to_code":"134/1924","longest_comment_block":{"end":247,"lines":28,"start":220},"parser":"python-tokenize"},"path":"tools/lifecycle_gate_dispatch.py","status":"M"}],"head":"45a2e902c8dbc7b0f9888d651099731cd9767d1c","repository_distribution":{"longest_comment_block":{"count":291,"max":107,"median":"2/1","p90":11},"ratio":{"count":291,"max":"127/188","median":"3/289","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

✅ **Implementation complete** — `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1` is verified at `45a2e902c8dbc7b0f9888d651099731cd9767d1c`, no target IV is open, and all three global checks are green. The source effect reads its target here; the closing outcome review remains owed. The tree merged with release 16.13.10 was not measured, and nothing was installed or released.

## Suggested CLAUDE.md Updates

None required by this verification.

## Handoff

- Source: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`, `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-impl-report-20261223-1157.md`, `none`
- Scope: `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md#IMPL-1`
- State: `verified`
- Evidence: `45a2e902c8dbc7b0f9888d651099731cd9767d1c` and `python3 tools/concurrent_test_run.py` (7634 tests, exit 0), plus seven managed mutations under `verifier:obs-verify-r1-1798023736`, all reddened and restored
- Next: `none`
