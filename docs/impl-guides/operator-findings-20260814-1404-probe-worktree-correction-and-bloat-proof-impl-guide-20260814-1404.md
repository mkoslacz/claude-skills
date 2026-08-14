# Implementation guide — Managed probe worktrees and bloat audit

**Toolkit version:** 7.3.0
**Generated:** 2026-08-14 14:04:00 +0200
**Source:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`
**Previous attempt:** `docs/impl-guides/operator-findings-20260814-0934-probe-workspace-lifecycle-impl-guide-20260814-0934.md`
**Severity filter:** `critical` — includes `OP-01`, `OP-02`, and carries the still-open predecessor
`docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`.
**Planning baseline:** committed `4e0787942db085d7a2d719a88c2f5b3244dfdd2f`. Implementation
must start from the later commit containing this guide. Uncommitted changes present during planning
are foreign and are not an implementation base; do not overwrite, stage, stash, reset, or otherwise
absorb them.

## Objective

Preserve the full probe contract with one managed detached Git worktree per active owner instead of
one full local clone per owner. Each owner gets an isolated checkout at the exact ref, copies only
its explicit uncommitted overlay into that checkout, reuses the checkout serially, and releases it on
every catchable exit. A later invocation may recover only a provably dead toolkit-owned worktree.

Use Git's worktree registry and lock reason as the only lifecycle authority. Do not add a daemon,
durable registry, sidecar receipt, extra Git ref namespace, or second state store. Add a read-only
bloat audit that proves object-store topology and workspace residue mechanically. Existing legacy
`tmp.*/probe`, `claude-501`, unregistered temporary data, live worktrees, and foreign changes are
never cleanup candidates.

## Why functionality is preserved and disk use falls

| Required behavior | Managed worktree mechanism | Mechanical proof |
|---|---|---|
| Probe cannot mutate the shared checkout | detached checkout at a separate exact path; reset and clean target only that path | snapshot/hash the shared checkout before and after mutation probes |
| Probe sees the exact committed base plus its owner's current files | create at the exact ref, then copy only an explicit owned-file overlay | fixture changes an owned file, confirms it appears in the probe, and confirms unrelated dirty files do not |
| Repository symlinks remain symlinks | every checkout/reset command that materializes tracked files carries `-c core.symlinks=true` | assert link type and target after add, reset, serial reuse, and recovery |
| Concurrent probes do not share mutable files | one path and lease per active owner; distinct owners get distinct paths | barrier-controlled concurrent-owner test |
| Serial probes do not multiply directories | one lazy path reused for the owner's batch and reset between operations | record path identity and allocation count over N operations |
| Catchable failures leave no managed residue | one owner context handles success, exception, command failure, `SIGINT`, and `SIGTERM` | subprocess tests inspect Git registry and exact root after exit |
| Crashes are recoverable without broad deletion | next invocation classifies only exact registered managed worktrees with valid typed lock reasons | simulated `SIGKILL`, live/PID-reuse/unprovable/foreign fixtures |
| Owners do not duplicate Git objects | all linked worktrees resolve the source repository's one canonical common directory | audit requires one unique common directory and zero private `.git/objects` under managed roots |

The saving is structural: separate checkouts still consume space for tracked files modified or not
shared by the filesystem, but the repository object database is no longer copied per owner. In the
planning fixture, three owner roots measured 36,876 KiB as worktrees versus 74,124 KiB as
`--no-hardlinks` clones. Treat that percentage as evidence, not a universal threshold; the audit's
portable gates are one common object store, zero private object stores, bounded paths, and zero
post-teardown residue.

## Triage and recurrence

Both new findings are critical and become implementation work. No rejection is proposed.

The still-open predecessor
`docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01` remains a source
because its isolation, ownership, teardown, recovery, and legacy-data boundaries are correct. This
guide supersedes only its planned clone mechanism, not the finding.

The subject has two prior cycles:

1. Commit `2b0f759c` introduced per-agent local clones after concurrent mutation of a shared tree
   produced false measurements. That cycle fixed checkout isolation but did not own resource
   lifecycle.
2. The 09:34 source report and guide identified lifecycle amplification, but the guide was not
   implemented and incorrectly retained clone duplication after treating inherited
   `core.symlinks=false` as a worktree limitation.

There are two, not three, prior cycles, and only the second emitted a fresh lifecycle finding. The
subject-recurrence stop gate is not reached. This correction must nevertheless close the full class
in one delivery attempt: functional isolation, bounded ownership, crash recovery, and bloat
observability are one contract.

## Baseline evidence

- HEAD is exactly `4e0787942db085d7a2d719a88c2f5b3244dfdd2f`; that commit contains the 09:34
  report and clone-based guide but no committed implementation report newer than the guide.
- `git clone -h` defines `--no-hardlinks` as “always copy”. N clone owners therefore have N common
  directories and N object databases.
- Git 2.50.1 exposes detached creation, `--lock --reason`, porcelain registry listing, exact
  unlock/remove operations, and canonical common-directory identity.
- In a disposable repository, plain worktree checkout inherited `core.symlinks=false` and broke a
  tracked link; per-command `-c core.symlinks=true` made both checkout and `reset --hard` correct.
- In the three-owner 12 MiB fixture, worktrees had one common directory, no private object stores,
  correct links, and 36,876 KiB under owner roots. `--no-hardlinks` clones had three common
  directories, three object stores, and 74,124 KiB.
- The four expected-effect tests named by the correction report do not exist at the committed
  baseline. There is no committed bloat-audit command.
- The planning worktree contains unrelated in-progress edits in files this guide will eventually
  touch. They remain foreign. Delivery starts only from an attributed, non-conflicting exact base.

### IMPL-01: Replace clone ownership with a managed detached worktree

**Source:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01`; carries `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — probe workspace owner
**Reasoning tier:** high

#### Context

The lifecycle owner needs an isolated mutable checkout, not an independent object database. Git
already owns linked-worktree registration and lock state. Reusing those primitives removes the
largest duplicated data structure and avoids inventing a parallel registry, while a typed lock
reason supplies the minimum ephemeral lease needed for conservative crash recovery.

#### What to do

1. Implement the shared owner in `references/scratch_workspace.py` with Python's standard library.
   Remove the managed full-clone route; do not retain clone and worktree as two competing state
   machines.
2. Resolve and pin before allocation:
   - canonical source worktree and Git common directory;
   - exact commit SHA under test;
   - canonical versioned managed-root prefix inside the platform temp root;
   - an explicit owner identity for worker, integrator, or verifier.
3. Create lazily with the equivalent of:
   `git -c core.symlinks=true -C <source> worktree add --detach --lock --reason <lease> <path> <sha>`.
   Do not change repository-local or global `core.symlinks` config. The lock reason is compact,
   single-line, versioned, typed data containing at least toolkit kind, schema version, canonical
   repository identity, owner, PID, process-start identity, nonce, and base SHA. It is the lease,
   not a second marker file or registry.
4. Bound one live path to one owner and reuse it across that owner's serial operations. Before each
   operation, restore only the managed worktree with per-command
   `git -c core.symlinks=true reset --hard <sha>` and `git clean -ffdx`, then copy only the explicit
   owner file set into it. Reject an overlay that escapes the source root, crosses a symlink, names
   an unowned file, or would write outside the managed checkout.
5. Run child probes with the worktree as their directory. Their contract permits repository reads
   and working-file mutation only. Reject or structurally prevent child commands that mutate common
   Git config, refs, hooks, worktree administration, reflogs, or object maintenance; the wrapper is
   the sole caller of its enumerated worktree/reset/clean operations.
6. On success, setup failure after registration, command failure, exception, `SIGINT`, and
   `SIGTERM`, validate the exact path and lease, unlock it, and remove that exact registered
   worktree. Never call broad recursive temp cleanup or broad `git worktree prune` as a substitute
   for identifying one owned record.
7. At the start of a later managed invocation, derive recovery candidates only from
   `git worktree list --porcelain -z` records whose canonical path is below the exact managed prefix
   and whose lock reason parses as this toolkit's valid schema for the same repository. Reclaim only
   when PID plus process-start identity proves the recorded process is dead. Fail closed for live,
   PID-reused, unprovable, malformed, unlocked, path-mismatched, symlinked, missing, or foreign
   records.
8. Add behavioral tests in `tests/test_scratch_workspace_contract.py` using disposable repositories
   and controlled subprocesses. Test behavior and Git/filesystem state, not instruction phrases.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- Dependencies: Python standard library and installed Git only
- Migration: one mechanism; delete obsolete managed-clone code only when it is attributed to the
  implementation base, never by absorbing current foreign WIP

#### Definition of Done

- [ ] `test_worktree_preserves_functional_probe_contract` passes: exact ref, explicit overlay, serial reset, tracked symlink preservation, and byte-stable shared checkout.
- [ ] `test_worktree_recovery_preserves_foreign_temp_data` passes: one dead owned worktree is reclaimed while live, PID-reused, unprovable, malformed, unlocked, unregistered, symlink/path-escape, legacy `tmp.*/probe`, and `claude-501` fixtures remain byte-identical.
- [ ] N serial operations for one owner create exactly one stable path; N simultaneous owners create N distinct paths and never share working files.
- [ ] No-probe execution allocates nothing.
- [ ] Success, setup failure after registration, child nonzero exit, exception, `SIGINT`, and `SIGTERM` leave zero registered or on-disk worktree owned by the finished process.
- [ ] A simulated `SIGKILL` leaves one auditable stale record; the next managed invocation reclaims exactly that record and no other path.
- [ ] Every checkout/reset materialization explicitly applies `core.symlinks=true`; source, global, and repository config remain byte-identical.
- [ ] No active managed path contains a private `.git/objects`; every active path resolves the source's canonical common directory.
- [ ] No daemon, durable marker registry, sidecar receipt, extra Git ref, broad prune, or second state store is introduced.

#### Edge cases

- Source or managed paths contain spaces and non-ASCII characters.
- An owner requests an unborn, moving, or abbreviated ref: require the already resolved full commit
  SHA and fail before allocation.
- Worktree creation registers metadata but checkout fails.
- A process dies after unlocking but before exact removal: audit flags the record/path and recovery
  fails closed unless ownership is still provable.
- PID reuse, unavailable process-start evidence, malformed lock reason, wrong repository identity,
  and duplicate owner records.
- An unrelated process replaces the worktree or an overlay component with a symlink.
- The registered path is missing: report it as divergence; do not broaden cleanup to prune foreign
  Git metadata.

#### Test scenarios

- **Unit:** lease serialization/parsing, repository identity, containment, path-type validation,
  live/dead/unprovable classification, overlay validation, and audit invariants.
- **Integration:** exact-ref add/reset/remove, symlink behavior, serial reuse, concurrent barriers,
  overlay copy, source immutability, every catchable exit, and simulated crash recovery.
- **Adversarial:** malformed or foreign worktree records, PID reuse, path replacement, missing paths,
  legacy temp fixtures, and prohibited Git-administration commands.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02, IMPL-03

### IMPL-02: Add a read-only workspace bloat audit

**Source:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-02`
**Severity/Priority:** critical
**Workstream:** A — probe workspace owner
**Reasoning tier:** high

