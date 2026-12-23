# Implementation guide — the unused --observer-json line goes

**Toolkit version:** 16.13.9
**Source:** `docs/audits/pragmatic-review-report-v183.md`
**Generated:** 2026-12-23 10:00:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md`
**First guide:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-1000.md`
**Acceptance sweep:** none

## Triage notes

`finding_guard.py open` lists `CR-01` of the source as unplanned, and the `medium` filter selects it. The planner re-ran its `Read how` at `b1789cb8cb3d451e03a7bd7cf2ddf10df5de617d`; it printed the recorded value.

| Finding | Disposition |
|---|---|
| CR-01 | IMPL-1: delete the flags, everything that exists only for them, their tests and their text |

### Reference patch

The planner wrote and ran the whole deletion: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/observer/prototype.patch`, SHA-256 `986b9af24fb369135831da5db2466376c1db2aa44673c4c4d2ba877a10ecddaf`. Unlike most prototypes it may be applied: `git apply` it in the writer's worktree, read every hunk against the card, and correct what differs. The card, not the patch, is the requirement.

### Points the prototype settled

1. **`main()` of the guard loses one level of indentation.** Its `try`/`finally` existed only to print the observer line. The body moves left by one level and no statement in it changes.
2. **`_ParsedArtifact` stays.** The worker pool still returns the artifact and its errors as values; only the counter field goes.
3. **`_argv_sha256` goes with the transcript.** Two live tests call it to compare a digest of an `argv` that the line above already compares directly. They keep the direct comparison.
4. **One live test sits in the deleted class.** `test_naming_mentions_matches_reader_visible_on_commonmark_edge_cells` moves to a class of its own.
5. **Three broken test helpers go.** `role_fixture_binding`, `role_fixture_stderr` and `role_fixture_stdout` have no caller and name dispatcher symbols that were deleted earlier.

### Prior cycles and scope

The subject has zero attempted cycles. There is no paperwork run, and no parked branch carries it. `--reader-route` and the rest of `references/optimization-shadow-contract.md` are out of scope.

### Shared controls

Work only on `claude/observer-removal-20261223`; a writer works in the worktree its brief names. Run every toolkit command as `tools/plumbrule-env <command>`. Guardian is off for this toolkit target. The card does not edit `version.txt`, `CHANGELOG.md` or `CLAUDE.md`, install, change `core.hooksPath`, merge, tag, push or release. Never write in a consumer repository, run its commands or read its secrets. No `SKILL.md` changes. The host is under load: a test that fails only by a time limit is not run, so repeat it.

`references/review-lifecycle.md` is on mandatory paths. The integration owner re-records the context figures after the writer's commit; the writer does not.

## Cards

### IMPL-1: delete the --observer-json line and everything that serves only it

**Source:** `docs/audits/pragmatic-review-report-v183.md#CR-01`
**Severity/Priority:** medium
**Workstream:** A — observer removal
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_runtime_execution_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,643 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `a50d0c70e0dc13e6b2a524495552d82e85fc6f7a`, every module exit 0 (this host's gate-timing log). The later commit on this branch adds only a document. Historical; the seconds size the run and are no threshold. modules: tests.test_finding_guard 60.6 s, tests.test_finding_guard_2 34.5 s, tests.test_lifecycle_gate_dispatch 187.8 s, tests.test_foreign_repo_gate 37.8 s, tests.test_runtime_execution_contract 9.1 s

#### Context

`finding_guard.py check` and `lifecycle_gate_dispatch.py --execute` each accept `--observer-json` and then append one tagged JSON line. Only tests read those lines. The path is flag → counter or transcript → line → splitter. It ends in the splitters, which no tool calls.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v183.md#CR-01` — Read how: `git grep -ciE -e 'optimization.observer' -e 'observer.json' -e 'read_?observer' -e '_observed_reader' -e 'gate_?transcript' -e 'gate_observer' -- tools references tests` — from the toolkit root. proxy: a line holding one of the mechanism's names; negative control: a planted `tools/zz_probe.py` line `OBSERVERS = "process observer"` -> not printed

Value at emission: 7 files: `references/finding_guard.py:34`, `references/optimization-shadow-contract.md:4`, `references/review-lifecycle.md:4`, `tests/test_finding_guard.py:24`, `tests/test_lifecycle_gate_dispatch.py:27`, `tests/test_runtime_execution_contract.py:4`, `tools/lifecycle_gate_dispatch.py:40`; target: prints nothing, exit 1

#### What to do

1. In `references/finding_guard.py`, delete the flag, its `check`-only refusal, `OPTIMIZATION_OBSERVER_SCHEMA`, `OPTIMIZATION_OBSERVER_PREFIX`, `_MarkdownReadObserver`, `_MARKDOWN_READ_OBSERVER`, `_CANONICAL_BLOCK_ONLY`, `_observed_reader`, `_optimization_observer_line`, `split_optimization_observer_output` and the counter field of `_ParsedArtifact`, with the code that fills it in `_parse_one`, `_parse_corpus` and `main`.
2. In `tools/lifecycle_gate_dispatch.py`, delete the flag, its refusal, its two uses in the option conflicts, the two constants, `ExecutedGateTranscript`, `_argv_sha256`, `executed_gate_transcript`, `_executed_gate_observer_line`, `parse_executed_gate_observer_line`, `_physical_output_lines` and `split_executed_gate_observer_output`. Correct the docstring of `commands_for_gate_ids`, which names two of them.
3. In `references/review-lifecycle.md`, delete the sentences from "For the prospective V3 observation only" to the end of that paragraph. In `references/optimization-shadow-contract.md`, delete the claim that two producer streams exist in code; keep the rule about a producer-owned stream.
4. Delete the nine tests that test only the mechanism: four in `OptimizationObserverTests`, four in `LifecycleGateDispatchTests` and `test_the_two_surviving_observer_splitters_are_still_named`. In each other test that touches the mechanism, remove only its observer or digest assertion.
5. Remove imports that nothing uses any more. Add no replacement, alias, tolerance for the old flag or test that pins its absence.

Reuse: `search` → none; the card only deletes.

#### Scope

- Files: `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py`, `references/review-lifecycle.md`, `references/optimization-shadow-contract.md`, `tests/test_finding_guard.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`, `tests/test_runtime_execution_contract.py`
- Pinned text: `--observer-json is accepted only by check`, `--observer-json requires ordinary --execute dispatch`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `git grep -ciE -e 'optimization.observer' -e 'observer.json' -e 'read_?observer' -e '_observed_reader' -e 'gate_?transcript' -e 'gate_observer' -- tools references tests`
- [ ] judgment: The reading prints nothing and exits 1.
- [ ] judgment: Every symbol named in steps 1 and 2 is gone from `tools/`, `references/` and `tests/`, and `ruff check`, `ruff format --check` and `mypy` pass.
- [ ] judgment: No verdict, refusal, exit status or ordinary output changes. In the diff of `main` in both files, every remaining statement is the one that was there, apart from its indentation.
- [ ] judgment: Exactly nine tests leave, the ones step 4 names, and no remaining assertion about live behaviour is weakened.
- [ ] judgment: The diff adds nothing in place of the mechanism. Bytes and AST statements fall in both Python source files.
- [ ] judgment: `tests.test_finding_guard`, `tests.test_finding_guard_2`, `tests.test_lifecycle_gate_dispatch`, `tests.test_foreign_repo_gate`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_refusal_route_census` and `tests.test_lifecycle_path_census` pass.

#### Edge cases

- `check` on a corpus large enough for the worker pool returns the same artifacts and errors as the serial route.
- `check` with no Git HEAD still prints its warning and still applies the attempted-card contract.
- `--execute --then-commit` still prints the plan first and the commit last.

#### Test scenarios

- **Unit:** the edge cells of `_naming_mentions` read as before, from their new class.
- **Integration:** `CorpusParseFanOutTests`, `ReaderBatchTests` and the commit test of the dispatcher pass without their observer assertions.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. The writer and the verifier launch only through `tools/wave_driver.py` and the Workflow tool, with explicit model and effort.

### Guide execution wave 1

- **Agent 1 — Workstream A: observer removal** — IMPL-1 — files: `references/finding_guard.py`, `references/optimization-shadow-contract.md`, `references/review-lifecycle.md`, `tools/lifecycle_gate_dispatch.py`, `tests/test_finding_guard.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/observer-removal` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Final integration checks path ownership, re-records the context figures, re-runs the reading, and runs the full published local block in `CLAUDE.md` once. The test count is 7,634: 7,643 less the nine tests step 4 names.

## Handoff

- Source: `docs/audits/pragmatic-review-report-v183.md`
- Scope: `docs/audits/pragmatic-review-report-v183.md#CR-01`
- State: `planned`
- Evidence: `uncommitted` at planning base `b1789cb8cb3d451e03a7bd7cf2ddf10df5de617d`. The source reading reproduced its recorded value.
- Next: `/start-impl docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`
