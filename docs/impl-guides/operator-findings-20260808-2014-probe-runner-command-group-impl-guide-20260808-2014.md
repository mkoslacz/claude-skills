# Implementation Guide — probe-runner command-group evidence

**Toolkit version:** 7.2.0
**Source:** `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`
**Generated:** 2026-08-08 20:14:06 +0200
**Severity filter:** low
**Baseline commit:** `cb4560fd0e8ff1120299a8481c9c1f3d433887f6` — fix: carry forward immutable named-model defect [IMPL-01]

## Scope and triage

This guide plans exactly `OP-01`: deterministic process-group evidence for the signal-during-close
test. It does not change `tools/probe_runner.py` behavior, relax the test, or adopt any other
global failure. No finding is proposed for rejection and no decision card is required.

## What will be done

- Replace the sandbox-dependent `ps` witness with a shell-PID witness and Python-native PGID lookup.
- Keep the test's live-writer, restored-bytes, non-zero exit, and dead-process-group assertions.

## Decision cards

None.

### IMPL-01: Make process-group evidence independent of external `ps`

**Source:** `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — signal-test fixture
**Reasoning tier:** standard

#### Context

The test is intended to prove that closing a probe terminates a still-live writer before restoring
the target. Its evidence fixture instead depends on a sandbox-permitted external `ps`, so an access
denial converts a meaningful regression test into a parse failure.

#### What to do

1. Have the fixture persist the shell PID using a POSIX shell built-in before it marks the mutation
   window open.
2. Resolve that PID's actual process group with `os.getpgid` in the Python test.
3. Preserve the original timing and assertions so the test still proves both restore ordering and
   process-group death; do not replace the scenario with a mock or skip.

#### Scope

- Files: `tests/test_probe_runner.py`
- New lifecycle artifacts: this source report, this guide, and their later implementation/verification/outcome reports
- Dependencies: none

#### Definition of Done

- [ ] The test never parses `ps` output or an externally derived `command-group` file.
- [ ] The PGID is resolved from a live command PID after the fixture window is open.
- [ ] The test still proves the restored target stays intact past the clobber time and the process group dies.
- [ ] The focused test and complete `tests.test_probe_runner` module pass repeatedly in the restricted sandbox.

#### Edge cases

- `shell=True` may exec or retain a script shell; the test must use the actual PID's PGID rather than assume equality.
- The cleanup must still kill a lingering group if an assertion fails.

#### Test scenarios

- **Unit:** run the targeted signal-during-close case with the recorded shell PID.
- **Integration:** repeat the module to prove the quality gate no longer depends on `ps` permissions.

#### Dependencies

- Blocked by: none
- Blocks: independent verification and outcome measurement of `OP-01`

## Execution plan

Runtime and workspace mode: single-agent sequential. This guide has one internal execution wave;
it is not a Review Cycle delivery round and does not consume the five-round delivery budget.

### Guide execution wave 1 — `standard`

- **Agent 1 — Workstream A: signal-test fixture** — IMPL-01 — files: `tests/test_probe_runner.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | 1 | S | standard | none |

## Handoff

- Source: `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`
- Scope: `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01`
- State: planned
- Evidence: `cb4560fd0e8ff1120299a8481c9c1f3d433887f6`; source report baseline
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`