#### Context

Cleanup cannot be accepted merely because a test process returned. Operators and CI need one
deterministic read that distinguishes valid active use, recoverable crash residue, ownership
ambiguity, duplicate object databases, and ordinary legacy temporary data. The read must derive
state from Git and the exact managed root and must never turn observation into deletion.

#### What to do

1. Add `audit` to `references/scratch_workspace.py`, with stable human output and `--json`. A
   representative invocation is:
   `python3 references/scratch_workspace.py audit --repo . --json`.
2. Derive rows from `git worktree list --porcelain -z`, canonicalize the source common directory,
   and select managed records only by exact prefix plus valid typed lock reason for that repository.
   Inspect the exact managed prefix only for registry/path divergence. Do not scan the platform temp
   root, bare `tmp.*`, legacy `probe`, or `claude-501` paths.
3. Report at least:
   - repository identity, exact source common directory, audit schema version, and timestamp;
   - managed registered count and exact path count;
   - one row per owner/path with base SHA and `live`, `stale`, or `unprovable` lease state;
   - duplicate-owner and registry/path-divergence findings;
   - unique common-directory count across managed worktrees;
   - count and paths of private `.git/objects` beneath managed worktrees;
   - best-effort logical and allocated bytes per managed path and totals, labelled with the
     measurement method and filesystem caveat.
