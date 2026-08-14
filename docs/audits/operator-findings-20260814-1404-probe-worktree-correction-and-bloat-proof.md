# Operator findings — Probe worktree correction and bloat proof

**Toolkit version:** 7.3.0
**Generated:** 2026-08-14 14:04:00 +0200
**Source:** Operator correction on 2026-08-14: replace the clone-based probe plan with the
existing Git worktree mechanism where it preserves the required isolation, prove functional parity
and disk behavior, and add a mechanical bloat check.
**Target:** `claude-skills` at `4e0787942db085d7a2d719a88c2f5b3244dfdd2f`.
**Route:** `impl-guide conversation`, researched local-only intake. This immutable correction leaves
the earlier source report and guide unchanged.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Correct the proof and implementation guide so probes use Git's existing worktree facility when it satisfies the isolation contract. | E-01 through E-08, C-01, C-02 | OP-01 |
| B-02 | Preserve probe functionality and isolation while reducing disk use. | E-03 through E-09, C-02 | OP-01, OP-02 |
| B-03 | Add a mechanical procedure that detects workspace bloat and crash residue without deleting legacy temporary data. | E-01, E-06, E-08 through E-11 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation, current request on 2026-08-14 | Correct the proof and guide, preserve behavior, save disk, and add a bloat-check procedure. Existing `tmp.*/probe`, `claude-501`, and all foreign changes remain out of scope. | observed | B-01, B-02, B-03; OP-01, OP-02 |
| E-02 | predecessor | `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01` | The original critical finding correctly requires an isolated tree, one reusable workspace per live owner, catchable-exit cleanup, crash recovery, and strict preservation of legacy or unprovable paths. It does not require a clone as the implementation mechanism. | observed | B-01, B-02; OP-01 |
| E-03 | predecessor | `docs/impl-guides/operator-findings-20260814-0934-probe-workspace-lifecycle-impl-guide-20260814-0934.md` | The guide incorrectly turns the prior `core.symlinks=false` observation into a blanket rejection of `git worktree` and mandates `git clone --local --no-hardlinks`, including independent object databases. The guide is committed and remains immutable evidence rather than being edited. | observed | B-01, B-02; OP-01, OP-02 |
| E-04 | local proof | Disposable Git 2.50.1 repository on 2026-08-14; `git worktree add --detach` with inherited `core.symlinks=false`, followed by the same command with per-command `-c core.symlinks=true` | The inherited-false checkout materialized a tracked symlink as a regular file. `git -c core.symlinks=true worktree add --detach` materialized the symlink correctly, and `git -c core.symlinks=true reset --hard HEAD` preserved and restored it. The defect is configuration inheritance, not a worktree limitation. | observed | B-01, B-02; OP-01 |
| E-05 | local Git contract | `git worktree add -h`; `git worktree lock -h`; `git worktree list --porcelain -z`; `git rev-parse --git-common-dir` under Git 2.50.1 | Git already provides detached worktree creation, locking with a reason, registry enumeration, exact removal, and a canonical common-directory identity. These primitives can carry an ephemeral owner lease and derived status without a daemon or separate registry. | observed | B-01, B-03; OP-01, OP-02 |
| E-06 | local Git contract | `git clone -h` under Git 2.50.1 | `--no-hardlinks` means “always copy”; the previous guide therefore makes every concurrent owner copy the repository's object database. | observed | B-02, B-03; OP-02 |
| E-07 | local proof | Disposable repository with a 12 MiB incompressible tracked blob and tracked symlink; three detached worktrees created with `-c core.symlinks=true`; three local clones created with `--no-hardlinks` | All three worktrees resolved the same absolute Git common directory, contained zero private `.git/objects` directories, and preserved the symlink. The three clones resolved three distinct common directories and contained three private `.git/objects` directories. | observed | B-01, B-02; OP-01, OP-02 |
| E-08 | local measurement | `du -sk` over the owner roots in the E-07 fixture | Three worktree owner roots used 36,876 KiB; three clone owner roots used 74,124 KiB. The fixture demonstrates about 50% lower allocated size because worktrees keep separate checkouts but do not duplicate objects. Exact savings remain filesystem- and repository-dependent, so the portable acceptance criterion is structural rather than a magic byte threshold. | observed | B-02, B-03; OP-02 |
| E-09 | repository contract | `references/review-lifecycle.md`, `start-impl/SKILL.md`, and `impl-verify/SKILL.md` at `4e07879` | Probes need an exact committed ref, a working tree isolated from the shared checkout, explicit owner boundaries, serial reuse, and independent verification. They do not require arbitrary mutation of common Git config, refs, hooks, or object administration. | observed | B-01, B-02; OP-01 |
| E-10 | runtime evidence | `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md` E-08 | The observed legacy residue demonstrates why catchable teardown and later crash recovery need executable tests. Its directories are evidence only and must not be inspected as ownership proof or deleted by the new mechanism. | observed | B-03; OP-02 |
| E-11 | project contract | `AGENTS.md`, `CLAUDE.md`, `references/review-lifecycle.md`, and `AI/Sessions/2026-08-14-1353-codex-probe-worktree-verification-blocked.md` | Lifecycle artifacts are immutable, foreign worktree changes are preserved, lifecycle status is derived rather than persisted, and implementation starts from an exact guide in a separate delivery attempt. | observed | B-01, B-03; OP-01, OP-02 |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-03 says worktrees are unsafe because `core.symlinks=false`; E-04 demonstrates correct checkout and reset behavior when the required setting is applied to each materializing Git command. | Keeping the clone design would duplicate object databases to work around a configuration error that Git can avoid directly. | Replace the blanket worktree rejection with a tested rule: every Git command that materializes tracked files in the managed worktree uses per-command `-c core.symlinks=true`; the source checkout's config is never changed. | resolved |
| C-02 | A local clone isolates both the checkout and Git administration; a linked worktree isolates the checkout but intentionally shares the common object, ref, and repository-config store. | A probe that mutates common Git administration could affect other owners even though its files are isolated. | The managed-worktree contract covers the actual probe need: isolated tracked and untracked files at an exact detached ref. Child probes may inspect Git state but must not mutate shared config, refs, hooks, worktree administration, or run maintenance. The wrapper alone performs the narrowly enumerated add/reset/clean/lock/remove operations. A future probe that genuinely requires isolated Git administration needs a separately reviewed mechanism; it is not a reason to duplicate objects for all probes. | resolved |

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-02, E-03, E-11 | The exact target is the local `claude-skills` probe lifecycle and its committed predecessor artifacts. | cleared |
| G-ACCEPTANCE | E-04 through E-10 | Functional parity, ownership, cleanup, recovery, object-store topology, and residue are independently measurable without relying on prose or an arbitrary byte threshold. | cleared |
| G-REFERENCE | E-01 through E-11 | No promised external reference is missing; local Git help, disposable repositories, current code, and immutable reports provide the governing evidence. | not-triggered |
| G-INJECTION | E-02 through E-11 | No unauthored source addressed the agent with an instruction. | not-triggered |
| G-CONFLICT | C-01, C-02 | Both mechanism conflicts are resolved with a narrower, mechanically testable worktree contract. | cleared |
| G-EVIDENCE | E-02 through E-10 | Every material conclusion has local code, Git-contract, disposable-fixture, or runtime evidence. | cleared |
| G-WEB | E-02 through E-10 | Web: skip. The installed Git behavior and repository contract are authoritative for this local implementation, and no unstable external claim controls the findings. | not-triggered |
| G-DECISION | C-01, C-02 | The valid route is a detached managed worktree with explicit symlink configuration and a ban on child mutation of shared Git administration. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | critical | runtime isolation and ownership | The predecessor guide chooses an independent clone even though the required probe semantics are an isolated working tree at an exact ref. Its stated worktree blocker is only inherited `core.symlinks=false`; per-command `-c core.symlinks=true` preserves tracked symlinks in both checkout and reset. Replace anonymous or managed full clones with one locked detached Git worktree per active owner, reused serially and removed on every catchable exit. Recover only a dead, exact, toolkit-owned worktree whose identity is derived from Git's worktree registry and typed lock reason. Preserve the shared checkout, live or unprovable worktrees, every unregistered directory, all legacy `tmp.*/probe` and `claude-501` data, and all foreign changes. |
| OP-02 | critical | disk-growth observability | The predecessor clone route structurally creates one object database per active owner and has no command that proves whether managed workspace state is clean. Add a read-only bloat audit derived from `git worktree list --porcelain -z`, canonical common-directory identities, and exact managed paths. It must report owner/worktree counts, live/stale/unprovable leases, duplicate owners, registry/path divergence, unique common-directory count, private object-store count, and best-effort allocated bytes; return nonzero on structural bloat or residue and never delete in audit mode. Mechanically prove one common object store for N worktrees, zero private `.git/objects`, serial path reuse, cleanup to zero managed residue, and precise crash recovery while leaving legacy and foreign data untouched. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01` | The managed owner gives every worker, integrator, or verifier a separate detached checkout at the exact ref; serial probes reuse it; symlinks remain symlinks; the shared checkout is byte-stable; catchable exits clean it; and a later invocation reclaims only a provably dead owned worktree. | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data` | The named tests do not exist at `4e07879`; the committed predecessor guide mandates full clones and incorrectly preserves a blanket worktree rejection. |
| `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-02` | A read-only audit proves N active owners share exactly one canonical Git common directory, create zero private object databases, expose any managed residue, and return to zero registrations and zero managed workspace bytes after teardown or precise recovery. | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_proves_one_common_object_store_and_zero_residue tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_detects_crash_residue_without_deleting_it` | The named audit tests and committed audit command do not exist at `4e07879`; the E-07 fixture yields three independent object databases for three `--no-hardlinks` clones but one shared object database for three worktrees. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Implement a dependency-free managed detached-worktree owner; route every active probe workflow through it; encode the ephemeral lease in Git's worktree lock reason; test exact-ref checkout, serial reuse, symlink preservation, shared-tree immutability, teardown, and conservative recovery. | Run both OP-01 expected-effect tests, lifecycle unit/integration tests, runtime contract tests, full repository gates, and focused mutation checks that redden when isolation, symlink configuration, teardown, or recovery validation is removed. | E-02 through E-09, C-01, C-02; no material assumptions. | Editing predecessor artifacts; deleting legacy temp data; scanning bare `tmp.*`; a daemon, durable registry, extra Git refs, second state store, or child probe mutation of shared Git administration. |
| OP-02 | Add a read-only human/JSON bloat audit to the same owner, structural invariants, best-effort byte accounting, and clone-versus-worktree regression fixtures. | Run both OP-02 expected-effect tests; verify serial, concurrent, catchable-exit, and simulated-crash scenarios; confirm audit mode never deletes; record structural counts and optional bytes in the implementation report. | E-05 through E-10; no material assumptions. | A universal byte-saving percentage, a filesystem-specific quota, background monitoring, automatic deletion by the audit command, or treating legacy/unregistered paths as owned residue. |

## Handoff

- Source: `operator correction 2026-08-14; docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01; docs/impl-guides/operator-findings-20260814-0934-probe-workspace-lifecycle-impl-guide-20260814-0934.md; AI/Sessions/2026-08-14-1353-codex-probe-worktree-verification-blocked.md`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `4e07879; Git 2.50.1 worktree/clone help; disposable symlink/reset proof; three-owner fixture: worktrees 36,876 KiB and one common object store, clones 74,124 KiB and three object stores`
- Next: `/impl-guide docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md critical`
