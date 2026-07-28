# Handover — two `/impl-verify` runs, 2026-07-28

Two implementation rounds landed today and **neither is verified**. All 25 of their
cases are `open`; only an `impl-verify` `verification_recorded` event can change that.
Run them **in separate sessions**, V5 first — its cases are the older ones and the
pipeline-contract round changed the machinery V5's verification will use.

Shared state, measured at handover time:

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Repo / component:** `repo_claude_skills` / `github.com/mkoslacz/claude-skills` / `toolkit`
- **Graph frontier:** `evt_28022b48f1f3f7da48745552`
- **`current_refs`:** `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`
- **Gates at that ref:** 445 tests OK · `ruff` clean · `mypy` clean (13 files) · coverage 76.7% vs `fail_under=73` · `install.sh` exit 0 · `lint --root .` complete
- **Boundary:** merged to local `main`; **not pushed, not deployed, not live**

**Re-measure everything before using it.** A concurrent session was writing to this
ledger and to `main` throughout, so the frontier and `current_refs` above may already
have moved. That is not a warning about staleness in the abstract — it is what
stranded two attempts in round 2 (see the PC prompt).

---

## Prompt 1 — V5 remediation

```text
/impl-verify docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md

Continued flow on the lineage graph. Do not auto-detect anything; these are the
exact immutable references.

Guide artifact : artifact_v5_plan_20260728
Guide digest   : sha256:8c12b17403eecdaeea8ed6a25e02ef97c42aad72a4e1c6dd5c133ba32c6b303d
Guide run      : run_v5_planning_20260728
Source review  : art_code_review_v5_20260728
Implementation report (registered, immutable):
                 artifact_v5_impl_report_20260728
                 sha256:58f96c6e555ebc7edae07ac18468ac58170b7818b81318fe2dbc4704c4be5c42
                 docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md

Verified candidate ref set (re-snapshot and confirm before use):
  repo_claude_skills / toolkit /
  sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834
  Exclusions: DEFAULT_EXCLUSIONS + docs/audits + docs/impl-guides.

Graph frontier at handover: evt_28022b48f1f3f7da48745552

Attempts (9, all implemented / unverified / cherry-picked):
  attempt_v5_a_write_path          IMPL-1,2,3,5
  attempt_v5_b_exclusions          IMPL-4
  attempt_v5_c_reference_guards    IMPL-6,12
  attempt_v5_d_byte_budgets        IMPL-8,10
  attempt_v5_e_coverage_gate       IMPL-9
  attempt_v5_f_merge_match         IMPL-11
  attempt_v5_g_enumerations        IMPL-13,14,15
  attempt_v5_h_dump_artifact       IMPL-16
  attempt_v5_i_function_length     IMPL-7

Cases (16, all open):
  case_369f4aefa244ccb875e17e18, case_455dd908d327f9933de929f4,
  case_544360841d535bf5075f8e5f, case_5914e0e9bfbcdae01c0351c9,
  case_65e5d1a4174a939a0f61f6b4, case_7320c2b3179dc25f9c0526eb,
  case_8649476f85e85e6bd722eb35, case_8b8803ac6f63ef2cfee25bde,
  case_8d66cd3c051904aa0f6b7fdf, case_90ded47282637a0fc9000cb4,
  case_9e987f16332f253db77146b3, case_a3cdecf0dc328dfdf46bfea2,
  case_d1fa0471f47501c5e1be7fb8, case_d4b857a4dd58641ef91438b5,
  case_e62765376dd99d6fec794b3e, case_fc74fd0276d61a22b0baf5e2

Integrations: evt_v5_r1_integration (8 attempts, 15 cases),
              evt_v5_r2_integration (1 attempt, 1 case)
Movement before the round: evt_v5_impl_movement, attemptless manual_hotfix,
              empty attempt_ids and case_ids — it claims no repair.

Four things this verification must not take on trust:

1. case_8649476f85e85e6bd722eb35 (IMPL-4) was implemented with NO production
   change. The defect was absent at the ref; the deliverable is 11 negative tests
   plus a mutation probe. Verify the guard, not a diff. Its two prior attempts
   both failed, so a third failure means the case needs a different hypothesis,
   not a retry.
2. case_a3cdecf0dc328dfdf46bfea2 (IMPL-7) claims behavioural purity proved by
   byte-identical `lint`, `project-cases` (both forms) and `resolve` output over
   the real ledger. That claim was made at sha256:815b4afe and the ledger has
   grown since. Re-derive it against a copy at the current ref rather than
   accepting the report's figures.
3. cli.parser GREW, 191 -> 209 lines, and stays whole. Its DoD binds it to "under
   the threshold OR a written justification", not to a number. Check the
   justification is in its docstring, then accept the growth.
4. The report's own `## Findings` table has already been ingested
   (12 cases, producer keys artifact_v5_impl_report_20260728:finding-N). Do not
   re-open them; they are separate work, not part of this guide's scope.
```

---

## Prompt 2 — Pipeline contract remediation

```text
/impl-verify docs/impl-guides/pipeline-contract-remediation-artifact_pipeline_contract_plan_20260728.md

Continued flow on the lineage graph. Do not auto-detect anything.

Guide artifact : artifact_pipeline_contract_plan_20260728
Guide digest   : sha256:2d923d449213bddfb8808111b83457c56e4f40f67c57e1d0422b085b36bf5a9e
Guide run      : run_pipeline_contract_plan_20260728
Source review  : art_pipeline_contract_20260728
                 sha256:bc6491c501738fe7119b39e3faf5a1cbaf01bd819d482f8444f70fd019e50db9
                 docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md
