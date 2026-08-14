# Implementation Report — operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- **Source reports:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`; `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`
- **Result commit:** `bc7bb3b768fc21841ae7291c54ba3ec21344fb80`
- **Toolkit version:** 7.3.0
- **Runtime and workspace mode:** Codex desktop; shared working directory, with the guide's one
  sequential workstream integrated by the orchestrator. A high-tier `gpt-5.6-sol`/`max` launch
  reported the expected base but made no writes before it was stopped; the orchestrator completed
  the single overlapping workstream serially. No isolated workspace, clone, stash, reset, or broad
  cleanup was used.
- **Reasoning tier applied:** the guide's `high` workstream was handled in the Codex/GPT-5
  orchestrating session after the no-write high-tier launch. This runtime did not expose a second
  per-agent effort value for the orchestrator, so no effort was silently inferred or degraded.
  The attempted delegated resolution was explicitly `gpt-5.6-sol` at `max`; no card resolved
  off-table and no mixed-tier uplift was retained.
- **Agent bases:** preflight/read-only agents, the no-write implementation launch, and the
  orchestrator all observed `a0d78fed08f84d661fbc245e8509fd07137d5eea`; there was no base mismatch.
- **Baseline tests:** 728
- **Final tests:** 736 (+8 net)
- **Branch coverage (changed files):** `references/scratch_workspace.py` 80% branch coverage
  under the final full coverage run; repository floors remain `references/finding_guard.py` 93%
  (floor 91) and `tools/*` 89% (floor 83).
- **Mutation score (changed files):** 7/7 specified revert probes matched (100% of the guided
  mutation set). No general mutation-test runner is configured.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-01, IMPL-02, and IMPL-03 share one deliberately
  sequential Git-registry worktree owner; their card evidence remains separate below.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | implemented | `bc7bb3b`; exact-SHA/overlay/symlink/serial/concurrent/catchable-exit/crash contract tests and 4 named expected-effect tests pass |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | implemented | `bc7bb3b`; read-only audit exposes topology, per-row bytes, structural violations, stale residue and clean assertion; `PROBE-COMMON-DIRECTORY`, `PROBE-PRIVATE-OBJECTS`, and `PROBE-REGISTRY-DIVERGENCE` match |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03` | implemented | `bc7bb3b`; active worker/verifier/lifecycle/CLAUDE contracts route through `ScratchWorkspace`, static route sweep is green, and all 7 integration probes ran in a managed detached worktree |

Fix level: shared mechanism. `references/scratch_workspace.py` is the only lifecycle owner; no
clone backend, marker, registry, receipt, ref, daemon, or broad prune was added.

## Probe results

The integrator ran these against detached commit `bc7bb3b768fc21841ae7291c54ba3ec21344fb80` in one
managed owner path. The transient input spec was validated first with
`python3 tools/probe_runner.py --spec /tmp/claude-skills-probe-spec.RZmG7W/managed-worktree-probes.json --root . --validate-only`;
the table records its byte-exact payloads and the final runner command, rather than a raw failure
count. The worktree was then released and the source audit was clean.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-WORKTREE-SYMLINKS` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` | reset `core.symlinks=true` → `core.symlinks=false` | `python3 tools/probe_runner.py --spec /tmp/claude-skills-probe-spec.RZmG7W/managed-worktree-probes.json --root <managed bc7bb3b checkout>` | match | `test_worktree_preserves_functional_probe_contract` |
| `PROBE-SERIAL-REUSE` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` | `if self._path is not None: return self._path` → deleted | same command | match | `test_worktree_preserves_functional_probe_contract` |
| `PROBE-EXACT-TEARDOWN` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` | `worktree remove --force` → `worktree list --force` | same command | match | `test_catchable_failures_and_administration_commands_leave_no_owned_residue` |
| `PROBE-STALE-RECOVERY` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` | `return "stale"` → `return "live"` | same command | match | `test_worktree_recovery_preserves_foreign_temp_data` |
| `PROBE-COMMON-DIRECTORY` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | `references/scratch_workspace.py` | `unique_common_directory_count=len(common_dirs)` → `0` | same command | match | `test_bloat_audit_proves_one_common_object_store_and_zero_residue` |
| `PROBE-PRIVATE-OBJECTS` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | `references/scratch_workspace.py` | append private object store → `pass` | same command | match | `test_audit_flags_malformed_git_admin_without_following_or_repairing_it` |
| `PROBE-REGISTRY-DIVERGENCE` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | `references/scratch_workspace.py` | `issues = ["unregistered-path"]` → `issues = []` | same command | match | `test_worktree_recovery_preserves_foreign_temp_data` |

