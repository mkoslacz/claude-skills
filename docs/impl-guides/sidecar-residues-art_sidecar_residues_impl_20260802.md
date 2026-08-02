# Implementation Report — Sidecar residue closure

## Semantic retrieval

- **Semantic summary:** Bound the thirteen selected sidecar-residue cases to five current-head attempts. Four attempts confirmed already-merged repairs without source changes; C exposed and removed one real full-gate residue, an unused local assignment in the repeatable continuity-matrix test. The result is implemented and unverified.
- **Delivery state:** `implemented` / `unverified`. No case is verified, resolved, deployed, or released by this report.
- **Provenance:** source guide `art_sidecar_completion_verify_close_plan_20260802` at `git:b5e05adc628b90854439a76b90ca52f339bb3798`; semantic implementation result `git:0a8cb961bebde3e29bf013e2d166dcfbb3e3e2c8`; full unittest and branch-coverage gates were rerun sequentially in a fresh local clone of that result.
- **Live/deployment boundary:** no push, version bump, release, deployment, `impl-verify`, or case closure occurred. Only C has a code-arrival integration; A, B, D, and E remain no-code candidates.
- **Retrieval terms:** sidecar residue closure; current-head attempt; no-op integration refusal; bound revision; displaced-head recovery; repeatable continuity matrix; unverified implementation.

## Summary

- **Source guide:** `docs/impl-guides/sidecar-residues-art_sidecar_completion_verify_close_plan_20260802.md`
- **Source guide bytes:** `sha256:3afb4a214707ad3a7a64c14c4e4fefb537292d6685ad7ddecc892c328111ed28`
- **Source report:** `docs/impl-guides/sidecar-completion-verify-art_sidecar_completion_verify_20260802.md`
- **Implementation run / artifact:** `run_sidecar_residues_impl_20260802` / `art_sidecar_residues_impl_20260802`
- **Toolkit version:** `4.1.0` (not bumped)
- **Baseline tests:** `1016`
- **Final tests:** `1016` (`+0`)
- **Branch coverage:** `79.4%` (configured `fail_under=73`)
- **Mutation score:** N/A — this repository has no mutation gate in its quality ladder.
- **Total cards:** `13` | ✅ `13` | ❌ `0` | ⏸️ `0`
- **Cards merged by shared root cause:** none; the five attempt scopes are the guide's immutable boundaries.

## Immutable source binding and result

| Field | Bound value |
|---|---|
| Guide artifact / run | `art_sidecar_completion_verify_close_plan_20260802` / `run_sidecar_completion_verify_close_plan_20260802` |
| Guide document / bytes | `docs/impl-guides/sidecar-residues-art_sidecar_completion_verify_close_plan_20260802.md` at `git:b5e05adc628b90854439a76b90ca52f339bb3798`; `sha256:3afb4a214707ad3a7a64c14c4e4fefb537292d6685ad7ddecc892c328111ed28` |
| Source graph frontier | `evt_sidecar_completion_verify_close_plan_settlement_20260802` |
| Code result R | `repo_claude_skills` / `toolkit` / `git:0a8cb961bebde3e29bf013e2d166dcfbb3e3e2c8` / `git-tree:4b282e3a104a4fb05ac403ce4a066a0bd8df2ab3` / `sha256:0a0d06722db5e18e3669d92b777596f2730a360f7be05e9f558a29375b87bf5e` |
| Code-arrival integration | `run_sidecar_close_c_integration_20260802`; `evt_sidecar_close_c_integrated_20260802` (`sha256:4edb68e77926dcd9cd55e449f027fe154801302a54091b95ca92d42c37d95188`) |
| Graph frontier before this report settlement | `evt_sidecar_close_c_integrated_20260802` |

