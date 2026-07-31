# Lineage backlog snapshot — 2026-07-31

One-time markdown export of every **active** case on the review-lineage
graph, taken immediately before the Step 2 archive-to-fresh-root cutover
of the lineage diet plan
([lineage-diet-plan-20260731.md](impl-guides/lineage-diet-plan-20260731.md)).
After the cutover this file is the working backlog; the archived ledger
remains the historical authority for everything below, and the case IDs
here are references into that archive, not live graph authority.

Active means `outcome` outside the graph's inactive set — not just `open` —
so a future `regressed` case would belong here too (Step 1's deviation,
carried forward). Source of truth at export time:
`project-cases --root . --summary` at head
`evt_session_wrapup_final_movement_20260731`: 248 cases total, 95 active.

Exported: 95 active cases; 1 deferred case listed separately.

## Implemented, evidence failed — re-attempt or re-plan first (2)

### `case_9f3cd8c345601c0abb2ffaf4`

**Every review report lists what the graph still holds open**

- Kind: capability; state: open/implemented/failed
- Evidence: `art_graph_ops_proposal_20260729` (docs/impl-guides/graph-onboarding-cost-art_graph_ops_proposal_20260729.md), observation `obs_1fb5f60dd42749125b179a2b`, status open
- Last ingress match: new via `art_graph_ops_proposal_20260729` row key `PROP-623b1ef3b7ab`
- Attempt `attempt_go_g_review_surfaces_graph` (guide `art_graph_ops_plan_20260729`): implemented/failed

### `case_efa45f7cb354ebb03dd332cb`

**The toolkit's skill count is derivable rather than restated**

- Kind: capability; state: open/implemented/failed
- Evidence: `art_open_threads_proposal_20260729` (docs/impl-guides/open-threads-sweep-art_open_threads_proposal_20260729.md), observation `obs_e014d9c5bfc808eabccbc99f`, status open
- Last ingress match: new via `art_open_threads_proposal_20260729` row key `PROP-1ffa448b10f5`
- Attempt `attempt_ot_c_derivable_count` (guide `art_open_threads_plan_20260729`): implemented/failed

## Implemented, evidence inconclusive (1)

### `case_272b60f8dd01b11c5262b6ed`

**A clean `npm ci` reports eight moderate dependency vulnerabilities, while CI has neither an audit policy nor a reviewed, time-bounded exception mechanism. The affected advisories could not be enumerated offline, so current exposure is visible but untriaged.**

- Kind: defect; state: open/implemented/inconclusive
- Evidence: `art_code_review_v7_reissued_20260730` (docs/audits/code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md), observation `obs_cd0ec1f5d393d1a373b2babb`, status open
- Last ingress match: new via `art_code_review_v7_reissued_20260730` row key `art_code_review_v7_reissued_20260730:finding-8`
- Attempt `attempt_audit_v7_executable_quality_20260730` (guide `art_audit_v7_remediation_plan_20260730`): implemented/failed
- Attempt `attempt_audit_remediation_dependency_audit_20260731` (guide `art_audit_remediation_completion_plan_20260731`): implemented/failed

## Implemented, unverified — verification is the missing step (15)

### `case_0d83003319a63256300084a5`

**Parse the exact legacy Markdown attempt-header layouts already present in registered guides while preserving raw-byte guide binding, literal statement text, and canonical digest validation before any attempt is recorded.**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_attempt_header_compatibility_proposal_20260730` (docs/impl-guides/attempt-header-art_attempt_header_compatibility_proposal_20260730.md), observation `obs_adc772bf2b1b6aaf30c4fb6e`, status open
- Last ingress match: new via `art_attempt_header_compatibility_proposal_20260730` row key `PROP-1EB860A90FCA`
- Attempt `attempt_attempt_header_compatibility_20260730` (guide `art_attempt_header_compatibility_plan_20260730`): implemented/unverified

### `case_209592ede3e31d0c4827f112`

**The graph answers which findings are not yet cases**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_findings_graph_proposal_20260729` (docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md), observation `obs_1ac97acf33844140b4442336`, status open
- Last ingress match: new via `art_findings_graph_proposal_20260729` row key `PROP-1e160661206e`
- Attempt `attempt_fg_a_unadmitted_census` (guide `art_fg_plan_20260729`): implemented/unverified

### `case_23fda91e92d3b1cd6c1f01ed`

**Document the local ready-layer runner and its non-authority boundary.**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_local_ready_layer_proposal_20260730` (docs/impl-guides/local-ready-layer-art_local_ready_layer_proposal_20260730.md), observation `obs_7cc216a0320fc2c654afe0ff`, status open
- Last ingress match: new via `art_local_ready_layer_proposal_20260730` row key `PROP-LOCAL-PROCEDURE`
- Attempt `attempt_local_ready_layer_b_20260730` (guide `art_local_ready_layer_plan_20260730`): implemented/unverified

### `case_2b2500b718c6d3c90f70ab52`

**The Files-changed column omits source files the round actually changed: `lineage/legacy_bootstrap.py` (changed**

- Kind: defect; state: open/implemented/unverified
- Evidence: `art_pd_v5p_verify_20260728` (docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md), observation `obs_50b827268392d52b1dfe2379`, status open
- Attempt `attempt_v5pf_a_report_mechanics` (guide `art_v5p_findings_plan_20260729`): implemented/unverified
- Absent markers: NO_INGRESS_MATCH_RECORDED

### `case_37e0b5cce794ca5901964b22`

**The round released 1.24.0 — `version.txt` says `1.24.0` and `CHANGELOG.md` carries a `## [1.24.0] - 2026-07-28**

- Kind: defect; state: open/implemented/unverified
- Evidence: `art_pd_v5p_verify_20260728` (docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md), observation `obs_d925808d7750a448b5e3aff4`, status open
- Attempt `attempt_v5pf_c_release_tag` (guide `art_v5p_findings_plan_20260729`): implemented/unverified
- Absent markers: NO_INGRESS_MATCH_RECORDED

### `case_58608dce44ce7d9fb91eb791`

**Findings reach the graph without anyone remembering to put them there**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_findings_graph_proposal_20260729` (docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md), observation `obs_f0cd846e81fe7122904868da`, status open
- Last ingress match: new via `art_findings_graph_proposal_20260729` row key `PROP-88c2017b4c22`
- Attempt `attempt_fg_b_automatic_admission` (guide `art_fg_plan_20260729`): implemented/unverified

### `case_6ba97a5237a4461f5dedccc5`

**Keep operating-system metadata from moving an unchanged snapshot**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_snapshot_metadata_proposal_20260730` (docs/impl-guides/snapshot-metadata-art_snapshot_metadata_proposal_20260730.md), observation `obs_06ce643a1e7304dc86877016`, status open
- Last ingress match: new via `art_snapshot_metadata_proposal_20260730` row key `PROP-74676E6D8B63`
- Attempt `attempt_snapshot_metadata_defaults_20260730` (guide `art_snapshot_metadata_plan_20260730`): implemented/unverified

