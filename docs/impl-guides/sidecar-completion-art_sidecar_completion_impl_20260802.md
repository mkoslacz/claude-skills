# Implementation Report — Sidecar completion

## Semantic retrieval

- **Semantic summary:** Completed the sidecar continuity boundary around the already-verified content-addressed/CAS storage core: transport, repository authority, worktree ownership, bounded GC lifecycle, revision-bound artifact truth, correction records, and evidence circuit. The result is implemented and unverified.
- **Delivery state:** `implemented` / `unverified`; all fourteen guide cases remain open. In particular, the prior aggregate failed evidence on `case_46af27ef65ad6c5af15469be` is not overwritten by its third attempt's unverified progress record.
- **Provenance:** source guide `art_sidecar_completion_plan_20260801`, raw digest `sha256:088f0f12943137ff3c279aec7d77c49cc24a812a770dd124e1013242ed61bca3`, immutable document `git:f5ceff6f58ab0674e6ee4325b44ce63b5f482d61`, graph-authoritative semantic ref `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55`, source artifact `art_lineage_self_movement_verify_20260801`.
- **Live/deployment boundary:** no version bump, push, merge to `main`, release, deployment, verification record, or case closure occurred in this run. The earlier one-time backup push remains historical; no new origin push was performed.
- **Retrieval terms:** sidecar transport; Git common-dir authority; immutable transaction refs; compare-and-delete; bound-revision artifact integrity; evidence gate; continuity circuit; unverified implementation.

## Immutable source binding and result

| Field | Bound value |
|---|---|
| Guide artifact / run | `art_sidecar_completion_plan_20260801` / `run_sidecar_completion_plan_20260801` |
| Guide document / bytes | `docs/impl-guides/sidecar-completion-art_sidecar_completion_plan_20260801.md` at `git:f5ceff6f58ab0674e6ee4325b44ce63b5f482d61`; `sha256:088f0f12943137ff3c279aec7d77c49cc24a812a770dd124e1013242ed61bca3` |
| Report artifact / run | `art_sidecar_completion_impl_20260802` / `run_sidecar_completion_impl_20260802` |
| Source frontier before this report | `evt_sidecar_completion_round_4_integration_20260802` (`sha256:089c471ea8668bac076d61c8b3a988b93f02535dbd610ab7d9d8beddfb60e65b`) |
| Result ref set R | `repo_claude_skills` / `toolkit` / `git:6459df144727e88c0a343db079b9856743baa220` / `git-tree:dfc5192168e715e9bdbee6ab2f29b8382b339bc7` / `sha256:ecd1779fa66e23a370d32e8e19eafbcb766e0b0b0840f86ccb7e3559023e36da` |
| Toolkit version | `4.1.0`; not bumped |

The graph sidecar was the sole authority for this report. No source identity was inferred from `latest`, a branch name, or a filesystem path.

## Results by workstream

