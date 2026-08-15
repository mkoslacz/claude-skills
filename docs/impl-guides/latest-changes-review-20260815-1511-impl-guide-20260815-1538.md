# Implementation guide — bounded parallel managed probes for production repositories

**Toolkit version:** 8.1.0
**Generated:** 2026-08-15 15:38:50 +0200
**Source:** `docs/audits/latest-changes-review-20260815-1511.md`
**Severity filter:** `low` — all three findings, `LCR-01` through `LCR-03`, are in scope.
**Planning baseline:** committed `fd064112ac3fe7d2cb9e8d0610b88dc1f4f6feda`. Preserve
foreign changes; do not stage, reset, stash, or absorb them.

## Objective

Make the already sound linked-worktree primitive the only executable probe route used by active
delivery skills, and add a fail-before-allocation disk-capacity contract that still permits truly
parallel owners. Remove the final pre-approved clone route. The target is unattended use against
foreign production repositories on macOS; Linux and Windows portability are deliberately excluded.

This work must preserve the properties that fixed the original bloat problem: one shared Git object
store, lazy checkout allocation, child temp/cache/build output contained inside the disposable
checkout, exact typed leases, and deterministic exact cleanup. It must not reintroduce a full-clone
fallback or replace bounded ownership with a temp-directory sweeper.

## Finding disposition

| Source finding | Severity | Disposition | Cards | Rationale |
|---|---|---|---|---|
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-01` | critical | planned | IMPL-01, IMPL-02 | The safe primitive exists, but active delivery instructions do not mechanically route probes through it. |
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-02` | medium | planned | IMPL-01 | Checkout allocation is unbounded and relocation can hide an old exact prefix from the current audit. |
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-03` | low | planned | IMPL-03 | The retired local-clone route remains pre-approved. |

No source finding is rejected, deferred, or already landed.

## Subject recurrence gate and prior-attempt lessons

The managed-probe lifecycle has already consumed four implementation-to-fresh-verification rounds,
plus guide and outcome sessions. The known lower bound is eleven sessions before delegated-agent
turns and older clone experiments are counted:

1. The initial managed-worktree implementation report at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1734.md`
   established the owner/audit route. Fresh verification at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
   found a same-owner race, over-permissive recovery, an indirect shared-Git configuration write,
   and acceptance of a tag-object SHA.
2. The repair report at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1859.md`
   closed those defects. Fresh verification at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md`
   found that `ScratchWorkspace.run()` blocked legitimate
   read-only Git on Darwin.
3. The repair report at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-2058.md`
   fixed the Darwin child-Git route. Fresh verification at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md`
   found that Finder metadata could make Git
   unregister a worktree while leaving its physical path, producing audit divergence.
4. The selective repair guide at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md`,
   its implementation report at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-impl-report-20260814-2335.md`,
   and fresh verification at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222-verify-report-20260815-0044.md`
   added exact clean/revalidate/remove semantics and verified a
   zero-residue owned closeout while preserving foreign paths.

An even earlier local-clone route and its discarded clone-based predecessor guide are negative
design evidence: checkout isolation must never regain a private object store. The normal recurrence
gate is reached. On 2026-08-15 the operator explicitly authorized another narrowly bounded round,
provided this guide incorporates those failed attempts, prevents renewed disk bloat, and preserves
parallel-agent execution. That waiver applies only to the three exact source findings above; a new
subject, broader scope, or another recurrence requires a new operator decision.

The binding consequences are:

- same-owner admission is serialized and refused, while distinct owners remain concurrently live;
- recovery remains exact, typed, and conservative—never name-based or scan-based;
- safe Darwin read-only child Git remains supported, while shared Git administration remains denied;
- exact cleanup and post-remove physical-path validation remain unchanged;
- no clone, private object store, extra ref, marker, daemon, registry, receipt, or second state store
  may be introduced.

## Binding managed-probe interface and safety contract

Both implementation workstreams must target this one interface; changing it is an integration
decision, not an agent-local choice:

```text
python3 <resolved-toolkit>/references/scratch_workspace.py run-probes \
  --repo <target-repository> \
  --ref <exact-40-character-commit-sha> \
  --owner <worker|integrator|verifier>:<identity> \
  --spec <source-relative-spec-path> [--spec <path> ...] \
  [--overlay <source-relative-path> ...] \
  --max-live-owners <positive-integer> \
  --max-managed-bytes <positive-integer> \
  --min-free-bytes <positive-integer> \
  --json