### `case_70d98def184fc4748b431f57`

**Keep the lineage inventory and attempt-opening contract synchronized with the dedicated writer.**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_attempt_header_baseline_regression_proposal_20260730` (docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_proposal_20260730.md), observation `obs_69feb7f0f1e6ff49834b17d0`, status open
- Last ingress match: new via `art_attempt_header_baseline_regression_proposal_20260730` row key `PROP-CONTRACT`
- Attempt `attempt_attempt_header_baseline_regression_20260730` (guide `art_attempt_header_baseline_regression_plan_20260730`): implemented/unverified

### `case_720b8d25a7e620e4b13b7f0a`

**Write a worker brief to an external output only after its byte-bound attempt event has been appended successfully, so a refused dispatch leaves no worker-visible instruction artifact.**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_attempt_header_compatibility_proposal_20260730` (docs/impl-guides/attempt-header-art_attempt_header_compatibility_proposal_20260730.md), observation `obs_39ceb4ff26f41a9d15d0e845`, status open
- Last ingress match: new via `art_attempt_header_compatibility_proposal_20260730` row key `PROP-F13A98F885BE`
- Attempt `attempt_attempt_header_compatibility_20260730` (guide `art_attempt_header_compatibility_plan_20260730`): implemented/unverified

### `case_7c7c1489131de208f998f70c`

**Every event this round appended carries local CEST wall-clock labelled `Z`. The head `evt_pd_impl_artifact` re**

- Kind: defect; state: open/implemented/unverified
- Evidence: `art_pd_v5p_verify_20260728` (docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md), observation `obs_3927130a41ed2d4e61ea309d`, status open
- Attempt `attempt_v5pf_b_ledger_clock` (guide `art_v5p_findings_plan_20260729`): implemented/unverified
- Absent markers: NO_INGRESS_MATCH_RECORDED

### `case_9359c4de19aa596ad50f9c73`

**Getting from the graph to a finding does not require knowing its file**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_findings_graph_proposal_20260729` (docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md), observation `obs_ff7bd20baf1f59fecfe08636`, status open
- Last ingress match: new via `art_findings_graph_proposal_20260729` row key `PROP-9089df657f3a`
- Attempt `attempt_fg_a_unadmitted_census` (guide `art_fg_plan_20260729`): implemented/unverified

### `case_ba9d276e4e3f6992c05a3ed8`

**Execute a compiled ready layer with bounded local process fan-out.**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_local_ready_layer_proposal_20260730` (docs/impl-guides/local-ready-layer-art_local_ready_layer_proposal_20260730.md), observation `obs_450668120ef27b299139e93f`, status open
- Last ingress match: new via `art_local_ready_layer_proposal_20260730` row key `PROP-LOCAL-RUNNER`
- Attempt `attempt_local_ready_layer_a_20260730` (guide `art_local_ready_layer_plan_20260730`): implemented/unverified

### `case_c25f6650f2b5f0a740705e2a`

**Two DoD bullets require a *result to be reported* — v5-verify IMPL-2's "the file is scanned for other inlined**

- Kind: defect; state: open/implemented/unverified
- Evidence: `art_pd_v5p_verify_20260728` (docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md), observation `obs_e4f505bc7d40bfdd8e466e2d`, status open
- Attempt `attempt_v5pf_a_report_mechanics` (guide `art_v5p_findings_plan_20260729`): implemented/unverified
- Absent markers: NO_INGRESS_MATCH_RECORDED

### `case_d546047a2e3fd42115d39347`

**Keep fixture-only causal history linear without weakening production guide-bound attempts.**

- Kind: capability; state: open/implemented/unverified
- Evidence: `art_attempt_header_baseline_regression_proposal_20260730` (docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_proposal_20260730.md), observation `obs_37fc9aff40fe829bf2e116bb`, status open
- Last ingress match: new via `art_attempt_header_baseline_regression_proposal_20260730` row key `PROP-FIXTURE`
- Attempt `attempt_attempt_header_baseline_regression_20260730` (guide `art_attempt_header_baseline_regression_plan_20260730`): implemented/unverified

### `case_f2fd8b33bf4217d8309b2f49`

**The attempt's recorded `hypothesis_digest` fixes route 1 — "let an integration bind an attempt whose opening h**

- Kind: defect; state: open/implemented/unverified
- Evidence: `art_pd_pcp_verify_20260728` (docs/impl-guides/pc-process-verify-art_pd_pcp_verify_20260728.md), observation `obs_6c4fb1960e256d97080f473d`, status open
- Attempt `attempt_pcpf_a_route_change` (guide `art_pcp_findings_plan_20260729`): implemented/unverified
- Absent markers: NO_INGRESS_MATCH_RECORDED

## Unstarted (77)

### `case_0173e4c6310fcca3f028b17f`

**The contract fixes `root_cause_digest = sha256({"root_cause": <statement>})` and gives a reproducible worked example. All six `hypothesis_digest` values the three guides published reproduce exactly from the sibling formula; **not one of the six `root_cause_digest` / `approach_digest` values does**. Swept 9 key names × 6 text transforms × 4 wrapper forms, including the double-`canonical_json` trap the section itself warns about — no match. The anti-loop guard `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares exactly these digests, so values from two conventions silently stop discriminating retries, which is the failure the digest-input section exists to prevent.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_impl_20260729` (docs/impl-guides/debt-and-capabilities-art_impl_20260729.md), observation `obs_6e46099205b9355084155fb5`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_0515a0d904471d521c24d181`

**Three markdown-structure traps cost time this round and none is stated anywhere: a `###` subsection inserted mid-`##`-section silently reparents every following paragraph until the next heading of its level; `raw.index("## Heading")` without surrounding newlines matches an inline citation (one matched 985 lines earlier); and `git checkout -- <file>` is the wrong undo for a mutation probe when the file also holds uncommitted work, because it restores HEAD and discards that work with the mutation.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_cf5be41dfd60ae0a72d82f79`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_0cabd939bef7ed787978442a`

**Nothing records which exclusion set produced a given ref. This run's `current_refs` was `sha256:55c312bb…` while a default-exclusion snapshot returned `sha256:c7852cf4…`; they agree only under a project convention (defaults ∪ `docs/audits` ∪ `docs/impl-guides`) that lives in no event. The manifest holds the exclusions, the ref set does not. Distinguishing "the code moved" from "I snapshotted differently" therefore depends on a human knowing the convention — and getting it wrong appends a permanent identity movement to an append-only ledger.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_b0ca96271e5de824a5c87043`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_139969ebb07d016bc63aa644`