| Stream | Attempt / hypothesis | Cases | Implemented result | Integration |
|---|---|---|---|---|
| A — transport and authority | `attempt_sidecar_transport_authority_20260801` / `hyp_d5888a9f519025b7` (`sha256:d5888a9f519025b7f0353684f0e520b90a744c2c1d729a6ab0c26d2202bf9531`) | `case_56c0f436bccea8738f86844f`, `case_47524970fd9fc79224200658`, `case_498acc7540a436dcfe7484fd`, `case_f0a60e3b381c01af80c726c5` | Public push/fetch transport, canonical common-dir plane, linked-worktree ownership/handoff, immutable fetch controls | Round 1 `cherry_pick`, `evt_sidecar_completion_round_1_integration_20260801` |
| B — runtime and recovery | `attempt_sidecar_runtime_recovery_20260801` / `hyp_081545449409802f` (`sha256:081545449409802fe34faef38a32993bc8fc0ee101d5602f292cc8bb3b8f32c7`) | `case_85cc7d9761269d97735397e3`, `case_6f1e5124c22560aa5f711445`, `case_0243bfd996152029c716e848`, `case_291b88e4d7a0786e89142e32`, `case_2b0f4f0af329f6dc7f71714e` | Batched sidecar reads, cutover/recovery lifecycle, public `gc` compare-and-delete route, refusal/mutation inventory | Round 2 `cherry_pick`, `evt_sidecar_completion_round_2_integration_20260802` |
| C — artifact truth | `attempt_artifact_binding_truth_20260801` / `hyp_d07e6a0af4661f6a` (`sha256:d07e6a0af4661f6ae8dc95e0b2c5173bd2b72c8c8da16c8a6a01812ec4044ac9`) | `case_bddf05f472afc4a415d56d70`, `case_839ed0d62efb2e9c42929a2c`, `case_0421ac18ab12a17de400b1da` | Revision-bound bytes, append-only eight-binding correction, settlement contract record | Round 1 `cherry_pick` |
| D — captured evidence | `attempt_sidecar_evidence_capture_20260801` / `hyp_a6950caaa544cbc3` (`sha256:a6950caaa544cbc3fd4408ad312568c09c702780435a8ab97fec7eb2d466c032`) | `case_7a4bdc324dbeca8fd6595150` | Compiler-issued evidence keys and captured two-session, adversarial, and validator controls | Round 3 evidence-only identity binding, not code arrival |
| E — continuity circuit | `attempt_sidecar_circuit_completion_20260801` / `hyp_07c1d8df777458f4` (`sha256:07c1d8df777458f4dd552c0862da1a11a79140be475c35bd96f66f359ffdf893`) | `case_46af27ef65ad6c5af15469be` | Third-attempt complete hermetic continuity matrix around A–D; no storage-core redesign | Round 4 evidence-only identity binding, not code arrival |

All five attempts have `work_state=implemented` and `evidence_state=unverified`; no verification event or outcome mutation was emitted.

## Source changes and integration repair

| IMPL | Result |
|---|---|
| IMPL-1–4 | `cad9445` established sidecar transport, canonical repository-plane discovery, linked-worktree ownership, and create-only fetch semantics. |
| IMPL-5–9 | `77f1098` added runtime/recovery coverage, public `sidecar-remove-transaction`, compare-and-delete preflight/race refusal, and command refusal inventory. |
| IMPL-10–12 | `47207b7` and `e18a032` bound artifact validation to immutable revisions, corrected eight historic bindings append-only, and completed settlement bindings. |
| IMPL-13 | Evidence-only controls and report records; no independent source patch. |
| IMPL-14 | Evidence-only third-attempt acceptance matrix; no independent source patch and no storage-core redesign. |

`a8ef602` repaired genuine integrated-gate defects before final acceptance: the `CLAUDE.md` enumeration for `artifact_binding.py`, two lean-cutover prose residues, the stale E2E assertion that treated a dirty worktree as revision-byte mutation, real linter decomposition, and `run_gc` length. The E2E correction preserves the actual mismatch test while testing the intended bound-revision semantics. `6459df1` is mechanical full-project formatting plus one `UP012` lint correction. The sole mypy error is the unchanged baseline at `lineage/artifact_binding.py:263`; its equivalent expression exists in `8c8d522` at line 266.

### IMPL-7 deviation: authorized out-of-band delivery

The executable compare-and-delete slice was supplied uncommitted through the operator-authorized Claude Code channel after the policy boundary block described by `DEC-2026-08-02-sidecar-plan1-policy-boundary`. It was re-gated in its candidate worktree (28/28 module tests; sidecar+settlement 60/60; targeted removal controls), committed as `da5da02ed78aa3144a5afc98144d89ebc10f6a3d`, anchored by immutable tag `impl-save/B-da5da02ed78aa3144a5afc98144d89ebc10f6a3d`, handoff-validated, and freshly cherry-picked as `77f1098`. The route remains fixture-only for `sidecar-remove-transaction`; it was never used against the real graph.

### Recovery review of immutable `impl-save` anchors

The four old tags were left untouched. Content, rather than ancestry/patch-id, was compared against `main` per the operator decision.

| Anchor | Classification | Evidence / action |
|---|---|---|
| `1fa1dc3` | `[re-implemented]` | Functional handoff validation is present in `start-impl/tools/workstream_handoff.py` on `main` through fresh commits including `11051b8`; no integration. |
| `952c84a` | `[re-implemented]` | The relevant execution gate is present in `start-impl/tools/execution_contract.py` through fresh commits including `5aec12d`; no integration. |
| `5020467` | `[re-implemented]` | The corresponding functional behavior is present on `main` under fresh content commits; no integration. |
| `a00824c` | `[covered-by-open-case]` | “fail closed on non-primary Git layouts” belongs to open plane-oracle `case_47524970fd9fc79224200658`; it was material only for a fresh current-base attempt, never a merge or cherry-pick from the rejected branch. |