```

The implementation may add test-only dependency injection, but the production grammar above is
fixed. Its semantics are also fixed:

1. **Toolkit/target separation.** The entry point resolves `tools/probe_runner.py` from the real
   path of its own installed toolkit, not from the target repository or caller's current working
   directory. `--repo` names the foreign target. Every `--spec` and `--overlay` is a validated
   target-repository-relative path copied through the existing explicit overlay boundary.
2. **One executable boundary.** Each spec is invoked as an argv-only Python child running
   `probe_runner.py`, and that child is launched only by `ScratchWorkspace.run()`. Callers do not
   own a subprocess, shell, `operation()` context, or direct `probe_runner.py` command. Repeated
   specs for one owner reuse one lazily allocated worktree serially.
3. **Capacity admission before bytes.** All recovery, live-owner counting, conservative checkout
   estimation, managed-byte accounting, and free-space checks occur under the existing
   `_registry_transaction` immediately before root creation and `git worktree add`. Refusal creates
   no managed root, path, registration, lease, or checkout bytes. The transaction covers only the
   short admission/allocation mutation; it is released before probe execution.
4. **Explicit three-part budget.** Admission requires all three positive limits. It refuses if the
   next owner would exceed the live-owner cap, aggregate managed-checkout budget, or free-space
   reserve. The JSON result records the requested limits, conservative estimate, pre/post observed
   bytes, live owners, free bytes, method, and refusal reason. There is no universal percentage or
   silently chosen repository-independent threshold.
5. **Conservative estimation.** The estimator accounts for the materialized tracked tree at the
   pinned SHA, filesystem allocation overhead, and declared LFS object sizes. It fails closed before
   allocation when submodules, checkout filters, missing LFS size declarations, measurement errors,
   or another repository feature prevents a safe estimate. Tests inject estimates and filesystem
   capacity; they do not manufacture giant repositories or multi-gigabyte files.
6. **Parallel ownership.** At least two distinct role-qualified owners can be admitted and execute
   concurrently when the explicit budget permits. A duplicate owner is refused. A third distinct
   owner is refused before allocation when an injected two-owner cap is reached. One owner's
   probe/cleanup must never be serialized behind another owner's probe execution.
7. **Two closeout scopes.** Every wrapper invocation proves its exact lease, registration, and
   deterministic owner path are gone after close; it tolerates other valid live owners. The
   integrator runs global `audit --assert-clean --json` only after all parallel owners have joined,
   and the fresh verifier repeats it after its exclusive batch. A per-worker global-zero assertion
   is forbidden because it would misclassify another legitimate parallel owner as residue.
8. **Registry-driven relocation.** Repository relocation is handled only from exact typed leases
   surfaced by the current repository's own Git worktree registry. A stale lease under a prior
   digest prefix may be reclaimed only when its typed reason, deterministic owner path, base SHA,
   dead process identity, and old prefix agree. Audit exposes such rows before recovery. No platform
   temp scan is added, and unregistered, malformed, ambiguous, live, or foreign siblings remain
   untouched.
9. **Contained growth and cleanup.** Existing child HOME/TMP/cache routing, Darwin sandbox, Git
   administration denial, catchable-signal cleanup, exact clean/revalidate/unlock/remove sequence,
   and post-remove absence check remain mandatory. `SIGKILL` leaves an auditable exact lease for a
   later conservative recovery; it never triggers a global sweeper.
10. **macOS scope.** `/usr/bin/sandbox-exec` and the Xcode-selected Git toolchain are accepted
    production dependencies. Do not add Linux/Windows fallback behavior or spend this round on
    portability.

### IMPL-01: Add the managed probe entry point and bounded concurrent admission

**Source:** `docs/audits/latest-changes-review-20260815-1511.md#LCR-01`,
`docs/audits/latest-changes-review-20260815-1511.md#LCR-02`
**Severity/Priority:** critical
**Workstream:** A — executable boundary, disk admission, and exact lifecycle
**Reasoning tier:** high

