# Implementation Report — probe-runner command-group evidence

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`
- **Source report:** `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`
- **Result commit:** `d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96` — fix: stabilize probe-runner process-group witness [IMPL-01]
- **Toolkit version:** 7.2.0
- **Historical execution capability:** the guide required the runtime-neutral `standard` reasoning capability for its one test-fixture workstream. The original execution did not retain a trustworthy runtime, model, effort, launch-call, workspace-mode, or agent-base record; this retrospective report deliberately makes no such resolution claim.
- **Baseline tests:** before the fix, the focused sandbox fixture could leave `command-group` empty after its external `ps` command was denied, then fail while parsing the empty value. The original implementation evidence records 1/1 focused and 64/64 module tests after the fix.
- **Final tests:** independently rerun at this report's commit: 12/12 consecutive focused executions of `SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` and 64/64 `tests.test_probe_runner`; `python3 -m ruff format --check tests/test_probe_runner.py`, `python3 -m ruff check tests/test_probe_runner.py`, configured `python3 -m mypy` (4 source files), and `git diff --check d6541c3^ d6541c3 -- tests/test_probe_runner.py` pass.
- **Branch coverage (changed files):** N/A — the change is a test-only fixture and no changed production module has a separate coverage target.
- **Mutation score (changed files):** N/A — the guide specified no revert probe and the repository has no configured mutation framework for this fixture.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01` | implemented | `d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96`; 12 consecutive focused runs and 64/64 `tests.test_probe_runner` independently rerun |

Fix level: inline (one sandbox-dependent test fixture). The fixture now writes `$$` through the
shell built-in `printf`, and the Python test resolves its live process group using `os.getpgid`.

## Architectural changes

None. This is a test-evidence repair: it removes one external-tool dependency while retaining the
existing live-writer, restored-bytes, non-zero-exit, and process-group-death assertions.

## Warnings

`python3 -m mypy tests/test_probe_runner.py` still reports three pre-existing strict-mode errors at
lines 846, 1604, and 1699. All are outside `d6541c3`'s diff; the repository's configured
`python3 -m mypy` gate passes for its four source files. They are not changed or waived by this card.

## CLAUDE.md Changes Made

None. The guide is limited to a single test fixture and establishes no new repository-wide
implementation convention.

## Deviations from plan

No implementation deviation. Runtime-resolution metadata for the historical run is not recoverable,
so this report records the guide's required capability without inventing a model, effort, workspace,
or agent-base claim.

## Failed / skipped cards

None.

## Follow-up

The invocation interface is open. In a fresh session, run
`/impl-verify docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md` using this exact implementation report.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`
- State: implemented
- Evidence: `d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96`; `python3 -m unittest tests.test_probe_runner`
- Next: in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md`
