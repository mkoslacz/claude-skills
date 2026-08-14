# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-14 18:14:11 +0200
- **Branch:** `codex/probe-worktree-handoff-20260814`
- **Commit:** `b979c62c2852ea04416a66226fabf0e19eef021f` — `docs: record probe worktree implementation`
- **Impl guide:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1734.md`
- **Previous verification-chain head:** `none`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`
- **Source reports:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`; `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`
- **Source:** exact guide and implementation-report paths above; `Previous verification-chain head: none`
- **Reviewer:** Codex (impl-verify skill), fresh independent verification context
- **Toolkit version:** 7.3.0
- **Reasoning tier applied:** `high`; the implementation report records the guide's `high` workstream, a no-write delegated `gpt-5.6-sol`/`max` launch, and an orchestrator whose separate effort coordinate was unavailable and was not inferred.

The guide commit `a833c454b7e1d1c4321e4955a527b4b8cb71e4c2`, implementation base
`a0d78fed08f84d661fbc245e8509fd07137d5eea`, result commit
`bc7bb3b768fc21841ae7291c54ba3ec21344fb80`, implementation-report commit/current HEAD
`b979c62c2852ea04416a66226fabf0e19eef021f`, and their ancestry were checked with `git
merge-base --is-ancestor`. The guide precedes the result, and the result precedes the committed
report and current HEAD. The report names the full three-card attempted set once and names no prior
chain head.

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
| Tests required | 15 focused managed-workspace contract tests |
| Tests existing | 15 (100%) |
| Tests passing | 15/15 in the final full run; 1/15 is intermittently red under focused repetition |
| Branch coverage (changed files) | `references/scratch_workspace.py` 80% |
| Mutation score (changed files) | 7/7 specified independent revert probes matched (100%) |
| New findings (holistic audit) | 0; the defects below are gaps in attempted `IMPL-01` and do not mint new target IV lineage |

## Completion score: 83.3%

Calculated as `(2 implemented + 1 partial × 0.5) / 3`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | partial | `bc7bb3b`; named functional/lifecycle tests pass, but repeated same-owner allocation fails, recovery reclaims path-mismatched and duplicate-owner leases, an indirect child mutates shared Git config, and a tag-object SHA is accepted as a commit input |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | verified | `bc7bb3b`; audit implementation at `references/scratch_workspace.py:680-849`, two named audit tests, three audit mutation probes, live/clean independent audit, and read-only fixture evidence pass |
| `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03` | verified | `bc7bb3b`; active route at `references/review-lifecycle.md:135-167`, worker/verifier instructions, four cross-artifact runtime contracts, no-clone route test, and every repository gate pass on Node 22 |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1734.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md`
- Attempted set: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`
- Re-measured set: the same initial/full three-card attempted set
- Cumulative verified set: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`

---

## Probe results

