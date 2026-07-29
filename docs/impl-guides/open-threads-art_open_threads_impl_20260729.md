# Implementation Report — open threads

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_open_threads_plan_20260729` at
  `sha256:dd5db5f580bc713046cb07c5b8fbddedd47d07b9f39c01252150f94affcbb6ef`;
  all six guide cases remain open pending `/impl-verify`.
- **Source proposal:** `art_open_threads_proposal_20260729` at
  `sha256:a9c627fee62ee3b1eae26fb16b9f6d8d2eb6bdfb54f6a88edcf3255886451e0c`.
- **Source ref set:** `repo_claude_skills` / `toolkit` at
  `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`.
  Both integrations are explicit `cherry_pick` carry-forward records; the
  guide was not re-registered after the first result changed the current tree.
- **Graph frontier:** `evt_ot_round2_integration_20260729`
  (`sha256:00074cc784d5cfade7d94e8a992236cbca382d668931b6cbb3a5dcacba4d5058`).
- **Attempts:**
  - `attempt_ot_a_sweep_skill` — IMPL-1…IMPL-4;
    `case_49b1e892a5590b7057f32fd7`,
    `case_66f363d3b6cd91f12a2b70bf`,
    `case_1ca9c81135ca27b885234ac4`,
    `case_1287d70667cddcffeb4ddd9b`; hypothesis
    `hyp_a548daeaafb95ee5`
    (`sha256:a548daeaafb95ee5e2cfe7c55249369da5a3abe0874ec5f7ac6f864d49b971cd`);
    approach
    `sha256:441a3cc1f5a34e897dd4e1681e724b598fcf4c62fa49726124f3088b019183b9`.
    **Expected / result refs:** `sha256:d045efae…` →
    `sha256:e3494feb…`; **work state:** implemented; **integration:**
    cherry-picked in round 1.
  - `attempt_ot_b_name_unreadable` — IMPL-5;
    `case_5bdb1270c92bc831df74fea7`; hypothesis
    `hyp_ef5ad57e24667f70`
    (`sha256:ef5ad57e24667f70d5606477cb95c3597fb579db250aeb297b044277358a1cfa`);
    approach
    `sha256:75ce84dc8ae2fa4dba4987f9e6049b1b35c7beb690afe66d4709c2849ef51a17`.
    **Expected / result refs:** `sha256:d045efae…` →
    `sha256:e3494feb…`; **work state:** implemented; **integration:**
    cherry-picked in round 1.
  - `attempt_ot_c_derivable_count` — IMPL-6;
    `case_efa45f7cb354ebb03dd332cb`; hypothesis
    `hyp_eb917628cc0454bb`
    (`sha256:eb917628cc0454bb71b28c2acd5cfc0210994e23b5daa883fe81d33a74417bfc`);
    approach
    `sha256:729012eab8d99bdfbf515066ee499fd6901b93fde3b0edf504c895c4847e3b1c`.
    **Expected / result refs:** `sha256:e3494feb…` →
    `sha256:6b40d9b8…`; **work state:** implemented; **integration:**
    cherry-picked in round 2.
- **Integrations:**
  - `evt_ot_round1_integration_20260729`, `cherry_pick`,
    `sha256:d045efae…` → `sha256:e3494feb…`, bound A and B, with proof
    `run_open_threads_round1_integration_20260729` /
    `art_open_threads_round1_integration_20260729`.
  - `evt_ot_round2_integration_20260729`, `cherry_pick`,
    `sha256:e3494feb…` → `sha256:6b40d9b8…`, bound C, with proof
    `run_open_threads_round2_integration_20260729` /
    `art_open_threads_round2_integration_20260729` at
    `sha256:d391b438e05d5295dbce1eb9ee5263584552325d90cebd4873b74ff448b1f636`.
- **Movement records:** no out-of-pipeline code movement; each result was
  snapshot-verified before its integration record.
- **Evidence/release boundary:** all implementation evidence is unverified;
  local branch only, not pushed and not deployed.

## Semantic retrieval

- **Semantic summary:** Added the eighteenth skill, `/open-threads`, which
  re-derives dated, non-artifact sweeps across explicit graph roots and makes
  safe producer resolution, admission, measured triage and routing explicit.
  The linter now exposes unreadable findings-table artifacts, while repository
  documentation derives its skill count from the filesystem. 701 tests and
  78.6% branch coverage pass at the integrated result; no case has been
  verified or deployed.
- **Delivery state:** implemented, not verified or deployed.
- **Provenance:** guide
  `docs/impl-guides/open-threads-plan-art_open_threads_plan_20260729.md`;
  source proposal
  `docs/impl-guides/open-threads-sweep-art_open_threads_proposal_20260729.md`;
  changes `c2e10e9..44947fe`; verification commands and outcomes below.
- **Live/deployment boundary:** local `codex/impl-guides-20260729` only; not
  pushed or deployed.
- **Retrieval terms:** open threads; findings admission; producer resolution;
  unreadable findings table; graph carry-forward; derived skill count.

## Summary

- **Source guide:** `docs/impl-guides/open-threads-plan-art_open_threads_plan_20260729.md`
- **Source report:** `docs/impl-guides/open-threads-sweep-art_open_threads_proposal_20260729.md`
- **Toolkit version:** 1.27.0 (`v1.27.0`)
- **Baseline tests:** 695 passing
- **Final tests:** 701 passing (+6), no failures
- **Branch coverage:** 78.6% total, threshold 73%
- **Mutation score:** N/A — quality tier 2; IMPL-5's required omission probe
  failed before restoration.
- **Total cards:** 6 | ✅ 6 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Results

| IMPL | Title | Status | Fix level | Files changed | New tests | Notes |
|------|-------|--------|-----------|---------------|-----------|-------|
| IMPL-1 | New open-threads skill | ✅ | shared mechanism | `open-threads/SKILL.md`, `open-threads/references` | shared reference integrity | 26,035 B; valid main-checkout symlink and all 18 client links installed |
| IMPL-2 | Producer resolution and admission | ✅ | shared contract | `open-threads/SKILL.md`, `references/lineage-v4.md` | contract coverage | Four-rung resolution, recorded fingerprint reproduction and oldest-first ingress |
| IMPL-3 | Measured triage | ✅ | shared mechanism | `open-threads/SKILL.md`, `references/lineage-v4.md` | procedure coverage | `live`, `absent`, `foreign`, `unmeasurable` have evidence requirements |
| IMPL-4 | Cross-repository routing | ✅ | shared mechanism | `open-threads/SKILL.md`, `references/lineage-v4.md` | procedure coverage | Foreign work requires a scoped target review and literal new findings row |
| IMPL-5 | Name unreadable findings artifacts | ✅ | shared mechanism | `lineage/linter.py`, `tests/test_lineage_v4_findings_ingress.py` | 2 | `lint` names exactly four currently unreadable artifacts |
| IMPL-6 | Derive skill count and document sweep | ✅ | shared documentation | `README.md`, `CLAUDE.md`, `tests/test_claude_md_enumerations.py` | 3 | 18-row table derived from `*/SKILL.md`; CLAUDE at 39,860 B |

**Files changed by the guide but claimed by no single card:** `CHANGELOG.md`,
`version.txt`, `tests/test_lineage_v4_routing_contract.py` and
`references/lineage-v4.md`'s routing ownership list. The last two are the
minimum cross-cutting repair required when the new graph-touching skill entered
the filesystem-derived partition.

## Architectural changes

- The new collector is intentionally a re-derived, dated audit output rather
  than a lineage artifact: it reads explicit roots and preserves literal
  producer rows rather than creating a cross-repository synthetic observation.
- Ingress now has a documented decision ladder: artifact contract, declared
  producer, reproduction against the registered fingerprint, then a stop.
  It does not guess a producer or fall back to a filename.
- Findings-table unreadability is first-class linter output on every return
  path that had a readable-table census; consumers can act on artifact IDs
  instead of reverse-engineering sparse warnings.
- Skill counts are mechanically derived from `*/SKILL.md`, with a non-vacuity
  guard and a temporary-skill fixture rather than hand-maintained prose.

## Quality gates

| Gate | Command form | Result |
|------|--------------|--------|
| Unit suite | `python3 -m unittest discover -s tests -t .` | 701 passing, 1 skipped |
| Style | `python3 -m ruff check . --cache-dir /tmp/claude-skills-ruff-cache` | clean |
| Types | `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` | clean, 14 source files |
| Coverage | redirected `COVERAGE_FILE=/tmp/claude-skills-coverage` run and report | 78.6%, threshold 73% |
| Graph | `python3 references/lineage-v4.py lint --root .` | complete; historical unadmitted rows remain warnings |

## Deviations from plan

- Adding `/open-threads` made the pre-existing filesystem-derived routing test
  correctly reject a newly unclassified graph-touching skill. The minimal
  ownership tuple and reference list changed from 10 to 11; this is a required
  integration repair rather than a new card.
- The guide assumed a README skills table, but no such table existed. A compact
  derived table was added and guarded, instead of inventing an unsupported
  update to an absent structure.
- The source card scope did not own `AGENTS.md`; its two stale unguarded
  counts are recorded below, not silently changed.
- A Round 1 immutable integration receipt and its evidence string contain an
  invalid expanded commit hash. The graph result ref set is correct; the old
  receipt is deliberately left byte-for-byte intact and the authoring defect
  is recorded below.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Contract defect | medium | `references/lineage-v4.md` Case-scoped attempts | The contract defines inputs for hypothesis, root-cause and evidence digests but not `approach_digest`. Two planning runs independently used an approach-object convention, so a future capability planner can produce an incomparable value without a refusal. | Define and pin the canonical `approach_digest` input beside the other digest formulas. |
| 2 | Contract defect | medium | `impl-guide/SKILL.md` `## OPERATOR PROPOSAL`, step 2 | The operator-proposal procedure does not say which text is normalized as the outcome sentence. Reproducing `PROP-1e160661206e` requires inferring the `## ` heading, so two planners can admit a different capability fingerprint from the same request. | Specify the exact source field and normalization algorithm for the proposal outcome sentence, with a fixture that reproduces the recorded fingerprint. |
| 3 | Documentation integrity | low | `AGENTS.md:5` and `AGENTS.md:92` | Both lines still state an unguarded `17 skills` although the repository now contains 18 `*/SKILL.md` files. The new mechanical guard covers README and CLAUDE only, leaving the Codex entrypoint stale. | Replace hand-maintained counts with derived wording or extend the enumeration test to every current-state surface. |
| 4 | Evidence protocol defect | medium | `docs/impl-guides/open-threads-art_open_threads_round1_integration_20260729.md` and attempt A evidence | The immutable Round 1 receipt and attempt evidence cite `7c3e01b1c1bf264e41c95e055f7b09d7a0f92c2d`, which is not the actual merge commit `7c3e01bdb3063448b6fb85938310043c46936c32`. The result ref set is valid, but forensic commit proof is not. | Make the implementation orchestrator obtain every immutable commit ID from `git rev-parse HEAD` immediately before writing a receipt, then validate it with `git cat-file -e` before graph registration. |

## Follow-up

- Run `/impl-verify` separately for this guide against
  `sha256:6b40d9b8…`; it alone may record `verified_delivered` for the six
  capability cases.
- Route the four process findings through this registered report's own
  `ingest-findings --artifact-file` event; do not modify this immutable report.
