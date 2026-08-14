# Implementation guide — deterministic managed-worktree teardown

**Toolkit version:** 7.3.0
**Generated:** 2026-08-14 22:22:57 +0200
**Source:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md`
**Previous attempt:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
**Severity filter:** `low` — includes both critical verification findings, `IV-01` and `IV-02`.
**Planning baseline:** committed `61fd5c1ff29d71804a918eee240b6c7a387be56c`. Preserve any
foreign worktree changes; do not stage, reset, stash, or absorb them.

## Objective

Make a completed, exact registered managed worktree deterministically removable when macOS writes
untracked desktop metadata inside that owned checkout. Keep the audit's opposite boundary intact:
an unregistered direct child of the exact managed root is foreign data, remains byte-identical, and
makes `--assert-clean` fail. The lifecycle authority remains only Git's worktree registry and the
typed lock reason; this work adds neither a clone fallback nor a cleanup authority outside one
validated registered checkout.

## Triage and recurrence

Both critical findings become implementation work; no rejection is proposed.

The same lifecycle subject has already consumed three delivery cycles:

1. The first managed-worktree implementation produced the initial partial verification report at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`.
2. The first selective repair added conservative owner/recovery handling, but the fresh report at
   `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md` remained partial on child execution.
3. The second selective repair fixed the Darwin child-Git path, then the current fresh report
   emitted `IV-01` and `IV-02` for host-metadata teardown residue.

The normal recurrence stop gate is therefore reached. The operator explicitly directed this task to
repair and re-verify until it succeeds; that is the authorization to continue with this narrowly
bounded fourth cycle. It does not authorize deleting foreign data or broadening the lifecycle.

## Baseline evidence

- The source report's real macOS exercise observed two distinct locations: an untracked
  `.DS_Store` inside an exact registered worktree made Git's exact removal nonempty, while a direct
  child at the per-repository root correctly appeared as `unregistered-path` in the read-only audit.
- `ScratchWorkspace.prepare()` already uses exact-worktree reset/clean semantics before each
  operation. `_remove_registered_path()` validates a typed registered row, unlocks it, then invokes
  exact `git worktree remove --force`, but does not establish the same clean precondition.
- The original guide requires exact unlock then remove, forbids broad recursive temp cleanup and
  `git worktree prune`, and requires zero registry rows, paths, and bytes only for an exclusive
  managed prefix. It separately requires foreign and unregistered data to remain unchanged.
- The source report's four named expected-effect tests, full Python suite, and Node 22 subgates
  passed. The new failure is a lifecycle closeout observable, not evidence for reviving the rejected
  clone mechanism.

### IMPL-01: Clean only the exact registered checkout before exact teardown

**Source:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md#IV-01`
**Severity/Priority:** critical
**Workstream:** A — owned teardown and audit boundary
**Reasoning tier:** high

#### Context

An exact registered path is wholly owned for the duration of its typed lease, so untracked metadata
inside it is eligible for the same Git-native clean used before normal operations. A direct child of
the managed root has no corresponding registry row and is not owned. The repair must preserve that
distinction under success teardown, stale recovery, remove failure, and audit.

#### What to do

1. Extend the exact registered-path teardown route in `references/scratch_workspace.py` so that,
   after validating the exact typed row and before the guide-required unlock/remove sequence, it
   invokes Git's exact checkout clean operation on that path. Keep `core.symlinks=true` scoped to
   the materializing/reset route; do not write Git configuration.
2. Revalidate the exact row after the clean and before unlock/remove. Do not clean a path merely
   because its name lies under the managed prefix.
3. After exact Git removal, require the exact registered path to be absent. If Git unregisters but
   a physical path remains, surface `ScratchWorkspaceSafetyError` and leave the residue for the
   read-only audit; never add `rm`, recursive deletion, `prune`, retry-by-scan, or a whitelist.
4. Route stale recovery through the same exact teardown primitive so a valid dead registered owner
   with in-checkout OS metadata is reclaimable, while malformed, unlocked, path-mismatched,
   unregistered, live, PID-reused, or unprovable entries remain preserved.
5. Keep root-level direct children—including `.DS_Store`—outside this cleanup authority. Audit must
   continue to report them as unregistered divergence and `--assert-clean` must remain nonzero.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A valid registered worktree containing an injected ignored/untracked `.DS_Store` is Git-clean
  before exact Git removal, leaves no registered or physical owned path, and ends with a green
  audit in its dedicated disposable root.
- [ ] A valid stale registered worktree with the same in-checkout metadata is reclaimed by the next
  invocation through exact Git operations only.
- [ ] A mocked/controlled Git removal that unregisters but leaves the exact path raises, leaves the
  path byte-identical, and is reported as nonclean; no manual recursive fallback occurs.
- [ ] Root-level `.DS_Store` and unregistered sibling fixtures remain byte/xattr-identical and make
  `--assert-clean` fail as `unregistered-path`.
- [ ] The four original guide-named expected-effect tests remain green, along with focused teardown,
  recovery, audit, and concurrency contracts.

#### Edge cases

- A `.DS_Store` can appear after an operation but before success teardown: it is inside the exact
  registered checkout and is cleaned only there.
- The same name at `<managed-root>/.DS_Store` or below an unregistered child is foreign and must
  not be cleaned, ignored, relocated, or treated as a successful closeout.
- Git removal can report success after registry removal while a path survives: retain the evidence,
  fail the owner operation, and let audit expose the divergence.
- A crash occurs before teardown: recovery first proves one dead exact typed lease, then uses the
  same bounded cleanup; it must not scan platform temp roots.