#### Context

`ScratchWorkspace` already supplies lazy linked-worktree allocation, a native Darwin write
boundary, exact typed recovery, and deterministic cleanup. The CLI exposes only `audit`, so active
skills still rely on an ad-hoc direct runner. Allocation also happens before any capacity decision,
and the current path-derived audit cannot see an exact typed row after its repository moves.

#### What to do

1. Add the fixed `run-probes` grammar and JSON evidence to
   `references/scratch_workspace.py`. Resolve the helper path from the toolkit module itself and
   run each target-relative spec through `ScratchWorkspace.run()` with explicit overlays.
2. Add an injectable, conservative capacity policy and apply it inside the existing registry
   transaction before creating the managed root or calling `git worktree add`. Use Git registry
   rows and exact path measurements as the only live authority; do not persist a quota database.
3. Preserve short allocation serialization but release the registry transaction before the child
   runs. Keep repeated specs serial within one owner and permit different owners to execute at the
   same time.
4. Add exact owner-local closeout evidence that ignores unrelated valid live owners. Keep the
   existing global audit semantics unchanged for the post-join integrator/verifier gate.
5. Extend registry-driven audit/recovery just enough to recognize one exact prior-digest typed lease
   after source relocation. Prove every matching component and stale process identity before exact
   cleanup; preserve all ambiguity.
6. Keep `tools/probe_runner.py` unchanged unless an executable compatibility defect is proven by a
   focused failing test. It remains a child implementation detail, not a public route.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New file: `tests/test_managed_probe_entrypoint_contract.py` (or one equivalently focused test
  module owned solely by this workstream)
- Conditional file: `tools/probe_runner.py` only after a concrete compatibility failure is recorded
- Dependencies: none

#### Definition of Done

- [ ] The fixed CLI works from outside the toolkit and against a disposable foreign repository
  that contains no toolkit files; it resolves the installed helper path and pins an exact commit.
- [ ] A probe can mutate only its managed checkout. Source status, tracked/untracked bytes, local and
  shared Git config, refs, index, and Git administration remain unchanged; global audit is clean
  after every owner joins.
- [ ] No probe route allocates a private object store or clone. The checkout shares the source
  common object directory, and no extra ref or durable non-Git lifecycle state is created.
- [ ] Capacity refusal occurs before managed-root creation and `git worktree add`, reports its
  estimate and inputs, and adds zero registrations, paths, logical bytes, or allocated bytes.
- [ ] Estimation covers tracked materialization and declared LFS sizes or fails closed. A fixture
  with an unprovable filter/submodule/LFS state refuses without allocation.
- [ ] Two distinct owners are simultaneously live and execute overlapping controlled probes when
  the injected budget permits; their exact owner-local closeouts succeed independently. A third
  owner under an injected two-owner limit refuses without changing the two live owners.
- [ ] Allocation transactions serialize the short registry mutation only. A barrier-based test
  proves one live probe does not block another distinct owner from starting/executing.
- [ ] A duplicate owner remains refused. Success, child/setup failure, exception, `SIGINT`, and
  `SIGTERM` leave the exact owner clean; `SIGKILL` leaves only recoverable typed evidence.
- [ ] Moving a disposable repository allows audit and later recovery of its one exact stale
  prior-digest lease without scanning temp roots. An unregistered sibling, malformed row, live row,
  and foreign data remain byte-identical.
- [ ] Existing Darwin read-only child Git, host-metadata teardown, orphan-path detection, and
  no-shared-Git-write tests stay green.

#### Edge cases

- The source repository moves while a valid owner is still live: preserve the live row and fail
  closed; never infer permission from an old prefix alone.
