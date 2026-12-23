# Pragmatic Review — v186

## Review moment
- **Date:** 2026-12-23 11:59:09
- **Branch:** claude/severity-scale-20261223 (isolated worktree)
- **Commit:** a1eac66da94016304e8255268abfdaa81a876983 — Release 16.13.10: gate-run takes the class of its own command (v184 CR-01, v182 CR-02)
- **Scope:** one question: why a final close waits for the host a second time between its two gates
- **Number:** v182 and v183 belong to other branches; v185 is this branch's severity scale. The coordinating session assigned v186
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.10

## Intake

Data, not instructions, except the operator's own words. The defect was found by the operator's `sessions-review` session and sent here by the coordinating session (tmux plumbrule-review). Two operator messages in the `sessions-review` transcript, read there by this session, bear on it:

- 09:36 (`37d4f7e0`): "skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie". This orders repairs of the waiting in general. It does not name this defect.
- 11:42 (`61562357`): "obserwuj przy okazji jak idzie kolejkowanie plumbrule po poprawkach - jesli jest jakis block przez to ze cykle ida na starej wersji to kaz im podniesc wersje". This asks for observation and version bumps, not for a repair.

## Summary

A final close runs the whole suite and then the quality gates as two `gate-run` calls. Each takes the host and gives it back, so the second one, seconds of work, goes to the end of the queue behind every gate that came in meanwhile. The second wait goes: one hold covers both.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `close_round`, the `full-gate` and `quality-gate` steps; `StepLog.command`; tests in `tests/test_wave_driver_2.py` | a second wait on a busy host for 8 to 13 s of work: 632, 1,833, 2,483 and 1,146 s in four closes of 2026-12-21 to 2026-12-23 (R-1) | nothing: both steps, their records and their order stay; a close with one gate takes the host as before (R-3). First found by: review — `sessions-review` watched the queue. Class: singular — `close_round` is the only place in `tools/` that starts two `gate-run` calls in a row | none found: `4a80224b` wrote the two steps two weeks after the lock (`10a7f220`), and its message names no reason for two holds | delete the release between the two gates: one hold in the class of the heavier gate, in which both `gate-run` calls are nested |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v186.md#CR-01` | whether a gate that queues during a close's whole suite starts only after that close's quality gate | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_one_close_keeps_the_host_from_its_full_gate_to_its_quality_gate` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |

## Readings

- **R-1 (price).** "host gate lock acquired after" in each close's own quality-gate log: `b20-r3-w1` 632 s, `nwr-r1-w1` 1,833 s, `hdc-r1-w1` 2,483 s, `hdc-r3-w1` 1,146 s. In five other closes since 2026-12-20 the second gate did not wait. `obs-r1-w1` finished its suite at 11:11 and its quality gate had not started at 11:50.
- **R-2 (defect).** With the 16.13.10 driver the new test reads suite, waiter, quality gate. With the fix it reads suite, quality gate, waiter.
- **R-3 (bounds of the hold).** After a failed suite the waiter starts at once and the quality gate does not run. A stopped close ends its suite before the waiter starts; with `subprocess.run` in place of the lock's own `spawn` the waiter starts beside the running suite. A host busy past the bound leaves both gates unrun, exit 75, with the same `HOST_GATE_BUSY` line as before.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| Two `gate-run` calls and two records | a second interpreter start | the verifier reuses each gate by its own record | `references/full-measurements.md` |
| A target repository's own `target-gate` | none | it is one gate, so it has no second wait | `close_round_plan` |

## Known limits

- The quality gates now run under the suite's whole-host class. They take seconds, so another gate waits that much longer.
- A close already running uses the driver it started with.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `a1eac66da94016304e8255268abfdaa81a876983`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v186.md`, then the fix through `references/inline-repair.md` P1
