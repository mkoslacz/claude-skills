# Implementation Report — Lossless local skill-token efficiency

## Semantic retrieval

- **Semantic summary:** Added two local, lossless output boundaries: an opt-in
  external transport for complete graph projections and digest-backed compact
  quality evidence for passing local gates.
- **Delivery state:** implemented and integrated in the repository; independent
  verification remains pending.
- **Provenance:** guide art_skill_token_efficiency_plan_r2_20260730; attempts
  attempt_skill_token_efficiency_graph_20260730 and
  attempt_skill_token_efficiency_quality_20260730; integration
  evt_skill_token_efficiency_integration_20260730.
- **Boundary:** no client-side tokenization, caching, deployment, release, or
  user-visible delivery fact is claimed.

## Summary

- **Source guide:** docs/impl-guides/skill-token-efficiency-art_skill_token_efficiency_plan_r2_20260730.md
- **Source analysis:** docs/impl-guides/skill-token-consumption-analysis-art_skill_token_efficiency_analysis_20260730.md
- **Toolkit version:** 1.30.0
- **Baseline:** an unfiltered graph read emitted 457,657 bytes (estimated
  114,415 output tokens); passing terminal and Node gates also forwarded large
  repetitive output.
- **Final tests:** affected Python 292 tests; full Python 926 tests; full Node
  56 tests; Node coverage, formatter, lint; Ruff format/check; mypy; terminal
  executable-quality ratchet.
- **Coverage:** lineage branch coverage 77.6%; terminal executable-quality
  ratchet passed (4 tests, 1 measured file).
- **Cards:** 2 total | ✅ 2 | ❌ 0 | ⏸️ 0
- **Versioning:** no version or changelog write was part of this capability.

## Results

| IMPL | Title | Status | Files changed | Evidence |
|---|---|---|---|---|
| IMPL-1 | Retain complete graph facts without forcing them through stdout | ✅ | lineage/cli.py, projection/routing tests, lineage and execution instructions | project-cases --compact-output preserves default bytes, publishes a fresh external projection with SHA-256 receipt, and rejects unsafe/colliding targets without graph mutation. |
| IMPL-2 | Keep full local test evidence while bounding successful output | ✅ | terminal router/quality tests, Node coverage runner/tests, tools README | Passing router matrix is quiet with assertion-only diagnostics; Node coverage stores raw stdout/stderr externally before a compact digest-backed result and keeps failures nonzero/bounded. |

## Architectural changes

- lineage/cli.py owns the opt-in compact transport. Default project-cases output
  has a separate compatibility branch and remains the full canonical
  projection.
- The compact publisher is new-file-only and no-follow: full bytes are retained
  externally while the session-facing receipt carries only bounded selection
  and digest facts.
- run-node-coverage.js separates child transcript retention from successful
  presentation. The full transcript is byte-exact in a fresh external file;
  success prints only test count, digest, and byte count.
- Terminal routing test diagnostics remain attached to assertions, so they
  appear on failure instead of being repeated on every success.

## Quality evidence

- Affected Python gate: 292 tests passed; external log
  sha256:cacd4e2480537a48cc612520941042cb6f85389a7b941d45d8b68839db1124de
  and exact external quality receipt retained.
- Node coverage gate: passed; external log
  sha256:dbd8f7f5abea6d185805eef9f5b2db42231b835229ff13b7cda6c0f7a74c8e81
  and exact external quality receipt retained.
- Full Python suite: 926 tests passed; branch coverage 77.6%.
- python3 -m ruff format --check, python3 -m ruff check, and
  python3 -m mypy passed.
- Full Node suite: 56 tests passed; npm run test:coverage,
  npm run format:check, and npm run lint passed.
- Terminal executable-quality ratchet passed: 4 tests, 1 measured file.

## Deviations from plan

The compact graph transport was strengthened from generic atomic replacement to
new-file-only, no-follow publication. This is stricter than the plan's
collision DoD and prevents replacement of existing external evidence.

## Failed / skipped cards

None.

## Findings

None.

## Continuation facts

- **Commits:** 0356fe3, e674629, b439d3.
- **Protection tags preserved:** impl-save/A-c6092951d01b0850a0abc8c3bc3ea59e6fe73d00;
  impl-save/B-d4236a94363bc778f9830575b1b79021c0479a1b.
- **Attempts:** attempt_skill_token_efficiency_graph_20260730,
  attempt_skill_token_efficiency_quality_20260730.
- **State:** implemented / integrated / unverified. A later independent
  impl-verify must assess both cards and may not infer client-side token
  savings beyond the measured local output paths.

# Lineage

- **Project:** project_claude_skills / github.com/mkoslacz/claude-skills.
- **Guide:** art_skill_token_efficiency_plan_r2_20260730 at
  sha256:1b5ae69ab48c57fb8c0102ce6b2e5628cad86f46047b638bf6b80f9373c627ab;
  cases case_cf8cf55d3d77ed246cebb0fd,
  case_94350212ede69330afd000f7.
- **Integration receipt:** art_skill_token_efficiency_integration_20260730 at
  sha256:8d76aae842ff1d78b56393d182a6ef7849c526b4af3b81cc1468430d9260098f.
- **Run / artifact:** run_skill_token_efficiency_implementation_20260730 /
  art_skill_token_efficiency_implementation_20260730.
- **Base / expected / result refs:**
  sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6 /
  sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6 /
  sha256:b1a46cbc8719233e765b65266f30941b1aa2b19dd8181e7a8d72a3aa47b29d21.
- **Graph frontier before report finalization:**
  evt_skill_token_efficiency_integration_20260730.