- Capacity can change between estimation and checkout materialization due to external processes:
  use the explicit reserve, validate the resulting checkout against the admitted budget, and close
  exactly on overrun. Do not claim a universal hard quota for arbitrary child output.
- No specs are supplied or validation fails: remain lazy and allocate zero bytes.
- One spec fails in a multi-spec owner batch: close the exact owner, retain its result evidence, and
  do not run later specs.
- Filesystem allocation metadata is unavailable: refuse admission rather than substitute an
  optimistic logical-size assumption.

#### Test scenarios

- **Unit:** injected estimator/free-space/live-owner states cover each allow/refuse boundary and
  prove refusal precedes root creation.
- **Concurrency:** two distinct owners rendezvous inside concurrently running children; the second
  starts before the first exits, while a third is refused under the exact cap.
- **Foreign repository:** invoke the toolkit CLI from another current directory against a target
  repo without toolkit files; compare source status/config/refs and final audit.
- **Relocation:** create one stale exact lease, move the source repository, rediscover it solely via
  the moved repo's Git registry, recover it, and preserve hostile/unregistered controls.
- **Mutation:** bypassing `run()`, moving admission after `worktree add`, weakening the estimate,
  globally asserting clean inside one worker, or accepting the third owner must redden a focused
  test; a comment-only control remains green.

#### Dependencies

- Blocked by: none
- Blocks: integration wave and fresh verification
- Parallel contract consumer: IMPL-02 (fixed interface above; no shared files)

### IMPL-02: Route active worker, integrator, and verifier instructions through `run-probes`

**Source:** `docs/audits/latest-changes-review-20260815-1511.md#LCR-01`
**Severity/Priority:** critical
**Workstream:** B — active delivery route and static contracts
**Reasoning tier:** high

#### Context

`start-impl` currently contains an executable direct `python3 tools/probe_runner.py --spec ...`
route and describes caller-owned `operation(...)`. That path does not mechanically reach the safe
child boundary. `impl-verify` and the shared lifecycle procedure must use the same fixed interface,
including owner-local closeout during a parallel wave and global-zero evidence only after join.

#### What to do

1. Replace every active worker/integrator/verifier executable probe instruction and template with
   the exact `run-probes` interface from this guide. Historical reports and guides remain immutable.
2. Explain toolkit-path resolution, exact target SHA, target-relative spec/overlay paths, unique
   role-qualified owner identities, serial reuse within an owner, and distinct-owner parallelism.
3. Require each owner to retain JSON admission/result/owner-closeout evidence. Require the
   integrator to wait for all owners before global `audit --assert-clean --json`; require the fresh
   verifier to repeat the exclusive global gate.
4. Require implementation reports to record limits, conservative estimate/method, observed
   pre/post bytes, live owner count, refusal if exercised, and the final global audit. Do not encode
   a universal percentage or promise zero bytes while another valid owner is live.
5. Extend static/runtime contracts so active skill text cannot regain direct executable
   `probe_runner.py`, caller-owned `operation()`, a clone route, or per-worker global-zero logic.

#### Scope

- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`,
  `tests/test_runtime_execution_contract.py`
- Conditional file: `tests/fixtures/skill-behaviour/context-budget.json` only if the canonical
  mandatory-path remeasurement requires it
- New files: none
- Dependencies: fixed interface in this guide; no code dependency on an unfinished IMPL-01 branch

#### Definition of Done

- [ ] Active skill/reference instructions contain no executable direct `probe_runner.py --spec`
  route and no caller-owned `ScratchWorkspace.operation()` subprocess path.
- [ ] Worker, integrator, and verifier examples use the fixed toolkit-resolved CLI grammar and
  state that it is the sole generic mutation-probe entry point.
- [ ] Each parallel agent has a unique role-qualified owner and owner-local closeout. Instructions
  preserve other valid owners and place global `audit --assert-clean` only after the join.
- [ ] Reports capture the exact capacity inputs, conservative estimate/method, owner concurrency,
  observed bytes, source-integrity proof, and final global audit.
- [ ] Runtime/static tests fail if direct runner execution, operation bypass, same-owner reuse across
  agents, per-worker global zero, or missing post-join audit is reintroduced.
- [ ] Installed-skill path resolution is explicit and does not assume the target production repo
  contains this toolkit's `tools/` or `references/` directories.
- [ ] Existing runtime-neutral reasoning/capability language, attribution rules, and lifecycle
  report schemas remain intact.

#### Edge cases

- A worker finishes while another worker is still probing: record exact owner cleanliness, not a
  false global residue failure.
- An agent is interrupted: the integrator must join/observe its terminal state before the global
  audit and may recover only an exact stale typed lease.
- Capacity admission refuses an agent: report the refusal as evidence and replan concurrency or
  limits explicitly; never fall back to source execution or cloning.
- Documentation changes may affect context budgets: remeasure the canonical fixture with its
  existing rationale rather than weakening ceilings.

#### Test scenarios

- **Static contract:** scan active skills/references for exactly one managed entrypoint and reject
  executable direct-runner, clone, or operation-bypass forms.
- **Parallel lifecycle contract:** owner-local closeout precedes join; global clean follows join.
- **Foreign layout contract:** examples resolve the toolkit independently of target cwd/layout.
- **Mutation:** deleting capacity evidence, unique-owner wording, or the post-join global audit must
  redden a focused test.

#### Dependencies

- Blocked by: none; implement against the binding interface in this guide
- Blocks: integration wave and fresh verification
- Parallel producer: IMPL-01 (disjoint files)

### IMPL-03: Remove the retired local-clone approval boundary

**Source:** `docs/audits/latest-changes-review-20260815-1511.md#LCR-03`
**Severity/Priority:** low
**Workstream:** C — executable permission hygiene
**Reasoning tier:** economy

#### Context

The managed design rejects clone fallbacks, but `.claude/settings.json` still pre-approves
`Bash(git clone --local*)`. Removing it closes the easiest route back to per-agent object-store
duplication.

#### What to do

1. Remove only the retired `Bash(git clone --local*)` permission entry.
2. Extend the lightweight contract to inspect agent permission files and fail if an executable local
   clone approval returns. Keep the existing baseline allowlist unchanged; it already has no clone
   entry.

#### Scope

- Files: `.claude/settings.json`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `rg -c '"Bash\\(git clone --local\\*\\)"' .claude/settings.json` returns zero matches.
- [ ] A focused test rejects executable local-clone approvals in agent permission files.
- [ ] No unrelated permission is added, removed, or broadened.
- [ ] Active no-clone and no-private-object-store contracts remain green.

#### Edge cases

- Textual historical evidence may mention `git clone --local`; the contract targets executable
  active permission/route surfaces, not immutable reports.
- Do not replace the removed approval with a differently spelled clone command or wrapper.

#### Test scenarios

- **Contract:** current permissions pass; injecting the retired entry into the fixture reddens the
  test; a historical prose mention does not.

#### Dependencies

- Blocked by: none
- Blocks: integration wave and fresh verification

## New reusable patterns

### Managed probe execution boundary

IMPL-01 creates the only production CLI and its mechanical safety/capacity behavior. IMPL-02 is a
parallel consumer of that already fixed interface. Future callers invoke it; they do not copy its
subprocess logic or expose `probe_runner.py` as another route.

### Owner-local versus wave-global closeout

An owner can prove only its own lease/path absent while peers are legitimately live. Global zero is
a wave property measured by the integrator after all owners join, then independently by the fresh
verifier. This distinction is what makes safety evidence compatible with real parallelism.

## Execution plan

Runtime/workspace mode: shared source directory with strict, disjoint file ownership. Agents must
report the exact commit they started from. They may not stage or commit another workstream's paths.

### Guide execution wave 1 — economy (parallel-safe independent cleanup)

- **Agent 1 — Workstream C** — IMPL-03 — files: `.claude/settings.json`,
  `tests/test_lightweight_contract.py` — complexity: S — reasoning: economy.

