# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-15 00:44:00 +0200
- **Branch:** codex/probe-worktree-handoff-20260814
- **Commit:** 305726feb9cd1c7e0b9f813970b2eb557617d679 — fix: make worktree metadata teardown deterministic [IMPL-01, IMPL-02]
- **Impl guide:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md
- **Implementation report:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-impl-report-20260814-2335.md
- **Previous verification-chain head:** none
- **Attempted cards:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01; docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02
- **Source reports:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md
- **Source:** exact guide, implementation-report, and previous verification-chain head paths above
- **Reviewer:** Codex (impl-verify skill), fresh independent verification context
- **Toolkit version:** 7.3.0
- **Reasoning tier applied:** high independent verification; the implementation report records high, resolved to gpt-5.6-sol at max.

Before verification, HEAD was the expected 305726feb9cd1c7e0b9f813970b2eb557617d679 and
the worktree was clean. The source report commit
61fd5c1ff29d71804a918eee240b6c7a387be56c and guide commit
42c98ae74a9db7a19b8179fd547fa1991e0c9d4c are ancestors of the implementation commit. The
implementation report is committed at that implementation commit; its contemporary
“uncommitted/staged” wording is historical narration, not missing lineage evidence.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 10 |
| DoD points met | 10 (100%) |
| Tests required | 12 focused guide/runtime checks plus repository quality gates |
| Tests existing | 12 (100%) |
| Tests passing | 12/12 directly; full Python suite 744/744 |
| Branch coverage (changed files) | N/A (no changed-file threshold); required guards: finding_guard 93%, tools 89% |
| Mutation score (changed files) | 3/3 semantic reverts matched; 1 comment-only green control stayed green |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculated as (2 implemented + 0 partial × 0.5) / 2.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01 | verified | Exact registered checkout clean/revalidation/removal behavior, stale recovery, post-remove divergence guards, and foreign-root preservation all passed in independent live and contract probes. |
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02 | verified | Fresh worker/verifier batches independently closed owned metadata to zero while preserving root-level foreign metadata byte/xattr-identically and audit-red. |

## Verification chain

- Report under test: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-impl-report-20260814-2335.md
- Previous verification-chain head: none
- New head: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-verify-report-20260815-0044.md
- Attempted set: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01; docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02
- Re-measured set: both attempted cards; this is the first verification pass for this guide.
- Cumulative verified set: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01; docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02

---

## Probe results