No anchor was `[genuinely-absent]`; therefore no missing-content stop or new finding admission was required.

## Acceptance matrix — IMPL-14

The hermetic driver `python3 /private/tmp/sidecar-plan1-E-matrix-20260802.py` exited `0`, emitted 10,200 bytes on stdout (`sha256:b43506e25b7be095b581b4f093cad728a14873c90403ae82991ba497213efbc8`), and emitted no stderr. It used temporary repositories and a local bare remote only.

| Row / responsible stream | Exact input → output refs | Command result / assertion |
|---|---|---|
| local append — A/B | `git:2d261d2e806a7873366b5dafc86ebecedc46e038` / `git-tree:8e0697108e748d078d00b4c978fd3cce857f1d27` / `sha256:c793d6aaa48bd4e4ce0b9543ad0027eafa63b9bd7428f86c7f081e09a0eea776` → same | `run_recorded` append completed and sidecar lint was complete. |
| owner worktree settlement — A/C | the preceding fixture ref → `git:3aa21cead631c7cc2e3004ac2408b8407e0fa260` / `git-tree:60130dee858bb5f41266784a7bd468cd2c5a5cd9` / `sha256:b20ce688e86efa97397d56fe64ac9c904b017495b2988de7b269de0446e0a029` | Ungranted finalizer refused exactly `SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED`; the same public finalizer succeeded after handoff and was reclaimed. |
| local-bare publication — A | linked settlement ref → same | Local bare namespace publish completed with four immutable transaction refs and no non-transaction ref. |
| clean-clone reconstruction — A/B | linked settlement ref → same | Fresh clone began with `[]`, fetched the namespace explicitly, reached the producer graph head `evt-e-matrix-settlement`, and lint was complete. |
| nested-root authority plane — A | linked settlement ref → same | Nested checkout resolved the same Git common directory and `sidecar` mode. |
| revision-bound lint — C | linked settlement ref → same | Dirty clone replacement still reported `verification_mode=bound_revision`, `integrity=verified_bytes`, and complete lint. |
| corrected historic receipts — C | R=`git:6459df144727e88c0a343db079b9856743baa220` / `git-tree:dfc5192168e715e9bdbee6ab2f29b8382b339bc7` / `sha256:ecd1779fa66e23a370d32e8e19eafbcb766e0b0b0840f86ccb7e3559023e36da` → same | Current graph lint was complete; exactly eight corrected bindings remained `verified_bytes` / `bound_revision`. |
| unrelated-movement negative — D/E | linked settlement ref → external `git:9b0825a38007eb89ab82da692ccba085bd04bb5a` / `git-tree:6a8a52165c6adab6abe6c998154b82851300b1bc` / `sha256:793c6ab8d662da374cf1a325f11ed6f64bb6039507dd575dbf87740e26da0f5e` | `root_review_preflight` returned exactly `stale` / `STALE_CODE_HEAD:source_ref_set`; graph heads did not move. |

## Record-required evidence

The following are captured outputs, not transcribed conclusions. The D records use the compiler-issued keys from brief `sha256:a99adc715edbd4ad7dd3cc4fb6b8b5c413bb0c7f2629369295a1cf7fd9c47408`.

<!-- start-impl-record-evidence: IMPL-1/sidecar_push_real_remote_census_and_clone -->
```text
..........................
----------------------------------------------------------------------
Ran 26 tests in 86.523s

OK
```

<!-- start-impl-record-evidence: IMPL-3/linked_worktree_owner_ref_controls -->
```text
..........................
----------------------------------------------------------------------
Ran 26 tests in 86.523s

OK
```