This card may finish before or during wave 2. Its files do not overlap either high-reasoning stream.

### Guide execution wave 2 — high (two concurrent owners)

- **Agent 2 — Workstream A** — IMPL-01 — files: `references/scratch_workspace.py`,
  `tests/test_scratch_workspace_contract.py`,
  `tests/test_managed_probe_entrypoint_contract.py`; `tools/probe_runner.py` only under the card's
  conditional gate — complexity: L — reasoning: high.
- **Agent 3 — Workstream B** — IMPL-02 — files: `start-impl/SKILL.md`,
  `impl-verify/SKILL.md`, `references/review-lifecycle.md`,
  `tests/test_runtime_execution_contract.py`, and the conditional context-budget fixture —
  complexity: M — reasoning: high.

Agents 2 and 3 start from the same attributed base and work concurrently. The interface and
semantics in this guide are the integration contract, so they do not need to edit the same file or
wait for one another. If either concludes that the fixed grammar must change, both stop and return
the decision to the orchestrator instead of drifting independently.

### Guide execution wave 3 — integration (sequential orchestrator)

1. Join every agent and verify attributed file ownership before integrating.
2. Reconcile code and instruction behavior against the fixed grammar. Resolve discrepancies in the
   owning workstream, not through an undocumented adapter or second entrypoint.
3. Run focused contracts, then a live foreign-repository exercise with two distinct concurrent
   owners, exact owner-local closeouts, a third-owner capacity refusal, and post-join global clean.
4. Verify source status/config/refs unchanged, one common object store, no private clone/object
   store, and zero managed registrations/paths/bytes after the join.
5. Run every repository quality gate. Run `./install.sh` after skill changes. Update `CLAUDE.md`
   only if the landed reusable pattern is not already represented, and only from the orchestrator.
6. Produce one implementation report, run the lossless guard, stage only attributed files and the
   report, and commit. Do not push.

| Guide execution wave | Agents | Cards | Parallelism | Dependencies |
|---|---:|---|---|---|
| 1 | 1 | IMPL-03 | independent; may overlap wave 2 | none |
| 2 | 2 | IMPL-01, IMPL-02 | concurrent, disjoint files, fixed interface | guide contract |
| 3 | orchestrator | integration | sequential join and gates | waves 1–2 terminal |

First delivery-round attempt cost is `2 + N = 5` sessions for `N = 3` card agents: one start-impl
orchestrator, three agents, and one fresh verifier. Later selective repair costs must be recalculated
from the exact remaining cards before admission.

## Quality gates

Run focused contracts first, including the exact prior regression surface:

```bash
python3 -m unittest -v \
  tests.test_scratch_workspace_contract \
  tests.test_managed_probe_entrypoint_contract \
  tests.test_runtime_execution_contract \
  tests.test_lightweight_contract
python3 references/scratch_workspace.py run-probes --help
rg -n "ScratchWorkspace\\(" --glob '*.py' --glob '!tests/**' \
  --glob '!references/scratch_workspace.py' .
rg -n 'python3 tools/probe_runner.py --spec|Bash\\(git clone --local\\*\\)' \
  start-impl/SKILL.md impl-verify/SKILL.md references/review-lifecycle.md \
  .claude/settings.json
```

Then run all repository gates from the exact implementation commit:

```bash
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

Run the Node 22 install, normalized npm-audit, test, coverage, format, and lint gates in
`design-prototype/tools` exactly as `AGENTS.md` specifies. The implementation report must also retain
the foreign-repository two-owner/third-refusal JSON evidence and the final global clean audit.

## Handoff

- Source: `docs/audits/latest-changes-review-20260815-1511.md`
- Scope: `docs/audits/latest-changes-review-20260815-1511.md#{LCR-01,LCR-02,LCR-03}`
- State: planned
- Evidence: committed planning baseline `fd064112ac3fe7d2cb9e8d0610b88dc1f4f6feda`; four prior implementation/fresh-verification rounds incorporated; operator recurrence waiver recorded on 2026-08-15
- Next: `/start-impl docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`
