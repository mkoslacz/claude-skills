# Implementation Report — Pointer contracts

## Semantic retrieval

- **Semantic summary:** Completed the three narrow pointer-contract repairs: truthful labeling of the existing `serial_base_contamination` diagnostic, mandatory repository/component identity independent of optional live-head checking, and graph-bound compilation of guide record-evidence markers through dispatch. The result is implemented and unverified.
- **Delivery state:** `implemented` / `unverified`; all three guide cases remain open. This run emitted no verification record, outcome mutation, or case closure.
- **Provenance:** source guide `art_pointer_hygiene_contract_plan_20260801`, raw digest `sha256:6f94f2623c9eefdac1d4231dfa09b388056128c8c92b66f24180e3fb327cd5cd`, immutable document at `git:34e131a4a947373ac81c9e637e66d5cadf81fb65`, semantic source ref `git:75a74f23562fb9d1d18d84708800c7101c6358d4`, source artifact `art_pointer_hygiene_residual_verify_20260801` (`sha256:522943d71a96bfa80111a7a014e1a6c2b59c9b0f295475c83502ee663020146d`).
- **Live/deployment boundary:** no version bump, new push, merge to `main`, release, deploy, `ingest-findings`, `impl-verify`, verification record, or case closure occurred. The earlier one-time sidecar backup push is historical only.
- **Retrieval terms:** serial diagnostic parity; source-bound guide bytes; record-required compiler; local-ready revalidation; repository identity; optional checkout currency; unverified implementation.

## Immutable source binding and result

| Field | Bound value |
|---|---|
| Guide artifact / run | `art_pointer_hygiene_contract_plan_20260801` / `run_pointer_hygiene_contract_plan_20260801` |
| Guide document / bytes | `docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_plan_20260801.md` at `git:34e131a4a947373ac81c9e637e66d5cadf81fb65`; `sha256:6f94f2623c9eefdac1d4231dfa09b388056128c8c92b66f24180e3fb327cd5cd` |
| Report artifact / run | `art_pointer_hygiene_contract_impl_20260802` / `run_pointer_hygiene_contract_impl_20260802` |
| Source frontier before this report | `evt_pointer_contracts_round_1_integration_20260802` (`sha256:9b80ccf5951fcc84461911028fd737f35519d882e9d2927fb634112b01d8d7b3`) |
| Result ref set R2 | `repo_claude_skills` / `toolkit` / `git:6e5be65a0267bbc345658267684f15ec728cf34b` / `git-tree:1c7e6e518ac93ab492f0b55fefdf8967801266f1` / `sha256:1d77291964131356ddc9aa5b09c6fe89cc63c2b591f0c53e6ef1025e40d1259a` |
| Toolkit version | `4.1.0`; not bumped |

The Git sidecar graph was the sole authority. No source identity was inferred from `latest`, a branch name, or a working-tree path.

## Results by workstream

| Stream | Attempt / hypothesis | Cases | Implemented result | Integration |
|---|---|---|---|---|
| A — executable start-impl contract | `attempt_pointer_contract_parity_20260801` / `hyp_db4c13c1b40522ab` (`sha256:db4c13c1b40522ab53e42e8193e4ba79e8aff3b6eb4e92cbebba23b77f497c00`) | `case_8dceb37a99a0ca0cbbf053c4`, `case_8717d74767f7bff7eba04967` | Re-labeled an existing diagnostic; added graph-bound guide parsing, declaration reconciliation, worker-brief and local-ready revalidation, plus source/marker mutation coverage | `evt_pointer_contracts_round_1_integration_20260802`, `cherry_pick` |
| B — stable source identity boundary | `attempt_source_identity_boundary_20260801` / `hyp_363d94ecb1fd1cd8` (`sha256:363d94ecb1fd1cd83856e6f0c2e53935d33cc71c1fdbc907d97fc0f4a6ac7a23`) | `case_c339b5c65f7696d6f1105a7b` | Split stable repository/component identity from optional live checkout head/tree/content verification while retaining complete public Git validation | `evt_pointer_contracts_round_1_integration_20260802`, `cherry_pick` |