<!-- start-impl-record-evidence: IMPL-5/sidecar_batch_read_measurements -->
```json
{"control": "IMPL-5 sidecar_batch_read_measurements", "environment": {"git": "git version 2.50.1 (Apple Git-155)", "platform": "macOS-26.5.2-arm64-arm-64bit", "pycache": "/private/tmp/claude-skills-pycache-B-record", "python": "3.12.6"}, "equivalence": "projection/raw-bytes/lint complete for both fixtures", "measurements": [{"cat_file_batch_children": 1, "elapsed_ms": 1227.223, "event_count": 111, "git_children": 147, "lint_status": "complete"}, {"cat_file_batch_children": 1, "elapsed_ms": 1561.943, "event_count": 1000, "git_children": 147, "lint_status": "complete"}], "result": "PASS"}
```

<!-- start-impl-record-evidence: IMPL-9/sidecar_command_error_mutation_inventory -->
```json
{"control": "IMPL-9 sidecar_command_error_mutation_inventory", "counts": {"producer_codes": 72, "producer_sites": 174, "records": 72}, "public_commands": ["active-planning-set", "append", "finalize-pipeline-artifact", "finalize-pipeline-verification-batch", "gc", "impl-verify-batch", "ingest-findings", "ingest-merged-review", "ingest-proposal", "ingest-review", "lint", "prepare-pipeline-settlement", "project-cases", "recover", "register-artifact", "sidecar-fetch", "sidecar-migrate", "sidecar-push", "sidecar-remove-transaction", "sidecar-status"], "result": "PASS", "zero_gap_counts": {"internal_classification": 0, "invalid_cli_commands": 0, "missing_assertions": 0, "missing_routes": 0, "mutation_probes": 0, "public_reachability": 0, "stale_routes": 0}}
```

<!-- start-impl-record-evidence: IMPL-11/eight_binding_correction_matrix -->
```text
control=IMPL-11/eight_binding_correction_matrix status=complete event=evt_artifact_binding_corrections_20260801 digest=sha256:5db3d8e51fb0205e4fb412e71b9e64ac662efa997b72daa59fbb6e89d87bcca8
art_lean_defect_repair_20260731 | original=git:44833baddeced425d4853ba3cd9d455807dc6020 | effective=git:f25b68eb126685f75c88b445c4e43b9bdf8b3b2b | digest=sha256:70356f50d46df4c69655d3dc953c2842f1f8ea34a9264abc396d1a3af145cbaf | verified_bytes
art_lean_repair_verify_20260731 | original=git:44833baddeced425d4853ba3cd9d455807dc6020 | effective=git:6cfb68f58fabf0dd0317409ed159f88a997f47d0 | digest=sha256:4313ca5bbef3989cac79d713fa4cca9404cd82f68f59ba59ae64e536e2cbe80a | verified_bytes
art_lean_root_defects_20260731 | original=git:b135439435504a1935a71edcb1bb5c7fac4d5065 | effective=git:7906254a8e90bc5264440f929b58550d8c2dc6af | digest=sha256:64ef96af79bd70b2a1779501388c799acc0d152ac675fd9682da7ffe2a1bd36a | verified_bytes
art_lineage_self_movement_plan_20260801 | original=git:44833baddeced425d4853ba3cd9d455807dc6020 | effective=git:114ff18ae989ad4a01023b6cbb656b4ae244f0eb | digest=sha256:b191b5e4d209869e2c9388ae1d86c17491cbd6c89591074a2ea9fe368aab97ea | verified_bytes
art_pointer_hygiene_impl_20260801 | original=git:bc31a0573656845076c29c911a6dedb4b27ed71f | effective=git:f18a518362c033784c27f9b64274773225ea0734 | digest=sha256:ad4fb1f6e9195d36d6db96bacd42217be392e2b95735c3a480480f7a411259a7 | verified_bytes
art_pointer_hygiene_plan_20260801 | original=git:6130083a0173754c30f28f4dc961b495a6f02f93 | effective=git:e07a0312a9a571d7422ea14efdc01756cea7c6ff | digest=sha256:1497d6950ff7b8df2e12b05992c116b1f5c4bd0a425c3b021eebe143a27d6029 | verified_bytes
art_pointer_hygiene_residual_plan_20260801 | original=git:f18a518362c033784c27f9b64274773225ea0734 | effective=git:114ff18ae989ad4a01023b6cbb656b4ae244f0eb | digest=sha256:e528583f530d2d0498f1e0eb7242b238a95f8eca828243ef4e656bbec81a05dd | verified_bytes
art_pointer_hygiene_verify_20260801 | original=git:f18a518362c033784c27f9b64274773225ea0734 | effective=git:4228be6be83e499e2eb7ef705e48d8430ab08a8a | digest=sha256:209efae78524ffd269d72dc6290bc55f4d55bd2279efb58edd41b840e5eb0267 | verified_bytes
```