The graph sidecar is the sole authority. No source identity was inferred from `latest`, a branch name, a tag, or a worktree path. This report is committed and bound by one subsequent `pipeline_settlement`; that settlement is a document-source move only, not repair evidence.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|---|---|---|---|---|---|---|---|
| IMPL-1 | Confirm mypy narrowing | complete | Type/report repair already merged without a current-head attempt | no-code confirmation | none | none | `lineage/artifact_binding.py:255` is explicit and mypy passes. |
| IMPL-2 | Confirm duplicate record output repair | complete | Duplicate output guard was already merged without current attempt evidence | no-code confirmation | none | none | Existing regression control passes; no normalization change was required. |
| IMPL-3 | Confirm report accuracy boundary | complete | Accuracy correction needed current evidence, not a historical-report rewrite | no-code confirmation | none | none | Current `CLAUDE.md` reports 79.4%; eight historical IDs remain intentionally unpinned because live-ledger fixtures are forbidden. |
| IMPL-4 | Confirm worktree rationale | complete | Historical prose needed current contract proof | no-code confirmation | none | none | Common-directory ownership wording matches the committed worktree contract. |
| IMPL-5 | Confirm displaced-head recovery | complete | Recovery rule was merged but not bound by this guide | no-code confirmation | none | none | Focused linked/primary displaced-head refusal passes. |
| IMPL-6 | Confirm bound-revision wording | complete | Former mutable-worktree explanation needed a bound-byte check | no-code confirmation | none | none | Bound-revision integrity controls distinguish the committed blob from mutable worktree bytes. |
| IMPL-7 | Confirm named transport | complete | Transport naming/census required current evidence | no-code confirmation | none | none | Local sidecar census is 88 transactions; read-only `origin` census is 73; no push was invoked. |
| IMPL-8 | Confirm writer-level no-op refusal | complete | Identity carry could otherwise be described as code arrival | no-code confirmation | none | none | `merge`, `cherry_pick`, and `rebase` refuse with `NO_OP_INTEGRATION_ARRIVES_NO_CODE:<operation>`; no `evidence_binding` operation is claimed. |
| IMPL-9 | Confirm repeatable continuity matrix | complete | The matrix was correct but its test contained a repository-wide lint residue | inline quality repair | `tests/test_lineage_v4_sidecar_integration.py` | none | Removed only the unused `appended` assignment; matrix behavior is unchanged and reruns green. |
| IMPL-10 | Confirm plane-oracle probes | complete | Plane proof needed a current shared-frontier check | no-code confirmation | none | none | Linked-worktree / primary frontier control passes without external-state mutation. |
| IMPL-11 | Confirm census and no-push completion | complete | Current-sidecar census had to be observed after the round | orchestrator evidence | none | none | Post-progress lint is complete with no warnings; local and remote counts are recorded above. |
| IMPL-12 | Rebind persistent transport-authority claim | complete | Prior aggregate attempt is immutable failed history | narrow no-code attempt | none | none | New attempt `attempt_sidecar_close_transport_rebind_20260802` is distinct from failed `attempt_sidecar_transport_authority_20260801`. |
| IMPL-13 | Narrow continuity binding | complete | Three broad historical hypotheses mixed independent residues | narrow no-code attempt | none | none | Only `hyp_8656bbf0767b36b4` was used; no fourth umbrella hypothesis was created. |

**Files changed by the implementation round, claimed by no card:** none. The report itself is the producer document and is bound separately by settlement.

## Attempt and integration state

| Stream | Attempt / hypothesis | Cases | Result ref | Integration state |
|---|---|---|---|---|
| A | `attempt_sidecar_close_typing_reporting_20260802` / `hyp_e8f68678d7a849c7` | `case_69342f936d6152150fc9944b`, `case_2b0574c15183950dcf9b23c8`, `case_a60e86da33b28ea7d916ea78` | exact candidate B (`git:b5e05adc628b90854439a76b90ca52f339bb3798`) | no integration; candidate only |
| B | `attempt_sidecar_close_recovery_authority_20260802` / `hyp_5869176a85efadf8` | `case_61bc1f4692afc37ac2839cfe`, `case_a23d8c6a26eeb2f66c1cf59e`, `case_1aed35f1394f133c8d2c1c86`, `case_9c1fc5a1ed39e236af00e305` | exact candidate B | no integration; candidate only |
| C | `attempt_sidecar_close_integration_evidence_20260802` / `hyp_64659a52c42083d7` | `case_b725eccd43889d6fd63570c3`, `case_1d13adcb1bf10c3fc02c6004`, `case_0274029a57b4997c22ee6916`, `case_84cbd0eb60226e614c0863e3` | R (`git:0a8cb961bebde3e29bf013e2d166dcfbb3e3e2c8`) | `merge` recorded by `evt_sidecar_close_c_integrated_20260802` |
| D | `attempt_sidecar_close_transport_rebind_20260802` / `hyp_be94418768431481` | `case_498acc7540a436dcfe7484fd` | exact candidate B | no integration; candidate only |
| E | `attempt_sidecar_close_continuity_narrow_20260802` / `hyp_8656bbf0767b36b4` | `case_46af27ef65ad6c5af15469be` | exact candidate B | no integration; candidate only |

Every new attempt has `work_state=implemented` and its own `attempt-progress/v1` evidence. The selected cases remain open. The inherited failed case evidence for D and E is preserved rather than overwritten by the new unverified attempt progress.

## Record-required evidence

<!-- start-impl-record-evidence: IMPL-1/guide_marker_impl_1_dod_02_837a72025568 -->
```text
command=python3 -m mypy lineage/artifact_binding.py
Success: no issues found in 1 source file
inspected_location=lineage/artifact_binding.py:255
```