**Define open-threads as reconciliation, admission, and measurement of unresolved lineage work with explicit transitions to scoped review or active-backlog planning.**

- Kind: capability; state: open/unstarted/unverified
- Evidence: `art_round_followup_proposal_20260730` (docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md), observation `obs_70354d29db9b74a7965abefc`, status open
- Last ingress match: new via `art_round_followup_proposal_20260730` row key `PROP-2d175b0fbfb4`
- Absent markers: NO_ATTEMPT_RECORDED

### `case_1976247906bce1b946091ecd`

**The `{guide-name}-…-{artifact_id}.md` composition IMPL-4 removed from `impl-guide` survives in six sites across two other skills. Following `start-impl:1002` literally would have named this round's implementation report at ~115 characters; the run wrote a 52-character name instead and recorded no deviation, so the instruction is both stale and silently unfollowed. The implementation report's `## Warnings` counted this pattern at two occurrences; it has at least eight.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_verify_report_20260727` (docs/impl-guides/pipeline-verify-artifact_pipeline_verify_report_20260727.md), observation `obs_63181f12d4be2a1e0452d095`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_1ce593c5d2b531fa10df89f8`

**Worktrees are created with `core.symlinks=false`, so all 17 `{skill}/references` symlinks materialize as 13-byte regular files while the index keeps mode 120000 and `git status` reports clean. Two agents reported it independently. A skill executing inside a worktree cannot resolve `references/*.md`, and IMPL-1's DoD item `[ -L {skill}/references ]` returns 17 false failures for a correct repository.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_2ad051b8fd4d00c616d5dca3`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_1f869d35e363b1c52c1d873d`

**The immutable Round 1 receipt and attempt evidence cite `7c3e01b1c1bf264e41c95e055f7b09d7a0f92c2d`, which is not the actual merge commit `7c3e01bdb3063448b6fb85938310043c46936c32`. The result ref set is valid, but forensic commit proof is not.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_open_threads_impl_20260729` (docs/impl-guides/open-threads-art_open_threads_impl_20260729.md), observation `obs_0325a1c507241f4c437b0ff5`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_231bc3bc121b054b57eb5fd0`

**The finalization order ends `… → register those exact bytes → append the events that resolve the artifact → lint → postflight resolve`, so **two mandatory steps run after the artifact's bytes are digested**. Any defect those steps surface is structurally unrecordable in the artifact that surfaced it: `## Findings` is the only part `ingest-findings` reads, and the digest is already bound. `start-impl/SKILL.md` names the deadline ("do this while the report is still editable — which is before it exists") but does not reconcile it with the order it then mandates, so the instruction and the procedure contradict each other. Reproduced by this repository's own v5 remediation run: the postflight `resolve` returned `stale` in both directions, that observation could not enter the implementation report it belonged to, and reaching a case required this separate review**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_6055b469fd0cbda6362f4537`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_241a46023a3183f35677a15a`

**The 40,000-byte hard cap leaves **48 bytes** of headroom at 39,952. One round's mandatory post-implementation CLAUDE.md update already consumed the budget once; this verification's own mandatory update has to fit in 48 bytes, which forces a curation pass inside every review cycle rather than once a quarter. A cap that is breached by the process that maintains the file is not yet calibrated.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_verify_report_20260728` (docs/impl-guides/v4-remediation-verify-artifact_v4_verify_report_20260728.md), observation `obs_40abcdf534eb1245f7227e58`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_29824712e169896224ad5995`

**Provide an opt-in round follow-up flow that turns newly admitted findings from one start-impl to impl-verify round into a visible, bounded next-work set.**

- Kind: capability; state: open/unstarted/unverified
- Evidence: `art_round_followup_proposal_20260730` (docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md), observation `obs_f51db0147e5abe7cf563a2b6`, status open
- Last ingress match: new via `art_round_followup_proposal_20260730` row key `PROP-f716280825c1`
- Absent markers: NO_ATTEMPT_RECORDED

### `case_2a03678557cb85e314ad3937`

**Kontrakt nakazuje każdemu przepływowi sekwencję `resolve → append exact immutable event(s) → lint → resolve postflight`. Dla `start-impl` ten postflight jest **strukturalnie niemożliwy**: `mode: resume` wymaga jednocześnie `expected_head_set` równego zapisanej głowie attemptu (`ATTEMPT_EXPECTED_HEAD_MISMATCH`) **i** równego bieżącym refom (`_current_ref_gate` → `STALE_CODE_HEAD:expected_head_set`), a integracja rundy — która jest jednym z „appended events" tej samej sekwencji — właśnie te dwie wartości rozdziela. Odtworzone na wszystkich trzech attemptach rundy: z głową attemptu → `STALE_CODE_HEAD:expected_head_set`, z głową bieżącą → `ATTEMPT_EXPECTED_HEAD_MISMATCH`. Nie ma wartości zwracającej `complete`. Skutek praktyczny: albo skill raportuje `stale` jako wynik poprawnej rundy, albo cicho pomija krok, który kontrakt nazywa obowiązkowym**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_b4081e2df5a7884d3fa3cbe7`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_2b335c6615d1a5e92de61e78`

**Both fixes span 16 and 17 sites and neither has an absence test, so a skill added later silently gets no untrusted-content citation and the version-display line can re-drift into a second variant. This repository's own documented guard for exactly this shape is an absence test across every file that could hold the pattern.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_0b94a184885061cb945ca221`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_3239dae33306d66240d84ad4`

****Eight of eight** worktree agents across two rounds were created at the pre-round commit rather than the declared base, and all eight recovered only because the expected-base block told them to check. The skill compensates for the harness on every single launch; nothing fixes the harness.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_54fdac752f5106eeff9cbfc6`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_33ecce742657436568793f83`

**The dynamic-ref matcher rejects any string containing `/head`, which matches a *filename* as readily as a symbolic revision. Measured this run: registering an integration receipt at `docs/impl-guides/head-move-artifact_headmove_20260729.md` returned `DYNAMIC_REF:document_ref` and appended nothing; renaming the file to `tree-move-…` with no other change registered cleanly. The token is meant to catch `refs/head`-style revisions, and the guard has no anchoring to the revision portion of a locator, so any document whose path segment begins with `head` is unregisterable.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_impl_20260729` (docs/impl-guides/debt-and-capabilities-art_impl_20260729.md), observation `obs_fff9746173e91227200c0b06`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_350f8f5cbff40d9fa741eeb4`

**Make the active-backlog path explicitly cover every active case after an opted-in full or delta code review, including cases first observed by implementation or verification.**

