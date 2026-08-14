# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-14 22:12:25 +0200
- **Branch:** codex/probe-worktree-handoff-20260814
- **Commit:** 3b989d50b347b9c0d5ebe4e49100a37da74180c2 — fix: restore Darwin managed probe child Git
- **Impl guide:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md
- **Implementation report:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-2058.md
- **Previous verification-chain head:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md
- **Attempted cards:** docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01
- **Source reports:** docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md; docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md
- **Source:** exact guide, implementation-report, and previous verification-report paths above
- **Reviewer:** Codex (impl-verify skill), fresh independent verification context; no subagents
- **Toolkit version:** 7.3.0
- **Reasoning tier applied:** high; the implementation report records high, resolved to gpt-5.6-sol at max; this independent verifier used the assigned high-reasoning context.

The report under test was opened and read before the guide. Git confirms guide commit
a833c454b7e1d1c4321e4955a527b4b8cb71e4c2 and prior verification-report commit
d74d93b6e7c6545fd5964af6c394f32e777e1711 are ancestors of the commit under test; the current
implementation report itself is committed at 3b989d5. Its contemporaneous “uncommitted selective
repair” wording is historical reporting text, not missing lineage evidence. The scenario commit
465a3571e55d59373fb4eb5b28cc99a4ea679a6a was used only to orient behavior checks; no mechanism,
diff, or cherry-pick from it was accepted as evidence.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 0 (0%) |
| ⚠️ Partial | 3 (100%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 24 |
| DoD points met | 19 (79.2%) |
| Tests required | 16 focused managed-workspace/runtime-contract methods |
| Tests existing | 16 (100%) |
| Tests passing | 16/16 directly; full Python suite 737/737 |
| Branch coverage (changed files) | references/scratch_workspace.py 80% |
| Mutation score (changed files) | 5/5 semantic revert probes matched; one comment-only green control stayed green |
| New findings (holistic audit) | 2 |

## Completion score: 50.0%

Calculated as (0 implemented + 3 partial × 0.5) / 3.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01 | partial | Exact-SHA typed-lease, no-clone, recovery, containment, functional Git, and all named contracts pass; an exact git worktree remove --force can still unregister and leave an owned physical worktree when macOS metadata makes removal non-empty. |
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02 | partial | Both named audit tests pass and the audit fails closed/read-only as designed, but a real fresh lifecycle leaves an unregistered .DS_Store, so --assert-clean exits 1 rather than proving zero residue. |
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03 | partial | Active instructions and four runtime contracts are correct and full quality tooling passes, but their required audit-closeout route is red in the managed lifecycle above. |

## Verification chain

- Report under test: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-2058.md
- Previous verification-chain head: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md
- New head: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md
- Attempted set: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01
- Re-measured set: all three guide cards. references/scratch_workspace.py, its contract tests, and references/review-lifecycle.md changed in the declared scopes since the previous report.
- Prior outcomes: IMPL-01 partial; IMPL-02 verified; IMPL-03 verified.
- Current outcomes: IMPL-01 partial; IMPL-02 partial; IMPL-03 partial.
- Cumulative verified set: none. The two downgraded prior closures have target IV lineage below.

---

## Per-card verification

### IMPL-01 — Replace clone ownership with a managed detached worktree ⚠️

**Status:** The Darwin child-Git repair works, and all required ownership boundaries are present, but
the catchable-success cleanup guarantee is not reliable when macOS adds Finder metadata during an
otherwise owned lifecycle.

**DoD checklist:**

- [x] test_worktree_preserves_functional_probe_contract passed from a fresh fixture: exact SHA,
  explicit overlay, reset, symlink behavior, and source stability all held.
- [x] test_worktree_recovery_preserves_foreign_temp_data passed: only the exact dead lease was
  reclaimed; live, PID-reused, unprovable, malformed, unlocked, unregistered, symlink/path-escape,
  legacy tmp.*/probe, and claude-501 fixtures stayed byte-identical.
- [x] Serial reuse/concurrent isolation, no-probe allocation, typed-lock validation, canonical common
  directory, and zero private object stores passed in the 12-method contract suite and a live
  verifier:round3-live-typed-lock exercise at full SHA.
- [ ] Catchable closeout always leaves zero owned on-disk worktree — **MISSING:** a fresh Node-22
  worktree containing macOS .DS_Store metadata made exact git worktree remove --force return 255
  (Directory not empty) after Git removed the registry row, leaving the former owned path on disk.
  No recursive fallback was attempted.
- [x] Controlled stale recovery reclaimed the exact dead registered owner and retained all ambiguous
  data. A deliberately interrupted verifier fixture was reclaimed by the next owner without a
  prune or broad scan.
- [x] core.symlinks=true remains per command; source/common config and refs stayed byte-stable.
- [x] No clone owner, marker registry, sidecar, daemon, extra ref, or broad worktree prune route
  exists. Active-route search finds only prohibitions/control references to git clone.

**Functional child and containment evidence:** At exact full SHA, ScratchWorkspace.run((git,
status, --short)) returned 0 even with an ambient /usr/bin path. A constructed nested bare Git
repository initialized and read status under the managed boundary; a constructed indirect git config
--local attempt was denied and common config/refs remained byte-stable. A nested ScratchWorkspace
failed closed before allocation. The corrected parent-side mutation batch matched the five named
repair reversions (DEVNULL-SINK, real Git, PATH prefix, sanitized selector, and nested-boundary
refusal); its green control stayed green.

**Close-order assessment:** _remove_registered_path() validates the exact typed lease, calls worktree
unlock, then worktree remove --force (references/scratch_workspace.py:722-732). Local Git 2.50.1
documents --force as permitting a locked worktree. Retaining the lock through removal is not counted
as a required repair: the guide explicitly requires unlock then exact remove and expressly models
death between them. The observed remove failure instead demonstrates that the current route correctly
refuses broad cleanup but does not fulfill its zero-residue success DoD.

### IMPL-02 — Add a read-only workspace bloat audit ⚠️

**Status:** The audit is structurally correct and conservative, but its clean assertion exposes a
real lifecycle residue on this host; thus the required clean teardown result is not verified.

**DoD checklist:**

- [x] test_bloat_audit_proves_one_common_object_store_and_zero_residue passed for serial,
  concurrent, and controlled teardown topology.
- [x] test_bloat_audit_detects_crash_residue_without_deleting_it passed and its audit read did not
  change the constructed residue.
- [x] Human/JSON output exposes source common directory, schema, timestamp, counts, rows, lease
  states, topology, private-object paths, byte method/caveat, and violations.
- [x] Live records resolved to one canonical common directory and no private .git/objects; the clone
  control remains test-only.
- [ ] Real clean teardown satisfies --assert-clean — **MISSING:** after a fresh canonical-root
  lifecycle/recovery, audit --assert-clean --json reported registered=0, paths=1,
  logical_bytes=6148, and one unregistered root .DS_Store, then exited 1.
- [ ] Real crash/recovery reaches an audit-clean state — exact stale worktree recovery succeeded,
  but the same root metadata remains a divergence and makes the post-recovery assertion nonzero.
- [x] The audit and automatic recovery left legacy/foreign data untouched; the new root .DS_Store
  and two earlier disposable fixture residues were preserved, not deleted or purged.
- [x] Tests use structural topology/residue rather than a byte-saving percentage.

**Independent audit evidence:** The canonical root was initially clean. A managed owner was
interrupted by the verifier harness, then the next owner reclaimed its valid stale typed lease. That
recovery left a FinderInfo-bearing .DS_Store at the managed root (6,148 logical bytes, 8,192
allocated bytes); --assert-clean correctly reported it as unregistered-path. Separately, after the
Node-22 quality subgates passed in a fresh custom fixture, exact removal failed on an in-worktree
.DS_Store; Git registration disappeared but the physical checkout remained. Audit reported this as
registry/path divergence. These fixtures are intentionally left intact outside the repository.

### IMPL-03 — Adopt the worktree owner across active probe workflows ⚠️

**Status:** The active route is centralized and correctly stated, but its mandatory audit-closeout
cannot be marked green while the owner above can leave detectable residue.

**DoD checklist:**

- [x] No active skill, CLAUDE.md, or shared reference instructs an executable anonymous/managed
  full-clone probe route.
- [ ] Worker, integrator, and verifier cleanup is proven after each batch — **MISSING:** their
  shared ScratchWorkspace closeout can produce the observed physical residue.
- [x] Active instructions distinguish isolated working files from shared Git administration and
  prohibit child mutation of the latter.
- [x] All four tests.test_runtime_execution_contract methods pass and cover helper invocation,
  full SHA, owner boundaries, reuse, cleanup/recovery, audit, legacy preservation, and clone
  prohibition.
- [ ] The required python3 references/scratch_workspace.py audit --repo . --assert-clean --json
  closeout passes in the independent integration route — **MISSING:** it exits 1 with the canonical
  root divergence described above.
- [x] Source/shared worktrees were byte-stable and all foreign/legacy data was preserved.
- [x] Full repository quality gates passed, apart from this distinct integration-closeout gate.

---

## Holistic audit

### Consistency across cards — ⚠️

Code and instructions consistently use a typed Git-worktree lease, exact SHA, explicit owners,
per-command symlink configuration, no clone backend, derived audit, and conservative recovery. The
same conservative rule means the audit accurately flags OS-generated residue but cannot satisfy the
active closeout promise once that residue appears.

### Regressions — ⚠️

All four named expected-effect tests passed in a clean rerun:

    python3 -m unittest \
      tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract \
      tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data \
      tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_proves_one_common_object_store_and_zero_residue \
      tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_bloat_audit_detects_crash_residue_without_deleting_it

Result: 4/4 in 20.934 s. The first wrapper invocation also ran all four successfully but then hit
the verifier shell's reserved status variable; it was retried cleanly and is not a product failure.
The complete scratch contract suite passed 12/12 in 38.275 s; the managed-Git/admin contract passed
1/1; runtime contracts passed 4/4; and the full Python branch suite passed 737 tests in 204.966 s.
The new red result is the independent post-lifecycle audit shown above, which downgrades the two
cards previously marked verified.

### Missed aspects — ⚠️

The implementation preserves foreign data exactly as required, but it lacks a route that both
preserves unexpected metadata and makes a completed owned lifecycle auditable as clean. This is not
an invitation to add rm -rf, broad temp cleanup, or git worktree prune.

### Implementation cleanliness — ✅

No clone mechanism, second state store, new ref, marker, daemon, recursive cleanup, or common-Git
administration write was found. Verification changed no implementation, test, or instruction file.

### Quality metrics — ⚠️

- Full Python coverage run: 737 tests, 204.966 s; references/scratch_workspace.py 80% branch
  coverage (no configured floor for that module).
- Coverage floors: references/finding_guard.py 93% against 91%; tools/* 89% against 83%.
- finding_guard.py check --root . --base HEAD: pass, 514 findings, 286 cards, 202 open, 502/502
  committed artifacts; payload budget, Ruff format/check, mypy, and ShellCheck passed.
- Node v22.22.3 / npm 10.9.8: npm ci, normalized npm audit, test, native coverage, format, and
  lint all passed in a fresh managed worktree before its closeout failure.
- The first mutation specification was malformed by the verifier fixture and yielded no valid
  semantic measurement; a fresh corrected parent-side batch then produced 5/5 matches plus one
  green control. A later canonical Node attempt initially selected Node 26 and an external cache
  forbidden by the child boundary; it was discarded as an invalid verifier setup. A harness timeout
  left one registered stale fixture, which the next managed owner reclaimed exactly.
- The report is deliberately untracked/unstaged at the request's boundary. The lifecycle guard can
  therefore check committed artifacts only; it cannot validate this new report until a future actor
  stages it. No staging was performed.

### Security & performance of new code — ⚠️

Shared Git administration remains structurally protected and recovery remains preservation-first.
The availability defect is lifecycle cleanup under host metadata, not an escape from the sandbox or
a request for broader deletion authority.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ❌ crit. | docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02 | references/scratch_workspace.py:722-732; managed-root audit | A fresh macOS-managed lifecycle can leave Finder .DS_Store residue after exact close/recovery. Audit correctly preserves and flags it, but --assert-clean is permanently red (registered=0, paths=1, 6148 logical bytes), violating the card's real clean-teardown/crash-recovery observables. | Add a deterministic host-metadata lifecycle regression test and repair the exact owned-closeout design so a completed fresh owner can reach audit-clean without deleting foreign/ambiguous data, broad scanning, pruning, or recursive cleanup. |
| IV-02 | Regression | ❌ crit. | docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03 | references/review-lifecycle.md:168; impl-verify/SKILL.md:48 | Active worker/verifier closeout mandates audit --assert-clean, but an independently exercised managed batch now exits nonzero from the residue in IV-01. The route is stated and contract-tested, yet is not operationally closable on this host. | Extend the active-route integration contract around the repaired lifecycle and require a fresh managed worker/verifier batch to finish with a green exact audit, while retaining the foreign-data preservation boundary. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md#IV-01 | A new deterministic managed-lifecycle regression test reaches audit --assert-clean after controlled host-metadata/closeout conditions without altering a foreign fixture. | Run that test and python3 references/scratch_workspace.py audit --repo . --assert-clean --json in its fresh fixture. | The fresh canonical observation exits 1 with an unregistered .DS_Store, registered=0, paths=1, and 6,148 logical bytes. |
| docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md#IV-02 | A fresh managed worker/verifier integration batch closes and its exact audit is green. | Run the runtime/integration contract and the exact audit-closeout command in a fresh disposable root. | The current independent closeout exits 1 from IV-01's root divergence. |

## Recommendation

⚠️ **New target IV planning required** — this report emitted IV-01 and IV-02. Run:

    /impl-guide docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md low

Do not add a clone fallback, a second registry, a broad prune, or a recursive temp-cleanup path.

## Handoff

- Source: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md; docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-2058.md; Previous verification-chain head docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#{IMPL-01,IMPL-02,IMPL-03}`, `IV-01`, `IV-02`
- State: partial
- Evidence: 3b989d50b347b9c0d5ebe4e49100a37da74180c2; all four named tests 4/4; full Python 737/737; Node-22 subgates green; canonical audit closeout exits 1 on preserved Finder metadata
- Next: /impl-guide docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md low