<!-- start-impl-record-evidence: IMPL-10/guide_marker_impl_10_dod_02_151e9c8f814c -->
```text
command=python3 -m unittest tests.test_lineage_v4_sidecar_integration.LineageV4SidecarIntegrationTests.test_linked_worktree_append_and_finalizer_share_clean_sidecar_frontier
.
----------------------------------------------------------------------
Ran 1 test in 7.092s

OK
current_graph_head=evt_sidecar_close_c_integrated_20260802
```

<!-- start-impl-record-evidence: IMPL-12/guide_marker_impl_12_dod_02_d829176d167f -->
```text
case_id=case_498acc7540a436dcfe7484fd
prior_attempt=attempt_sidecar_transport_authority_20260801 hypothesis=hyp_d5888a9f519025b7 work=implemented evidence=failed
new_attempt=attempt_sidecar_close_transport_rebind_20260802 hypothesis=hyp_be94418768431481 work=implemented evidence=unverified
result=prior failure remains immutable history; this report does not revive or rewrite it.
```

<!-- start-impl-record-evidence: IMPL-13/guide_marker_impl_13_dod_02_64cd0b8b1493 -->
```text
case_id=case_46af27ef65ad6c5af15469be
historical_attempt_count=3 failed broad hypotheses
new_attempt=attempt_sidecar_close_continuity_narrow_20260802 hypothesis=hyp_8656bbf0767b36b4 work=implemented evidence=unverified
independent_proofs=mypy narrowing; repeatable continuity matrix; displaced-head recovery control
scope=no fourth umbrella hypothesis and no reuse of a prior hypothesis digest.
```

<!-- start-impl-record-evidence: IMPL-2/guide_marker_impl_2_dod_02_01669830d3b0 -->
```text
command=python3 -m unittest tests.test_start_impl_execution_contract.RoundManifestContractTests.test_record_evidence_refuses_byte_identical_output_under_two_keys
.
----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

<!-- start-impl-record-evidence: IMPL-3/guide_marker_impl_3_dod_02_b7914c40ac59 -->
```text
command=rg -n "branch coverage \*\*79\.4%|eight corrected artifact IDs are pinned by no test|live-ledger" CLAUDE.md docs/impl-guides/sidecar-completion-verify-art_sidecar_completion_verify_20260802.md references tests
docs/impl-guides/sidecar-completion-verify-art_sidecar_completion_verify_20260802.md:84: the eight corrected artifact IDs are pinned by no test (synthetic shape only); CLAUDE.md still states branch coverage 80.0% against the measured 79.4%.
CLAUDE.md:217: branch coverage **79.4%** gated at fail_under=73.
result=the accepted eight-ID boundary remains explicit; no live-ledger fixture was introduced.
```

<!-- start-impl-record-evidence: IMPL-4/guide_marker_impl_4_dod_02_8ec0e61a4afb -->
```text
command=python3 -m unittest tests.test_lineage_v4_hardening.BoundRevisionDocumentIntegrityTests
..
----------------------------------------------------------------------
Ran 2 tests in 11.859s

OK
prose_location=references/start-impl-dispatch.md:381-386
```

<!-- start-impl-record-evidence: IMPL-5/guide_marker_impl_5_dod_02_94eee83e71c0 -->
```text
command=python3 -m unittest tests.test_lineage_v4_sidecar_integration.LineageV4SidecarIntegrationTests.test_bounded_handoff_refuses_displaced_linked_and_primary_heads
.
----------------------------------------------------------------------
Ran 1 test in 5.366s

OK
recovery_location=references/lineage-v4-recovery.md:230-261
```

<!-- start-impl-record-evidence: IMPL-6/guide_marker_impl_6_dod_02_84208b392f4a -->
```text
command=python3 -m unittest tests.test_lineage_v4_hardening.BoundRevisionDocumentIntegrityTests
..
----------------------------------------------------------------------
Ran 2 tests in 11.859s

OK
condition=bound Git blob integrity; mutable worktree content is not substituted for revision bytes.
```

<!-- start-impl-record-evidence: IMPL-7/guide_marker_impl_7_dod_02_32be3f0c6422 -->
```text
command=git for-each-ref --format='%(refname)' refs/review-lineage/v4/transactions | wc -l
local_transaction_refs=88
command=git ls-remote origin 'refs/review-lineage/v4/transactions/*' | wc -l
origin_transaction_refs=73
transport_contract=references/lineage-v4.md:97-105,591-592
push_invocations=0
```

<!-- start-impl-record-evidence: IMPL-8/guide_marker_impl_8_dod_02_45e365744477 -->
```text
command=python3 -m unittest tests.test_lineage_v4_validation.NoOpIntegrationRefusalTests
..
----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
refusal=NO_OP_INTEGRATION_ARRIVES_NO_CODE:<merge|cherry_pick|rebase>
evidence_binding=excluded; no such integration operation is claimed.
```

<!-- start-impl-record-evidence: IMPL-9/guide_marker_impl_9_dod_02_bd507f517a52 -->
```text
command=PYTHONPYCACHEPREFIX=/private/tmp/execute-source-a.d9sQaJ/pycache python3 -m unittest tests.test_lineage_v4_sidecar_integration.LineageV4SidecarIntegrationTests.test_continuity_circuit_matrix_is_repeatable
.
----------------------------------------------------------------------
Ran 1 test in 5.698s

