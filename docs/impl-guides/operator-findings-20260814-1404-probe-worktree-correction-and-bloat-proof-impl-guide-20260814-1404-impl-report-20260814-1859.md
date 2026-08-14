# Implementation Report — operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404 (repair)

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- **Source reports:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`; `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`
- **Invocation mode:** repair/selective
- **Verification feedback:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1734.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`
- **Result commits:** `b82c611` (`fix: harden managed probe worktree leases`); `206ada6` (`test: make same-owner worktree race deterministic`)
- **Toolkit version:** 7.3.0
- **Runtime and workspace mode:** Codex desktop, shared source directory. Repair probes ran only in a
  lazily-created detached linked worktree at `206ada6951e3a34d9ac5c85992a5c846683b996d`; the source
  checkout, all foreign changes, legacy `tmp.*/probe`, `claude-501`, and other temporary data were not
  cleaned or changed.
- **Reasoning tier applied:** `high`, resolved to `gpt-5.6-sol` at `max` for the fresh verifier and
  repair-design work. This is the selective repair required by its fresh independent verification
  feedback, not a replacement guide.
- **Baseline tests:** 736 at the first implementation handoff; 737 after the repair contracts.
- **Mutation score (repair effects):** 5/5 specified revert probes matched (100%).
- **Total cards in this invocation:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | implemented | `b82c611`, `206ada6`; exact commit-object, owner serialization, fail-closed recovery, and structural child-write-boundary contract tests pass; 5/5 independent repair probes match |

The repair remains one Git-native linked-worktree owner. It adds no clone backend, marker, second
registry, receipt, ref, daemon, broad prune, Git configuration write, or recursive temporary cleanup.
Commit `465a3571e55d59373fb4eb5b28cc99a4ea679a6a` remained behavior and test-scenario reference only.

## Repair delivered

1. **Exact detached commit input:** `resolve_full_sha()` now rejects a full annotated-tag object SHA
   unless the supplied 40-character value itself is the resolved commit object. `HEAD`, branches,
   abbreviations, unborn repositories, and tag objects fail before allocation.
2. **One live owner transaction:** allocation, stale recovery, registry inspection, add validation,
   rollback, and close use a short advisory kernel lock on the existing Git common directory, with a
   process-local lock for threads. The lock is not durable lifecycle state and disappears on crash;
   the Git registry plus typed `worktree --lock --reason` lease remains the only authority.
3. **Conservative recovery:** a row must use the deterministic owner-derived path and be the sole
   typed row for that owner in both the snapshot and removal recheck. Path-mismatched and duplicate
   stale records are preserved and reported rather than unlocked or removed.
4. **Structural generic-child boundary:** on this Darwin host every arbitrary child runs under an
   inherited `sandbox-exec` filesystem-write policy. It permits writes only inside the managed
   checkout, denies the linked `.git` pointer plus link/clone primitives, strips Git routing
   overrides, and fails before allocation if the host boundary is absent. The scope is explicitly
   Git-administration write authority, not a claim to confine arbitrary network or hostile-code
   behavior.
5. **Deterministic concurrency proof:** the same-owner in-process race now instrumentally proves
   that at most one `git worktree add` runs; a separate two-process barrier test proves exactly one
   live lease survives without a Git index-lock collision.

## Repair-probe evidence

The transient spec at
`/tmp/claude-skills-repair-probes.RiPXNZ/repair-probes.json` was validated first with:

```bash
python3 tools/probe_runner.py --spec /tmp/claude-skills-repair-probes.RiPXNZ/repair-probes.json --root . --validate-only
```

The batch ran in one managed detached worktree owned by
`integrator:repair-probes-206ada6`, then the exact source closeout command returned zero. Each row
below compares the mutation run with its own baseline run.

| Probe | Target change | Command | Verdict | Reddened test |
|---|---|---|---|---|
| `REPAIR-OWNER-TRANSACTION` | replace the allocation registry transaction with `nullcontext()` | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_concurrent_distinct_owners_and_same_owner_race_are_bounded` | match | `test_concurrent_distinct_owners_and_same_owner_race_are_bounded` |
| `REPAIR-OWNER-PATH` | remove the deterministic owner-path check | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data` | match | `test_worktree_recovery_preserves_foreign_temp_data` |
| `REPAIR-DUPLICATE-FAIL-CLOSED` | remove both snapshot and removal-recheck duplicate-owner guards | same recovery command | match | `test_worktree_recovery_preserves_foreign_temp_data` |
| `REPAIR-CHILD-SANDBOX` | invoke the generic child without the inherited boundary | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_managed_context_closes_standalone_operations_and_guards_git_admin` | match | `test_managed_context_closes_standalone_operations_and_guards_git_admin` |
| `REPAIR-EXACT-COMMIT-OBJECT` | remove the resolved-object equality check | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_full_ref_and_declared_overlay_are_required_before_allocation` | match | `test_full_ref_and_declared_overlay_are_required_before_allocation` |

The post-probe source audit was executed exactly as:

```bash
python3 references/scratch_workspace.py audit --repo . --assert-clean --json
```

It returned `managed_registered_count=0`, `managed_path_count=0`, zero logical/allocated bytes,
no private object store, no divergence, no violation, and no rows. `git worktree list --porcelain`
then listed only the source worktree.

## Quality evidence

After this report and the deterministic Node-reporter contract were staged, the full repository gate
sequence was rerun with `/usr/local/opt/node@22/bin` first on `PATH` (Node `v22.22.3`).

- **Python full suite:** 737 tests, `OK`, in 297.377 seconds. Branch coverage: changed
  `references/scratch_workspace.py` 81%; `references/finding_guard.py` 93% (floor 91); `tools/*`
  89% (floor 83).
- **Lifecycle/static:** `finding_guard.py check --root . --base HEAD` passed for 500/500 artifacts;
  `skill_payload_budget.py`, Ruff format/check, mypy, and ShellCheck passed.
- **Node 22 gates:** `npm ci`; normalized `npm audit` policy (0 advisory paths, 0 approved
  exceptions); `npm run test` (301 passed, 4 skipped, 0 failed; 305 total); `npm run test:coverage`
  (passed receipt, 305 tests); Prettier; and ESLint all passed.
- **Context payload remeasure:** `tests/fixtures/skill-behaviour/context-budget.json` was updated
  after the mandatory lifecycle-reference change; all five measured packages remain within budget.

## Deviations from plan

The portable guide permits only the standard library and installed Git for lifecycle authority. A
generic arbitrary child cannot be structurally prevented from modifying common Git administration
under the same Unix identity using only those facilities. On the supported Darwin host, the repair
therefore uses the native inherited filesystem-write boundary and deliberately fails closed where it
is unavailable. It does not add an alternative clone mechanism or silently run unconfined children.

The current Node 22 default test reporter uses the human `ℹ pass` summary, whereas the existing
Python contract deliberately parses TAP `# pass` / `# fail` lines. Its invocation now explicitly
requests `--test-reporter=tap`; package-level human test output and product behavior are unchanged.

## Follow-up

- Commit only this repair-attributed report and deterministic TAP-contract correction.
- Start a fresh context, print and open this exact report, and run
  `/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`.
- Do not treat the prior partial verification as closed until that fresh verifier independently
  checks the four reproduced defects and the repair evidence.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`
- State: `implemented`
- Evidence: `b82c611`, `206ada6`; 5/5 repair revert probes matched; source `audit --assert-clean --json` is clean; 737 Python and all Node 22 gates pass
- Next: commit this report, then print/open this exact report and run `/impl-verify docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md` in a fresh context
