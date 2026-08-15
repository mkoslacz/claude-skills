# Latest Changes Review — managed probe worktree disk and production readiness

**Toolkit version:** 8.1.0

**Scope:** `v8.0.0..v8.1.0`; `HEAD`, `origin/main`, and `v8.1.0` all resolve to `995251526df7805b6b80d5f1c009ee8acb085111`, so there is no post-v8.1.0 commit or working-tree diff to review

**Diff size:** 40 files changed, +7,557/-429 lines across 25 commits

**Areas reviewed:** 2, 4, 5, 7, 8, 10, 14, 15, 16, 18, 20, 23

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ❌ crit. | `start-impl/SKILL.md:242` | The release provides a sound managed-worktree primitive but not one executable end-to-end probe route. `start-impl` still tells the integrator to run `python3 tools/probe_runner.py --spec ...` directly and describes `operation(...)`, while the native shared-Git write boundary is applied only by `ScratchWorkspace.run()`. The helper CLI exposes only `audit`, and no non-test caller invokes `ScratchWorkspace`. Because `probe_runner.py` executes each spec command with `shell=True`, an ad-hoc caller that follows the literal skill can mutate shared Git administration or the source checkout despite the canonical prose saying it must not. | Add one argv-only managed-probe entry point that resolves the exact SHA, owns the role-qualified batch, runs `probe_runner.py` through `ScratchWorkspace.run()`, and performs `audit --assert-clean` at closeout. Make both `start-impl` and `impl-verify` use only that entry point and add a foreign-repository end-to-end test proving source status/config and the managed audit remain clean. |
| LCR-02 | ⚠️ med. | `references/scratch_workspace.py:1378` | Allocation has no capacity contract. Every distinct live owner materializes a full tracked working tree before any free-space or size check, and child temp/cache/build output is intentionally redirected into that tree until owner close. Linked worktrees eliminate private object-store duplication, but large monorepos, LFS-heavy checkouts, concurrent owners, or `SIGKILL` residue can still consume checkout-size multiples. Recovery is opportunistic on a later invocation of the same repository identity; moving the repository changes the path-derived identity and leaves the old prefix outside the new repository's audit scope. | Add a pre-allocation capacity policy with a configurable free-space reserve and maximum simultaneous managed checkout budget, fail before `git worktree add`, and report the estimate. Keep stale recovery exact and conservative; add injected-capacity and repository-relocation tests rather than a broad temp sweeper. |
| LCR-03 | 💡 low | `.claude/settings.json:64` | The retired bloat route remains pre-approved as `Bash(git clone --local*)`. Active instructions forbid probe clones, but the permission survived the release that removed them, so a regression can recreate the old disk-heavy behavior without an approval boundary. | Remove the permission and extend the existing no-executable-clone-route contract to cover agent permission files. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-01` | executable managed-probe CLI routes and non-test `ScratchWorkspace` callers | `python3 references/scratch_workspace.py --help`; then `rg -n "ScratchWorkspace\\(" --glob '*.py' --glob '!tests/**' --glob '!references/scratch_workspace.py' .` | CLI exposes only `{audit}`; caller search returns 0 |
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-02` | explicit capacity/free-space policy before allocation | `rg -n -i "disk[_ -]?usage\|free[_ -]?space\|quota\|byte budget\|maximum live owner\|maximum live checkout\|lfs_skip_smudge\|GIT_LFS" references/scratch_workspace.py start-impl/SKILL.md impl-verify/SKILL.md references/review-lifecycle.md` | 0 matches |
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-03` | retired local-clone permission entries | `rg -c '"Bash\\(git clone --local\\*\\)"' .claude/settings.json` | 1 |

## Pattern Deviations

| # | CLAUDE.md Section | Documented Convention | Actual Code | File:Line |
|---|-------------------|----------------------|-------------|-----------|
| 1 | Hard-won patterns — managed mutation probes | Generic probe children use `ScratchWorkspace.run()` so they cannot write shared Git administration. | The skill documents a direct `probe_runner.py` command and `operation(...)`; no executable production caller invokes `run()`. | `start-impl/SKILL.md:246` |
| 2 | Hard-won patterns — no clone backend | Managed probes never retain a full-clone route. | The old `git clone --local` permission remains allowed. | `.claude/settings.json:64` |

## Disk and teardown evidence

- The managed route is lazy: constructing or entering an owner allocates no checkout; a no-probe batch consumes zero managed bytes.
- A live checkout of this repository at `995251526df7805b6b80d5f1c009ee8acb085111` measured 14,184 KiB and 767 regular files. Closing the owner returned the managed audit to zero registrations, zero paths, zero bytes, and zero violations.
- Linked worktrees share the source repository's one common object directory. The release tests assert there is no private object store per owner, unlike the previous clone control.
- Cleanup covers success, setup/child failure, exceptions, `SIGINT`, and `SIGTERM`. `SIGKILL` is deliberately detected as stale evidence and recovered only by a later exact owner allocation; audit itself is read-only.
- The current host contains 68 unrelated `tmp.*` directories totalling about 904 MiB. About 902 MiB is concentrated in two Xcode `DerivedData`/clang/xcresult roots, not under `codex-managed-probe-worktrees-v1`. Thirteen retained npm-audit evidence directories total only 144 KiB. The managed-worktree audit is correctly not a global temp sweeper, so these remain a separate hygiene concern.
- The safe generic-child boundary currently depends on `/usr/bin/sandbox-exec` and the Xcode-selected Git toolchain. Unsupported hosts fail closed before allocation; that is safe but not cross-platform operability.

## Quality-gate evidence

- `python3 -m unittest -v tests.test_scratch_workspace_contract tests.test_runtime_execution_contract.ManagedProbeWorkspaceContractTests tests.test_runtime_execution_contract.ProbeResultsReportTests`: 28 tests passed in 30.945 s.
- `python3 references/scratch_workspace.py audit --repo . --assert-clean --json`: clean; zero managed registrations, paths, logical/allocated bytes, private object stores, and violations.
- Live allocate/measure/close check: 14,184 KiB during the owner lifetime; exact zero-residue audit after close.
- Repository state before report creation: clean `main`, equal to `origin/main` and `v8.1.0`.
- The v8.1.0 release evidence records the full Python and Node quality gates as green; this review reran the targeted contracts most relevant to disk and worktree safety.

## Summary

The v8.1.0 architecture is a substantial improvement over v8.0.0: it removes per-probe object-store duplication, makes allocation lazy, contains child temp/cache output inside the disposable checkout, uses exact leases, and cleans deterministically on every catchable path. It solves the previous clone-driven steady-state bloat in the managed mechanism itself.

It is not yet safe by construction for unattended use across arbitrary production repositories. The production skill does not mechanically force the safe runner, checkout disk use is unbounded, and the retired clone permission remains. On a stable macOS repository of known size, a supervised run that explicitly uses `ScratchWorkspace.run()`, limits concurrent owners, and ends with `audit --assert-clean` is suitable now; broad default rollout should wait for LCR-01 and LCR-02.

❌ **Needs fixes before unattended production rollout** — 3 findings, of which LCR-01 and LCR-02 are release-gating for arbitrary production repositories.

## Handoff
- Source: `v8.0.0..v8.1.0`
- Scope: `LCR-01`, `LCR-02`, `LCR-03`
- State: `reviewed`
- Evidence: `995251526df7805b6b80d5f1c009ee8acb085111; 28 targeted tests passed; managed audit clean; live checkout 14,184 KiB and zero residue after close`
- Next: `/impl-guide docs/audits/latest-changes-review-20260815-1511.md`
