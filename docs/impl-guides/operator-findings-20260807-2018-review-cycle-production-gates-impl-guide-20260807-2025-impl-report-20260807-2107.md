# Implementation Report — Review Cycle production gate repairs

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
- **Source report:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- **Result commits:** `5780db4`, `593600e`, `d33c61a`
- **Toolkit version:** `7.1.1`
- **Runtime and workspace mode:** Codex collaboration through `spawn_agent` in a shared working directory. The four disjoint workstreams were integrated serially by the orchestrator; only it staged and committed.
- **Reasoning tier applied:** IMPL-01 requested `standard` and ran on `gpt-5.6-terra` at per-agent `high`; IMPL-02, IMPL-03, and IMPL-04 requested `high` and each ran on `gpt-5.6-sol` at per-agent `xhigh`. No card degraded, mixed bundles were not used, and no work resolved off-table.
- **Agent bases:** IMPL-01 started at `c76c33f8d0f1afbe1d839ead379aafb4e17b89ed`; IMPL-02 and IMPL-03 at `5780db4719666b6dd323e1627aa2f5659c7edd1a`; IMPL-04 at `593600e5eaecdfdb00d6cb65fee62049215bb74e`. Each matched its assigned round.
- **Baseline tests:** Node behavior was `219` pass, `1` runtime-dependent coverage failure, `3` skipped before IMPL-01. The committed base already carried a Python version-copy drift; it was not a result of this round.
- **Final tests:** Node behavior is `225` pass, `0` fail, `4` skipped on the local Node 26 process; Node 22 native coverage passes with `229` tests. The full Python suite has one pre-existing version-copy failure, detailed below; all new and in-scope checks pass.
- **Branch coverage (changed files):** Node 22 native coverage receipt passed for `229` tests; Python `references/finding_guard.py` is `93%` branch coverage. The native runner is a ratchet rather than a changed-file coverage reporter.
- **Mutation score (changed files):** N/A — no mutation runner is configured. IMPL-02 and IMPL-03 each used discriminating temporary reverts against their new invariants.
- **Total cards:** 4 | ✅ 4 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.
- **Version:** not bumped; this is a repair round and version-bump authority remains with the operator.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-01` | implemented | `5780db4`; `PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` passes and unsupported majors fail before evidence allocation. |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-02` | implemented | `593600e`; `node --test test/quality/npm-audit-policy.test.js` is `15/15`, and the live retained audit is clean v2 with byte/digest provenance. |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-03` | implemented | `593600e`; `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` is `289/289`. |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-04` | implemented | `d33c61a`; workflow contract `4/4`, scoped documentation contract `9/9`, and Node 22 coverage receipt passed. |

IMPL-01 makes the native V8 coverage measurement an explicit Node 22 contract, so a runtime-counting difference cannot masquerade as a product regression. IMPL-02 changes dependency auditing from a single opaque JSON read into retained stdout, stderr, and exit-status provenance with a fail-closed v2 observation. IMPL-03 gives historical evidence a repairable future locus or a visible settled baseline, rather than an endless immutable EFF. IMPL-04 makes the CI and public commands call those contracts consistently.

## Architectural changes

- Native coverage performs its runtime-major preflight before it allocates evidence or spawns the child test process.
- Audit normalization has four observations — `clean`, `vulnerable`, `unavailable`, and `invalid` — with distinct audit evidence failure codes and separate policy parsing errors.
- Expected effects now require a mutable post-emission locus; historical lifecycle artifacts remain baseline evidence rather than the sole repair target.
- CI and the three published quality-gate blocks preserve all audit capture provenance and name Node 22 as the native coverage runtime.

## Warnings

- `tests.test_version_consistency.VersionConsistencyTests.test_version_copies_agree_on_the_live_tree` is already red at the IMPL-04 base: `version.txt` and `CHANGELOG.md` are `7.1.1`, while the pre-existing `CLAUDE.md` Current state line is `7.1.0`. It is outside this guide's three findings and was deliberately not changed.

## CLAUDE.md Changes Made

- Replaced the masked audit command in the quality-gate block with retained stdout, stderr, canonical exit-status, and normalized-evidence capture.
- Documented Node 22 on `PATH` as the exact native coverage measurement precondition.

## Deviations from plan

None. The mutable-locus rule was incorporated into the existing expected-effects contract without growing the shared-reference invocation budget; its detailed Class-B procedure remains in `outcome-review/SKILL.md`.

## Failed / skipped cards

None. The unrelated pre-existing version-copy gate remains a scope-gated warning, not a failed card.

## Follow-up

- Run `/impl-verify docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md` in a fresh independent session.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
- Scope: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04}`
- State: `implemented`
- Evidence: `5780db4`, `593600e`, `d33c61a`; Node 22 native coverage, audit-policy suite, lifecycle suite, CI/document contract suite
- Next: `/impl-verify docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