4. Define exit status independently from byte magnitude:
   - zero when all managed records are valid live owners or the fully clean state and all structural
     invariants hold;
   - nonzero for stale or unprovable residue, duplicate owners, divergence, more than one common
     directory, any private object store, invalid lease/path, or measurement failure that prevents a
     claimed invariant.
   Audit mode never unlocks, removes, repairs, prunes, or writes.
5. Add a deterministic `--assert-clean` mode or equivalent CI gate that requires zero managed
   registrations, zero managed paths, zero managed bytes, zero private object stores, and no
   divergence after the tested owner lifecycle completes.
6. Build the bloat regression around structural fixtures, not a universal percentage:
   - one owner, N serial operations: one stable path and one common directory during the batch;
   - N concurrent owners: N paths but one common directory and zero private object stores;
   - teardown: zero managed registry rows, paths, and bytes;
   - simulated `SIGKILL`: one stale row and nonzero audit; next invocation reclaims exactly one;
   - reference fixture: N `clone --local --no-hardlinks` repositories expose N independent common
     directories/object stores, while N worktrees expose one;
   - all legacy and unregistered fixtures remain unchanged.
7. Record the human and JSON audit output before recovery, after recovery, and after clean teardown
   in the implementation report. Byte counts are diagnostic; structural invariants determine pass.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New dependencies: none