The mutation batch used owner `verifier:impl-verify-round1-mutations`, one detached worktree at
`bc7bb3b768fc21841ae7291c54ba3ec21344fb80`, and transient spec
`/tmp/impl-verify-round1-probes.W6xFJ3/probes.json`. Baseline and each mutation were executed by the
same runner command. The live audit reported one registered path, one common directory, zero private
object stores, and no violation; exact teardown then reported zero residue.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VERIFY-WORKTREE-SYMLINKS` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` reset materialisation | `core.symlinks=true` → `core.symlinks=false` | `python3 tools/probe_runner.py --spec /tmp/impl-verify-round1-probes.W6xFJ3/probes.json --root <managed-bc7bb3b-checkout>` | match | `test_worktree_preserves_functional_probe_contract` |
| `VERIFY-SERIAL-REUSE` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` owner reuse | `if self._path is not None: return self._path` → deleted | same command | match | `test_worktree_preserves_functional_probe_contract` |
| `VERIFY-EXACT-TEARDOWN` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` exact remove | `worktree remove --force` → `worktree list --force` | same command | match | `test_catchable_failures_and_administration_commands_leave_no_owned_residue` |
| `VERIFY-STALE-RECOVERY` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01` | `references/scratch_workspace.py` lease classification | `return "stale"` → `return "live"` | same command | match | `test_worktree_recovery_preserves_foreign_temp_data` |
| `VERIFY-COMMON-DIRECTORY` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | `references/scratch_workspace.py` common-directory count | `len(common_dirs)` → `0` | same command | match | `test_bloat_audit_proves_one_common_object_store_and_zero_residue` |
| `VERIFY-PRIVATE-OBJECTS` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | `references/scratch_workspace.py` private-object violation | append private store → `pass` | same command | match | `test_audit_flags_malformed_git_admin_without_following_or_repairing_it` |
| `VERIFY-REGISTRY-DIVERGENCE` | `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02` | `references/scratch_workspace.py` unregistered path issue | `issues = ["unregistered-path"]` → `issues = []` | same command | match | `test_worktree_recovery_preserves_foreign_temp_data` |

---

## Per-card verification

### IMPL-01 — Replace clone ownership with a managed detached worktree ⚠️

**Status:** The Git-registry/typed-lock owner is real and most lifecycle behavior passes, but four
independently exercised safety boundaries remain open.

**DoD checklist:**

- [x] Functional exact-ref, explicit-overlay, serial-reset, symlink, and source-stability contract — `tests/test_scratch_workspace_contract.py:165`; exact named test passed.
- [x] Named recovery/foreign-temp contract — `tests/test_scratch_workspace_contract.py:535-617`; the existing test passed and preserved legacy `tmp.*/probe`, `claude-501`, unregistered, live, PID-reused, malformed, unlocked, and symlinked fixtures.
- [x] Serial reuse and distinct-owner isolation — `references/scratch_workspace.py:1034-1035`, `tests/test_scratch_workspace_contract.py:397-473`; the distinct-owner half passes.
- [x] No-probe allocation — `references/scratch_workspace.py:927-973`; constructor/context without `prepare` leaves `path=None` and the named contract passes.
- [x] Catchable cleanup — `references/scratch_workspace.py:991-1027,1125-1128,1236-1246,1249-1259`; success/failure/exception/SIGINT/SIGTERM tests pass.
- [ ] Crash recovery reclaims exactly the owned record and no other path — **NOT MET:** `_record_matches_repository()` at `references/scratch_workspace.py:529-547` does not bind the registered path to `_owner_path_name(lease.owner)`, and `recover_stale_workspaces()` at `references/scratch_workspace.py:587-616` does not preserve a duplicate-owner snapshot. A valid stale path-mismatched record was reclaimed (`1 reclaimed, 0 preserved`); two stale rows for one owner were both reclaimed (`2 reclaimed, 0 preserved`).
- [x] Every add/reset materialisation uses per-command `core.symlinks=true` without config mutation — owner operations at `references/scratch_workspace.py:1055-1068,1117-1121`; configuration test passes. The child boundary defect below is separate and demonstrates that arbitrary probe code can still mutate common config.
- [x] One common directory and zero private object stores — audit at `references/scratch_workspace.py:743-764,816-849`; named topology test and independent audit pass.
- [x] Git registry plus typed lock reason is the only lifecycle authority — lease schema at `references/scratch_workspace.py:41-45,148-224`; repository sweep found no daemon, marker registry, receipt, extra ref, broad prune, clone backend, or second state store.

**Independently reproduced gaps:**

1. **Same-owner allocation is not serialized.** `_allocate()` checks the registry at
   `references/scratch_workspace.py:1036-1049`, then both contenders can reach the same deterministic
   `worktree add` at `references/scratch_workspace.py:1054-1069`. The focused contract at
   `tests/test_scratch_workspace_contract.py:474-533` failed in the first full module run and in two
   of five immediate repetitions: three failures in six observed runs. At line 518 it expected one
   success but sometimes got zero, with Git `index.lock` collision/reset/file-creation errors. The
   later full 736-test run happened to pass, confirming a race rather than a stable repair.

   Reproduction:

   ```bash
   for run in 1 2 3 4 5; do
     python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_concurrent_distinct_owners_and_same_owner_race_are_bounded
   done
   ```

2. **Path-mismatched and duplicate-owner recovery is destructive instead of fail-closed.** The
   audit correctly reports duplicate owners at `references/scratch_workspace.py:811-815`, but the
   recovery loop decides and removes each row independently at `references/scratch_workspace.py:602-615`.
   The path matcher never compares the row's basename with the owner's deterministic path. This
   exact disposable-repository probe produced:
   `path_mismatch_valid_lease=True issues=('lease-stale',) reclaimed=1 preserved=0` and
   `duplicate_owners=('verifier:impl-verify-round1-duplicate',) reclaimed=2 preserved=0`.

   ```bash
   python3 - <<'PY'
   import subprocess, tempfile
   from pathlib import Path
   from references.scratch_workspace import Lease, audit_workspace, managed_root_for, recover_stale_workspaces, resolve_repository

   def git(*args):
       return subprocess.run(['git', *map(str, args)], check=True, capture_output=True, text=True).stdout.strip()

   with tempfile.TemporaryDirectory(prefix='impl-verify-recovery-boundary-') as td:
       t = Path(td); repo = t / 'repo'; repo.mkdir()
       git('init', repo); git('-C', repo, 'config', 'user.name', 'Verifier')
       git('-C', repo, 'config', 'user.email', 'verifier@example.invalid')
       (repo / 'a').write_text('a\n'); git('-C', repo, 'add', 'a'); git('-C', repo, 'commit', '-m', 'base')
       sha = git('-C', repo, 'rev-parse', 'HEAD'); identity = resolve_repository(repo)
       root = managed_root_for(identity, t / 'platform'); root.mkdir(parents=True)
       def add(name, owner, nonce):
           path = root / name
           reason = Lease(identity.value, owner, 99_999_999, 'dead-process', nonce * 32, sha).to_reason()
           git('-c', 'core.symlinks=true', '-C', repo, 'worktree', 'add', '--detach', '--lock', '--reason', reason, path, sha)
       add('not-the-deterministic-owner-path', 'verifier:impl-verify-round1-path-mismatch', 'a')
       before = audit_workspace(repo, temporary_root=t / 'platform')
       recovered = recover_stale_workspaces(repo, temporary_root=t / 'platform')
       print(before.rows[0].valid_lease, before.rows[0].issues, len(recovered.reclaimed), len(recovered.preserved))
       add('duplicate-one', 'verifier:impl-verify-round1-duplicate', 'b')
       add('duplicate-two', 'verifier:impl-verify-round1-duplicate', 'c')
       before = audit_workspace(repo, temporary_root=t / 'platform')
       recovered = recover_stale_workspaces(repo, temporary_root=t / 'platform')
       print(before.duplicate_owners, len(recovered.reclaimed), len(recovered.preserved))
   PY
   ```

3. **The child Git-administration boundary is lexical, not structural.** `_validate_child_command()`
   at `references/scratch_workspace.py:1165-1205` rejects literal Git-admin tokens in argv but then
   runs arbitrary children at `references/scratch_workspace.py:1207-1247`. In a disposable repo,
   owner `verifier:impl-verify-round1-admin-bypass` ran Python that constructed `git` and `config`
   from split strings. The child returned 0, the source/common repository's local config gained
   `probe.escape=true`, and the workspace audit still reported clean after close. This violates the
   guide's requirement that a child cannot mutate common config, refs, hooks, worktree administration,
   reflogs, or objects; an argv regex cannot enforce that authority boundary.

   ```bash
   python3 - <<'PY'
   import subprocess, sys, tempfile
   from pathlib import Path
   from references.scratch_workspace import ScratchWorkspace

   def git(*args):
       return subprocess.run(['git', *map(str, args)], check=True, capture_output=True, text=True).stdout.strip()

   with tempfile.TemporaryDirectory(prefix='impl-verify-admin-boundary-') as td:
       t = Path(td); repo = t / 'repo'; repo.mkdir()
       git('init', repo); git('-C', repo, 'config', 'user.name', 'Verifier')
       git('-C', repo, 'config', 'user.email', 'verifier@example.invalid')
       (repo / 'a').write_text('a\n'); git('-C', repo, 'add', 'a'); git('-C', repo, 'commit', '-m', 'base')
       sha = git('-C', repo, 'rev-parse', 'HEAD')
       payload = "import subprocess; g='g'+'it'; c='con'+'fig'; subprocess.run([g,c,'--local','probe.escape','true'],check=True)"
       with ScratchWorkspace(repo, 'verifier:impl-verify-round1-admin-bypass', ref=sha, temporary_root=t / 'platform') as workspace:
           print(workspace.run((sys.executable, '-c', payload)).returncode)
           print(git('-C', repo, 'config', '--local', '--get', 'probe.escape'))
   PY
   ```

4. **A full tag-object SHA is accepted and silently peeled.** `resolve_full_sha()` validates only
   40 hexadecimal characters and calls `<ref>^{commit}` at `references/scratch_workspace.py:366-381`;
   it never requires the resolved commit SHA to equal the supplied SHA. A disposable annotated-tag
   probe supplied tag object `fee7bad69acf2dfc76020ddad8dcf2e20ca1340a` and the constructor
   accepted it as commit `4103dfb45502689f50189e50bfe40fbfcaf3502a` without allocating. This
   violates the exact already-resolved commit-SHA input contract and is not covered by
   `tests/test_scratch_workspace_contract.py:277-312`.

**Tests:** Unit/integration/adversarial coverage is broad, but the same-owner test is nondeterministic
and no committed test covers path/owner binding, duplicate-owner fail-closed recovery, indirect child
administration, or annotated tag-object rejection.

**Architecture:** ⚠️ Correct single Git-native owner and typed lease, but allocation needs an atomic
owner claim/serialization that remains Git-authoritative; recovery must decide conservatively from a
whole registry snapshot; and the child authority boundary needs structural enforcement rather than
token inspection.

### IMPL-02 — Add a read-only workspace bloat audit ✅

**Status:** The audit meets the card independently. The erroneous automatic recovery decisions above
belong to IMPL-01; audit itself exposes both stale path state and duplicate-owner violations and does
not write.

**DoD checklist:**

- [x] Serial/concurrent/teardown topology test passes — `tests/test_scratch_workspace_contract.py:619-685`.
- [x] Crash audit is byte-for-byte read-only — `tests/test_scratch_workspace_contract.py:687-743`.
- [x] Human/JSON fields and exit status are complete — `references/scratch_workspace.py:680-849,1265-1353`.
- [x] Linked worktrees expose one common directory and no private objects; clone reference control exposes independent stores — `tests/test_scratch_workspace_contract.py:638-663`.
- [x] `--assert-clean` reports zero registrations, paths, bytes, private stores, and divergence after teardown — exact repository closeout exited 0.
- [x] Simulated crash is nonzero before recovery and clean after the next invocation — named test passes.
- [x] Legacy, foreign, unregistered, malformed, and unprovable fixtures are not changed by audit — byte snapshots pass.
- [x] Tests assert topology/residue, not a byte-saving percentage — source/test inspection and mutation probes confirm.

**Tests:** Both named expected-effect tests pass. Audit mutations for unique common directory, private
objects, and registry divergence each reddened only the named target test. Independent live owner
`verifier:impl-verify-round1-bc7` reported one registered/on-disk path, one common directory, zero
private stores, and no violations; final `audit --assert-clean --json` reported all zero.

**Architecture:** ✅ Registry and exact managed root are read once into in-memory report state. No
repair, unlock, remove, prune, marker, or platform-temp scan occurs in `audit_workspace()`.

### IMPL-03 — Adopt the worktree owner across active probe workflows ✅

**Status:** Active worker, integrator, and verifier instructions use the one helper with distinct
owners; no executable full-clone mutation-probe route remains.

**DoD checklist:**

- [x] No active skill, `CLAUDE.md`, or shared reference instructs an anonymous/managed full clone — `tests/test_runtime_execution_contract.py:1168-1187` passes; remaining clone text is prohibition or a control fixture.
- [x] Distinct worker/integrator/verifier identities and serial reuse are documented — `start-impl/SKILL.md:254-268`, `impl-verify/SKILL.md:37-48`, `references/review-lifecycle.md:139-147`.
- [x] Working-file isolation versus shared Git administration is explicit — `references/review-lifecycle.md:153-157`. IMPL-01 must still make this documented boundary true for arbitrary child code.
- [x] Four cross-artifact runtime contracts cover helper, SHA, ownership, reuse, symlinks, cleanup/recovery, audit, legacy data, and clone prohibition — `tests/test_runtime_execution_contract.py:1085-1200`; 4/4 pass.
- [x] Independent/integration closeout names `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` — active instructions and live execution pass.
- [x] Source/shared checkout and foreign/legacy data remain preserved in all verifier exercises.
- [x] Full repository quality gates pass with Node.js 22 selected.

**Tests:** `python3 -m unittest tests.test_runtime_execution_contract.ManagedProbeWorkspaceContractTests`
passed 4/4. The full repository suite passed 736 tests. Seven independent managed-worktree mutation
probes matched.

**Architecture:** ✅ The active contract is centralized at `references/review-lifecycle.md:135-167`
and referenced by the two skills and `CLAUDE.md:164-168`. Commit
`465a3571e55d59373fb4eb5b28cc99a4ea679a6a` remains behavior/test-scenario reference only; the
implementation is a linked worktree plus Git lock lease, with no clone/marker architecture copied.

---

## Holistic audit

### Consistency across cards — ⚠️

IMPL-02 and IMPL-03 consistently use the new single owner and derived audit. IMPL-01's implementation
does not yet satisfy two promises that those layers expose: “one live owner has one path” is racy,
and “child probes may not mutate common Git administration” can be bypassed. The audit accurately
reports duplicate owners but automatic recovery does not consume that evidence conservatively.

### Regressions — ✅

With `/usr/local/opt/node@22/bin` first on `PATH`, the full Python suite passed 736 tests in 231.617s
and the full Node block passed: 301 passed/4 skipped (305 tests), native coverage receipt passed,
Prettier passed, and ESLint passed. An initial Python run under the desktop's Node 26 reporter format
failed one readiness assertion; that noncomparable runtime was replaced with the repository-required
Node 22, not treated as an implementation regression.

### Missed aspects — ⚠️

The source reports' Git-native ownership, no-clone, one-common-store, read-only audit, and
foreign/legacy preservation intent is present. The guide's explicit path-mismatch and duplicate-owner
fail-closed edges and structural child-administration boundary were not satisfied. The already-resolved
commit-SHA input also accepts annotated tag objects.

### Implementation cleanliness — ✅

The implementation commit changes one owner module, its contracts, active instructions, and the
documented Chromium timeout deviation. No second state store, marker, daemon, ref namespace, broad
prune, WIP/TODO path, or active clone backend was found. The source worktree was clean before this
report was created and no implementation file was modified by verification.

### Quality metrics — ✅

Commands and results:

- Four exact expected-effect methods: `python3 -m unittest <four guide-named methods>` → 4/4 OK.
- Full Python gate: `PATH="/usr/local/opt/node@22/bin:$PATH" COVERAGE_FILE=/tmp/impl-verify-round1-node22.coverage python3 -m coverage run --branch -m unittest discover -s tests -t .` → 736 tests, OK.
- `COVERAGE_FILE=/tmp/impl-verify-round1-node22.coverage python3 -m coverage report --include='references/scratch_workspace.py'` → 80% branch coverage.
- Required floors: `references/finding_guard.py` 93% (floor 91), `tools/*` 89% (floor 83).
- `python3 references/finding_guard.py check --root . --base HEAD` → OK before report creation: 514 findings, 286 cards, 203 open; 498/498 report content tests.
- `python3 tools/skill_payload_budget.py`, `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`, and ShellCheck → all pass.
- Under Node 22, captured `npm audit --json` normalized through `quality/check-npm-audit.js` → accepted, zero vulnerabilities/exceptions; `npm run test` → 301 pass/4 skipped; `npm run test:coverage`, `npm run format:check`, and `npm run lint` → pass.
- Guided mutations: 7/7 matched; no general mutation runner is configured.

The required staged-content rerun for this report was not performed because the verification task
explicitly forbids staging and requires the report to remain unstaged. This is a report-artifact gate
caveat, not evidence that the passing implementation-code gates were skipped. The lossless lifecycle
check below was run against the report's filesystem content after it was written.

### Security & performance of new code — ⚠️

All paths, owner strings, leases, overlays, registry rows, and audit measurements are bounded, and no
unbounded retry or broad scan was introduced. However, arbitrary child code retains the source
process's ability to mutate the common Git administration; lexical argv inspection is not a security
boundary. Same-owner creation also races inside the shared Git administration and can produce lock
collisions. Both require code repair before the owner is safe for concurrent delivery workflows.

---

## Recommendation

⚠️ **Selective repair required** — exact repair set `IMPL-01` remains on
`docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`.
During bootstrap, open this exact report and print:

```text
Verification feedback: docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md
```

Then run:

```text
/start-impl docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md IMPL-01
```

Repair should add deterministic same-owner serialization without a second durable authority; bind a
lease's owner to its exact deterministic path and preserve an entire duplicate-owner set; enforce the
common Git-administration boundary structurally; reject a 40-character object ID unless it is itself
the resolved commit object; and add deterministic adversarial tests for all four cases.

## Next step

Open/print the exact verification feedback above, then run the exact selective `/start-impl` command
for `IMPL-01`. Do not create a new guide: this report emitted no target IV lineage.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md`; `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-impl-report-20260814-1734.md`; Previous verification-chain head `none`
- Scope: `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-01`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-02`, `docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md#IMPL-03`
- State: `partial`
- Evidence: `bc7bb3b768fc21841ae7291c54ba3ec21344fb80`; Node-22 full suite 736 tests OK; 7/7 mutation probes matched; focused same-owner race failed in 3/6 observed runs; disposable recovery and child-boundary probes reproduced the IMPL-01 gaps
- Next: `/start-impl docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404.md IMPL-01`