<!-- start-impl-record-evidence: IMPL-13/adversarial_external_movement -->
```json
{"adversarial_boundary": {"dirty_refusal": {"reason": "GIT_TREE_DIRTY:1:src/dirty.py", "status": "stale"}, "external_source_ref_set": [{"component": "toolkit", "content_digest": "sha256:793c6ab8d662da374cf1a325f11ed6f64bb6039507dd575dbf87740e26da0f5e", "head": "git:9b0825a38007eb89ab82da692ccba085bd04bb5a", "repo_id": "repo-d-control", "tree": "git-tree:6a8a52165c6adab6abe6c998154b82851300b1bc"}], "graph_heads_after": ["evt-d-control-settlement-2"], "graph_heads_before": ["evt-d-control-settlement-2"], "stale_reasons": ["STALE_CODE_HEAD:source_ref_set"], "stale_status": "stale"}, "control": "IMPL-13/adversarial_external_movement", "fixture_only": true, "graph_heads_before_external": ["evt-d-control-settlement-2"], "source_ref_set_before_external": [{"component": "toolkit", "content_digest": "sha256:cfdd0038699bde82fc41538599a8c0f524f6a343879fc6971af7850b1b62075e", "head": "git:acf1ce1d7d0a6f56cad49fc994d754c134d19cca", "repo_id": "repo-d-control", "tree": "git-tree:09e6fdf8247e8bc799822f3c61f5793feb3ddee5"}]}
```

