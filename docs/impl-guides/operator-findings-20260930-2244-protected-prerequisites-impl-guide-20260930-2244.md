# Implementation guide — protected measurement prerequisites

**Toolkit version:** 15.3.0
**Source:** `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md`
**Generated:** 2026-09-30T22:49:09
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`
**Parent cycle:** `docs/impl-guides/review-cycle-protected-prerequisites-20260930-2244.md`
**Acceptance sweep:** none

## Subject history and triage

One shared workspace/measurement boundary owns all three outcomes; keep one implementation card to avoid concurrent edits to its lease and sandbox plumbing. Existing 20260928 diagnostics introduced ordinary measurement, but contain no lifecycle card/outcome for outside-Git temporary storage or child ps; subject attempted-cycle count 0, paperwork-path count 0. The Asystent consumer intake is prerequisite evidence, not this subject's attempt. No rejection/landed/discharged row, scope addition or version change is proposed.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| OP-01 | ProtectedWorkspace.handle → managed_measurement.run_measurement → ScratchWorkspace; Agent 1 | Real temporary directory has no Git root; owned resource disappears. | Orchestrator |
| OP-02 | Explicit public measurement capability → native child profile; Agent 1 | Genuine ps sees caller PID; caller stays confined. | Orchestrator |
| OP-03 | Public dynamic-tool schema, prompt bridge and measurement docs; Agent 1 | Cheap preflight and unchanged consumer selectors; native evidence retained. | Orchestrator, then protected independent owners |

## Cards

### IMPL-1: Repair the protected measurement prerequisite boundary

**Source:** `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-01`, `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-02`, `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — Protected measurement resources
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4150 tests across 80 modules; `python3 tools/concurrent_test_run.py`; reachable baseline `636e9fc3c0ec7fbd7dca95fa9a1a5e0a58e89f2b`, retained `docs/diagnostics/evidence/protected-followup-validation-20260928.json`. Historical run exit 1, documentation-only correction verified by scoped 91/91 rerun; not asserted as an all-green full run. Current full run is owed after integration; no ceremonial before rerun. Modules: unmeasured.

#### Context

E-03 in the source is the fresh public-handler native baseline; its fixture admission is not an independent verdict. No product defect or cause of the original consumer 77/78 is inferred. Source requirements remain conjunctive: valid temp and genuine process observations must coexist with the existing protection, resource accounting and cleanup. Use explicit request capabilities so new permissions are visible in the generated tool and evidence; reject unknown/invalid requests before allocation. Preserve default probe behavior.

#### Reading at guide time

Local code reading: `references/scratch_workspace.py::_child_environment` redirects all temporary selectors into `.scratch-child-tmp` under the leased checkout; `tools/protected_workspace.py` exposes no temporary/process capability, and `tools/managed_measurement.py` records the unchanged native result. `references/full-measurements.md` names the ordinary public route. The bootstrap defect is in `tools/inner_redispatch.py::cycle_ledgers`, covered by `tests/test_inner_redispatch.py`; unrelated duplicate metadata must be filtered before exact-parent validation.

`docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-01` — An admitted protected owner calls `plumbrule_workspace` action `run-measurement`, kind `reading`, requesting outside-Git temporary storage, with Python `tempfile.TemporaryDirectory()` followed by `git -C <resolved temporary directory> rev-parse --show-toplevel`; inspect the native status and path, then owner cleanup and source/Git integrity.

Value at emission: Fresh public broker diagnostic: git exit 0 and root equals managed checkout; command exit 1; clean owner closeout.

`docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-02` — An admitted protected owner calls the same public `run-measurement` path with explicit process observation, runs the genuine `/bin/ps -p <own PID> -o pid=,ppid=,command=`, and checks native exit zero plus its own PID; an ordinary write attempt outside granted roots remains denied.

Value at emission: Fresh public broker diagnostic: PermissionError for /bin/ps; command exit 1; clean owner closeout.

`docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-03` — An admitted protected owner executes the documented prerequisite command through public `run-measurement` before running the exact four unchanged consumer unittest selectors listed below; retain native stdout/stderr/status, pinned consumer head, limits, source/Git integrity and cleanup on passing and failing commands.

Value at emission: No documented supported capability/preflight for these prerequisites; historical unchanged gate: 2367 tests, three failures plus one error; ordinary gate: 2367 tests and 8/8 stages passed.

#### What to do

1. Extend the existing managed owner/lease mechanics to supply a real external temporary area for an explicitly requested ordinary measurement. Derive ownership from the existing Git lease; cover capacity, audit, stale recovery, rollback and teardown, without a parallel registry. Reject unsafe/symlink/in-checkout placement before launching a command. Do not disguise Git discovery.
2. Expose explicit narrow process observation in the same public request. Use the actual root-owned system ps, with no mock, copied substitute, arbitrary executable exception or blanket caller/verifier unsandboxing. The measured local candidate is an exact `/bin/ps` execution-only exception; independently test retained parent/sibling write denials and surface the scope in evidence.
3. Document an exact cheap `run-measurement` preflight that creates/writes/removes a temp directory, observes actual `git rev-parse` no-root and real ps own PID, exits nonzero on any failed prerequisite, and runs before costly gates. Keep capacity/time/output bounds explicit. Integrate the schema, bridge, evidence and documentation without a new state store.
4. Preserve strict exact-parent cost/ledger admission while fixing the observed unrelated historical duplicate-field enumeration blocker in `tools/inner_redispatch.py`, with HEAD/index/worktree controls in `tests/test_inner_redispatch.py`. This prerequisite is recorded as a pre-admission bootstrap deviation, never as a successful ordinary writer launch or a refunded cost.
5. Add focused behavioral and real native-boundary tests including public schema/dispatch, success, native nonzero, timeout/cleanup, source/shared-Git/ref/config/hook/unrelated-file integrity, invalid capability and capacity refusals, and both granted/default behavior. Preserve the consumer tests verbatim. Hand back a reproducible four-selector command for the parent to run against the consumer pin through the public handler and for independent judgment.

