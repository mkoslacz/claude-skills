# Operator findings — probe-runner command-group evidence

**Generated:** 2026-08-08 20:14:06 +0200
**Source:** operator authorization to repair the global `test_probe_runner` quality-gate blocker
**Target:** `tests/test_probe_runner.py`

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | deterministic test evidence | The surviving-command regression fixture derives its process group through external `ps`. In restricted sandboxes `ps` can fail with `Operation not permitted`, leaving `command-group` empty and raising `ValueError` before the test measures the restore invariant. Record the shell PID with a built-in, derive the group in Python, and retain the live-writer/process-group assertions. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01` | the signal-during-close regression test completes its restore/process-group invariant without parsing an external `ps` output | `python3 -m unittest tests.test_probe_runner.SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` | the fixture may write an empty `command-group`; parsing it raises `ValueError: invalid literal for int() with base 10: ''` |

## Handoff

- Source: operator authorization 2026-08-08; observed full Python discovery failure
- Scope: `OP-01`
- State: reviewed
- Evidence: `tests/test_probe_runner.py` pre-fix external `ps` fixture; focused failure in the current sandbox
- Next: `/impl-guide docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md low`