<!-- start-impl-record-evidence: IMPL-13/two_session_no_self_movement -->
```json
{"control": "IMPL-13/two_session_no_self_movement", "fixture_only": true, "lint_status_before_external": "complete", "positive_consecutive_session": {"action": "ingest_review", "graph_heads": ["evt-d-control-settlement-2"], "manual_hotfix_event_ids": [], "refresh_question_present": false, "source_ref_set": [{"component": "toolkit", "content_digest": "sha256:cfdd0038699bde82fc41538599a8c0f524f6a343879fc6971af7850b1b62075e", "head": "git:acf1ce1d7d0a6f56cad49fc994d754c134d19cca", "repo_id": "repo-d-control", "tree": "git-tree:09e6fdf8247e8bc799822f3c61f5793feb3ddee5"}], "status": "complete"}, "session_one": {"artifact_id": "art-d-control-session-1", "document_ref_set": [{"component": "toolkit", "content_digest": "sha256:5211982bd2d36d6f7e4bf7a1d2f18cd2275e1d646602c68453095c47bd1113e9", "head": "git:f3065f1c2666d411ae82b6df02216803c8f8ecd1", "repo_id": "repo-d-control", "tree": "git-tree:0b98b5e07fe492446d12459f9019bf0cd2e1551d"}], "frontier": ["evt-d-control-settlement-1"], "receipt": {"changed_paths": ["docs/session-1.md"], "document_bindings": [{"digest": "sha256:2f79bbf604a8de0a5f6a6bd45e9c19ae2487971ee41130a1d96724c9eb03871d", "path": "docs/session-1.md"}], "event_template_digest": "sha256:b89f8d163dc33375c05898253d3ec74e8829800bee81f40962fe517eb88f41a5", "expected_graph_heads": ["evt_e145f84a35a2141daf2c9de9"], "expected_ref_set": [{"component": "toolkit", "content_digest": "sha256:afdedbf764632ce7b04a2eb83d0c1423bbac6f3483b5bc1b8f4e2cfdaeb02ab8", "head": "git:6adb6b479f9c0f7cf19a92c4a6e0b07e87205f2c", "repo_id": "repo-d-control", "tree": "git-tree:db0600ff52adbe1a4b92fbafddf1190ee2c66344"}], "intent_digest": "sha256:f99d63c804a456d563f78712ea5fb3c19c3c266621e9b9928285e8166dcd6d7e", "invocation_id": "d-control-session-1", "receipt_digest": "sha256:b9f55dede29eafcccc96de1b3cffa9ed2b6b816f7f49f312e89044490818decf", "result_ref_set": [{"component": "toolkit", "content_digest": "sha256:5211982bd2d36d6f7e4bf7a1d2f18cd2275e1d646602c68453095c47bd1113e9", "head": "git:f3065f1c2666d411ae82b6df02216803c8f8ecd1", "repo_id": "repo-d-control", "tree": "git-tree:0b98b5e07fe492446d12459f9019bf0cd2e1551d"}], "schema": "review-lineage/v4-pipeline-settlement-receipt"}}, "session_two": {"artifact_id": "art-d-control-session-2", "document_ref_set": [{"component": "toolkit", "content_digest": "sha256:cfdd0038699bde82fc41538599a8c0f524f6a343879fc6971af7850b1b62075e", "head": "git:acf1ce1d7d0a6f56cad49fc994d754c134d19cca", "repo_id": "repo-d-control", "tree": "git-tree:09e6fdf8247e8bc799822f3c61f5793feb3ddee5"}], "frontier": ["evt-d-control-settlement-2"], "receipt": {"changed_paths": ["docs/session-2.md"], "document_bindings": [{"digest": "sha256:fd63e4f592330c70a7138efabfff24c067d2ed8aa0cc0a7ec5a53ae7a006cd50", "path": "docs/session-2.md"}], "event_template_digest": "sha256:f83012fc4db38c0d7db04f9c7a73e30dd1dba5487e8821d60a015927e5529c8e", "expected_graph_heads": ["evt-d-control-settlement-1"], "expected_ref_set": [{"component": "toolkit", "content_digest": "sha256:5211982bd2d36d6f7e4bf7a1d2f18cd2275e1d646602c68453095c47bd1113e9", "head": "git:f3065f1c2666d411ae82b6df02216803c8f8ecd1", "repo_id": "repo-d-control", "tree": "git-tree:0b98b5e07fe492446d12459f9019bf0cd2e1551d"}], "intent_digest": "sha256:68be3c689c174fec147930c46de9d0c417374b8313ad91943ae22ab694fcd968", "invocation_id": "d-control-session-2", "receipt_digest": "sha256:086419d0be3f7c132bc001c51ee8f6b1f74b5e4a80ce34481c889b30c88804f1", "result_ref_set": [{"component": "toolkit", "content_digest": "sha256:cfdd0038699bde82fc41538599a8c0f524f6a343879fc6971af7850b1b62075e", "head": "git:acf1ce1d7d0a6f56cad49fc994d754c134d19cca", "repo_id": "repo-d-control", "tree": "git-tree:09e6fdf8247e8bc799822f3c61f5793feb3ddee5"}], "schema": "review-lineage/v4-pipeline-settlement-receipt"}}, "sidecar_mode": "sidecar"}
```

<!-- start-impl-record-evidence: IMPL-13/validator_record_evidence_mapping -->
```json
{"accepted_status": "accepted", "brief_sha256": "sha256:a99adc715edbd4ad7dd3cc4fb6b8b5c413bb0c7f2629369295a1cf7fd9c47408", "control": "IMPL-13/validator_record_evidence_mapping", "mapping": [{"card_id": "IMPL-13", "key": "adversarial_external_movement"}, {"card_id": "IMPL-13", "key": "two_session_no_self_movement"}, {"card_id": "IMPL-13", "key": "validator_record_evidence_mapping"}], "refusals": [{"mutation": "missing", "reason": "handoff.record_evidence: missing_record_evidence: IMPL-13/adversarial_external_movement needs non-empty fenced output; retry after recording it"}, {"mutation": "transcribed_without_marker_and_fence", "reason": "handoff.record_evidence[0].fenced_output: missing_fenced_output: requires marker, opening fence, output, and closing fence"}, {"mutation": "orphan", "reason": "handoff.record_evidence: orphan_record_evidence: contains a record key not required by the canonical worker brief"}, {"mutation": "wrong_card", "reason": "handoff.record_evidence[0]: wrong_card_record_key: marker must match the record card_id and key"}]}
```

## Quality and operational controls

