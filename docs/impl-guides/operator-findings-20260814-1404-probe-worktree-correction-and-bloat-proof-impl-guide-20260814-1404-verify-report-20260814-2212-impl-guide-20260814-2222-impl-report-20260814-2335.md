# Implementation Report — deterministic managed-worktree teardown

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md`
- **Source report:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md`
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02`
- **Result commit:** uncommitted; this report and only the five guide-owned files are staged before the final quality rerun and commit.
- **Toolkit version:** 7.3.0
- **Runtime and workspace mode:** Codex desktop, shared source directory, one sequential workstream because both cards own the same teardown primitive. No legacy `tmp.*/probe`, `claude-501`, foreign managed-root child, or other temporary data was selected for cleanup.
- **Reasoning tier applied:** high, resolved to `gpt-5.6-sol` at max for the implementation workstream by the active runtime calibration. Independent precommit and adversarial reviewers made no repository edits.
- **Agent bases:** the guide-admitted base was `42c98ae74a9db7a19b8179fd547fa1991e0c9d4c`. The workstream initially received a mistyped expected hash, stopped before editing, then resumed after the actual admitted hash was confirmed. Both independent reviewers inspected that base plus the visible attributed diff.
- **Baseline tests:** 737 Python tests at the preceding verification; the four original expected-effect tests were green before this report.
- **Final tests:** 744 staged Python tests passed in 461.565 seconds (+7); Node 22 passed 301 tests with 4 explicit skips, and native Node coverage passed 305 tests.
- **Branch coverage (changed files):** `references/finding_guard.py` 93% (floor 91%); `tools/*` 89% (floor 83%).
- **Mutation score (changed files):** every semantic revert probe matched; one comment-only green control remained green.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-01 and IMPL-02 share one exact Git-registry-owned teardown boundary but retain separate card evidence.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01` | implemented | exact owned checkout clean, row revalidation, and bidirectional post-remove absence checks; dedicated live/stale metadata and orphan tests pass |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02` | implemented | fresh worker/verifier runtime contract proves zero owned residue while root-level foreign metadata is byte/xattr-stable and audit-red |

Fix level: shared mechanism. `references/scratch_workspace.py` remains Git-worktree-registry and
typed-lock-reason authoritative. This repair adds no clone backend, marker, second registry,
receipt, ref mutation, daemon, broad prune, recursive deletion, or Git configuration write.
Commit `465a3571e55d59373fb4eb5b28cc99a4ea679a6a` remained a behavior/scenario reference only and
was not cherry-picked.

## Probe results

Each semantic revert was applied only to a disposable managed-checkout copy, tested against its
matching baseline, and restored before the next probe. The canonical source audit ended clean.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A-CLEAN` | IMPL-01 | `references/scratch_workspace.py` | exact `git clean -ffdx` → omitted | focused teardown/stale contract pair | match | `test_teardown_cleans_owned_host_metadata_and_audits_clean`; `test_stale_recovery_cleans_owned_host_metadata` |
| `PROBE-A-REVALIDATE` | IMPL-01 | `references/scratch_workspace.py` | post-clean exact-row validation → omitted | focused row-revalidation contract | match | `test_teardown_revalidates_the_row_after_clean_before_unlock` |
| `PROBE-A-ORPHAN-FAILURE` | IMPL-01 | `references/scratch_workspace.py` | failed-remove physical-residue guard → omitted | focused controlled-remove contract | match | `test_orphaned_path_after_git_remove_fails_closed` |
| `PROBE-A-ORPHAN-SUCCESS` | IMPL-01 | `references/scratch_workspace.py` | successful-remove registry/path absence guard → omitted | focused controlled-remove contract | match | `test_orphaned_path_after_git_remove_fails_closed`; `test_registry_row_after_successful_remove_fails_closed` |
| `PROBE-A-FOREIGN-ROOT` | IMPL-01 | `references/scratch_workspace.py` | root-child audit classification → omitted | focused root-preservation contract | match | `test_root_metadata_and_unregistered_sibling_remain_foreign` |
| `PROBE-B-LIFECYCLE` | IMPL-02 | `references/review-lifecycle.md` | owned/foreign boundary clause → omitted | runtime lifecycle contract | match | `test_lifecycle_contract_has_all_mechanical_boundaries`; `test_fresh_worker_and_verifier_batches_close_owned_metadata_only` |
| `PROBE-GREEN-CONTROL` | IMPL-01 | `references/scratch_workspace.py` | module-doc punctuation only | same focused contracts | green-control | — |

## Architectural changes

1. Teardown now validates one exact typed row, runs Git's own `clean -ffdx` only in that exact
   registered checkout, validates the row again, then performs the guide-required exact unlock and
   remove sequence.
2. Both outcomes of removal are observed. A vanished registry row with surviving bytes, or a
   surviving exact registry row with a vanished path, raises `ScratchWorkspaceSafetyError`; the
   helper never hides either divergence with an unbounded cleanup.
3. Stale recovery uses the same primitive. Metadata inside a proven-dead registered checkout is
   reclaimed; a direct child at the managed root is still foreign, byte/xattr-stable, and
   deliberately keeps `audit --assert-clean` nonzero.
4. The runtime contract exercises fresh `worker:` and `verifier:` closeout rather than only unit
   implementation details. The canonical lifecycle reference carries the boundary once, and the
   mandatory-path context fixture was remeasured without moving any ceiling.

## CLAUDE.md Changes Made

None. The lifecycle reference remains the single detailed instruction source; changing `CLAUDE.md`
would duplicate this narrowly scoped behavior.

## Deviations from plan

The independent precommit review found a missing post-success registry observation after the first
implementation pass. The same bounded primitive was extended before final gates, with a controlled
inverse orphan test. This tightens the guide's zero-registry-and-zero-path closeout condition; it
does not broaden cleanup authority.

## Quality evidence

Before report staging, the implementation workstream recorded scratch-worktree contracts 17/17,
runtime contracts 44/44, context-budget contracts 8/8, the four legacy expected-effect tests 4/4,
Ruff, mypy, payload budget, diff check, and canonical audit clean. Independent reviewers then
confirmed owned metadata cleanup, stale recovery, root-data preservation, both post-remove orphan
directions, and an empty forbidden-mechanism scan.

The required staged-content rerun passed: full Python coverage ran 744 tests in 461.565 seconds;
the coverage guards were 93% and 89%; `finding_guard.py check --root . --base HEAD` accepted 516
findings, 288 cards, and 505/505 artifacts; payload budget, Ruff format/check, mypy, and ShellCheck
passed. With Node 22.22.3 and npm 10.9.8 explicitly selected, `npm ci`, the captured npm-audit
policy, `npm run test` (301 pass, 4 explicit skips), native coverage (305 tests), format, and lint
all passed.

## Follow-up

- **Bootstrap gate closed:** start a fresh session, print and open
  `Implementation report under test: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-impl-report-20260814-2335.md`, then run
  `/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md`.
- **Interface gate open:** in a fresh session run `/impl-verify` with exactly that guide and report;
  do not discover or substitute an implementation report.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md`
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02`
- State: implemented
- Evidence: staged repair; full Python, static, Node 22, focused contracts, and independent adversarial checks pass
- Next: print/open this exact implementation report, then run `/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md` in a fresh context