- State: derived in memory and printed only; no persisted audit registry

#### Definition of Done

- [ ] `test_bloat_audit_proves_one_common_object_store_and_zero_residue` passes for serial, concurrent, and teardown phases.
- [ ] `test_bloat_audit_detects_crash_residue_without_deleting_it` passes and proves audit mode is byte-for-byte read-only.
- [ ] Human and JSON output expose every required count, row, classification, measurement method, and invariant violation.
- [ ] N linked worktrees resolve one common directory and contain zero private `.git/objects`; the clone control resolves N common directories and N private object stores.
- [ ] Clean teardown satisfies `--assert-clean` with zero managed registrations, paths, and bytes.
- [ ] Simulated crash makes the audit nonzero before recovery and clean after the next invocation reclaims the exact dead owned worktree.
- [ ] Legacy `tmp.*/probe`, `claude-501`, unregistered directories, live worktrees, and malformed or unprovable records are not modified by audit or automatic cleanup.
- [ ] Tests do not assert an arbitrary byte-saving percentage; they assert topology and residue, while retaining byte values as diagnostics.

#### Edge cases

- Sparse files, APFS clone-on-write, hardlinks, compression, and filesystems that cannot expose
  allocated bytes: report what is measurable and do not infer physical reclaim from logical size.
- A managed worktree disappears during audit: return nonzero divergence rather than retrying with a
  wider scan.
- Audit runs while owners start or stop: take one registry snapshot, label the observation, and fail
  closed if a row cannot be reconciled.