Implementation report (registered, immutable):
                 artifact_pc_impl_report_20260728
                 sha256:5b4c96d267b2a7a8f814ede546974da18af8a24f3f332c0ea137615fa6c74455
                 docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md

Verified candidate ref set (re-snapshot and confirm before use):
  repo_claude_skills / toolkit /
  sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834

Graph frontier at handover: evt_28022b48f1f3f7da48745552

Attempts — EIGHT exist, SIX were integrated. Verify the integrated six:
  attempt_pc_a_proposal_items             IMPL-1  cherry-picked
  attempt_pc_b_version_path               IMPL-2  cherry-picked
  attempt_pc_c_start_impl_rules           IMPL-3,6,7,8  cherry-picked
  attempt_pc_d_proposal_root_at_current   IMPL-4  cherry-picked
  attempt_pc_e_ingress_clock_at_current   IMPL-5  cherry-picked
  attempt_pc_f_proposal_routing           IMPL-9  cherry-picked

STRANDED, do not verify, do not treat as failures:
  attempt_pc_d_proposal_root              integration_state: candidate
  attempt_pc_e_ingress_clock              integration_state: candidate
  These are the attempts the round actually opened and worked under. A concurrent
  session advanced current_refs between their attempt_started and this round's
  integration, and _apply_integration then requires expected_head_set to equal
  BOTH current_refs (projection_handlers.py:1034) AND each attempt's own recorded
  head (:1067) — values a concurrent head move separates permanently. The work was
  re-bound at the current head under identical hypothesis and root-cause digests
  with no code re-run. They are left on the graph deliberately. This is finding 1
  of the implementation report and is already case_4e0c85827db37be81461a3b9.

Cases (9, all open):
  case_3f494f79934aee6a720b11ce, case_3ff383243314b9fc364b4e8e,
  case_40a1ac6ae1dfc09d36735a9e, case_6ad6dcb032d8fef38b269043,
  case_a6b0bce734baae55e9159d6b, case_ccedc13f7ff8b2d1aff283e6,
  case_d98d7956c532dca83879cbeb, case_f8e9f3e75e592052cd528d63,
  case_fa4f0ab3619a5de7ab2df284

Integrations: evt_pc_r1_integration (3 attempts, 6 cases)
              evt_pc_r2_integration (2 attempts, 2 cases) — proof artifact is
                artifact_pc_r2_rebound_20260728, NOT
                artifact_pc_r2_integration_20260728. The latter is registered,
                unmutated, verifies complete, and was never used by an
                integration: it described the binding that was refused. Both are
                on the graph on purpose.
              evt_pc_r3_integration (1 attempt, 1 case)
Movement before the round: evt_ingress_clock_movement, attemptless manual_hotfix.
              It carried a REPAIR — the recorded_at escape — because the pipeline
              could open no case for the defect that had disabled its own ingress.
              That is why case_a6b0bce734baae55e9159d6b (IMPL-5) exists: to carry
              it on a real attempt. Verify the attempt, not the movement.

Five things this verification must not take on trust:

1. case_a6b0bce734baae55e9159d6b (IMPL-5) required no production change to the
   escape itself — the deliverable is a behavioural test plus a DECIDED
   convention. Verify that the convention is written where a reader lands from
   the refusal code (lineage/model.py utc_now and
   _require_recorded_at_not_before_parents, and references/lineage-v4.md beside
   the event envelope), and that lint over a COPY of the ledger still returns
   complete with the three historical inversions intact.
2. case_f8e9f3e75e592052cd528d63 (IMPL-7) claims the postflight window exists.
   It is executable: run `resolve` with flow start-impl, mode resume, after an
   attempt_progressed and BEFORE that round's integration, with expected_head_set
   equal to current_refs. It returned complete four times this session. If it
   does not for you, the card failed.
3. case_ccedc13f7ff8b2d1aff283e6 (IMPL-4) is only half-visible without IMPL-9.
   The marker is additive and nothing forces a caller to declare it, so verify
   that impl-guide's OPERATOR PROPOSAL step 3 requires
   bootstrap {source_kind: proposal, reason} at GENESIS. Without that sentence
   the marker never appears from the one path that creates such roots.
4. case_40a1ac6ae1dfc09d36735a9e (IMPL-1) has a reproduction in the report with
   exact before/after CLI output. Re-run it; do not accept the transcript.
5. The report's `## Findings` table has already been ingested (5 cases, producer
   keys artifact_pc_impl_report_20260728:finding-N). Do not re-open them.
```

---

## What these two runs do **not** cover

**21 open cases have no guide** and therefore no attempt to verify. They need
`/impl-guide`, not `/impl-verify`:

- **12** from `artifact_v5_impl_report_20260728` — the v5 run's process findings,
  including the local-time-as-`Z` stamping defect, the unpersisted snapshot manifest,
  the unstated exclusion convention, and the caches the documented lint gates write
  into the audited tree.
- **5** from `artifact_pc_impl_report_20260728` — the attempt-to-integration
  concurrency window, the unchecked bytes of registered artifacts, `run_ingest_review`'s
  surviving unknown-key half, two skills' under-described capabilities, and the
  `mypy .` scope trap.
- **4** from the concurrent session's own reviews.

Planning them is a separate `/impl-guide` run against those two implementation
reports, whose cases are already open — the guide has something to plan on.