Both attempts started on the exact base `git:7ed5970a5271f4f9a459acd836097a20bffea81a`, progressed separately to R2 with `work_state=implemented` and `evidence_state=unverified`, and were integrated only after the complete repository gate.

## Implementation and integration

The immutable candidate `29fd0574efa0dc0f4a4c6df45a16c62ab2ab482c` was accepted with its `impl-save/B-29fd0574efa0dc0f4a4c6df45a16c62ab2ab482c` anchor and freshly cherry-picked as `ba19e32`. The immutable candidate `c92f6b9d3ad48f36e4a113b2ebb2c681659db62d` was accepted with its `impl-save/A-c92f6b9d3ad48f36e4a113b2ebb2c681659db62d` anchor and freshly cherry-picked as `6e5be65`. The anchors remain untouched.

The integration record binds exact base `7ed5970` to R2 and both literal progress-evidence digests: A `sha256:f7f23e9276e638586bd092c48cd8ceb2e06a737dd7edf0ac5f328a648f15f27b`, B `sha256:c9f90179eedb7f8cbe3d2ec7089448b137fe7ce7e2bd3957ccc5b90fdbc11713`.

### IMPL-1 erratum — diagnostic, not new control

This report is the append-only erratum to the immutable source claim in the pointer-hygiene residual material: `serial_base_contamination` is a named earlier diagnosis and ordering improvement over the pre-existing ownership refusal. It does not widen the rejected file set or add a second control. The historical source artifact and historical implementation report remain byte-identical. The new truth table covers clean, owned, serial-owned, foreign, and serially contaminated changes; only the last shape gets the earlier named reason.

### IMPL-2 — bound guide-marker circuit

`round_manifest.py` now resolves a registered `guide` artifact from the sidecar graph, reads only its effective bound Git blob through `read_bound_document_bytes`, verifies raw bytes against the graph artifact digest and requested guide digest, then passes those bytes to the pure parser. It never treats the current guide path or `HEAD` as authority. The parser reads only selected-card DoD checkbox bullets outside fenced and inline-code examples, supports wrapped bullets, detects duplicate card headings, derives stable text fingerprints and collision-safe keys from all guide markers before partial-card filtering, and refuses missing, duplicate, orphaned, wrong-card, wrong-ordinal, text-drift, and key-drift declarations.

The public worker-brief CLI refuses unbound manual record requirements. With `--round-manifest`, it re-resolves the same graph binding, validates the compiled manifest against the immutable bytes, derives the selected mapping, and carries it unchanged to completion, merge, and final-report validation. The existing local-ready runner independently repeats that binding before dispatch; legacy v1 manifests without a source-bound guide remain valid and no working-tree fallback is introduced.

Current graph-bound compiler output at R2:

```json
{"guide":{"artifact_id":"art_pointer_hygiene_contract_plan_20260801","digest":"sha256:6f94f2623c9eefdac1d4231dfa09b388056128c8c92b66f24180e3fb327cd5cd","source_ref":"git:34e131a4a947373ac81c9e637e66d5cadf81fb65:docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_plan_20260801.md"},"planned":{"expected_launch_count":2,"ready_layer":["A","B"]},"record_required":[{"card_id":"IMPL-2","key":"guide_marker_dod_07","ordinal":7,"text":"Paste the derived guide-marker → compiled-key → report-block matrix for this guide and one negative omission control.","text_fingerprint":"sha256:2fa81ddd631f1635a29a740c92743f7e38043fe248ee77e0d97c32c48f6f2a59"}],"sha256":"sha256:a168e9ccc363e94bde7d5e23029cf1b69fc5d0e646a27bb2836ca1bfb2f3757f"}
```

### IMPL-3 — identity outside optional live-head checking