- A `.git` file is malformed or points outside the expected common directory.
- Multiple repositories use the same versioned platform-temp parent: repository identity and exact
  prefix keep their records separate.

#### Test scenarios

- **Unit:** JSON schema, exit-status matrix, allocated/logical byte fallback, common-directory
  uniqueness, object-store discovery, and divergence reporting.
- **Integration:** serial and parallel owners, catchable cleanup, crash residue/recovery, clone
  reference fixture, clean assertion, and read-only audit snapshots.
- **Mutation:** remove unique-common-directory, private-object-store, stale-residue, and divergence
  checks independently; each mutation must redden its named contract test.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: IMPL-03

### IMPL-03: Adopt the worktree owner across active probe workflows

**Source:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01`, `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-02`; carries `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — probe workspace owner
**Reasoning tier:** high

#### Context

A correct helper does not change behavior while active instructions still allocate clones or allow
ad hoc cleanup. Worker self-checks, serial integration, and independent verification need the same
owner with distinct leases. Documentation must state the narrower worktree boundary accurately:
working files are isolated; common Git administration is shared and therefore not a child-probe
mutation surface.

#### What to do

1. Update `start-impl/SKILL.md` so each worker owns at most one lazy managed worktree across its
   assigned cards, copies only its declared files before a scratch probe, and reports owner/audit
   outcomes without presenting self-check numbers as independent verification evidence.
2. Update `impl-verify/SKILL.md` so one verifier owns one worktree for its serialized probe batch at
   the exact commit under test, resets it between probes, and releases it after success or failure.
3. Update `references/review-lifecycle.md` to require the managed worktree route for mutation probes:
   isolated checkout, exact SHA, per-command symlink configuration, explicit overlays, no child Git
   administration writes, one owner/path, serial reuse, derived audit, conservative recovery, and no
   broad cleanup. Remove the blanket worktree rejection from active instructions.
4. Update `CLAUDE.md` with the concise canonical contract and pointer to the shared reference/helper.
   Do not duplicate implementation detail across skills.
5. Replace phrase-only checks in `tests/test_runtime_execution_contract.py` with active-instruction
   contracts for helper invocation, owner boundaries, reuse, exact-ref behavior, independent-owner
   separation, audit/clean assertion, legacy preservation, and prohibition of the clone command.
6. Sweep active `SKILL.md`, `CLAUDE.md`, and `references/` files for anonymous or managed full-clone
   probe routes. Route each current callsite through this single owner. Historical reports and guides
   remain untouched.
7. Run focused mutation probes against the worktree invocation, `core.symlinks=true`, owner reuse,
   teardown, stale classification, unique common directory, and private-object-store checks. Record
   the exact reddened set in the implementation report.

#### Scope

- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `CLAUDE.md`, `tests/test_runtime_execution_contract.py`
- Uses: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- Historical lifecycle artifacts: read-only

#### Definition of Done

- [ ] No active skill, `CLAUDE.md`, or shared reference instructs a probe owner to create an anonymous or managed full clone.
- [ ] Worker, integrator, and verifier use distinct explicit owner identities; each reuses one path serially and cleans it after its batch.
- [ ] Active instructions distinguish isolated working files from shared Git administration and prohibit child mutation of the latter.
- [ ] Runtime contracts fail if helper invocation, exact SHA, owner assignment, serial reuse, symlink configuration, cleanup, recovery, bloat audit, or legacy-data boundary is removed.
- [ ] `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` is part of the integration and independent-verification closeout.
- [ ] Source and shared worktrees remain untouched; all foreign changes and legacy temp data are preserved.
- [ ] Full repository quality gates pass, including `finding_guard.py` and payload budgets.

#### Edge cases

- A card needs no mutation probe: allocate nothing.
- A worker has uncommitted owned files: copy only those explicit paths after reset; never import the
  whole dirty source tree.
- The integrator and verifier run the same probe sequentially: they are separate owners and never
  share a live path.
