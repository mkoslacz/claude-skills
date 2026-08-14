# Operator findings — Managed probe workspace lifecycle

**Toolkit version:** 7.3.0
**Generated:** 2026-08-14 09:34:31 +0200
**Source:** Operator conversation on 2026-08-14: persist the diagnosed `start-impl` probe-clone defect as a report and implementation guide in `claude-skills`, then provide a fresh-session handoff prompt.
**Target:** `claude-skills` at `d3370c153f4e4a8cd9af698915407f9a5b9e4af8`.
**Route:** `impl-guide conversation`, researched local-only intake.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Persist the diagnosed repeated `start-impl` probe-clone defect as a source report in the `claude-skills` repository. | E-01, E-02, E-03, E-05, E-06, E-08 | OP-01 |
| B-02 | Produce an implementation guide in the same repository that fixes the class systemically rather than changing one leaked directory. | E-01, E-03, E-04, E-05, E-06, E-07, E-09 | OP-01 |
| B-03 | Provide a paste-ready handoff prompt for a fresh implementation session in `claude-skills`. | E-01, E-10, E-11 | Delivery requirement: satisfied by the guide Handoff and the operator-facing response; it does not mint a second product finding. |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation, current request on 2026-08-14 | The operator explicitly requests the report, implementation guide, and a handoff prompt in the `claude-skills` repository. | observed | B-01, B-02, B-03; OP-01 |
| E-02 | operator | Conversation, immediately preceding diagnosis on 2026-08-14 | The operator identifies repeated `start-impl` use within one session as the amplification concern and requires a systemic reading of the defect. | observed | B-01; OP-01 |
| E-03 | local | `start-impl/SKILL.md:248-267` at `d3370c1` | `HOW TO IMPLEMENT A CARD` gives each implementing agent `git clone --local . "$(mktemp -d)/probe"` and relies on the prose instruction `delete it when you are done`; allocation therefore happens inside the per-card worker procedure, not once at the attempt boundary. | observed | B-01, B-02; OP-01 |
| E-04 | local | `references/review-lifecycle.md:169-176` at `d3370c1` | Clone isolation is necessary: probes mutate a checkout, prior concurrent mutation of one shared tree produced clean restores with false measurements, and a worktree is rejected because `core.symlinks=false` breaks the repository symlink contract. | observed | B-02; OP-01 |
| E-05 | local | `tests/test_runtime_execution_contract.py:278-304,1350-1372` at `d3370c1` | The executable contract pins the phrases `use your own scratch clone` and `delete it when you are done`; it does not execute a lifecycle owner, bound allocations, or assert that temporary directories disappear. | observed | B-01, B-02; OP-01 |
| E-06 | history | Git commit `2b0f759c` and `git blame -L 248,265 -- start-impl/SKILL.md` | The anonymous clone route was introduced on 2026-08-06 as the repair for agents violating the shared-tree mutation ban. The repair solved isolation but added no mechanically owned cleanup boundary. | observed | B-01, B-02; OP-01 |
| E-07 | history | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-07`; successor guide `...-impl-guide-20260806-2039.md#IMPL-8` | One earlier cycle named the probe-isolation subject, implemented the per-agent local-clone route, and emitted no later resource-lifecycle finding. This intake is the first measured lifecycle/amplification recurrence, so the subject-recurrence stop gate is not reached. | observed | B-02; OP-01 |
| E-08 | runtime | `getconf DARWIN_USER_TEMP_DIR`; live `find` and `lsof` on 2026-08-14; DIX scan recorded in `AI/Sessions/2026-08-14-0908-codex-claude-temp-leak.md` | The user temp root contains 21 `tmp.*/probe` directories with no open handles. The same-day DIX scan measured them at about 74.5 GB nominal in aggregate, about 3.36 GB each. Nominal size includes hard-linked or cloned data and is not a promise of equal physical reclaim. | observed | B-01; OP-01 |
| E-09 | local | `python3 references/finding_guard.py open --root .` filtered for `probe`, `scratch`, `clone`, `mktemp`, and temporary-workspace terms | No current open finding names this resource-lifecycle defect; a new `OP-nn` identity is required rather than binding the plan to a nearby closed isolation finding. | observed | B-02; OP-01 |
| E-10 | memory | `AI/Sessions/2026-08-14-0912-codex-start-impl-probe-amplification.md` | The verified boundary is one managed workspace per concurrently active owner, reused serially, with orchestrator-owned cleanup and crash recovery; deletion of the current legacy directories is a separate operation. | observed | B-02, B-03; OP-01 |
| E-11 | memory | project memory `feedback_plan_impl_separate_sessions.md` | A session that emits an implementation guide stops at handoff; implementation starts from the exact guide in a fresh session. | observed | B-03 |
| E-12 | local | `AGENTS.md`, `CLAUDE.md`, and `README.md` at `d3370c1` | Repository-facing lifecycle artifacts are English, live under `docs/audits/` and `docs/impl-guides/`, cite exact identities, pass `finding_guard.py`, and are committed without unrelated changes. | observed | B-01, B-02, B-03 |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-03 and E-05 state that agents delete scratch clones when done; E-08 observes 21 abandoned clones without live handles. | A prose cleanup obligation cannot be accepted as the lifecycle control or Definition of Done. | Preserve the isolation requirement from E-04, but replace anonymous allocation and prose deletion with one executable owner that bounds, reuses, tears down, and safely reaps only its own marked workspaces. | resolved |

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-03, E-12 | The exact target is the local `claude-skills` repository and its probe workflow. | cleared |
| G-ACCEPTANCE | E-03, E-05, E-08, C-01 | Acceptance is independently checkable: allocations are bounded per live owner, sequential probes reuse one workspace, every catchable exit leaves no owned workspace, and a later invocation reaps stale marked workspaces while preserving live and unmarked paths. | cleared |
| G-REFERENCE | E-01, E-03, E-04 | No promised external reference is missing; the named repository and local runtime supply the governing evidence. | not-triggered |
| G-INJECTION | E-03 through E-12 | No unauthored source addressed the agent with an instruction. | not-triggered |
| G-CONFLICT | C-01 | The observed residue resolves the conflict against prose-only cleanup without weakening isolation. | cleared |
| G-EVIDENCE | E-03 through E-09 | Every material conclusion has observed code, test, history, or runtime evidence. | cleared |
| G-WEB | E-03 through E-09 | Web: skip. No unstable, externally governed, or high-stakes external claim controls the finding; current local and canonical evidence is sufficient. | not-triggered |
| G-DECISION | E-04, E-08, C-01 | Removing isolation and retaining anonymous per-probe clones are both rejected by observed failures; the remaining scope is the managed lifecycle of isolated clones. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | critical | runtime resource lifecycle | The probe workflow creates an anonymous `$(mktemp -d)/probe` clone from a procedure that may run per card and per agent, while cleanup is only a natural-language instruction. Repeated cards, concurrent workers, repair attempts, and independent verification therefore multiply repository-sized temporary trees; 21 abandoned clones reached about 74.5 GB nominal on the observed host. Keep isolated clones, but replace the anonymous call site with one lazy managed workspace per concurrently active owner, reuse it for that owner's serial probes, clean it after success, command failure, and catchable termination, and safely reap only stale marked workspaces on a later invocation after crashes. Live, unmarked, path-escaping, and symlinked targets must never be deleted. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01` | managed probe workspaces are bounded per active owner, reused across serial probes, removed on every catchable exit, and safely recovered after a simulated crash without touching live or unmarked paths | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_serial_probes_reuse_one_workspace tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_all_catchable_exit_paths_remove_owned_workspace tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_next_run_reaps_only_stale_marked_workspaces` | command fails because `tests.test_scratch_workspace_contract` and a managed scratch-workspace runner do not exist; the active instruction executes one new anonymous `mktemp` clone per use, and the observed host contains 21 abandoned `tmp.*/probe` directories |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Add a shared executable scratch-workspace owner; route implementing-agent and independent-verification probes through it; replace phrase-only lifecycle assertions with behavioral allocation, cleanup, recovery, and path-safety tests. | Run the three expected-effect tests, the runtime-execution contracts, the full Python quality gates, and `finding_guard.py`; independently mutate or remove the lifecycle control and confirm the named tests redden. | E-03 through E-09; no material assumptions. | Deleting the 21 legacy anonymous directories; deleting `claude-501`; changing probe semantics; allowing probes in a shared working tree; adding a daemon, repository registry, or second lifecycle state store. |

## Handoff

- Source: `operator request 2026-08-14; conversation diagnosis; AI/Sessions/2026-08-14-0912-codex-start-impl-probe-amplification.md`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `d3370c1; start-impl/SKILL.md:255; tests/test_runtime_execution_contract.py:300-301; commit 2b0f759c; 21 live tmp.*/probe directories with no open handles; same-day DIX measurement about 74.5 GB nominal`
- Next: `/impl-guide docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md critical`