- Kind: capability; state: open/unstarted/unverified
- Evidence: `art_round_followup_proposal_20260730` (docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md), observation `obs_70ab7ca011c8e56ae61150be`, status open
- Last ingress match: new via `art_round_followup_proposal_20260730` row key `PROP-40a69c0d6d22`
- Absent markers: NO_ATTEMPT_RECORDED

### `case_3904f845173eaecb4fc11451`

**`register_finalized_artifact` verifies the artifact's bytes but not its `document_ref`, so an artifact can be registered at a revision absent from the graph (demonstrated). This is the v3 finding's own evidence, still live.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v3_verify_report_20260727` (docs/impl-guides/code-review-report-v3-impl-guide-verify-report-artifact_v3_verify_report_20260727.md), observation `obs_1d64349661afe4eb2ab6f720`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_3b1c5cf82bc1299144a0d790`

**The `WORKTREE LOSS` template's fields ("Reported changes", "Time wasted") assume work existed and was lost. An agent that crashes before committing produced none, and the template cannot express that without a false claim. Only the first state justifies hunting for partial results.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_38492262d6f36c9ccb8bf51e`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_47226c69564ded43cf442303`

**Confirmed live at the verified ref: `_resolve_guide` gates `source_ref_set` through `_current_ref_gate` (strict equality), so a report whose findings IMPL-1 now admits at a carried-forward ref still cannot be planned from. Admission and planning disagree about currency.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_verify_report_20260727` (docs/impl-guides/pipeline-verify-artifact_pipeline_verify_report_20260727.md), observation `obs_0b298a4bc1787e923851ed52`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_49607a8c83840630d11fe8f0`

**The guide's ownership map assigns four test files to round-1 workstreams and none to Workstream F, whose card nevertheless requires test scenarios and whose DoD is unsatisfiable without one. The workstream wrote 12 tests, ran them, mutation-probed six pins, then reverted them to respect exclusive ownership and handed over a patch. Had the orchestrator dropped that hand-off the fix would have shipped unguarded.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_a28290f5ad13a24035e821de`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_4a6d9a2a211496a9869f9232`

**Coverage instrumentation costs about 2.6× here (13.8 s → 35.9 s, and 44 s at the final ref), which puts a full-suite coverage run over the file's own `<30s` fast-tier budget. The guidance and the tool it prescribes disagree on this project.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_2a28894af84102d8e18cc6db`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_4c099ca5066a3b920844ea8a`

**A frame killed at the timeout leaves a truncated `job.out` on disk. It is correctly counted as a failure now, but a later `generate-fig.js` run would consume the truncated file as if it were good. Deleting it was deliberately left out, because a re-run that times out would then destroy a previously good dump.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_5476c331c16b888278ee9567`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_4cd8f5bfc43d7a6ab9728fb7`

**Both lines still state an unguarded `17 skills` although the repository now contains 18 `*/SKILL.md` files. The new mechanical guard covers README and CLAUDE only, leaving the Codex entrypoint stale.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_open_threads_impl_20260729` (docs/impl-guides/open-threads-art_open_threads_impl_20260729.md), observation `obs_0e71becad8cedd6bd4f9fb58`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_5afa28e5cb5b845a55024610`

**Before this round no test invoked `ingest-findings` or `ingest-merged-review` through `cli_main`. The library functions below them were well covered; the CLI layer where the defect actually lived was not covered at all, which is why a 554-test suite never saw it. A coverage percentage cannot show this — the uncovered thing was a call path, not a line.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_678037831d72e29ddae89236`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_5d4cdcba227b58f21af3dbf4`

