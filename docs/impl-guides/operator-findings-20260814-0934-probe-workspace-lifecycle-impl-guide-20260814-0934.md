# Implementation guide — Managed probe workspace lifecycle

**Toolkit version:** 7.3.0
**Generated:** 2026-08-14 09:34:31 +0200
**Source:** `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`
**Severity filter:** `critical` — includes `OP-01`.
**Baseline:** clean `d3370c153f4e4a8cd9af698915407f9a5b9e4af8`.

## Objective

Keep the checkout isolation required for trustworthy mutation probes while making every scratch
clone a bounded, reusable, and mechanically owned resource. One concurrent worker or serial
integrator may own one lazy workspace; cards and probes must not allocate a new repository copy each
time. Catchable exits clean immediately, and the next invocation safely recovers marked residue left
by an uncatchable crash without touching live or unrelated temporary data.

## Triage and recurrence

`OP-01` is critical and becomes implementation work. No rejection is proposed.

The adjacent probe-isolation subject has consumed one prior cycle:

1. `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-07`
   observed implementing agents mutating the shared tree. Its successor
   `...-impl-guide-20260806-2039.md#IMPL-8` produced commit `2b0f759c`, which introduced the
   per-agent `git clone --local` route and phrase-level tests. That cycle fixed measurement
   isolation and emitted no resource-lifecycle finding.

This is the first measured lifecycle/amplification finding for that infrastructure, so the
subject-recurrence operator gate is not reached. `finding_guard.py open` contains no open recurrence
to add as another source.

## Baseline evidence

- `start-impl/SKILL.md:255` executes `git clone --local . "$(mktemp -d)/probe"` inside the
  per-card implementation procedure; line 258 delegates cleanup to prose.
- `tests/test_runtime_execution_contract.py:300-301` asserts only the two phrases `use your own
  scratch clone` and `delete it when you are done`.
- `references/review-lifecycle.md:169-176` proves why a shared tree and `git worktree` are not safe
  substitutions.
- The observed macOS user temp root contains 21 `tmp.*/probe` directories with no open handles;
  the same-day DIX scan measured about 74.5 GB nominal across them.
- The exact expected-effect command fails because `tests.test_scratch_workspace_contract` does not
  exist.

### IMPL-01: Introduce the managed scratch-workspace owner

**Source:** `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — scratch workspace lifecycle
**Reasoning tier:** high

#### Context

The existing route correctly isolates a mutation-capable worker but has no executable owner for the
allocated directory. The helper must preserve isolation and symlink behavior while making allocation,
reuse, teardown, and post-crash recovery one shared mechanism rather than instructions every skill or
agent reimplements.

#### What to do

1. Add a dependency-free shared runner at `references/scratch_workspace.py`. Give it a narrow
   interface that creates a local clone at an exact source ref, runs or exposes the bounded workspace
   for one named owner, resets it between serial probe operations, and tears it down when the owner
   exits.
2. Allocate lazily under one versioned, toolkit-owned prefix inside the platform temp root. Record
   the minimum marker and lease evidence needed to distinguish this tool's workspace, the creating
   user, repository, owner, process instance, and base ref. Keep all lifecycle metadata inside that
   temporary root; add no repository registry, daemon, Git ref, or second state store.
3. Bound allocation to one workspace per live owner. A worker reuses its path across cards and
   serial checks; a serial integrator or verifier reuses one path across the batch. Concurrent owners
   receive distinct paths and never share a probed tree.
4. Clean on success, clone failure, probe-command failure, exception, `SIGINT`, and `SIGTERM`.
   Because `SIGKILL` and process crashes cannot run teardown, reap stale marked workspaces on the next
   managed invocation after proving their recorded owner instance is no longer live.
5. Fail closed on missing or malformed markers, live leases, user mismatch, path escape, unexpected
   file type, and any symlink or reparse point in the deletion boundary. Never widen cleanup to bare
   `tmp.*`, legacy anonymous `probe` directories, or another application's temporary data.
6. Preserve the current successful clone behavior for repository symlinks and local Git objects.
   Reset only the validated managed clone between probes; the source and shared working trees remain
   untouched.
7. Add behavioral tests in `tests/test_scratch_workspace_contract.py` using small disposable Git
   repositories and controlled child processes. Measure allocation count and filesystem state rather
   than searching for reassuring prose.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- Dependencies: Python standard library only

#### Definition of Done

- [ ] The three expected-effect tests from the source report pass under their exact names.
- [ ] N serial probe operations for one owner allocate exactly one clone path and reset it between operations.
- [ ] N simultaneous owners receive N distinct paths; no path is shared concurrently.
- [ ] Success, clone failure, command failure, exception, `SIGINT`, and `SIGTERM` leave zero workspace owned by the finished process.
- [ ] A following invocation removes a simulated stale marked workspace but preserves a live workspace, an unmarked directory, a malformed marker, and a symlink/path-escape target.
- [ ] The managed clone preserves the repository's `{skill}/references` symlink contract and never mutates the source checkout.
- [ ] The helper adds no non-standard dependency, daemon, persistent registry, or broad temp-directory cleanup.
- [ ] Existing tests pass.

#### Edge cases

- No probe requested: allocate nothing.
- The same PID is reused: process identity must not rely on PID alone.
- Source paths contain spaces or non-ASCII characters.
- Clone creation stops after the marker is created but before checkout completes.
- The process is killed without a catchable signal; recovery happens only on a later managed invocation.
- An attacker or unrelated process replaces a workspace component with a symlink before cleanup.

#### Test scenarios

- **Unit:** marker validation, lease identity, containment, stale/live classification, and reset policy.
- **Integration:** disposable Git repositories covering serial reuse, parallel isolation, every catchable exit, simulated crash recovery, symlink preservation, and source-tree immutability.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

### IMPL-02: Route every probe-producing workflow through the owner

**Source:** `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — scratch workspace lifecycle
**Reasoning tier:** high