`require_ref_set_matches_git` remains the public complete check, composed from stable identity plus live checkout currency. In ingress, repository and supplied component identity are always validated first; `verify_source_head=False` now skips only live Git head/tree/content and clean-tree comparison. The library and public CLI matrix covers matching, repository mismatch, and component mismatch for both flag values, including synthetic/unavailable local-head callers. Re-nesting identity under the flag is mutation-guarded.

## Record-required evidence

This is the exact non-empty fenced output carried by the accepted A handoff; it is preserved without normalization.

<!-- start-impl-record-evidence: IMPL-2/guide_marker_dod_07 -->
```text
source_ref: git:34e131a4a947373ac81c9e637e66d5cadf81fb65:docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_plan_20260801.md
guide_digest: sha256:6f94f2623c9eefdac1d4231dfa09b388056128c8c92b66f24180e3fb327cd5cd
matrix: IMPL-2 / DoD 7 / guide_marker_dod_07 / this fenced report block
negative omission: record_required=[] -> refused: record_required: missing declaration IMPL-2/7
```

## Quality and operational controls

| Control | Captured result |
|---|---|
| Focused A | `69` tests in `4.531s`, `OK`; independent physical-clone handoff accepted. |
| Focused B | `133` ingress/CLI tests in `44.241s`, `OK`; `16` public Git-boundary helper tests in `4.237s`, `OK`; independent physical-clone handoff accepted. |
| Full Python suite / coverage | `1009` tests in `404.043s`, `OK`; branch coverage `79.4%` from an isolated coverage file. |
| Ruff | `416 files already formatted`; all checks passed. |
| Mypy | Only the unchanged baseline `lineage/artifact_binding.py:263` (`arg-type`); no new error. |
| Node quality | `69` tests passed; Prettier and ESLint (`--max-warnings=0`) passed after hermetic `npm ci`. |
| ShellCheck | All tracked `*.sh` passed at `--severity=error`. |
| Installer | `./install.sh` refreshed 18 repository-owned links for each of Claude and Codex: `36` links total. |
| Sidecar / lineage | Before lifecycle records: sidecar mode, `60` transactions, complete lint with no errors. The deliberate Plan 1 unadmitted-findings warning remains the sole warning. |

## Deviations and boundaries

- `start-impl/tools/local_ready_runner.py` is the single minimal cross-file build/import restoration. Without re-resolving bound bytes there, a source-bound manifest could not reach the existing dispatch path. The accepted handoff records it as such; `tests/test_start_impl_local_ready_runner.py` is the corresponding owned but unclaimed attribution row and is retained visibly here.
- The bootstrap `guide_marker_dod_07` declaration used before implementation is not treated as proof. The current graph-bound compiler output and the captured omission refusal are the proof after implementation.
- The report contains no new `## Findings` table: no new case-opening observation was made, and `ingest-findings` is outside this session.
- No new sidecar push occurred. The one-time historical origin backup remains `49/49`; local sidecar refs have advanced only through authorized lifecycle and settlement records.
- This report is implementation evidence only. The next action is a separate `/impl-verify` for this guide/report pair; it must not be combined with the independent Plan 1 verification.

## Continuation facts

- Open, implemented/unverified cases: `case_8dceb37a99a0ca0cbbf053c4`, `case_c339b5c65f7696d6f1105a7b`, `case_8717d74767f7bff7eba04967`.
- Attempts: A `attempt_pointer_contract_parity_20260801` / `hyp_db4c13c1b40522ab` / root `sha256:a55f9b900473644be295833df997f5112938663a975448668c75b8aef7c74db6`; B `attempt_source_identity_boundary_20260801` / `hyp_363d94ecb1fd1cd8` / root `sha256:07be5ea0434f8d5d9614ebb1d1d12c1299b48c17ab7400a2da96b8c72ef5ee7e`.
- The report settlement must bind this document commit separately from R2. After it, re-resolve the graph frontier, report artifact binding, source guide binding, and all three case projections before handing off two distinct later `/impl-verify` sessions.
