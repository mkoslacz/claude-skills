# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-14 20:06:15 +0200
- **Branch:** `codex/probe-worktree-handoff-20260814`
- **Commit:** `c5705fd3c91baf03f1c5251809c0e226391ea7d0` — `test: stabilize probe worktree repair verification`
- **Impl guide:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1859.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`
- **Source reports:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`; `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`
- **Source:** exact guide and implementation-report paths above; exact previous verification-chain head above
- **Reviewer:** Codex (impl-verify skill), fresh independent verification context
- **Toolkit version:** 7.3.0
- **Reasoning tier applied:** `high`, resolved to `gpt-5.6-sol` at `max`; this verifier used the
  independently assigned context and launched no sub-agent.

Lineage was checked mechanically. The guide commit
`a833c454b7e1d1c4321e4955a527b4b8cb71e4c2`, prior implementation-report commit
`b979c62c2852ea04416a66226fabf0e19eef021f`, prior verification commit
`38983863bc05da555776d6731a67352b6278ac2c`, repair commits
`b82c611789b2995c273e3202e72828528ed54e5f` and
`206ada6951e3a34d9ac5c85992a5c846683b996d`, and repair implementation-report/current-HEAD commit
`c5705fd3c91baf03f1c5251809c0e226391ea7d0` are in the required ancestry order. The report under
test names only `IMPL-01` as attempted and names the prior verification report as its chain head.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 2 (66.7%) |
| ⚠️ Partial | 1 (33.3%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 24 |
| DoD points met | 23 (95.8%) |
| Tests required | 16 focused managed-workspace/runtime contract methods |
| Tests existing | 16 (100%) |
| Tests passing | 16/16 directly; the managed child route cannot execute the legitimate Git setup/read prerequisite used by independent mutation probes |
| Branch coverage (changed files) | `references/scratch_workspace.py` 81% |
| Mutation score (changed files) | N/A: 0/5 attempted managed revert probes yielded a valid semantic measurement because baseline and mutant both stopped at child Git setup |
| New findings (holistic audit) | 0; the remaining defect is a gap in already-partial `IMPL-01` and does not mint target IV lineage |

## Completion score: 83.3%

Calculated as `(2 implemented + 1 partial × 0.5) / 3`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | partial | `c5705fd`; all four defects from the previous verifier are independently repaired, but `ScratchWorkspace.run()` blocks legitimate read-only Git on Darwin and therefore does not preserve the card's child-probe contract |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | verified | `c5705fd`; both named audit tests, derived topology, read-only behavior, legacy preservation, live audit, and exact clean closeout remain green |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03` | verified | `c5705fd`; four runtime contracts pass, the active-source sweep has no executable managed-clone route or second lifecycle mechanism, and full repository gates pass |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1859.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
- New head: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md`
- Attempted set: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`
- Re-measured set: all three guide cards. `references/scratch_workspace.py`, its contracts, and the shared lifecycle route changed inside the declared scopes of `IMPL-01`, `IMPL-02`, and `IMPL-03`, so the previously verified cards were not carried forward without measurement.
- Prior outcomes: `IMPL-01` partial; `IMPL-02` verified; `IMPL-03` verified.
- Current outcomes: `IMPL-01` partial; `IMPL-02` verified; `IMPL-03` verified.
- Cumulative verified set: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`

---

## Probe results

### Positive behavioral probes

| Probe | Card | Command/target | Verdict | Independent observation |
|-------|------|----------------|---------|-------------------------|
| `VERIFY-EXACT-COMMIT-OBJECT-R2` | `IMPL-01` | disposable annotated-tag object supplied as the exact ref | match | tag object rejected before managed-root allocation; `TAG_OBJECT_REJECTED True`, `ALLOCATED_BEFORE_REJECTION False` |
| `VERIFY-SAME-OWNER-THREAD-R2` | `IMPL-01` | focused same-owner thread barrier, repeated 10 times | match | 10/10 passed; exactly one success and one bounded error, with at most one concurrent `worktree add` |
| `VERIFY-SAME-OWNER-PROCESS-R2` | `IMPL-01` | focused two-process barrier, repeated 5 times | match | 5/5 passed; exactly one live lease and one `ScratchWorkspaceSafetyError` without a Git lock collision |
| `VERIFY-RECOVERY-AMBIGUITY-R2` | `IMPL-01` | disposable valid stale, path-mismatched, and duplicate-owner leases | match | exact valid stale lease reclaimed once; path mismatch and both duplicates preserved; legacy `tmp.legacy/probe` and `claude-501` byte-stable |
| `VERIFY-STRUCTURAL-ADMIN-R2` | `IMPL-01` | actual managed owner `verifier:round2-shared-admin-boundary` at exact `c5705fd` | match | direct common config/ref writes, config hardlink, and indirect Python `git config --local` all failed; common config/ref bytes remained unchanged; live and closeout audits clean |
| `VERIFY-MANAGED-READONLY-GIT-R2` | `IMPL-01` | `ScratchWorkspace.run(("git", "status", "--short"), check=False)` | mismatch | returned 128: Apple Git could not create `xcrun_db-*` outside the writable root and could not open `/dev/null` read/write |
| `VERIFY-CLEAN-AUDIT-R2` | `IMPL-02` | `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` | green-control | zero rows, paths, bytes, private object stores, divergence, and violations after every independent owner closeout |

The decisive mismatch is not a write to the outer linked-worktree `.git` file or common Git
administration. Those writes are denied as intended. It occurs before a read-only Git command can
operate: Darwin's Apple Git attempts an `xcrun_db-*` cache write under `/var/folders/...`, while the
helper sets `GIT_CONFIG_GLOBAL=/dev/null` and Git opens that path read/write. Both paths are outside
the sandbox's sole writable subtree. A disposable nested `git init` wholly beneath the managed
checkout fails for the same two external paths and creates no nested `.git`. The direct read-only
`git status` failure independently establishes the functional defect because the guide explicitly
permits repository reads; nested initialization is corroborating evidence, not the basis of the
verdict.

### Managed revert probes

One managed owner at exact `c5705fd3c91baf03f1c5251809c0e226391ea7d0` attempted the five
repair-report reversions through `tools/probe_runner.py`. Each spec was syntactically collected and
the mutated module was independently confirmed to be the imported module, but both baseline and
mutated test execution stopped in disposable-repository setup at the same sandboxed Git failure.
The runner therefore reported `mismatch` with no reddened set. These rows are recorded as attempted
non-measurements and are not converted into a mutation score.

| Probe | Target | Payload | Verdict | Reddened set |
|-------|--------|---------|---------|--------------|
| `REPAIR-OWNER-TRANSACTION-R2` | allocation transaction | replace the registry transaction with `nullcontext()` | mismatch | —; baseline and mutant errored before assertion |
| `REPAIR-OWNER-PATH-R2` | recovery owner/path binding | remove deterministic owner-path check | mismatch | —; baseline and mutant errored before assertion |
| `REPAIR-DUPLICATE-FAIL-CLOSED-R2` | recovery duplicate guards | remove snapshot and removal-recheck guards | mismatch | —; baseline and mutant errored before assertion |
| `REPAIR-CHILD-SANDBOX-R2` | generic child wrapper | invoke the child without the inherited boundary | mismatch | —; baseline and mutant errored before assertion |
| `REPAIR-EXACT-COMMIT-OBJECT-R2` | ref resolver | remove resolved-object equality check | mismatch | —; baseline and mutant errored before assertion |

---

## Per-card verification

### IMPL-01 — Replace clone ownership with a managed detached worktree ⚠️

**Status:** The four defects reported by the preceding verifier are repaired. The new structural
boundary is nevertheless over-broad: it prevents a legitimate repository read and prevents the
managed verifier from obtaining semantic baseline/mutant results. The card remains partial.

**DoD checklist:**

- [ ] Functional probe behavior is fully preserved — exact ref, overlay, reset, symlink, and source-stability tests pass, but an explicitly permitted read-only `git status` cannot run through `ScratchWorkspace.run()`.
- [x] Recovery reclaims one exact dead owner while preserving live, PID-reused, unprovable, malformed, unlocked, unregistered, symlink/path-escape, path-mismatched, duplicate-owner, `tmp.*/probe`, and `claude-501` fixtures.
- [x] Serial reuse and simultaneous distinct owners are isolated; same-owner thread and process contenders are serialized.
- [x] No-probe construction/context allocates nothing.
- [x] Success, setup failure, child nonzero, exception, `SIGINT`, and `SIGTERM` exact cleanup contracts pass.
- [x] Simulated `SIGKILL` recovery reclaims exactly the provable stale record and no ambiguous path.
- [x] Checkout/reset applies per-command `core.symlinks=true`; source, global, and repository configuration remain byte-stable.
- [x] Active managed paths use the canonical common directory and expose no private `.git/objects` store.
- [x] Git registry plus typed lock reason remains the only durable lifecycle authority; no daemon, marker, sidecar, extra ref, broad prune, clone owner, or second state store was introduced.

**Prior-defect disposition:**

1. Full annotated-tag object SHA rejection: repaired and rejected before allocation.
2. Same-owner thread/process serialization: repaired; 10 thread and 5 process repetitions passed.
3. Path-mismatched and duplicate-owner recovery: repaired; all ambiguous rows preserved.
4. Indirect Python mutation of shared config/refs: repaired structurally; direct, indirect, and hardlink attempts failed without changing shared administration.

**Remaining functional gap:** `_CHILD_SANDBOX_PROFILE` denies all writes outside the managed
checkout, while `_child_environment()` routes global Git configuration to `/dev/null`. On this
Darwin host, `ScratchWorkspace.run()` consequently cannot execute even a validator-approved
read-only Git command. The implementation meets the negative common-administration boundary but
not the positive half of the card's contract: repository reads plus working-file mutation remain
usable. This also makes the standard managed mutation route unable to distinguish a semantic
mutation from its green control.

**Architecture:** ⚠️ The Git-native owner, typed lease, advisory transaction lock, deterministic
path, whole-snapshot recovery, and structural shared-administration denial are sound. The child
environment/profile integration needs a narrow Darwin-compatible adjustment that retains the
shared-admin denial while allowing required read-only Git execution.

### IMPL-02 — Add a read-only workspace bloat audit ✅

**Status:** Verified again after the shared owner changed.

**DoD checklist:**

- [x] Serial, concurrent, and teardown topology contract passes.
- [x] Crash-residue audit is byte-for-byte read-only.
- [x] Human and JSON output expose the required stable fields, rows, classifications, methods, and violations.
- [x] Linked worktrees resolve one common directory with zero private objects; clone remains only a reference control.
- [x] Clean teardown satisfies `--assert-clean` at zero registrations, paths, bytes, private stores, and divergence.
- [x] Simulated crash is nonzero before recovery and clean after exact recovery.
- [x] Legacy, foreign, malformed, unprovable, live, and unregistered fixtures are not modified.
- [x] Structural topology and residue, not an arbitrary byte-saving percentage, determine pass.

**Evidence:** Both named audit tests pass in focused and full execution. Independent live and
closeout audits were clean, and legacy `tmp.legacy/probe` plus `claude-501` snapshots remained
byte-identical. The IMPL-01 child-execution defect does not alter the audit's read-only derivation.

**Architecture:** ✅ Audit state remains derived in memory from the Git registry and exact managed
prefix. It creates no repair registry and performs no unlock, remove, prune, marker, or platform-temp
scan.

### IMPL-03 — Adopt the worktree owner across active probe workflows ✅

**Status:** Verified again after the owner and shared lifecycle text changed. The route correctly
mandates the one helper and no executable managed clone survives. Its current implementation cannot
complete a legitimate Git-using child batch, but that implementation defect is assigned to the
already-partial owner card rather than duplicatively downgrading this adoption card.

**DoD checklist:**

- [x] No active skill, `CLAUDE.md`, or shared reference instructs an anonymous or managed full clone.
- [x] Worker, integrator, and verifier identities are distinct; each serially reuses and closes one path.
- [x] Active instructions distinguish isolated working files from shared Git administration and prohibit child mutation of the latter.
- [x] Four runtime contracts cover helper invocation, exact SHA, ownership, reuse, symlinks, cleanup/recovery, audit, legacy preservation, and clone prohibition.
- [x] Exact `audit --repo . --assert-clean --json` closeout is present and independently passes.
- [x] Source/shared worktrees and foreign/legacy data remained unchanged.
- [x] Full repository gates pass, subject only to the unstaged-report caveat below.

**Architecture:** ✅ The active route remains centralized in `references/review-lifecycle.md` and
referenced by the delivery skills. Source scanning found no executable clone route, marker, second
registry, broad cleanup, or copied historical state machine.

---

## Holistic audit

### Consistency across cards — ⚠️

The code and active instructions agree on one Git-native owner, exact SHA, explicit overlays,
conservative recovery, derived audit, and structural shared-administration denial. They disagree on
the positive child contract: instructions permit repository reads, while the Darwin sandboxed route
cannot perform one.

### Regressions — ✅

The full Python suite passed 737 tests. The first complete Node 22 test run had one 60-second
Puppeteer WebSocket launch timeout in `held stale initialization cannot acquire resources or return
a live layer` (300 pass, 1 fail, 4 skip). The isolated failing test then passed in 38 seconds, and a
complete Node 22 rerun passed 301 tests with 4 intentional skips and zero failures. Coverage,
Prettier, and ESLint subsequently passed. This bounded rerun evidence classifies the first result as
an environmental browser-launch flake, not a product regression.

### Missed aspects — ⚠️

The repair addressed every prior verifier defect, including the requested preservation of legacy
`tmp.*/probe` and `claude-501`. It missed the positive execution half of structural confinement:
legitimate read-only Git must still work inside a managed child.

### Implementation cleanliness — ✅

The repair remains scoped to the owner, contracts, shared route, and deterministic reporter fixture.
No clone/marker/second registry/ref namespace/broad cleanup was introduced. Verification changed no
implementation, test, or instruction source and left every managed owner cleanly closed.

### Quality metrics — ✅

Commands and results:

- Seven repair-focused methods: 7/7 passed in 26.070 seconds.
- Managed runtime route: 4/4 passed.
- Full Python branch suite: 737 tests, `OK`, in 463.399 seconds.
- Changed-owner branch coverage: `references/scratch_workspace.py` 81%.
- Required coverage floors: `references/finding_guard.py` 93% (floor 91); `tools/*` 89% (floor 83).
- `python3 references/finding_guard.py check --root . --base HEAD` before report creation: OK, 514 findings, 286 cards, 202 open; 500/500 artifacts.
- `python3 tools/skill_payload_budget.py`, Ruff format/check, mypy, and ShellCheck: pass.
- Node `v22.22.3`, npm `10.9.8`: `npm ci` passed; normalized `npm audit` accepted zero advisory paths and zero exceptions.
- Node tests: initial full run 300 pass/1 timeout/4 skip; targeted retry 1/1 pass; final full rerun 301 pass/4 skip/0 fail (305 total).
- `npm run test:coverage`: passed receipt for 305 tests; `npm run format:check` and `npm run lint`: pass.
- Independent managed audit after each exercise: exact clean result.
- Managed mutation batch: five attempted reversions, zero valid semantic measurements because green controls and mutants hit the same child Git prerequisite error.

The required staged-content rerun for this report was not performed because this verification task
explicitly forbids staging and requires the report to remain unstaged. The implementation-code gate
results above are complete; report-artifact validation is limited to an unstaged lifecycle check.

### Security & performance of new code — ⚠️

The repair materially strengthens safety: shared Git config/refs cannot be changed by direct,
indirect-Python, or hardlink routes, same-owner allocation is serialized, and ambiguous recovery is
non-destructive. The remaining issue is availability rather than shared-administration escape: the
write sandbox also denies Git's required external runtime/cache paths. No broad scan, retry loop,
private object store, or disk-bloat mechanism was found.

---

## Recommendation

⚠️ **Selective repair required** — exact repair set `IMPL-01` remains on
`docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`.
During bootstrap, open this exact report and print:

```text
Verification feedback: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md
```

Then run:

```text
/start-impl docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md IMPL-01
```

Repair should preserve the structural denial of writes to shared Git administration while making a
validated read-only Git command operational on Darwin. Avoid routing global configuration to a path
Git opens for write when that path is outside the writable boundary, and safely accommodate or
pre-resolve Apple Git's required runtime cache behavior. Add a deterministic contract that executes
an actual allowed read-only Git command through `ScratchWorkspace.run()` and a managed
`probe_runner` green-control/mutant pair. Do not create a clone fallback, marker, second registry,
extra ref, or broad cleanup path.

## Next step

Open/print the exact verification feedback above, then run the exact selective `/start-impl` command
for `IMPL-01`. Do not create a new guide: this report emits no target IV lineage.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`; `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1859.md`; Previous verification-chain head `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`
- State: `partial`
- Evidence: `c5705fd3c91baf03f1c5251809c0e226391ea7d0`; all four prior IMPL-01 defects independently repaired; read-only managed Git returned 128; Python 737 tests OK; final Node-22 full rerun 301 pass/4 skip; exact audit clean
- Next: `/start-impl docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md IMPL-01`