**Sekcja poprawnie wyprowadza zbiór wykluczeń jako sumę `DEFAULT_EXCLUSIONS` i wykluczeń rundy, ale jej rozpisany przykład zakłada, że `docs/audits` i `docs/impl-guides` są wykluczone, i **na tej podstawie stwierdza**, że raport implementacyjny oraz receipty integracyjne leżą poza audytowanym drzewem. W projekcie, którego polityka bierze snapshoty z samymi wykluczeniami domyślnymi, oba **są** w zakresie — a wtedy rozpisana kolejność („merge → … → round commit → progress → integrate") zostawia ostatni zapis wewnątrz drzewa **po** ostatnim snapshocie, czyli produkuje dokładnie to `STALE_CODE_HEAD`, któremu ta sekcja ma zapobiegać. Orkiestrator musiał wyprowadzić własną kolejność: receipt i raport przed snapshotem wyniku, rejestracja raportu po integracji na tym samym ref secie**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_768e33bfe277ea3e46828072`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_5f1bc3231390ae84fb709323`

**Żądanie `ingest-proposal` niosące klucz **`findings`** zamiast **`items`** kończy się `status: complete`, `appended: true`, zarejestrowanym artefaktem, zarejestrowanym runem, zainicjalizowanym grafem — i **zerem case'ów**, bez ostrzeżenia i bez błędu. Odtworzone na czystym repozytorium: `cases: 0`, `observations: 0`, `lint` → `complete`, `warnings: []`. `findings` jest kluczem, którego używa **każdy inny ingress** tego toolkitu i którym posługuje się sekcja `### Partial-bootstrap ingress` kontraktu, więc pomyłka jest domyślna, a nie egzotyczna. Skutek: feature request operatora znika bez śladu, a graf wygląda na zdrowo zrootowany. Dla proposala pusta lista pozycji **nigdy** nie jest sensowna — w odróżnieniu od review bez tabeli znalezisk, które kontrakt świadomie dopuszcza**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_ec7b201ff37edf2b746dc7b6`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_6514215fb153f9c3dbb5e38a`

**A purity probe needs its own vacuity check and nothing says so. Two independent workstreams this round produced a first baseline that short-circuited before the projection was read — `STALE_GRAPH_HEAD` in one case, `MISSING_REF:source_artifact_id` in the other. Both sides would have matched and proved nothing. A third hit the same shape from the other direction: a byte appended to a file under `docs/impl-guides/` produced no warning because **not every file in that directory is a registered artifact** — wrong target, not a failed check.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_27812fb2d04a27ab52e91194`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_659d5d2b497204a9e52f72b4`

**Two registered receipts of this run describe `outstanding_case_ids` loosely — as "cases this attempt does not cover" — when the resolver returns every case the guide planned that is not yet **resolved**, including cases already attempted and integrated. Round 1's receipt additionally states that an agent stalled without committing, which finding 1 establishes was false when written. Both artifacts' bytes are bound and were deliberately not edited: mutating a registered artifact is the exact defect this round added a detector for.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_5118e90be77e81b77ecedc9f`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_65c17b514081e256ded57d15`

**Running any of these tools end to end requires a donor `.fig` for its schema chunk, and none is checked in — the README says to extract one from a real Figma export. Verifying IMPL-3, IMPL-14 and IMPL-15 required synthesizing a valid `fig-kiwi` donor that exists only in a scratchpad.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_a5bca67ccbb024bdf4905cfd`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_671b0dc89429ccc0ef7f933e`

**The new 40,000-byte CLAUDE.md cap left 94 bytes of headroom after a single round's mandatory post-implementation update, and this run had to trim its own additions twice to land under it. A cap that one documentation pass consumes entirely will force a curation pass every round, not once a quarter.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_0c205ad699a6204b7997449d`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_677525dd5561a3389a972219`

**The skill instructs an agent to split a shared-mechanism change into a behaviour-preserving refactor commit and then the fix, and to tag the last one; the merge protocol's primary path is `git cherry-pick impl-save/{letter}`, which takes exactly one commit. The two instructions are in the same file and contradict each other. Measured this run: the round-1 pick took the docstring and the new test and silently left the split behind, and only the card's own derived AST check caught it. Two of fourteen workstreams produced two commits.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_c4904ba13d34f389f402c228`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_75d9b86d2022d70f74eb54a9`

**The rule says to commit "when you are DONE with all your work". An agent lost to an API stall mid-task had committed nothing, so the recovery order (tag → hash → branch → worktree path) found nothing at every step. Instructing per-card commits then collides with the documented recovery `git cherry-pick impl-save/{letter}`, which takes exactly one commit and would silently take only the last of several.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_671020a0aab9741d0907ddfe`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_77582addd05d76f701074b13`

**`project-cases` does not expose a case `kind`, although a report that explains capability-specific attempt semantics needs to distinguish a capability from a defect without re-reading the event log.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_graph_ops_impl_20260729` (docs/impl-guides/graph-ops-art_graph_ops_impl_20260729.md), observation `obs_8e01c6a75ee2b185f39d408d`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_77c21ecbdde5a35eecece09f`

**A guide's `## Handoff — observations this planning run made about the pipeline` table reaches no case and now no detector either. `guide` is excluded from `CASE_OPENING_ARTIFACT_TYPES` by name, and the new unadmitted-findings scan derives its type set from that constant, so a guide's handoff rows are invisible to both. The three 2026-07-29 guides carry four such rows routed to "a scoped review" nobody has run; they have been unactionable since the guides were finalized and immutable.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_impl_20260729` (docs/impl-guides/debt-and-capabilities-art_impl_20260729.md), observation `obs_e8fe84805429c4b2d602533c`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_7a6203aa1d2ec07692419d92`

**On the `GENESIS` branch, `init_ledger` writes two events before the CAS-checked append; a competitor in that window returns `appended: false` with bootstrap events on disk (demonstrated).**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v3_verify_report_20260727` (docs/impl-guides/code-review-report-v3-impl-guide-verify-report-artifact_v3_verify_report_20260727.md), observation `obs_65bd8a5ad562341bb0b3636f`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_7c038fc7e95321a7f318247d`

**Three of this run's eight cards were planned against premises that were false at the base commit: a report's ref sets described as git-diffable when `create_snapshot` always writes a content digest; the `recorded_at` recovery route described as passing a host-clock check when restating a future parent is ahead of it by definition; and a join placed on `graph.observations`, which holds no `producer_key` at all (216 observations, five keys each). Nothing in the planning skill requires a card's stated premise about code to be re-verified against that code before the card is written; the only thing that catches it is the implementing agent's "card conflicts with the code → trust the code". Two rounds have now hit this, five cards total.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_impl_20260729` (docs/impl-guides/debt-and-capabilities-art_impl_20260729.md), observation `obs_cae0f8a16c6bc4323c75a37e`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_809137eca2feca7a04c287b6`

**The card's own DoD checklist does not require a mutation probe, while the workstream-level conventions state both its cards' DoDs require one. The agent followed the more specific instruction and probed anyway. No rule states which mutation such a probe should perform, either — it derived one from the card's edge-case language.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_c71a77ce8bc73ddb89f3e53a`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_8212cee34b5f59c5290c3640`

**The guide's head note stated all sixteen findings were "re-confirmed present at that new ref", yet three separate agents found stale inherited counts in their own cards — 33 vs 36 bullets, 9 vs 12 gotchas, 8 vs 9 issues, 13/~14 vs 12/16 headings. A re-confirmation that checks existence but not the numbers reads as a stronger warranty than it is.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_f740653f6f890958609344ae`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_8230f3061e20d9e4234671d5`

**Three Round 2 cards named one site and had two (IMPL-4, IMPL-5, IMPL-10). Each DoD is phrased against whichever site the reviewer looked at, so satisfying the DoD leaves the defect live. `start-impl`'s "find all occurrences" step caught all three.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_0d60e502aab697f9ccb7e5aa`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_826aaee65e887890df131297`

**A frame killed at the 90 s bound leaves a truncated `job.out` on disk. It is correctly counted as a failure now, but a later `generate-fig.js` run consumes whatever is on disk and would take the truncated dump as good. Deleting it was deliberately left out because a re-run that times out would then destroy a previously good dump — so the safe fix is neither keeping nor deleting.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_verify_report_20260728` (docs/impl-guides/v4-remediation-verify-artifact_v4_verify_report_20260728.md), observation `obs_3fd6ce143856b3bc80347980`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_870eec0e67efdca7d8b53b0d`

**Ścieżka „operator dyktuje featury → dokument → `ingest-proposal` → case'y `kind: capability` → plan → `verified_delivered`" **istnieje w całości** i została odtworzona wykonaniem (dwa case'y `capability` otwarte na czystym repozytorium bez żadnego review). Nie ma jej natomiast **w zdaniu, które decyduje o uruchomieniu skilla**: `description` mówi „Transforms a **report** (code review, product review, conversation findings)", a triggery to „turn report into tasks", „prepare guide", „plan the implementation". Ani słowa o feature, nowej funkcjonalności, „chcę żeby to robiło X". Operator proszący o featury a, b, c nie trafia tam i uznaje, że nowej funkcjonalności nie da się wpiąć do grafu — co zdarzyło się właścicielowi tego repozytorium w tej sesji. Sekcja `## OPERATOR PROPOSAL` w ciele skilla jest niewidoczna dla routingu, bo routing czyta wyłącznie `description`**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_6614858b34f9ec18fba7d8aa`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_8817cce15efa0e6f30a33a41`

**Keep merge-reviews presentation-only and make the choice between round follow-up, active backlog, open threads, and review merge explicit and testable.**

- Kind: capability; state: open/unstarted/unverified
- Evidence: `art_round_followup_proposal_20260730` (docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md), observation `obs_e3defedb491727b8c747392d`, status open
- Last ingress match: new via `art_round_followup_proposal_20260730` row key `PROP-3d7ceb3a06ed`
- Absent markers: NO_ATTEMPT_RECORDED