#### Test scenarios

- **Unit:** controlled exact-remove failure and row revalidation keep physical residue visible and
  reject cleanup of an unregistered/root-level fixture.
- **Integration:** a disposable macOS-compatible metadata fixture inside a live owner, then inside
  a stale owner, reaches a clean audit; the corresponding root-level fixture remains nonclean.
- **Mutation:** removing the pre-remove exact clean reddens the in-worktree metadata test; allowing
  or deleting root metadata reddens the preservation test; removing the post-remove absence check
  reddens the orphan-path test; a comment-only control stays green.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

### IMPL-02: Prove worker and verifier closeout against the repaired boundary

**Source:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md#IV-02`
**Severity/Priority:** critical
**Workstream:** A — owned teardown and audit boundary
**Reasoning tier:** high

#### Context

The active worker/integrator/verifier route already names the owner, full SHA, and audit closeout.
It needs a deterministic integration contract that proves the repaired helper closes a fresh batch
cleanly without weakening the explicit foreign-data boundary.

#### What to do

1. Add a runtime/integration contract that runs a fresh explicit managed owner batch in one
   dedicated disposable temporary root, injects controlled in-checkout host metadata, and verifies
   the exact audit closeout after the batch.
2. Keep the existing active instruction route centralized in `references/review-lifecycle.md`; add
   only the concise boundary clarification needed to distinguish an owned checkout's Git clean from
   root-level foreign data. Do not duplicate platform-specific mechanics into every skill.
3. Re-measure the mandatory-path context fixture if the canonical reference changes, preserving all
   existing ceilings and rationale conventions.
4. Keep the integration assertion adversarial: a root-level metadata fixture must still be preserved
   and make the closeout nonzero, while the owned-checkout variant must be clean.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`, `references/review-lifecycle.md`,
  `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: IMPL-01

#### Definition of Done

- [ ] A fresh managed worker/verifier-style batch with in-checkout metadata ends at zero registered
  rows, managed paths, and managed bytes in its exact disposable root.
- [ ] The same test proves a root-level foreign metadata fixture stays byte/xattr-identical and is
  not falsely reported clean.
- [ ] Active instructions still prohibit clone fallbacks, broad prune, recursive temp cleanup, and
  child shared-Git administration writes.
- [ ] The runtime contract fails if the helper invocation, exact closeout assertion, or preservation
  distinction is removed.
- [ ] All focused runtime, scratch-worktree, lifecycle, and repository quality gates pass.

#### Edge cases

- Ambient platform temp data is never inspected outside the supplied exact disposable root.
- A verifier or worker batch that fails before closeout leaves its exact typed record for audit and
  conservative recovery; the integration test must not hide it.
- The reference wording may state the ownership boundary but may not create a marker/allowlist for
  OS metadata.

#### Test scenarios

- **Contract:** worker/integrator/verifier owner identities remain explicit, distinct, and audit
  their dedicated root only.
- **Integration:** owned metadata cleans; root metadata persists and makes clean assertion fail.
- **Regression:** remove the pre-close Git clean or treat root metadata as managed; the focused
  contract reddens.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

## Execution plan

Runtime and workspace mode: shared source directory, one sequential high-reasoning workstream.
Both cards depend on one lifecycle primitive and its test fixtures, so parallel edits would overlap
the cleanup authority and produce misleading probe evidence.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: owned teardown and audit boundary** — IMPL-01, IMPL-02 — files:
  `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`,
  `tests/test_runtime_execution_contract.py`, `references/review-lifecycle.md`,
  `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: high

Order inside the workstream:

1. Establish a clean attributed base and record the foreign-data boundary.
2. Implement and prove IMPL-01's exact owned-checkout teardown/recovery behavior.
3. Implement IMPL-02's fresh worker/verifier integration contract and context remeasurement.
4. Run mutation probes from the prepared managed checkout only where the probe itself does not nest
   the generic child filesystem boundary.

### Guide execution wave 2 — integration (sequential)

1. Run the four original expected-effect tests by exact name.
2. Run the new owned-metadata teardown, root-metadata preservation, orphan-path, stale-recovery,
   and active-route integration tests.
3. Capture audit JSON while live, after controlled crash, after recovery, after owned metadata
   closeout, and after root-level foreign metadata; only the owned-clean case may assert clean.
4. Run the full Python, lifecycle, static, ShellCheck, and Node 22 quality gates from `AGENTS.md`.
5. Stage only attributed files plus the new implementation report, run the lossless check, then
   commit. Preserve every other path, including legacy `tmp.*/probe`, `claude-501`, and external
   temporary fixture data.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01, IMPL-02 | M | high | IMPL-02 after IMPL-01 |
| 2 | 1 sequential | integration | M | high | wave 1 |

## Quality gates

Run from the exact implementation commit:

```bash
python3 -m unittest \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_proves_one_common_object_store_and_zero_residue \
  tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_detects_crash_residue_without_deleting_it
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

Then run the Node 22 npm gates in `design-prototype/tools` exactly as `AGENTS.md` specifies. Run
`./install.sh` after any skill instruction change. Do not cherry-pick or revive commit
`465a3571e55d59373fb4eb5b28cc99a4ea679a6a`; it remains behavior/scenario reference only.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md`; previous attempt `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md#{IV-01,IV-02}`
- State: planned
- Evidence: committed planning baseline `61fd5c1ff29d71804a918eee240b6c7a387be56c`; source report documents the independent failing lifecycle observation
- Next: `/start-impl docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-impl-guide-20260814-2222.md`