- An active instruction example or test fixture mentions historical `git clone`: distinguish a
  control fixture from an executable probe route; immutable reports are excluded from the active
  sweep.
- Foreign WIP overlaps a scoped file at delivery start: stop that file's implementation until its
  owner commits, moves, or explicitly hands it off; do not stash or overwrite it.

#### Test scenarios

- **Contract:** all three roles resolve the same helper but distinct owner boundaries; legacy clone
  commands are absent from active instructions.
- **Integration:** worker overlay, integrator batch, verifier batch, audit closeout, and no-probe
  path.
- **Adversarial:** remove each half of the contract and confirm the corresponding behavioral or
  runtime-contract test reddens.

#### Dependencies

- Blocked by: IMPL-01, IMPL-02
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Git-native managed probe worktree | IMPL-01 | `references/scratch_workspace.py` | worker scratch probes, serial integration, independent verification |
| Derived probe-workspace bloat audit | IMPL-02 | `references/scratch_workspace.py audit` | integration closeout, independent verification, operator diagnostics |

Both patterns derive authority from Git's existing worktree registry. Neither is a review lifecycle,
daemon, durable registry, cleanup service, or second source of state.

## Execution plan

Resolve runtime and workspace mode at delivery time per `references/runtime-execution.md`. All three
cards share one implementation and overlapping contract files, so they form one sequential `high`
workstream. Parallel implementation would create conflicting ownership of the lifecycle state
machine and its tests. The current planning worktree's foreign changes are a hard preflight boundary,
not material to copy into the implementation.

### Guide execution wave 1 — `high` (sequential workstream)

- **Agent 1 — Workstream A: probe workspace owner** — IMPL-01, IMPL-02, IMPL-03 — files:
  `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`,
  `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `CLAUDE.md`,
  `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: high

Order inside the workstream:

1. Establish exact clean/attributed base and foreign-change boundary.
2. Implement and green IMPL-01 functional/lifecycle tests.
3. Implement and green IMPL-02 audit/topology tests.
4. Adopt the mechanism under IMPL-03 and green runtime contracts.
5. Run mutation probes only in the new managed worktree.

### Guide execution wave 2 — Integration (sequential)

1. Run all four expected-effect tests by exact name.
2. Run the serial-owner, concurrent-owner, catchable-exit, and simulated-crash matrices.
3. Capture `audit --json` while live, after simulated crash, after recovery, and after clean teardown.
4. Confirm the clone control has N object stores and the worktree path has one common store and zero
   private `.git/objects`; do not require a fixed byte percentage.
5. Confirm every legacy and foreign fixture is byte-identical.
6. Run all repository quality gates and focused mutation probes.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01, IMPL-02, IMPL-03 | L | high | card order inside Workstream A |
| 2 | 1 sequential | integration | M | high | wave 1 |

## Quality gates

Run from the exact implementation commit:

```bash
python3 -m unittest \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_proves_one_common_object_store_and_zero_residue \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_detects_crash_residue_without_deleting_it
python3 references/scratch_workspace.py audit --repo . --assert-clean --json
python3 -m coverage run --branch -m unittest discover -s tests -t .
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
```

Then run the `design-prototype/tools` npm gates from `AGENTS.md`. Node.js 22 must be on `PATH` for
comparable native coverage. Run `./install.sh` after skill changes. Stage and commit only attributed
implementation files and the new implementation report; preserve all foreign changes.

## Handoff

- Source: `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md; previous attempt docs/impl-guides/operator-findings-20260814-0934-probe-workspace-lifecycle-impl-guide-20260814-0934.md`
- Scope: `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01`, `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-02`, `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01`
- State: `planned`
- Evidence: `uncommitted on 4e07879; Git 2.50.1 symlink/reset proof; three-owner fixture: worktrees 36,876 KiB with one common object store, clones 74,124 KiB with three object stores; predecessor guide unexecuted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
