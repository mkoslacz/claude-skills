# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-15 19:37:27 +0200
- **Branch:** `main`
- **Commit:** `30e54449315d5dbdc67eabf9dd5189241bb2b9da` — `docs: record managed probe implementation [IMPL-01, IMPL-02, IMPL-03]`
- **Impl guide:** `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`
- **Implementation report:** `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538-impl-report-20260815-1858.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`
- **Source reports:** `docs/audits/latest-changes-review-20260815-1511.md`
- **Reviewer:** Codex (fresh independent `impl-verify` skill run)
- **Toolkit version:** 8.1.0
- **Reasoning tier applied:** verification high → `gpt-5.6-sol` / inherited xhigh; implementation report records IMPL-01 and IMPL-02 high → `gpt-5.6-sol` / xhigh, and IMPL-03 economy → `gpt-5.6-luna` / xhigh.
- **Managed-probe capacity evidence:** not applicable to this verifier invocation because neither exact input supplied a runnable target-relative mutation-spec artifact. The fixed route, its explicit three-limit envelope, conservative estimate/method, pre/post measurements, concurrent owners, and refusal evidence were independently exercised by the 130-test focused suite, including `tests.test_managed_probe_entrypoint_contract`.
- **Managed-probe owner closeout:** not applicable because this verifier did not invent or run an unspecified mutation probe. Focused foreign-repository/concurrency contracts proved exact owner-local closeout, including clean pre-allocation refusal, peer preservation, duplicate-owner non-claims, and post-join zero.
- **Source-integrity evidence:** the worktree was clean at the start commit and remained clean after the focused and full gates. `test_cli_resolves_installed_runner_and_preserves_foreign_source` independently compared source status, tracked/untracked bytes, index, local/common Git configuration, refs, and worktree registry across the installed-toolkit foreign-target route; the hostile hook/attribute tests also passed.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` exited 0 after all tests with `managed_registered_count=0`, `managed_path_count=0`, `logical_bytes=0`, `allocated_bytes=0`, `private_object_stores=[]`, `registry_path_divergence=[]`, and `violations=[]` at `2026-08-15T17:35:33.011173+00:00`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 acceptable integration deviation |
| 🗑️ No longer needed | 0 |
| Total DoD points | 20 |
| DoD points met | 20 (100%) |
| Tests required | 10 scenario families |
| Tests existing | 10 (100%) |
| Tests passing | 130/130 focused; 800/800 full Python; 301/301 non-skipped Node (4 deliberate skips) |
| Branch coverage (changed executable files) | 72.3% across `references/scratch_workspace.py` and `tools/probe_runner.py`; configured repository floors pass at 92% for `references/finding_guard.py` and 86% for `tools/*` |
| Mutation score (changed files) | N/A — no general mutation runner is configured; focused admission, route, permission, recovery, and sanitation mutation contracts pass |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculation: `(3 × 1.0 + 0 × 0.5) / (3 - 0) × 100 = 100%`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01` | verified | implementation `edadfb17c5d2221a6cd85d6099c1225e2c9f9bf6`; independently inspected `references/scratch_workspace.py`; all 27 managed-entrypoint and 19 scratch-workspace contracts passed inside the 130-test focused run. |
| `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02` | verified | implementation `edadfb17c5d2221a6cd85d6099c1225e2c9f9bf6`; active instruction and runtime-contract sweeps passed, with one fixed toolkit-resolved grammar and global audit only after join. |
| `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03` | verified | `.claude/settings.json:50`; clone permission and executable-variant regression contracts at `tests/test_lightweight_contract.py:599` and `tests/test_lightweight_contract.py:1488` passed. |

## Verification chain

- Report under test: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538-impl-report-20260815-1858.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538-verify-report-20260815-1937.md`
- Attempted set: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`
- Re-measured set: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`
- Cumulative verified set: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`

No independently runnable byte-exact mutation spec was supplied by either exact input, so this verifier did not invent a probe or use an alternate direct-runner route. The implementation report's probe rows were treated as implementation evidence only; the focused contracts and full gates were independently re-executed.

---

## Per-card verification

### IMPL-01 — Add the managed probe entry point and bounded concurrent admission ✅

**Status:** Fully implemented at the intended shared mechanism, closing LCR-01 and LCR-02 without adding a clone, private checkout backend, marker, ref, daemon, sweeper, shared-config write, or second lifecycle registry.

**DoD checklist:**

- [x] Fixed CLI works outside the toolkit against a disposable foreign repository and resolves the runner from the toolkit module — `references/scratch_workspace.py:3240`, `references/scratch_workspace.py:3319`, `tests/test_managed_probe_entrypoint_contract.py:219`.
- [x] Each spec reaches the argv-only child only through `ScratchWorkspace.run()`; source status/bytes, index, configuration, refs, and Git administration remain stable — `references/scratch_workspace.py:3100`, `references/scratch_workspace.py:3430`, foreign/hook/attribute E2Es at `tests/test_managed_probe_entrypoint_contract.py:219`, `:306`, `:448`, and `:530`.
- [x] The managed checkout is a linked worktree sharing the source common object directory, with no clone/private backend or durable non-Git lifecycle state — `references/scratch_workspace.py:2623`, `tests/test_scratch_workspace_contract.py:1591`.
- [x] Capacity refusal precedes managed-root creation and `git worktree add`, reports estimate/inputs, and leaves zero registration/path/bytes — admission at `references/scratch_workspace.py:2636`; limits/refusal at `:2757`; allocation begins at `:2806`; tests at `tests/test_managed_probe_entrypoint_contract.py:596` and `:1081`.
- [x] Estimation covers pinned tracked materialization plus immutable declared spec/overlay bytes and fails closed for unsafe filters, transforms, submodules, sparse inputs, and LFS materialization — `references/scratch_workspace.py:1860`, `:2236`; tests at `tests/test_managed_probe_entrypoint_contract.py:1601` and `:1645`-`:1732`.
- [x] Two distinct owners execute concurrently; duplicate/third-owner refusals preserve peers and allocate no refused owner — `tests/test_managed_probe_entrypoint_contract.py:1446`, `:1558`.
- [x] Registry serialization ends before probe execution, proven by the overlapping barrier contract — allocation transaction at `references/scratch_workspace.py:2636` ends before `ScratchWorkspace.run()` launches at `:3100`; concurrency test at `tests/test_managed_probe_entrypoint_contract.py:1446`.
- [x] Success, failure, exception, `SIGINT`, and `SIGTERM` clean exactly; `SIGKILL` leaves typed recoverable evidence — `references/scratch_workspace.py:3147`; `tests/test_scratch_workspace_contract.py:1659` and `:1759`.
- [x] Relocation recovery is driven only by the current Git registry and exact prior-digest leases, preserving live, malformed, unregistered, and foreign controls byte-for-byte — `references/scratch_workspace.py:867`, `:1165`; tests at `tests/test_managed_probe_entrypoint_contract.py:1734` and `:1871`.

**Tests:** Unit, concurrency, foreign-repository E2E, relocation, mutation, source-integrity, and Darwin boundary contracts all exist and pass; 46 directly relevant managed/scratch tests passed.

**Edge cases:** Empty/invalid specs, missing/symlink/sparse inputs, estimate/measurement failure, duplicate owner, third-owner cap, setup/add failure, child failure, signals, relocation ambiguity, live foreign controls, external attributes, and hostile hooks are covered.

**Architecture:** Correct. Git's worktree registry plus typed lease remains the only durable authority; the production CLI is one thin orchestrator over `ScratchWorkspace.run()`.

### IMPL-02 — Route active worker, integrator, and verifier instructions through `run-probes` ✅

**Status:** Fully implemented, closing LCR-01's active-instruction route and aligning worker, integrator, verifier, lifecycle, and report-evidence language.

**DoD checklist:**

- [x] Active skill/reference instructions expose no executable direct `probe_runner.py --spec` route and no caller-owned `ScratchWorkspace.operation()` subprocess route — `tests/test_runtime_execution_contract.py:1313`.
- [x] Worker, integrator, and verifier examples carry the exact fixed toolkit-resolved grammar and name it as the sole route — `start-impl/SKILL.md:248`, `impl-verify/SKILL.md:40`, `references/review-lifecycle.md:148`; contract at `tests/test_runtime_execution_contract.py:1346`.
- [x] Unique role-qualified owners, peer-preserving owner-local closeout, terminal join, and post-join global audit order are explicit — `start-impl/SKILL.md:248`-`:265`, `impl-verify/SKILL.md:40`-`:52`, `tests/test_runtime_execution_contract.py:1284` and `:1359`.
- [x] Implementation/verification report templates require limits, estimate/method, observed pre/post bytes, concurrency/refusal, source integrity, and final audit — `start-impl/SKILL.md:395`-`:400`, `impl-verify/SKILL.md:286`-`:291`, contract at `tests/test_runtime_execution_contract.py:1398`.
- [x] Static/runtime tests reject direct-runner execution, operation bypass, clone routes, owner reuse, premature global zero, and missing evidence — `tests/test_runtime_execution_contract.py:1313`-`:1437`.
- [x] Installed-toolkit path resolution is independent of target cwd/layout — canonical text at `references/review-lifecycle.md:154`; foreign-layout E2E at `tests/test_managed_probe_entrypoint_contract.py:219`.
- [x] Runtime-neutral tier/capability language, attribution rules, lifecycle schemas, and context budgets remain intact — focused runtime/lightweight contracts and the payload-budget gate pass.

**Tests:** All static route, lifecycle ordering, report field, foreign-layout, runtime-neutrality, and mutation contracts passed in the 130-test focused suite.

**Edge cases:** A worker finishing while peers remain live, an interrupted agent, a refused admission, and post-join global-zero ordering are all represented in active text and tests.

**Architecture:** Correct. The canonical lifecycle reference owns the full boundary; the two skills repeat only their runnable role-specific contract. Removing the active direct-runner permission in `.claude/settings.json` was outside IMPL-02's declared file list, but is an acceptable integration-level narrowing directly supporting the sole-route requirement. It added or broadened no permission and is not a material defect.

### IMPL-03 — Remove the retired local-clone approval boundary ✅

**Status:** Fully implemented, closing LCR-03.

**DoD checklist:**

- [x] The exact retired `Bash(git clone --local*)` permission is absent — `.claude/settings.json:50`-`:68`; the guide's exact `rg` returns no matches.
- [x] The focused contract scans active agent permission files and rejects direct, short-option, global-option, wrapper, and bare executable clone approvals — `tests/test_lightweight_contract.py:599`, `:1488`, `:1526`.
- [x] No permission was added or broadened. The only additional removal was the directly related child-runner approval, a fail-closed enforcement of IMPL-02's sole-entrypoint contract; the baseline allowlist remains unchanged.
- [x] Active no-clone and no-private-object-store contracts pass — `tests/test_runtime_execution_contract.py:1313`, `tests/test_scratch_workspace_contract.py:1591`.

**Tests:** The current configuration passes; injected historical prose remains ignored; injected `git clone`, `git clone --local`, `git clone -l`, combined short options, wrapper/global-option variants, and direct-runner permissions are rejected.

**Edge cases:** Historical reports/guides remain immutable and are excluded from executable permission scans; differently spelled active clone approvals are covered.

**Architecture:** Correct. Permission hygiene remains in `.claude/settings.json` with the existing lightweight-contract family as the regression boundary.

---

## Holistic audit

### Consistency across cards — ✅

The executable interface, active instructions, permission boundary, JSON evidence, and tests agree on one toolkit-resolved `run-probes` route. IMPL-01 supplies the mechanism, IMPL-02 supplies all active consumers, and IMPL-03 removes the retired clone approval. Owner-local closeout remains distinct from the post-join global-zero audit.

### Regressions — ✅

- Focused: `python3 -m unittest -v tests.test_scratch_workspace_contract tests.test_managed_probe_entrypoint_contract tests.test_runtime_execution_contract tests.test_lightweight_contract` → 130 tests, all passing in 119.577 s.
- Full Python: `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 800 tests, all passing in 250.439 s.
- Node 22.22.3: `npm run test` → 305 tests, 301 passing, 4 deliberate skips, 0 failures; `npm run test:coverage` → passed with 305 tests.
- Build/static gates: Ruff format/check, mypy, shellcheck, Prettier, ESLint, skill payload budget, and normalized npm audit all pass.

### Missed aspects — ✅

LCR-01, LCR-02, and LCR-03 each map to and are closed by the verified cards. The 202 legacy references outside this target remain global-integrity inputs only; they were not reinterpreted as current scope. No source-audit intent was lost: sole safe execution, bounded pre-allocation admission/concurrency, exact recovery/foreign preservation, and clone permission hygiene all landed.

### Implementation cleanliness — ✅

The implementation commit changes only its declared/conditional mechanism, instruction, permission, fixture, and test surfaces. `tools/probe_runner.py` changed only after the documented compatibility failure and exports pure preflight helpers; it remains a child detail. No clone backend, private object-store backend, marker, extra ref, daemon, second registry, sweeper, shared Git-config write, debug code, or WIP route was introduced. The verification worktree was clean at `30e54449315d5dbdc67eabf9dd5189241bb2b9da` before this report was created.

### Quality metrics — ✅

- `references/finding_guard.py`: 92% combined coverage, floor 91%.
- `tools/*`: 86% combined coverage, floor 83%.
- Changed executable implementation pair: 72.3% branch coverage and 80.2% combined line/branch coverage; the repository defines no changed-file floor for `references/scratch_workspace.py`.
- No general mutation runner is configured. Focused mutation-style contracts cover interface bypass, capacity ordering/limits, semantic preflight, attributes/hooks, owner closeout, relocation ambiguity, and permission spellings.

### Security & performance of new code — ✅

All CLI/path/owner/limit/spec inputs validate before allocation. Capacity admission holds the repository transaction across recovery, measurement, estimation, immutable declared-input snapshotting, and the short allocation mutation, then releases it before child execution. The two-owner barrier proves probes are not serialized behind peers; duplicate/third owners refuse without mutation. Exact typed leases and deterministic owner paths bound recovery/cleanup, while malformed, live, unregistered, ambiguous, and foreign data is preserved. Darwin sandboxing, transient hook/attribute neutralization, child HOME/TMP/cache routing, shared-Git administration denial, and post-remove absence checks remain intact.

---

## Recommendation

✅ **Implementation complete** — cumulative closure covers all three target cards, no target IV is open, and every global check is green.

The verifier was explicitly instructed not to stage or commit. Therefore the report remains an unstaged immutable file for the orchestrator, and the skill's staged-report content-level test rerun is intentionally unavailable under that operator constraint. The lossless guard is still run directly against the saved report before handoff.

## Next step

Run `/redo-code-review` in a new session to confirm the broader improvement, then `/session-wrap-up` to close the iteration.

## Handoff

- Source: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538-impl-report-20260815-1858.md`, Previous verification-chain head `none`
- Scope: `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03`
- State: `verified`
- Evidence: `30e54449315d5dbdc67eabf9dd5189241bb2b9da`; 130 focused and 800 full Python tests passed; Node 22 gates passed; final `audit --assert-clean --json` returned exact zero state
- Next: `none`