OK
command=python3 -m ruff check --cache-dir /private/tmp/execute-source-a.d9sQaJ/ruff-cache tests/test_lineage_v4_sidecar_integration.py
All checks passed!
commit=0a8cb961bebde3e29bf013e2d166dcfbb3e3e2c8
```

## Quality and operational controls

| Control | Captured result |
|---|---|
| Full Python suite | `python3 -m unittest discover -s tests -t .`: `1016` tests in `378.888s`, `OK`, run sequentially in a fresh local clone of R. |
| Branch coverage | `python3 -m coverage run --branch -m unittest discover -s tests -t .`: `1016` tests in `303.293s`, `OK`; `python3 -m coverage report`: total `79.4%`. |
| Ruff | `ruff format --check`: `420 files already formatted`; `ruff check`: `All checks passed!`. |
| Mypy | `mypy --cache-dir …`: `Success: no issues found in 18 source files`; focused `artifact_binding.py` check also passed. |
| Terminal quality ratchet | `4` tests passed; lines `64.8%` and branches `40.8%`, above `60%` / `38%` thresholds. |
| Sidecar / lineage | After all five progress records and before C integration, lint returned `complete` with no warnings. The selected-case projection returned exactly `13` requested and `13` returned cases. |
| Transport census | Local sidecar transaction refs: `88`; read-only `origin` refs: `73`; no `sidecar-push` or Git push ran. |

## Architectural changes

None. The only source edit removes an unused test-local binding. The existing continuity circuit, sidecar authority model, and no-op integration refusal remain unchanged.

## Warnings

None introduced by this implementation round.

## CLAUDE.md Changes Made

None. The existing `CLAUDE.md` coverage claim already matches the measured `79.4%`; no durable repository convention changed in this narrow closure.

## Deviations from plan

- The guide anticipated no source change when its manual repairs were present. The full Ruff gate exposed one real in-scope residue: unused `appended` at `tests/test_lineage_v4_sidecar_integration.py:305`. It was removed, targetedly tested, committed as `0a8cb961bebde3e29bf013e2d166dcfbb3e3e2c8`, and recorded as the sole code-arrival integration.
- A, B, D, and E deliberately record exact B candidate results without a fabricated identity integration. No `evidence_binding`, `manual_hotfix`, `cherry_pick`, `rebase`, or synthetic code change was used.

## Failed / skipped cards

None. All thirteen cards have current implementation evidence; independent verification and closure are intentionally deferred to `/impl-verify`.

## Findings

No new finding was discovered or admitted. No `ingest-findings` command was run.

## Continuation facts

- Selected cases remain open: `case_69342f936d6152150fc9944b`, `case_61bc1f4692afc37ac2839cfe`, `case_a23d8c6a26eeb2f66c1cf59e`, `case_2b0574c15183950dcf9b23c8`, `case_b725eccd43889d6fd63570c3`, `case_1d13adcb1bf10c3fc02c6004`, `case_1aed35f1394f133c8d2c1c86`, `case_9c1fc5a1ed39e236af00e305`, `case_0274029a57b4997c22ee6916`, `case_a60e86da33b28ea7d916ea78`, `case_84cbd0eb60226e614c0863e3`, `case_498acc7540a436dcfe7484fd`, `case_46af27ef65ad6c5af15469be`.
- Progress evidence digests: A `sha256:84a060adc4fa238f201aa669b22e104145a6b3a4646a7e3a005cf14686518c9a`; B `sha256:157697994454807049a02ab1c1561dd72d8a5beca579d73346932d3e4cd84604`; C `sha256:fd72092cc484eda46b87433b6cffa3b4b0bc531aa7ef17386a9da84f58de6e35`; D `sha256:eaab4a09bc032d76debfece9961bc4058720e0e42cfc0d30c41f3590af577c37`; E `sha256:bcc3b85c2968aba029e5e29fd51d11fd55caf1655160ae8dbfbf3dae761f72b0`.
- The next authoritative step is one independent, source-bound `/impl-verify` invocation against this implementation artifact, its five attempt IDs, and the post-settlement frontier. It must decide verification and case outcomes; this implementation report does not.