Follow existing patterns in ScratchWorkspace, ProtectedWorkspace._measure, managed_measurement.run_measurement and tests/test_protected_measurement.py. Do not refactor unrelated machinery.

#### Scope
- Files: `references/scratch_workspace.py`, `tools/protected_workspace.py`, `tools/managed_measurement.py`, `tests/test_protected_measurement.py`, `tests/test_protected_codex_flow.py`, `tests/test_protected_workspace.py`, `tests/test_scratch_workspace_contract.py`, `references/full-measurements.md`, `references/managed-probe-worktrees.md`, `references/runtime-execution.md`, `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`
- New files: none unless a narrowly needed regression fixture belongs inside the listed test modules.
- Dependencies: none.

#### Definition of Done
- [ ] Ordinary package initialization no longer parses unrelated malformed ledgers as this cycle; a duplicate field that claims this exact parent remains refused in HEAD, index and worktree. Historical ledger bytes stay unchanged.
- [ ] Public requested temporary storage is writable and genuinely outside every Git checkout, without symlink/routing tricks; source, shared Git and unrelated paths remain protected.
- [ ] Existing capacity admission, owner lease, recovery/audit and teardown account for the complete owned resource on success and failure; no companion registry or leaked resource.
- [ ] Explicit capability executes genuine system ps with native exit/status/output, while the caller/verifier and other executables retain filesystem protections; no ps stub or test weakening.
- [ ] Cheap public preflight proves both prerequisites with native failure preservation before costly measurements; docs, dynamic schema, prompt bridge and evidence agree.
- [ ] Exact four unchanged consumer tests at `6841109ca9b6e72e5cc13decaaf6500f4a50917b` pass through the repaired protected route; retain before/after evidence and consumer integrity. This reading belongs to integration/independent verification, never a full consumer sweep.
- [ ] Focused affected modules pass; required integrated full test/coverage/quality gates and independent holistic review pass. Documentation corpus readers `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_lifecycle_gate_dispatch` are included by the unchanged full gate.

#### Edge cases
- Refused capacity or ambiguous/symlink/inside-Git temporary placement starts no measured command and neither deletes nor adopts unrelated files.
- Native nonzero and timeout keep failure output and remove only this owner's complete resources; another live owner remains intact.
- Requesting real ps never permits the measured caller or a different executable to write source, shared Git, hooks/config/refs or unrelated files through direct paths or aliases.

#### Test scenarios
- **Unit:** Invalid capability values are refused before allocation and the existing no-capability/probe contract stays unchanged.
- **Integration:** Real public preflight distinguishes outside-Git and ps prerequisites independently; disabling each relevant mechanism produces its own failed observation while restoration recovers success.
- **Integration:** All four original consumer selectors run without source/test/probe edits and retain genuine subprocess results; success/failure runs prove cleanup and source/Git integrity.

#### Dependencies
- Blocked by: none.
- Blocks: nothing.

## Execution plan

**Internal redispatch limit:** 1
Resolve runtime/workspace via references/runtime-execution.md. One agent owns the shared mechanism; the parent authors the guide and owns integration. Fresh protected independent owners judge and measure outcomes. This is one initial implementation attempt, not three finding attempts.

### Guide execution wave 1 (single owner)
- Relation forced by: file ownership — all three outcomes edit the same workspace and public measurement plumbing; tests read that same owner's bytes.
- **Agent 1 — Workstream A: Protected measurement resources** — IMPL-1 — files: `references/scratch_workspace.py`, `tools/protected_workspace.py`, `tools/managed_measurement.py`, `tests/test_protected_measurement.py`, `tests/test_protected_codex_flow.py`, `tests/test_protected_workspace.py`, `tests/test_scratch_workspace_contract.py`, `references/full-measurements.md`, `references/managed-probe-worktrees.md`, `references/runtime-execution.md`, `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted command: `python3 -m unittest tests.test_protected_measurement tests.test_protected_codex_flow tests.test_protected_workspace tests.test_scratch_workspace_contract`. A sandbox refusal is retained, not converted to pass. Parent runs the integrated full gate once; fresh verification owns its required independent full gate, because this toolkit has no full-gate reuse boundary.

## Handoff
- Source: `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md`
- Scope: `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-01`, `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-02`, `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-03`
- State: `planned`
- Evidence: `dd6154688f467f729cce31c70084c06f57187487`; fresh E-03 baseline; source history above.
- Next: `/start-impl docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`