The first symlink probe targeted worktree creation and correctly measured a mismatch because the
later reset rematerialised the link. It was not rounded up: the final, validated probe targets the
reset materialisation command and is the matching row above.

## Audit evidence

The audit is derived from `git worktree list --porcelain -z` plus the exact versioned repository
prefix. It neither scanned nor changed `tmp.*/probe`, `claude-501`, or foreign/unregistered paths.

- **Live final-probe JSON:** one registered path and one path on disk; `unique_common_directory_count=1`,
  `private_object_stores=[]`, `registry_path_divergence=[]`, and no violations. The detached base was
  `bc7bb3b768fc21841ae7291c54ba3ec21344fb80`.
- **Simulated SIGKILL before recovery (human + JSON):** `managed_registered_count=1`,
  `managed_path_count=1`, one `worker:audit-crash-evidence` row with `lease_state=stale`,
  `issues=["lease-stale"]`, `unique_common_directory_count=1`, zero private stores, and one
  `lease-stale` violation; the child return code was `-9`.
- **After next managed invocation recovered the stale lease (human + JSON):** one live
  `integrator:audit-recovery-evidence` row, `managed_registered_count=1`,
  `unique_common_directory_count=1`, zero private stores/divergence/violations.
- **After clean teardown (human + JSON):** `managed_registered_count=0`,
  `managed_path_count=0`, `logical_bytes=0`, `allocated_bytes=0`, `rows=[]`, and `violations=[]`.
  The final repository closeout command was
  `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` and exited 0.

## Architectural changes

- Added the standard-library `ScratchWorkspace` owner. It requires a role-qualified owner and an
  already-resolved full 40-character SHA, creates one deterministic detached linked worktree per
  owner, applies `-c core.symlinks=true` at add/reset materialisation, and validates the exact
  Git-registry lease before unlock/remove.
- Added conservative stale recovery from the Git worktree registry and a typed, compact lock reason.
  It fails closed for malformed, live, PID-reused, unprovable, missing, symlinked, path-escaped,
  unlocked, foreign, and unregistered entries.
- Added a read-only human/JSON bloat audit with common-directory topology, private object-store,
  logical/allocated-byte, duplicate-owner, divergence, and clean-residue evidence.
- Replaced the active clone procedure with worker/integrator/verifier owner guidance and active
  runtime contracts. `465a3571e55d59373fb4eb5b28cc99a4ea679a6a` supplied scenarios only; none of its
  clone/marker implementation was reused.

## Warnings

- A loaded desktop made Puppeteer's default 30-second Chromium launch wait flaky during the full
  Node gate. The browser-backed test now uses a 60-second launch timeout; the test still exercises
  the same lifecycle and geometry assertions.
- `ScratchWorkspace.run()` rejects shells, direct/proxy Git-administration argv, Git routing
  overrides, and literal interpreter proxy attempts. The probe contract remains argv-only and
  limited to declared probe code; it is not an authority to mutate shared Git administration.

## CLAUDE.md Changes Made

- Replaced the stale “implementation has not started” handoff with the canonical managed-probe
  boundary and a pointer to `references/review-lifecycle.md#managed-mutation-probe-worktrees`.
- Recorded that clone commit `465a3571` remains behavioral reference only.

## Deviations from plan

1. The guide's scope did not name `design-prototype/tools/test/comments/panel-controls.test.js`.
   The final required Node gate reproducibly timed out while Chromium published its WebSocket
   endpoint under concurrent desktop load; a focused rerun passed. Raising only the launch timeout
   to 60 seconds made the exact full command pass without changing product behavior.
2. The final hardening pass tightened the helper beyond the first green implementation: strict
   full-SHA input, empty-declaration overlay rejection, deterministic same-owner path collision,
   standalone-operation cleanup, fuller human audit fields, and explicit malformed Git-admin proof.
   These are direct IMPL-01/02 edge cases, not a second checkout mechanism.

## Failed / skipped cards

None. All requested cards are implemented; no clone route or foreign temporary data was removed.

## Follow-up

- **Bootstrap gate closed:** start a fresh session, print and open
  `Implementation report under test: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1734.md`, then run
  `/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`.
- **Version bump not taken:** this fix did not have explicit operator approval for a version or
  changelog change.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`
- State: `implemented`
- Evidence: `bc7bb3b768fc21841ae7291c54ba3ec21344fb80`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 736 tests, OK
- Next: print/open this exact implementation report, then run `/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md` in a fresh context