Each probe used `python3 tools/probe_runner.py` in a fresh, verifier-owned linked
`ScratchWorkspace` checkout at the implementation SHA, never a clone. The temporary JSON spec
contained the byte-exact old and new payload summarized below; its command field is recorded in the
Command column. The checkout and spec were external verifier fixtures, not repository artifacts.
Each post-probe audit reported zero registered rows, managed paths, and managed bytes.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-IV-R4-CLEAN` | IMPL-01 | `references/scratch_workspace.py:730-734` | exact `_run_git(path, ["clean", "-ffdx"])` plus revalidation → clean call omitted | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_teardown_cleans_owned_host_metadata_and_audits_clean tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_stale_recovery_cleans_owned_host_metadata` | match | `test_teardown_cleans_owned_host_metadata_and_audits_clean`; `test_stale_recovery_cleans_owned_host_metadata` |
| `PROBE-IV-R4-FOREIGN-ROOT` | IMPL-01 | `references/scratch_workspace.py:1010-1014` | registered-only direct-child audit filtering → unconditional `continue` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_root_metadata_and_unregistered_sibling_remain_foreign tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_fresh_worker_and_verifier_batches_close_owned_metadata_only` | match | `test_root_metadata_and_unregistered_sibling_remain_foreign`; `test_fresh_worker_and_verifier_batches_close_owned_metadata_only` |
| `PROBE-IV-R4-POST-REMOVE` | IMPL-01 | `references/scratch_workspace.py:761-764` | post-success exact registry-row safety error → omitted | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_registry_row_after_successful_remove_fails_closed` | match | `test_registry_row_after_successful_remove_fails_closed` |
| `PROBE-IV-R4-GREEN-CONTROL` | IMPL-01 | `references/scratch_workspace.py:725` | teardown docstring terminal `.` → `!` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_teardown_cleans_owned_host_metadata_and_audits_clean tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_stale_recovery_cleans_owned_host_metadata tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_registry_row_after_successful_remove_fails_closed tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_root_metadata_and_unregistered_sibling_remain_foreign` | green-control | — |

---

## Per-card verification

### IMPL-01 — Clean only the exact registered checkout before exact teardown ✅

**Status:** Verified. The helper cleans only an exact valid registered lease, revalidates before
unlock/removal, and fails closed on either registry/path divergence.

**DoD checklist:**

- [x] An independently created exact registered checkout with `.DS_Store` plus macOS xattrs closed
  to zero registered rows, paths, and bytes; `references/scratch_workspace.py:726-769` performs
  exact clean, revalidation, and post-remove checks.
- [x] A genuinely stale verifier lease created by process exit with in-checkout metadata was
  reclaimed by the next invocation through `_recover_stale_workspaces_locked()` at
  `references/scratch_workspace.py:792-836`; its dedicated audit was clean.
- [x] Controlled Git remove outcomes that unregister but retain a physical path fail closed and
  preserve the bytes; the complementary surviving-registry-row outcome also fails closed
  (`test_orphaned_path_after_git_remove_fails_closed` and
  `test_registry_row_after_successful_remove_fails_closed`).
- [x] A direct managed-root `.DS_Store` and unregistered sibling retained identical bytes and
  xattrs, and `audit --assert-clean` remained nonzero with `unregistered-path`.
- [x] The four original guide-named tests, six focused teardown/recovery/audit contracts, and
  semantic mutation probes passed.

**Tests:**

- Unit/integration: ✅ 10/10 direct scratch-workspace methods passed, including the four legacy
  expected-effect methods and all six new cleanup-boundary methods.
- Live managed-worktree audit: ✅ owned closeout and stale recovery ended clean; foreign-root
  control was preserved and deliberately audit-red.
- Mutation: ✅ the exact pre-clean, foreign-root classification, and post-remove registry guards
  each reddened only their predicted tests; a docstring-only control stayed green.

**Edge cases:**

- ✅ Metadata inside a registered checkout is removed by Git-native clean before exact teardown.
- ✅ Metadata at the managed root or in an unregistered direct child is not cleanup authority.
- ✅ Registry disappearance with a physical survivor, and registry survival with a vanished path,
  both remain observable safety errors.

**Architecture:** ✅ The implementation keeps Git's worktree registry and typed lock reason as the
sole authority. No clone fallback, recursive removal, prune, ref/config write, marker, or parallel
state store was introduced.

### IMPL-02 — Prove worker and verifier closeout against the repaired boundary ✅

**Status:** Verified. The runtime contract now exercises distinct fresh `worker:` and `verifier:`
batches and proves the owned/foreign boundary rather than only helper internals.

**DoD checklist:**

- [x] `test_fresh_worker_and_verifier_batches_close_owned_metadata_only` creates a dedicated
  root, closes both owned metadata cases to zero registered rows, paths, and bytes, and verifies
  CLI audit success.
- [x] The same contract preserves a root-level metadata fixture byte/xattr-identically and proves
  that its audit closeout is nonzero.
- [x] `references/review-lifecycle.md:150-176` centrally retains the no-clone, no-prune,
  no-recursive-cleanup, and no child shared-Git-administration boundary.
- [x] The focused runtime contract and the two semantic boundary probes fail when the helper clean
  or foreign-data distinction is removed.
- [x] Context-budget, lifecycle, Python, static, ShellCheck, and Node 22 quality gates passed.

**Tests:**

- Runtime integration: ✅ 2/2 direct methods passed:
  `test_lifecycle_contract_has_all_mechanical_boundaries` and
  `test_fresh_worker_and_verifier_batches_close_owned_metadata_only`.
- Independent live probe: ✅ managed verifier ownership used a linked worktree; no clone fallback
  was used and each owned post-probe audit was clean.
- Quality gates: ✅ full Python 744/744; Node 22.22.3 test 301 pass/4 explicit skips and native
  coverage 305; npm audit, formatting, and lint passed.

**Edge cases:**

- ✅ Each audit was limited to its explicitly supplied disposable root.
- ✅ Foreign root data was retained as evidence instead of being hidden to make closeout green.
- ✅ Active instruction wording states the boundary once in the lifecycle authority.

**Architecture:** ✅ The contract lives in the runtime execution suite and the concise behavioral
boundary lives in the shared lifecycle reference, without duplicating platform cleanup mechanics
through active skills.

---

## Holistic audit

### Consistency across cards — ✅

The helper, runtime contract, lifecycle instruction, and audit use the same exact ownership rule:
only a valid registered checkout is cleanable; an unregistered direct root child is foreign. Live
owned/stale/foreign probes exercised all three outcomes at the implementation SHA.

### Regressions — ✅

The four original guide-named expected-effect methods, all 12 focused checks, and the complete
Python branch suite passed: 744 tests in 501.650 seconds. Required coverage guards passed at 93%
for `references/finding_guard.py` and 89% for `tools/*`.

### Missed aspects — ✅

Both source-report target findings are closed: the prior in-checkout host-metadata residue now
cleans through the exact owned route, while the worker/verifier audit route is demonstrably
closable without weakening the separate foreign-data boundary.

### Implementation cleanliness — ✅

The attributed diff contains the bounded helper, focused contracts, one canonical lifecycle
clarification, and context-fixture remeasurement. A scan found no added clone mechanism, broad
prune, recursive cleanup, Git configuration/ref mutation, or alternate ownership state. This
verification made no implementation, instruction, or test edits.

### Quality metrics — ✅

`finding_guard.py check --root . --base HEAD` passed for 516 findings, 288 cards, and 505 committed
artifacts. Payload budget, Ruff format/check, mypy, and ShellCheck passed. Under explicitly selected
Node v22.22.3/npm 10.9.8, `npm ci`, normalized npm audit, `npm run test`, native coverage,
format check, and lint all passed.

### Security & performance of new code — ✅

Cleanup remains bounded to one validated registered worktree and uses Git's native exact clean/remove
operations. Recovery remains preservation-first for every ambiguous or foreign record; audit remains
read-only. No broad filesystem walk or clone fallback was introduced.

---

## Recommendation

✅ **Implementation complete** — cumulative closure covers every target card, no target IV is open,
and all global checks are green.

## Next step

none

## Handoff

- Source: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md; docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-impl-report-20260814-2335.md; Previous verification-chain head none
- Scope: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-01; docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md#IMPL-02
- State: verified
- Evidence: 305726feb9cd1c7e0b9f813970b2eb557617d679; independent owned/stale/foreign managed-worktree probes; full Python 744/744; required static and Node 22 gates
- Next: none