#### Context

A correct helper does not fix the leak while active skill instructions continue to create anonymous
clones. Adoption must cover implementing-agent scratch checks and the serialized integrator or
independent-verification path, while retaining the shared-tree prohibition and the measured reason
not to use `git worktree`.

#### What to do

1. Replace the direct anonymous `$(mktemp -d)/probe` route in `start-impl/SKILL.md` with the managed
   runner. The orchestrator assigns the owner boundary in each workstream brief, and one agent reuses
   its lazy workspace across all assigned cards.
2. Make the integrator and `impl-verify` use one managed workspace for each serialized probe batch at
   the exact commit under test. They must release it after the batch on both success and failure.
3. Update `references/review-lifecycle.md` so clone isolation and managed lifecycle are one contract:
   no shared-tree mutation, no worktree fallback where symlinks break, no anonymous temporary clone,
   and no per-probe allocation for a serial owner.
4. Update `CLAUDE.md` with the new canonical owner boundary and the crash-recovery rule. Keep detailed
   mechanics in the shared runner/reference rather than duplicating them across skills.
5. Replace the phrase-only acceptance in `tests/test_runtime_execution_contract.py` with assertions
   that active instructions invoke the shared runner, assign an owner boundary, require reuse, and
   prohibit the legacy anonymous clone command. Keep the behavioral lifecycle proof in
   `tests/test_scratch_workspace_contract.py`.
6. Sweep active skill and reference instructions for equivalent anonymous probe-clone routes. Route
   every active occurrence through the same owner; historical reports remain immutable evidence and
   are not edited.
7. Execute focused mutation or removal checks against the owner invocation, serial-reuse rule,
   catchable-exit cleanup, and stale-recovery guard. Record the exact reddened test set in the
   implementation report.

#### Scope

- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `CLAUDE.md`, `tests/test_runtime_execution_contract.py`
- New files: none beyond IMPL-01
- Dependencies: IMPL-01

#### Definition of Done

- [ ] No active skill or shared reference contains `git clone --local . "$(mktemp -d)/probe"` or an equivalent unowned probe clone.
- [ ] A `start-impl` worker owns at most one lazy clone across all of its assigned cards and reports the managed owner/path outcome without treating scratch numbers as recorded verification evidence.
- [ ] The integrator and independent verifier each reuse one managed clone across a serialized probe batch and leave no owned workspace after completion.
- [ ] Shared-tree mutation remains forbidden, and the measured `core.symlinks=false` worktree boundary remains documented and tested.
- [ ] Runtime contract tests fail when runner invocation, owner assignment, reuse, cleanup, stale recovery, or the shared-tree boundary is removed.
- [ ] Historical lifecycle reports are not modified, and the implementation does not delete existing legacy `tmp.*/probe` or `claude-501` data.
- [ ] `python3 -m unittest discover -s tests -t .`, coverage thresholds, `finding_guard.py`, payload budget, Ruff, mypy, and shellcheck pass.

#### Edge cases

- A workstream has no card requiring an ad hoc probe: no clone is allocated.
- An agent checks several cards and the integrator later re-executes their recorded probes: agent and integrator are separate owners and never share a live workspace.
- A repair attempt begins while residue from a killed prior attempt exists: only stale marked workspace from the helper is reaped.
- An old report contains the legacy command: immutable reports remain unchanged and are excluded from the active-instruction sweep.

#### Test scenarios

- **Contract:** start-impl and impl-verify both point to the same managed runner and carry distinct owner boundaries.
- **Regression:** the shared-tree prohibition, worktree symlink explanation, agent ownership limits, and report evidence boundary stay green.
- **Adversarial:** remove each lifecycle half independently and confirm the intended behavioral or runtime-contract tests redden.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Managed scratch-workspace owner | IMPL-01 | `references/scratch_workspace.py` | implementing-agent scratch checks, integrator probe batches, independent verification |

The owner replaces anonymous allocation; it does not create another review lifecycle, persistent
state store, executor, or closure path.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`.
Both cards create and adopt one cross-cutting mechanism and therefore remain in one `high` workstream;
splitting them across agents would duplicate the contract and create conflicting ownership of its
tests. All work stays inside one initial `/start-impl` attempt.

### Guide execution wave 1 — `high` (sequential workstream)

- **Agent 1 — Workstream A: scratch workspace lifecycle** — IMPL-01, IMPL-02 — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `CLAUDE.md`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: high

### Guide execution wave 2 — Integration (sequential)

Run the expected-effect tests first, then all repository quality gates. Execute focused revert or
mutation probes only through the newly managed isolated workspace, confirm every target restores
byte-for-byte, and record the reddened set. Do not delete the observed legacy temporary directories
as part of this implementation.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01, IMPL-02 | L | high | IMPL-02 follows IMPL-01 inside Workstream A |
| 2 | 1 sequential | integration | M | high | wave 1 |

## Handoff

- Source: `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`
- Scope: `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`
- State: `planned`
- Evidence: `uncommitted on d3370c1; source intake cleared with code, test, Git-history, runtime, and memory evidence; expected-effect module absent at baseline`
- Next: `/start-impl docs/impl-guides/operator-findings-20260814-0934-probe-workspace-lifecycle-impl-guide-20260814-0934.md`
