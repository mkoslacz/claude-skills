# Implementation guide — managed mutation probes over Git-fixture tests

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md`
**Generated:** 2026-10-06T11:14:52
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Both findings (`OP-01`, `OP-02`, medium) clear the filter and one card carries both, because OP-02's test executes the code OP-01 changes. None is proposed for rejection, `landed` or discharge. The subject is the probe child's temporary root. `tools/probe_runner.py` gained the `temp-root-contained` refusal as a deliberate repair (IV-04, `test_an_unobservable_empty_difference_is_refused_inside_the_child`), which converged; no earlier cycle attempted to give probes an external temporary root. Attempted-cycle count 0, paperwork-cycle count 0.

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01`, `OP-02` | `impl-verify/SKILL.md` `## MUTATION-PROBE WORKSPACE` and `references/worker-execution-protocol.md` → `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes …` → `main` → `_run_probes` → `ScratchWorkspace(capabilities=…)` → `run` → `_child_environment` (TMPDIR/TMP/TEMP) → `tools/probe_runner.py` `temp_root_containment`. Owner IMPL-1, through the parser option and `_run_probes` forwarding. | OP-01's `--help` reading lists `--capability`; OP-02's entry-point test scores a Git-fixture probe with the capability and refuses it without | orchestrator:integration (integrated whole-tree gate, once) |

## Cards

### IMPL-1: Let run-probes request external temporary storage

**Source:** `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01`, `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02`
**Severity/Priority:** medium (OP-01), medium (OP-02)
**Workstream:** A — Probe temporary root
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4763 tests across 98 modules; `python3 tools/concurrent_test_run.py`; measured at `3372d65fffb27dcb740fbaf282e7696afd2eff6d` by the independent verifier of `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-1006.md`, exit 0; `13e68e7f` and `cf2d0bf4` add only lifecycle reports. Modules: `tests.test_managed_probe_entrypoint_contract`, `tests.test_scratch_workspace_contract`, `tests.test_probe_runner`, `tests.test_runtime_execution_contract` unmeasured seconds.

#### Context

`run-probes` builds its `ScratchWorkspace` without capabilities (`references/scratch_workspace.py` `_run_probes`, around 6189-6213), so the child's TMPDIR/TMP/TEMP are always `<worktree>/.scratch-child-tmp` (`_child_environment`, 4372-4418) and `tools/probe_runner.py` refuses an empty difference as `temp-root-contained`. Tests that build Git repositories under the temporary root therefore cannot be probed: both verifications of the recovery eligibility guide recorded all five probes `refused` (`…-verify-report-20261006-0336.md`, `…-1006.md`). The lease capability `external-temporary-storage` already exists and the lease, sandbox `TEMP_ROOT` rule, child environment, placement checks and teardown all follow it; only the probe entry point never passes it, and `references/managed-probe-worktrees.md:103` says probes cannot use it. A clone route is forbidden by `test_active_instructions_expose_no_lower_level_probe_route`.

#### Reading at guide time

`docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` — `python3 references/scratch_workspace.py run-probes --help`

Value at emission: usage lists no `--capability` option at `13e68e7f`

`docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02` — `python3 -m unittest tests.test_managed_probe_entrypoint_contract` passes, including a new test asserting a scored verdict with `--capability external-temporary-storage` and `temp-root-contained` without it; with the capability plumbing reverted the new test fails

Value at emission: no such test

#### What to do

1. Add an optional `--capability` option to the `run-probes` subparser accepting only `external-temporary-storage` (default: none). Forward the chosen capabilities through `_run_probes` to `ScratchWorkspace`, to `_unallocated_owner_closeout` on the refusal path, and record them in the run's JSON evidence. Without the option every byte of behaviour and evidence stays as today.
2. Do not add `process-inspection` to probes and do not touch `tools/protected_workspace.py` (the Codex `plumbrule_workspace` `run-probes` action stays as is).
3. Update the prose that says probes never get the resource: `references/managed-probe-worktrees.md` (around line 103: a probe whose subject builds Git repositories under the temporary root may request it; capacity, audit and teardown as for ordinary measurements), the comment in `_child_environment`, and the `tools/probe_runner.py` module doc and `temp_root_containment` docstring. Document the option in prose only, never inside a full `run-probes … --json` command, so the fixed command grammar tests stay unchanged.
4. In `tests/test_managed_probe_entrypoint_contract.py`, beside `test_an_unobservable_empty_difference_is_refused_inside_the_child`, add a test whose probe subject is observed only by a test that creates a Git repository under `tempfile` and asserts on it: with `--capability external-temporary-storage` the verdict is not `refused` (the mutation reddens the predicted test) and the external directory is absent after a clean owner closeout; the same plan without the option is `refused` with `temp-root-contained`.

Follow the pattern in: `test_an_unobservable_empty_difference_is_refused_inside_the_child` and the external-temp tests of `tests/test_scratch_workspace_contract.py`.

#### Scope
- Files: `references/scratch_workspace.py`, `references/managed-probe-worktrees.md`, `tools/probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01`: `python3 references/scratch_workspace.py run-probes --help` lists `--capability` with the single choice `external-temporary-storage`.
- [ ] `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02`: `python3 -m unittest tests.test_managed_probe_entrypoint_contract` passes with the new test; with the forwarding in `_run_probes` reverted the new test fails.
- [ ] `tests.test_scratch_workspace_contract`, `tests.test_probe_runner` and `tests.test_runtime_execution_contract` pass unchanged in assertion content.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (`ruff format --check`, `ruff check`, `mypy`)

#### Edge cases
- Without `--capability` the child's TMPDIR is `<worktree>/.scratch-child-tmp` and the existing refusal test passes unchanged.
- An unknown capability value (for example `process-inspection`) is rejected by the parser before any allocation.
- After a run with the capability, the `<owner>-tmp` sibling directory does not exist and `scratch_workspace.py audit --assert-clean` reads zero managed bytes.

#### Test scenarios
- **Unit:** none beyond the parser rejection of an unknown value.
- **Integration:** the entry-point test scores the Git-fixture probe with the capability and refuses it without; reverting the forwarding makes the scored arm refuse.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one `standard` agent. All waves remain inside this guide's initial `/start-impl` attempt; its fresh verify completes one round.

### Guide execution wave 1
- **Agent 1 — Workstream A: Probe temporary root** — IMPL-1 — files: `references/scratch_workspace.py`, `references/managed-probe-worktrees.md`, `tools/probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate the writer's commit and run the integrated whole-tree gate once.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md`
- Scope: `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01`, `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02`
- State: `planned`
- Evidence: `cf2d0bf44cfbbab2175efec6b52848f0786084da`; source report committed through the staged-role gate; baseline 4763 tests at `3372d65f`
- Next: `/start-impl docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md`