### `case_890045db96888e7b5c444fd4`

**An unscoped `assertIn` is vacuous for any sentence the file also cross-references: deleting the real instruction leaves the pointer behind and the test stays green. Found by mutation sweep in tests written the same session — one vacuous test and two vacuous assertions across two agents. These skills deliberately cite their own rules, so this is a hazard for the whole exact-string convention, not one bad test.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_b829bb790684c31b650ff203`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_89c34b432699ce82aab39d91`

**The card scoped lint to `lineage/` and `tests/`. `brain-memory/setup/retrieval-eval.py` (854 lines) is neither, and carried six real lint findings — a gate installed to the card's letter would have been blind to the largest unscoped file in the repository.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_f7fd39cd59e945f99d193890`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_92b0079942fdaf5fc832e039`

**The source finding described the defect as "no temp-and-rename **and** no timeout wrapper"; the card's What-to-do and DoD bind only the first half. The agent implemented what the DoD binds and flagged the gap rather than silently doing or skipping it. The timeout half now travels unplanned. This is the recorded "v4 finding 11" shape recurring — a finding naming several things where the DoD binds one, so the unbound half closes by omission.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_8acef365ee4f9ade5e9e72ff`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_9abe27250f5146e547f4437f`

**Capability attempts correctly carry `approach_digest` in their event, but current `project-cases` output presents that value under `root_cause_digest`; the report API therefore contradicts the capability contract it is meant to display.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_graph_ops_impl_20260729` (docs/impl-guides/graph-ops-art_graph_ops_impl_20260729.md), observation `obs_d9adb7055b661dc4781d29e5`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_9ce163df98867d6de37b70d0`

**Worktree agenta jest tworzony na commicie **starszym niż `HEAD` orkiestratora**, i nie jest to rzadkie: w tej rundzie trafiło **3 na 3 agenty**, każdy jedenaście commitów za zadeklarowaną bazą, w tym agent rundy 2 uruchomiony wiele minut po commicie bazowym. Poprzednia runda w tym samym repozytorium: 5 na 6. Wszystkie trzy naprawiły się same wyłącznie dlatego, że prompt niósł blok „Expected base commit"; agent bez tego bloku implementuje wobec drzewa, którego nie ma, i produkuje commit cherry-pickujący się **czysto** na sprzeczny kod — czyli tryb awarii, po którym nie zostaje żaden ślad do zauważenia. Sam SKILL.md nazywa to zjawisko, ale opisuje jako pomiar jednej rundy; druga niezależna runda podnosi to z anegdoty do charakterystyki**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_86a6ad11d03c8bca668e3882`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_9e772f4f81c6bd8637cb775e`

**The card requires a new scoped unit pin yet declares no test file, while also requiring the existing shared-reference integrity test to pass unchanged. The implementation necessarily adds an unowned test file, weakening exclusive-file planning.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_lang_proto_impl_20260729` (docs/impl-guides/language-scaffold-art_lang_proto_impl_20260729.md), observation `obs_8f170d949a300fc7ae12d52a`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_a0396fdd9c0cbdc5c032804e`

**Two byte caps are effectively exhausted. `CLAUDE.md` finished at 39,867 of 40,000 — 133 bytes, the fourth consecutive round to finish within 60 bytes of the cap even after overflowing four entries. `start-impl/SKILL.md` is at 86,090 of 88,000 — 97.8%, which trips the escalation criterion the budget document states.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_14f3e483632114e2a74be96a`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_a07ae36e616803eac5fadaa5`

**A successful `append` returns `{"event": {...}}` with no `appended` key, while a refusal returns `{"status", "reasons"}`. A caller checking a success flag reads a landed event as a failure — this run did exactly that, reported `WS-A APPEND FAILED`, and only discovered the event was on disk when the retry returned `STALE_GRAPH_HEAD` naming the event it had just written.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_921692f8d748d5075dbb0aa4`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_a68d102c57576fa80c1ed8b6`

**Graf zrootowany wyłącznie na `proposal` — czyli na dokumencie, który **nie zaobserwował ani jednej linii kodu** — nie dostaje markera ani ostrzeżenia; `proposal` nie należy do `ROOT_BOOTSTRAP_SOURCE_KINDS` (`{verification_report, implementation_report, delta_review, session_note}`), więc nie może zadeklarować `bootstrap`. Odtworzone: ingest na `GENESIS` → `complete`, `lint` → `complete`, `warnings: []`. Relacja jest przez to odwrócona: graf zrootowany na raporcie weryfikacyjnym, który kod **widział**, niesie `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE` na zawsze, a graf zrootowany na czystej intencji operatora milczy. Ostrzeżenie ma mówić „ten graf widzi mniej, niż myślisz" — a nie widzi go dokładnie ten root, który widzi najmniej**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_5b051df9b1b4fb03642cdb1c`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_a7bfc4e47606fdb8271bc452`

**The scaffold has no standard producer for hub `preview-*.png`; the refresh can only run a user-supplied preview hook or report a named skip, so a default end-to-end visual refresh remains undefined.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_prototype_loop_impl_20260729` (docs/impl-guides/prototype-loop-art_prototype_loop_impl_20260729.md), observation `obs_733f3f014c58d8cb0ac3fe42`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_b1689d2123a6ab6d90a7aad9`

**The contract defines inputs for hypothesis, root-cause and evidence digests but not `approach_digest`. Two planning runs independently used an approach-object convention, so a future capability planner can produce an incomparable value without a refusal.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_lang_proto_impl_20260729` (docs/impl-guides/language-scaffold-art_lang_proto_impl_20260729.md), observation `obs_73c4a2a2ebfa4de05e4d6605`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_b2b082bb6b7aaaaeb936d12a`

**Confirmed live: `_resolve_guide` accepts `{review, merged_review, verification_report, legacy}` while `CASE_OPENING_ARTIFACT_TYPES` includes `implementation_report`. After IMPL-1 such a report can open cases and can never be named as `/impl-guide`'s source — including this round's own implementation report, whose ten findings therefore have no planning route.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_verify_report_20260727` (docs/impl-guides/pipeline-verify-artifact_pipeline_verify_report_20260727.md), observation `obs_ecc917c915f976d5204acefd`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_b94216c5c0d58f2edf242ff8`

**The review states leftover cross-file DoD "can never be recorded against it" once an attempt is *integrated*. `allowed_transitions["implemented"]` is empty, so the attempt closes at its **progress event**, before any integration exists. Proved behaviourally against a ledger holding zero integration events. The stated deadline is later than the real one, which makes the merge-time window look optional when it is the only window.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_34f85cae198889180eb52041`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_ba851f4d9336c54eecde26e5`