| Control | Captured result |
|---|---|
| Full Python suite and coverage | `995` tests in `359.867s`, `OK`; branch coverage `79.4%` (configured `fail_under=73`). |
| Ruff | `415 files already formatted`; all checks passed. |
| Mypy | One unchanged baseline error: `lineage/artifact_binding.py:263`, proven present on pre-B base `8c8d522`; no new mypy error was introduced. |
| Node quality | `69` tests passed; Prettier check and ESLint (`--max-warnings=0`) passed. |
| ShellCheck | All tracked `*.sh` passed at `--severity=error`. |
| Installer | `./install.sh` successfully refreshed the repository-owned 18 symlinks for each of Claude and Codex (36 links total). |
| Sidecar / lineage | Before E integration: sidecar mode, `56` local transaction refs, complete lint, no errors/warnings. After this report's settlement, lint is rerun. |
| Origin census | Read-only current census: local `56`, origin `49`. The authorized historical backup had reached `49/49`; no subsequent push is authorized or was made. |

## Deviations and boundaries

- D and E use `merge` lifecycle records with identical expected/result ref sets. They are explicitly **evidence-only bindings**, not code arrival, stale recovery, observed external movement, or verification. This makes the model tension auditable without claiming a new source commit.
- The full-gate repair was necessary because A/C had been integrated before a full repository gate. The final round gate was full rather than targeted.
- No `ingest-findings` command was run. The findings below are deliberately unadmitted operational observations, not new cases.
- Push, merge to `main`, release, deployment, and `impl-verify` remain outside this run. The next step is a fresh, separate `/impl-verify` using this report and the exact attempt records.

## Findings

These five rows are required operational findings for a later admission decision. They are not admitted in this session by operator instruction.

| # | Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|---|
| 1 | process visibility | medium | `impl-save/F-*` recovery anchors | Immutable `impl-save` tags are not visible to `lint` or `project-cases`, so recovery provenance is outside the normal case projection. | Add an auditable recovery-review record path that names inspected immutable anchors without changing them. |
| 2 | authority contract | medium | implementation-guide DoD grammar | There is no dedicated DoD marker for an action that requires operator authority. | Add a parseable operator-authority marker and require it before such action is dispatched. |
| 3 | handoff contract | medium | `/start-impl` handoff | The handoff should declare all required permissions up front, rather than discovering them after dispatch. | Make required permissions a compiled handoff field and validate it before attempt start. |
| 4 | execution policy | medium | environment boundary | Environment policy can block a valid implementation slice; the boundary needs a routable transfer to another authorized environment. | Represent the policy boundary and approved alternate environment as a bounded route, retaining fresh current-base implementation. |
| 5 | integration gate | high | A/C round integration | A/C integrated without the complete repository gate; targeted green output was insufficient. | Require a full integration gate before recording a code-arrival integration for a round. |

## Continuation facts

- All guide cases remain open and implemented/unverified: `case_56c0f436bccea8738f86844f`, `case_47524970fd9fc79224200658`, `case_bddf05f472afc4a415d56d70`, `case_839ed0d62efb2e9c42929a2c`, `case_85cc7d9761269d97735397e3`, `case_498acc7540a436dcfe7484fd`, `case_6f1e5124c22560aa5f711445`, `case_0243bfd996152029c716e848`, `case_f0a60e3b381c01af80c726c5`, `case_291b88e4d7a0786e89142e32`, `case_2b0f4f0af329f6dc7f71714e`, `case_0421ac18ab12a17de400b1da`, `case_7a4bdc324dbeca8fd6595150`, `case_46af27ef65ad6c5af15469be`.
- Attempt progress evidence: A `sha256:81aedf5452b155e328d3ce2a671c6d19af634aea55a45e9361239b50dc5aef9e`; B `sha256:1f0fe70d453b1bf60329a9bcf49ae0422aa51a2d88ad68e23606e5b11a8923ff`; C `sha256:f8ee799c4c2d67cc8eec17f0052481b33da4f51723248266d05ca9691eba9081`; D `sha256:9a8fb28516f0e1acabddd24529b434234c9dc27d217d6903ad6ff4aaf1208638`; E `sha256:96f9f8a1a3a875e234b4f5297c51c6bbccb40a9b84c8a5fe852b27a057c5bd46`.
- Next authoritative action after this report settlement is a separate source-bound `/start-impl` run for `art_pointer_hygiene_contract_plan_20260801`, followed later by two separate `/impl-verify` sessions — one per implementation report. No verification is performed here.
