# Implementation Report — bounded parallel managed probes for production repositories

## Summary

- **Source guide:** `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`
- **Source report:** `docs/audits/latest-changes-review-20260815-1511.md`
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`
- **Result commit:** `edadfb17c5d2221a6cd85d6099c1225e2c9f9bf6`
- **Toolkit version:** 8.1.0
- **Runtime and workspace mode:** Codex desktop; shared working directory. The guide's three disjoint workstreams ran in parallel and were integrated only after every worker reached a terminal state; no isolated-worktree claim was made.
- **Reasoning tier applied:** IMPL-01 high → `gpt-5.6-sol` / xhigh; IMPL-02 high → `gpt-5.6-sol` / xhigh; IMPL-03 economy → `gpt-5.6-luna` / xhigh. Each effort was resolved per agent from the orchestration session; no tier degraded, was uplifted by a retained mixed bundle, or resolved off-table.
- **Agent bases:** IMPL-01, IMPL-02, and IMPL-03 each reported `407810b17574778cd61a7b10fd200f6f8d979913`; integration therefore required no mismatch merge or rebase.
- **Baseline tests:** 166 affected contracts, all passing; `finding_guard open` projected 205 global references, of which only LCR-01..03 entered this delivery.
- **Final tests:** 800 full Python tests passing; 130 focused integrated managed-probe/runtime/lightweight tests passing (+2 after the final sanitation repair).
- **Branch coverage (changed files):** N/A — the configured repository gates scope branch floors to `references/finding_guard.py` (92%, floor 91) and `tools/*` (86%, floor 83), rather than publishing a changed-file-only report.
- **Mutation score (changed files):** N/A — no general mutation runner is configured. The targeted contract suite includes admission, route, permission, recovery, and sanitation mutations.
- **Managed-probe capacity evidence:** disposable foreign-repository CLI tests use explicit `max_live_owners=2`, `max_managed_bytes=1073741824`, and `min_free_bytes=1`; injected concurrency tests use cap 2, managed budget 8589934592, reserve 1048576, and a conservative 1048576-byte / 524288-logical-byte estimate. They prove estimate/cap/reserve/unsafe-input refusals precede root and `worktree add`, retain zero rows/paths/bytes, and record the JSON admission envelope.
- **Managed-probe owner closeout:** role-qualified workers prove their own exact lease/registry/path closeout while a peer stays live; the duplicate-owner CLI refusal correctly proves its invocation did not allocate without falsely claiming the pre-existing live owner's path absent. The post-join audit is run only after terminal join.
- **Source-integrity evidence:** foreign CLI, hostile hook, external/system-attribute, declared-overlay, and child-created-attribute E2Es snapshot source status, tracked and untracked bytes, index, config, refs, worktree registry, and foreign controls. They remain byte-identical; helper Git uses transient hooks/attributes neutralization and writes no shared config.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` exited 0 with zero managed registrations, paths, logical bytes, allocated bytes, private stores, and violations.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — IMPL-01 and IMPL-02 consumed the fixed interface, and IMPL-03 remained an independent permission-boundary change.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01` | implemented | `edadfb1`; 27 managed-entrypoint and 19 scratch-workspace contracts cover sole child route, capacity/refusal, concurrent owners, exact relocation/SIGKILL recovery, attributes/hooks/LFS, semantic preflight, and exact cleanup. |
| `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02` | implemented | `edadfb1`; 84 runtime/lightweight contracts prove the fixed grammar, no direct runner/operation route, unique owners, post-join audit, report evidence, and context-budget remeasurement. |
| `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03` | implemented | `edadfb1`; permission tests reject direct, short, global-option, wrapper, and bare executable `git clone` approvals and direct child-runner approvals. |

Fix level: shared mechanism for IMPL-01/02; one exact active permission-boundary removal for IMPL-03.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `MANAGED-ROUTE-01` | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01` | foreign target CLI and `ScratchWorkspace.run()` | ad-hoc/direct execution → one toolkit-resolved argv-only child boundary | `python3 -m unittest tests.test_managed_probe_entrypoint_contract` | match | `test_cli_resolves_installed_runner_and_preserves_foreign_source` |
| `CAPACITY-02` | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01` | admission transaction | allocation before proof → conservative pre-add refusal plus post-add truthful evidence | `python3 -m unittest tests.test_managed_probe_entrypoint_contract` | match | `test_refusal_precedes_root_and_worktree_add_with_json_evidence`, `test_two_live_owners_overlap_and_duplicate_or_third_refuse` |
| `INSTRUCTION-03` | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02` | active delivery instructions | direct runner/operation prose → fixed `run-probes` grammar and owner-local lifecycle evidence | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_every_documented_managed_route_uses_the_fixed_grammar`, `test_owner_local_closeout_precedes_the_post_join_global_audit` |
| `PERMISSION-04` | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03` | `.claude/settings.json` | clone and direct child-runner approvals → absent, regression-guarded approvals | `python3 -m unittest tests.test_lightweight_contract.AllowlistContractTests` | match | `test_active_agent_permission_files_reject_clone_approvals`, `test_active_agent_permission_files_reject_direct_probe_runner_approvals` |

## Architectural changes

- Added `scratch_workspace.py run-probes` as the only generic managed mutation-probe entry point. It resolves the installed toolkit runner, pins a full SHA, snapshots only declared target-relative input, and launches the child only through `ScratchWorkspace.run()`.
- Admission now runs under the existing Git-registry transaction before managed-root creation and `git worktree add`. It uses an explicit three-part limit, materialized-tree estimate, allocation-unit rounding, immutable declared input, and a post-allocation conservative-overrun closeout.
- Semantic spec checks now read pinned Git blobs plus admitted snapshots without materializing a worktree. Missing, sparse, symlinked, malformed, semantically stale, inert, ambiguous, empty, or unsafe inputs refuse with zero allocation.
- Helper-owned Git mutation disables hooks and external/system attributes transiently. Before every serial reset, the exact owned worktree is sanitized without following symlinks and only raw pinned `.gitattributes` leaves are restored; foreign source data is not touched.
- Active delivery instructions and report templates use the fixed grammar and preserve owner-local versus post-join global audit scopes. The obsolete clone and direct-runner active approvals are removed and guarded.

## Warnings

None.

## CLAUDE.md Changes Made

None. The existing hard-won managed-probe convention remained accurate; the executable and lifecycle documentation changed in its owned delivery files.

## Deviations from plan

The conditional `tools/probe_runner.py` file was changed after a focused concrete compatibility failure: malformed JSON/schema and semantic specs could otherwise reach allocation before child refusal. It now exports pure parse/preflight helpers only; child execution remains solely through `ScratchWorkspace.run()`.

The final integration also removed the active direct-runner permission. This is required by the guide's sole-entrypoint contract and does not add another route; the planned local-clone removal remains present.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538-impl-report-20260815-1858.md` using these exact paths.
- **Version bump:** not requested; no version, changelog, tag, push, or deployment was made.

## Handoff

- Source: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`
- Scope: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`
- State: `implemented`
- Evidence: `edadfb17c5d2221a6cd85d6099c1225e2c9f9bf6`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 800 tests, OK
- Next: `/impl-verify docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538-impl-report-20260815-1858.md`
