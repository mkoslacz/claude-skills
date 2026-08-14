# Implementation Report — operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404 (selective repair)

## Summary

- **Source guide:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md
- **Source reports:** docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md; docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md
- **Invocation mode:** repair/selective
- **Verification feedback:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md
- **Previous verification-chain head:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md
- **Newest prior implementation evidence:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1859.md
- **Attempted card subset:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01
- **Result commit:** uncommitted selective repair; this report and its four attributed files are staged before the final quality rerun and commit.
- **Toolkit version:** 7.3.0
- **Runtime and workspace mode:** Codex desktop in the shared source directory; one sequential high
  workstream. The integrator used one lazy detached worktree with explicit overlays for the
  mutation batch, then closed it. No foreign path, legacy tmp.*/probe, claude-501, or other
  temporary data was selected for cleanup.
- **Reasoning tier applied:** high, resolved to gpt-5.6-sol at max from the active calibration.
  The later verifier must use a fresh independent context at the same tier or stronger.
- **Agent bases:** root started at d74d93b6e7c6545fd5964af6c394f32e777e1711; three bounded
  design/review agents inspected that same committed base plus visible repair and made no edits.
- **Baseline tests:** 737 at d74d93b.
- **Final tests:** 737 staged Python tests passed in 281.832 seconds; the Node 22 suite passed
  301 tests with 4 explicit skips.
- **Branch coverage (required guards):** references/finding_guard.py 93% (floor 91%) and tools/*
  89% (floor 83%).
- **Mutation score (repair effects):** 5/5 semantic revert probes matched; one explicit
  comment-only green control remained green.
- **Total cards in this invocation:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none; the positive Git-read gap, PID identity dependency,
  and non-reentrant native boundary are one IMPL-01 child-execution repair.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01 | implemented | direct git-status and nested-Git contracts pass; 5 semantic managed revert probes match; exact source audit is clean |

Fix level: shared mechanism. The repair retains one Git-native linked-worktree owner and adds no
clone backend, marker, second registry, receipt, ref, daemon, broad prune, Git configuration write,
or recursive temporary cleanup. Commit 465a3571e55d59373fb4eb5b28cc99a4ea679a6a remained a
behavior/scenario reference only and was not cherry-picked.

## Probe results

The transient specification at /tmp/claude-skills-sandbox-repair-probes.3V3Dr8/probes.json
validated before execution. One integrator worktree at exact
d74d93b6e7c6545fd5964af6c394f32e777e1711 overlaid only
references/scratch_workspace.py and tests/test_scratch_workspace_contract.py. The integrator
invoked the trusted tools/probe_runner.py parent-side from that prepared checkout, rather than
putting a suite that constructs ScratchWorkspace under a generic child boundary. Each suite-owned
run therefore remained a first-level native boundary. The batch returned zero; source audit had
zero registrations, paths, logical/allocated bytes, private object stores, and violations.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| SANDBOX-DEVNULL-SINK | IMPL-01 | references/scratch_workspace.py | remove exact /dev/null write allowance | managed probe_runner batch | match | `test_managed_context_closes_standalone_operations_and_guards_git_admin` |
| SANDBOX-REAL-GIT | IMPL-01 | references/scratch_workspace.py | resolved developer Git → /usr/bin/git shim | same | match | `test_managed_context_closes_standalone_operations_and_guards_git_admin` |
| SANDBOX-PATH-PREFIX | IMPL-01 | references/scratch_workspace.py | remove resolved-Git PATH prefix | same | match | `test_managed_context_closes_standalone_operations_and_guards_git_admin` |
| SANDBOX-SANITIZED-SELECTOR | IMPL-01 | references/scratch_workspace.py | sanitized selector environment → ambient environment | same | match | `test_managed_context_closes_standalone_operations_and_guards_git_admin` |
| SANDBOX-NESTED-FAIL-CLOSED | IMPL-01 | references/scratch_workspace.py | nested boundary refusal → unsafe continuation | same | match | `test_managed_context_closes_standalone_operations_and_guards_git_admin` |
| SANDBOX-GREEN-CONTROL | IMPL-01 | references/scratch_workspace.py | resolver docstring-only change | same | green-control | — |

## Repair delivered

1. **Positive Darwin Git route:** the child boundary allows only the exact /dev/null device Git
   opens read/write, resolves the active developer toolchain with a sanitized
   /usr/bin/xcode-select --print-path, and prefixes its regular Git binary after caller
   environment values. Direct git status and interpreter-spawned nested git init work with an
   ambient /usr/bin PATH without granting /var or shared Git-admin writes.
2. **Structural containment stays negative:** the child has only its managed checkout as a writable
   tree; linked .git, common configuration, refs, link creation, and clone creation are denied.
3. **Sandbox-safe lease identity:** Darwin uses the standard-library ctypes binding to the system
   libproc PID record rather than the setuid /bin/ps executable. It validates result size, PID,
   seconds, and microseconds before accepting darwin-proc:<sec>:<usec>.
4. **No unsafe recursive fallback:** native Seatbelt profiles cannot stack. A nested generic run
   fails before allocation rather than reusing the outer writable root, which could let the inner
   child modify an inner repository's common Git administration. The Darwin contract creates that
   counterexample under the outer root and proves inner path None, byte-stable config, and clean
   outer audit.
5. **Canonical instructions:** references/review-lifecycle.md now describes the non-reentrant
   boundary. The mandatory-path context budget was remeasured for every affected family and each
   remains within its existing ceiling.

## Quality evidence

Focused checks completed before this report:

- scratch-worktree plus runtime contracts: 55 tests passed.
- context-budget contract: 8 tests passed after exact remeasurement.
- Ruff format/check on changed Python: passed.
- scratch workspace audit --repo . --assert-clean --json: clean.

The required staged-content rerun completed green:

- full Python suite: 737 tests in 281.832 seconds; both branch-coverage guards passed at 93% and
  89% respectively;
- finding guard: 514 findings, 286 cards, 202 open, and 502/502 artifacts;
- skill payload budget, Ruff format/check, mypy, and ShellCheck: passed;
- Node 22: `npm ci` and the captured audit policy accepted zero advisory paths; `npm run test`
  passed 301 tests with 4 skips; native coverage passed 305 tests; format and lint passed.

## CLAUDE.md Changes Made

None. The concise canonical managed-worktree contract already points to
references/review-lifecycle.md, so this repair updates the one detailed source of truth rather than
duplicating a Darwin-specific implementation detail.

## Deviations from plan

The guide constrains lifecycle authority to Git's worktree registry and typed lock reason. This
repair preserves that authority and uses the host-native filesystem boundary only to contain
arbitrary generic children under the same Unix identity. Unsupported or nested native invocations
fail closed before allocation; no clone fallback, second lifecycle store, or broad cleanup path is
introduced.

## Follow-up

Commit only this report and the attributed repair. In a fresh context, print and open:

Implementation report under test: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-2058.md

Then run:

/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md

## Handoff

- Source: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md
- Scope: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01
- State: implemented
- Evidence: staged selective repair; 5/5 semantic managed revert probes match, one green control
  passes, direct functional child-Git contracts pass, and exact source audit is clean
- Next: stage and commit this report with its attributed repair, then print/open this exact report
  and run /impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md in a fresh context