**`if len(graph.heads) != 1:` can never execute: `load_graph` appends `PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION` to `graph.errors` for any multi-head graph, so the `if graph.errors:` return always wins. Pre-existing, one of two uncovered lines in the module at the base commit and still uncovered.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_64d6f87daafc9b56a394d6f3`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_bab49bd9d4d48384d78e7ddf`

**IMPL-7 lists nine cited skills, calls the same set eleven in the execution plan, and simultaneously requires a set derived from repository-writing/auditing duties. The actual derived set is 17, so an implementer cannot satisfy all three statements without expanding the immutable scope.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_lang_proto_impl_20260729` (docs/impl-guides/language-scaffold-art_lang_proto_impl_20260729.md), observation `obs_6ba4b95afecf64033add4d22`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_ca7bc77b13bc0ba32844aa29`

**Both fixes span 16 and 17 sites and neither has an absence test. I confirmed 16/17 and 17/17 by hand today; nothing stops a skill added tomorrow from silently carrying no untrusted-content citation, or the version-display line re-drifting into a second variant — the exact five-variant decay IMPL-12 was created to undo. This repository's own documented guard for a multi-site fix is an absence test across every file that could hold the pattern, and it is the one guard these two fixes lack.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_verify_report_20260728` (docs/impl-guides/v4-remediation-verify-artifact_v4_verify_report_20260728.md), observation `obs_abcc5a9d0984325f734bb720`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_cae14bf57153b235df6b79de`

**The capability this run delivered immediately found 56 finding rows across 7 registered artifacts with no case on the graph, including the 14 rows of `art_pd_impl_report_20260728` that `CLAUDE.md` already describes as "remaining to be planned from that artifact". They are now detectable and admissible with one `ingest-findings --artifact-file` per artifact, but nothing schedules that, and the carry-forward rule refuses an artifact at a ref the head chain no longer carries forward — so the window is not open indefinitely.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_impl_20260729` (docs/impl-guides/debt-and-capabilities-art_impl_20260729.md), observation `obs_537f2071a916d6404f2ea0a1`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_cd1fd530f423a1896760eea4`

**IMPL-16 replaced the stale four-skill list in the opening sentence with a category so it could not go stale again. One section down, `### Who runs this` still enumerates: ten graph-touching skills, then six deliberately outside. That is 16 of 17 — `design-prototype` appears in neither list, having been added in 1.19.0 after the paragraph was written. Confirmed genuinely outside the graph (zero lineage references in its SKILL.md), so the omission is a documentation gap, not a routing one — but it is the same drift the card was fixing.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_verify_report_20260728` (docs/impl-guides/v4-remediation-verify-artifact_v4_verify_report_20260728.md), observation `obs_06529c2fcff59bf73151ee4e`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_cf3fa339a8c9d30ef124ffe0`

**Procedura każe rozwiązać `version.txt` przez „this file's real path → parent dir → `version.txt`". Przy instalacji przez symlink (`~/.claude/skills/start-impl` → repo) realna ścieżka tego pliku to `<repo>/references/version-display.md`, a jej katalog nadrzędny to `<repo>/references/` — **`version.txt` tam nie leży**, tylko poziom wyżej, w korzeniu repozytorium. Procedura nie odtwarza wartości, którą sama publikuje; wersję (1.21.0) znalazłem, idąc łańcuchem symlinków ręcznie. Jest to ta sama klasa defektu, którą tamta runda naprawiała w `CLAUDE.md` projektu: dokument opisujący drogę do liczby, który do niej nie prowadzi**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_14ca3f4497aedf80340228f3`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_d169657f9248aa3458d979ce`

**The operator-proposal procedure does not say which text is normalized as the outcome sentence. Reproducing `PROP-1e160661206e` requires inferring the `## ` heading, so two planners can admit a different capability fingerprint from the same request.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_open_threads_impl_20260729` (docs/impl-guides/open-threads-art_open_threads_impl_20260729.md), observation `obs_c61930d2f7323e52f8166eed`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_d20f75df1d5debb9a357a1e3`

**Both say the 22 cases were implemented across "three rounds and **eight** attempts". The graph holds **nine** for this guide — the ninth is `att_r3_deferral_contractrow_20260727`, the deferral attempt this same release introduced as a named mechanism. The implementation report says nine.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_verify_report_20260727` (docs/impl-guides/pipeline-verify-artifact_pipeline_verify_report_20260727.md), observation `obs_d3b59dd4e75eb8f420092156`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_d4c3cda71699338700ea755d`

**Installing the quality gate made the repository generate `.coverage`, `.ruff_cache/` and `.mypy_cache/` inside the audited tree. The snapshot deliberately does not read `.gitignore`, so these enter the ref set and make the recorded code head depend on when someone last ran the linter. This run had to delete them by hand before every snapshot.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_0e9391ba5fc1f895560f7414`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_d65757b69c162eb480b5268e`

**A finding's claim about a file becomes a case and then a card without anyone re-opening the file. Two of twenty cards this round were planned against premises false at the base. One propagated through three artifacts — a round-3 integration receipt, an implementation report's finding 4, then the card — and none re-checked it. The contract guards a *fix* that names too few sites; nothing guards a *finding* that names a site which does not exist. Implementing agents caught both only because "card conflicts with the code → trust the code" sent them to the file.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_675b7ee97dbdca299213f35c`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_de3a4cd4651d11a0bdb0241a`

**The command cannot distinguish "you sent no findings" from "everything you sent was already on the graph": both return `complete` with `FINDINGS_ALREADY_ADMITTED` and `appended: false`. After this round's whitelist the misnamed-key route is closed, so the residual is a misleading warning rather than a silent loss.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_1104d88ebff38564baceb8c5`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_de3df24e05b74b1a85f51bd1`

**Route a validated round follow-up set through a single planner entry point into source-bound guides and explicit handoffs without creating a mixed-provenance guide.**

- Kind: capability; state: open/unstarted/unverified
- Evidence: `art_round_followup_proposal_20260730` (docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md), observation `obs_8970d42138119c2e386a25f3`, status open
- Last ingress match: new via `art_round_followup_proposal_20260730` row key `PROP-1c74e1abea1a`
- Absent markers: NO_ATTEMPT_RECORDED

### `case_dfcb1001c4df1b9a9f3d84e2`

**Source finding 11 named function length alongside file size and listed `ingress.py`; IMPL-11's DoD bound only `model.py`'s size and `cli.main`. Four functions of ≥150 lines remain, and `ingest_review` at **220** is now the longest in the package — it grew from the 217 the guide measured. The file-size half of the finding closed; the function-length half never had a DoD point, so it closed by omission rather than by work.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_verify_report_20260728` (docs/impl-guides/v4-remediation-verify-artifact_v4_verify_report_20260728.md), observation `obs_71ca09266c49e7f433aa68f9`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_e086c0a478f451ad050a3315`

