# Implementation Report — prototype stakeholder loop

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_prototype_loop_plan_20260728` at
  `sha256:17d27d47c3b6378465e8a0edfb50936f68154cd06cd0fcd483e5c2494f084fa4`;
  guide cases `case_d1906ee0a7f8e27c1a0eaadb`,
  `case_064fdb1c5143b09e75a4552e`,
  `case_be1f9051273bfbc33cb232ce`, and
  `case_3907d37f34ef2ca7352cecfd` remain open pending `/impl-verify`.
- **Source proposal:** `art_prototype_loop_proposal_20260728_r2` at
  `sha256:7b3aaeb7035c710f3430e869e580f7e68b5e1a40603a65b9fe77791ebf984426`.
- **Source ref set:** `repo_claude_skills` / `toolkit` at
  `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`.
  Both integrations are explicit `cherry_pick` carry-forward records; the
  immutable guide was not re-registered after either code result advanced the
  tree.
- **Graph frontier:** `evt_proto_round2_integration_20260729`
  (`sha256:b842851060b322be951bc69bf8460e0008b4c389c6b4087fec5a1f26cc58073e`).
- **Attempts:**
  - `attempt_proto_a_comment_layer` — IMPL-1–2;
    `case_d1906ee0a7f8e27c1a0eaadb`; hypothesis `hyp_f971e3d995d3fd75`
    (`sha256:f971e3d995d3fd75518c9e680fefa0580b45417a0212176d8cb19a0db0362011`);
    approach `sha256:d486750422e5741813372fbc69a4ce091ade9b9b15af9a8861ed35ebadd2ebb9`.
    **Expected / result refs:** `sha256:5ce24dac…` → `sha256:5fa57cd7…`;
    **work state:** implemented; **integration:** cherry-picked in round 1;
    **route change:** none.
  - `attempt_proto_b_dump_writeback` — IMPL-3–4;
    `case_d1906ee0a7f8e27c1a0eaadb`; hypothesis `hyp_cafafeb48bfadda2`
    (`sha256:cafafeb48bfadda23c96355410233497775f2b26e359516d3e101e2e775af1ba`);
    approach `sha256:353900f7080a824492cbdcf5d458fe6d31a441347b45eb1b7505bc15c8bdad08`.
    **Expected / result refs:** `sha256:5ce24dac…` → `sha256:5fa57cd7…`;
    **work state:** implemented; **integration:** cherry-picked in round 1;
    **route change:** none.
  - `attempt_proto_c_generators` — IMPL-5–6;
    `case_064fdb1c5143b09e75a4552e`; hypothesis `hyp_762401e43b769a54`
    (`sha256:762401e43b769a549e917aa954815bc4167084593c14a491b2c32f29e7407480`);
    approach `sha256:353b96b828ca21472e50373f899784c27f338d32953511e3cab16b2e2021d551`.
    **Expected / result refs:** `sha256:5ce24dac…` → `sha256:5fa57cd7…`;
    **work state:** implemented; **integration:** cherry-picked in round 1;
    **route change:** none.
  - `attempt_proto_d_panel_sheets` — IMPL-7–8;
    `case_be1f9051273bfbc33cb232ce`; hypothesis `hyp_9ff62866dde67558`
    (`sha256:9ff62866dde675580224e5e6af386a0af3588a5e57de6a1a3e4bd6a846fad7f0`);
    approach `sha256:a1c6c66a96841ff6cba87476320cdf7b262b66521aa6da3554b203bd57b3579c`.
    **Expected / result refs:** `sha256:5ce24dac…` → `sha256:5fa57cd7…`;
    **work state:** implemented; **integration:** cherry-picked in round 1;
    **route change:** none.
  - `attempt_proto_e_self_refresh` — IMPL-9–10;
    `case_3907d37f34ef2ca7352cecfd`; hypothesis `hyp_a9dd6c3fb56dd582`
    (`sha256:a9dd6c3fb56dd5825384e1af90530e7b46a911bc855a9e1210aa52da318494ff`);
    approach `sha256:0696e0cf667b4e516e99073b3d7a5dc39731c68cb7e54d1da10bf1eed96fa608`.
    **Expected / result refs:** `sha256:5ce24dac…` → `sha256:5fa57cd7…`;
    **work state:** implemented; **integration:** cherry-picked in round 1;
    **route change:** none.
  - `attempt_proto_f_skill_and_release` — IMPL-11–15; all four guide cases;
    hypothesis `hyp_1b5546297750308d`
    (`sha256:1b5546297750308def53778ff0dc29beaf192d8b6041e23c83b517105cef3fec`);
    approach `sha256:bcb3f85052a2a587d7f4b0e2d5a399d6bcfda24aba0f8dee3e9a404459f2f96b`.
    **Expected / result refs:** `sha256:5fa57cd7…` → `sha256:f6d131e3…`;
    **work state:** implemented; **integration:** cherry-picked in round 2;
    **route change:** `ROUTE CHANGE from the recorded hypothesis: none.`
- **Integrations:**
  - `evt_proto_round1_integration_20260729`; `cherry_pick`;
    `sha256:5ce24dac…` → `sha256:5fa57cd7…`; attempts A–E; all four guide
    cases; proof `run_prototype_loop_round1_integration_20260729` /
    `art_prototype_loop_round1_integration_20260729` at
    `sha256:22fa4c7b5cfc4e230dd1672772a598e655318f509ff5a813767e5053952a4c92`.
  - `evt_proto_round2_integration_20260729`; `cherry_pick`;
    `sha256:5fa57cd7…` → `sha256:f6d131e3…`; attempt F; all four guide
    cases; proof `run_prototype_loop_round2_integration_20260729` /
    `art_prototype_loop_round2_integration_20260729` at
    `sha256:2859c76d190c3ffac0093bae28e3f5516644afb3a937541888e172ebb38d78e4`.
- **Movement records:** none in this implementation run. A concurrent
  `active-backlog` plan artifact advanced the graph frontier without moving the
  code ref; F was appended after that CAS frontier and remains an ordinary
  integration, not an out-of-pipeline hotfix.
- **Evidence/release boundary:** unverified; local annotated `v1.29.0`, not
  pushed or deployed.

## Semantic retrieval

- **Semantic summary:** Added an opt-in, protected stakeholder-comment loop to
  static prototypes, generated changelog/use-case sheets and one guarded
  refresh workflow; 718 tests, static quality gates and isolated export/data
  boundaries pass at local tag `v1.29.0`, while all capability cases remain
  unverified and not deployed.
- **Delivery state:** implemented, not verified or deployed.
- **Provenance:** guide
  `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_plan_20260728.md`;
  source proposal
  `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`;
  changes `9256703..fc986e0`; verification commands and outcomes below.
- **Live/deployment boundary:** local `codex/impl-guides-20260729` and local
  annotated tag `v1.29.0` only; neither pushed nor deployed.
- **Retrieval terms:** stakeholder comments; static prototype; Firestore
  boundary; changelog sheet; use-case documentation; refresh loop; export
  safety; untrusted data.

## Summary

- **Source guide:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_plan_20260728.md`
- **Source report:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`
- **Toolkit version:** 1.29.0 (`v1.29.0`)
- **Baseline tests:** 695 passing
- **Final tests:** 718 passing (+23), no failures
- **Branch coverage:** 78.6% total, threshold 73%
- **Mutation score:** structural mutation probes passed; no percentage quality
  tier is configured.
- **Total cards:** 15 | ✅ 15 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Results

| IMPL | Title | Status | Fix level | Files changed | New tests | Notes |
|------|-------|--------|-----------|---------------|-----------|-------|
| 1–2 | Opt-in comment layer | ✅ | shared mechanism | `proto-comments.js`, CSS, config, rules | comment contract | anchored/re-anchored threads, deep links, live pins, export/file no-op |
| 3–4 | Dump and agent writeback | ✅ | shared mechanism | `comments.js`, package metadata | CLI behavior | service-account-only data path, untrusted input and stale-thread protection |
| 5–6 | Changelog and use-case generators | ✅ | shared mechanism | `build-changelog.js`, `build-usecases.js` | generator behavior | atomic JSON, product docs and coverage validation |
| 7–8 | Panel content sheets | ✅ | shared mechanism | `proto-tools.js`, CSS | contract coverage | one lazy content-sheet primitive for both generated sources |
| 9–10 | Self-refresh | ✅ | shared mechanism | `refresh.js`, workflow | node/YAML checks | guarded sequence: changelog → use cases → preview hook → Figma |
| 11–14 | Skill and contract tests | ✅ | shared documentation | `SKILL.md`, stakeholder-loop test | 11 | explicit trusted/untrusted and lineage boundaries, operational handoff |
| 15 | Release surfaces | ✅ | release | README, CLAUDE, changelog, version, pipeline notes | release-tag contract | local annotated `v1.29.0` after the release commit |

**Files changed by the guide but claimed by no single card:**
`design-prototype/tools/package-lock.json`, `design-prototype/tools/package.json`,
the Round 1 integration receipt and this report; the lockfile is the necessary
Firebase Admin dependency closure, and the receipts are graph evidence.

## Architectural changes

- Comment data is an optional workshop substrate, not a new backend for a
  prototype: browser configuration is public but restrictive; credentials stay
  in the CLI path; comments never become review-lineage data by accident.
- One anchor format survives panel state, locale and viewport changes, with
  selector/text fallback and an orphan tray instead of silently losing a
  stakeholder thread.
- The content sheet has one fetch/render seam; changelog and use cases differ
  only in their renderer and schema, so a second divergent asynchronous path
  is not introduced.
- Refresh remains an orchestration boundary and explicitly reports a missing
  preview producer rather than inventing an unreviewed capture mechanism.

## Warnings

None beyond the registered finding below.

## CLAUDE.md Changes Made

- Replaced the planned-only stakeholder-loop wording with its shipped optional
  comment, generated-content and refresh capabilities.
- Updated the design-prototype module summary and the toolkit release state to
  1.29.0.

## Deviations from plan

- The immutable guide still named historical version 1.24.0. The repository
  was already at 1.28.0, so this round correctly released the next minor,
  1.29.0, rather than regressing the version or reusing an old tag.
- The Phase 6 panel API deliberately remains a simple state-option array. The
  richer `doc` fields belong to `usecases.json` and its generator, which is the
  actual schema that validates them; the documentation now says so explicitly
  instead of advertising an unsupported panel configuration shape.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Implementation limitation | low | `design-prototype/tools/refresh.js` preview step | The scaffold has no standard producer for hub `preview-*.png`; the refresh can only run a user-supplied preview hook or report a named skip, so a default end-to-end visual refresh remains undefined. | Define one canonical preview-capture producer and its artifact contract in a separate planned capability before making preview generation mandatory. |

## Follow-up

- Run `/impl-verify` for this guide against `sha256:f6d131e3…`; it alone may
  record `verified_delivered` for these four capability cases.
- The registered finding is admitted from this report's exact bytes; do not
  amend this immutable report to carry follow-up evidence.