**`_resolve_guide` accepts source artifact types `{review, merged_review, verification_report, legacy}` while `CASE_OPENING_ARTIFACT_TYPES` includes `implementation_report`. After IMPL-1 such a report can open cases but can never be named as `/impl-guide`'s source.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_636a792cdb610c59793678f0`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_e933eb671b23faa2cf03dec2`

**IMPL-1 names two currency gates; there is a third. `_resolve_guide` gates `source_ref_set` through `_current_ref_gate` (strict equality), so after admission succeeds at a carried-forward ref, `/impl-guide` on that same report still returns `stale`/`STALE_CODE_HEAD:source_ref_set`. Verified empirically. The card's stated goal — unblocking `PROC-1…15` in practice — is half delivered: those findings can now be admitted but not planned from.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_5e6f1701de01a9ede7c347b2`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_e9ce8caf52ae700db67898c0`

**The review formats require the actual case kind, but `project-cases` omits `kind`; both formats must render it as unavailable and cannot distinguish capability from defect from their own read-only input.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_graph_onboarding_verify_20260729` (docs/impl-guides/graph-onboarding-art_graph_onboarding_verify_20260729.md), observation `obs_5bd3a1c0fdafb5837ef343be`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_e9ebde613c038ae6123bf9ae`

**The legacy-bootstrap family's CLI handlers forward the whole request dict downward without a request-key whitelist, so an unknown key is still read past after this round closed the four ingress handlers. Measured by two independent workstreams. A related earlier report of `request.get("source_available")` being fail-open needs one correction: that call takes **no default at all** and the fail-open comes from the guard being `is False`; two of its three sites are now closed at the CLI boundary anyway, and the legacy-bootstrap forwarding is the real residual.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_9d7c45996df5be1d35515ef6`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_ed0048dcf1e7f3f85cd9b181`

**An ingress builds its whole event, so it supplied `utc_now()` and had no way to state `recorded_at`. Against a ledger head stamped ahead of true UTC — which this one was, by ~1h50m, because its events carry local wall-clock time labelled `Z` — every ingress is refused with `RECORDED_AT_PRECEDES_PARENT` and **no case can be opened on the graph at all** until the wall clock catches up. The three ingress commands are the only ones with no escape: `append`, `register-artifact` and `record-integration` take a whole event document and can restate the parent's instant, which equality accepts. Reproduced by this review's own admission being refused. The repair (an optional caller `recorded_at` on all four ingresses) had to be delivered as **out-of-pipeline movement**, because opening a case for it required the ingress it had disabled**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pipeline_contract_20260728` (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md), observation `obs_3112a480b743d0aa2cede5fc`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_f15ad35a63a5eae2e7f4b3ad`

**Of the 16 `model.py:NNN` / `cli.py:NNN` citations the projection split had to update, **12 were already wrong at the base commit** — one described as "inside `_apply_artifact`" was a dataclass comment, another pointed at `directory.mkdir`. Two arguments recorded in `CLAUDE.md` rested on them. Line-number citations decay faster than anyone renumbers them.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_v4_impl_report_20260728` (docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md), observation `obs_ad9a5ee67fe8bc7e9bf30933`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_f459cbc97e3badb807ad8563`

**The guide's published digest formula `sha256(canonical_json({…}))` double-encodes, because `lineage.model.sha256` applies `canonical_json` itself; following it literally reproduces nothing. Its published *values* are correct. Separately, the guide digests `case_ids`, which lets a narrowed retry produce a fresh digest for an unchanged strategy — the bypass `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` exists to prevent.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_11bea2548cdbfc8b8968defd`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_f5cd1793eb711695ea3f4fef`

**The stale-tag sweep classified a leftover `impl-save/*` tag with `git merge-base --is-ancestor {tag} main`, but the merge protocol is `cherry-pick`, which mints new hashes — so the check returns NO for a perfectly merged tag and NO for an abandoned one, and cannot discriminate. Measured on all five Round 1–2 tags: `ancestor-of-main=no`, `patch-on-main=yes`. Any run ending before its own tag cleanup makes the next run stop and ask about already-merged work.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `artifact_pipeline_impl_report_20260727` (docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md), observation `obs_c77047be88e495cf52bb0547`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_fac5eac4a002fcd0c57b90a3`

**The skill says how to *recover* a lost agent's work but never how to tell a slow agent from a dead one, and every signal it names — tag, commit hash, branch — is git-shaped, so a card whose DoD demands a multi-step non-git proof produces none of them for its whole duration. This run declared a live agent dead on that basis and committed its uncommitted work; the agent returned 2h28m later, having been mid-proof the whole time. Its own framing: a liveness heuristic keyed on commit activity misjudges exactly the cards whose DoD demands a slow, non-git-visible proof. The worktree lock was the one available liveness signal and it was read backwards — the harness holds it *for a running agent*.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_pd_impl_report_20260728` (docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md), observation `obs_a5c2b77a055c723dd8ba51e4`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

### `case_facbc3236e7c001f9ac9d940`

**The mandatory post-implementation `CLAUDE.md` update has no guidance for a `CLAUDE.md` that is already at its 40,000-byte hard cap. It bound twice in this single run: once at 40,053 bytes when a workstream's required cross-file edit was applied, and once at 40,260 when the mandatory update itself was written. Both times the orchestrator had to invent the consolidation. A workstream had separately declined a conditional edit to the same file with 42 bytes of headroom. The step reads as append-only while the cap makes it a replace-or-overflow operation.**

- Kind: defect; state: open/unstarted/unverified
- Evidence: `art_impl_20260729` (docs/impl-guides/debt-and-capabilities-art_impl_20260729.md), observation `obs_effacbfb82832205e58867fc`, status open
- Absent markers: NO_ATTEMPT_RECORDED, NO_INGRESS_MATCH_RECORDED

## Deferred (inactive, listed for completeness)

### `case_fa55c760cf997a1f79fd1ee1`

**Provide a host-owned mandatory handoff renderer and post-render receipt that alone may attest handoff_delivery shown, and a fan-out dispatch receipt for ready workstreams.**

- Kind: capability; state: deferred/unstarted/unverified
- Evidence: `art_flow_throughput_proposal_20260730` (docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md), observation `obs_e0d6a730079ba9acae9c01f9`, status open
- Last ingress match: new via `art_flow_throughput_proposal_20260730` row key `PROP-HOST-HANDOFF-AND-DISPATCH`
- Absent markers: NO_ATTEMPT_RECORDED
