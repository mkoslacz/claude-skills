# Pragmatic Review — v189

## Review moment
- **Date:** 2026-12-23 13:40:06
- **Branch:** claude/severity-scale-20261223 (isolated worktree)
- **Commit:** 8090647d27fdfd41e6fa05960266d82436ce0716 — docs: pragmatic review v188 — a verifier's two gates wait for the host twice (CR-01)
- **Scope:** one question: which runs load the host without a slot of the host gate pool
- **Number:** the coordinating session assigned v189
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.10

## Intake

Data, not instructions. The session `plumbrule-p2` found this and the coordinating session (tmux plumbrule-review) confirmed it and commissioned the repair on 2026-12-23. The operator's message of 09:36 that day orders repairs of the waiting in general and does not name this defect; `docs/audits/pragmatic-review-report-v187.md` quotes it. The coordinating session reports 0% idle and a load of 120 to 187 that morning; those figures were not re-measured here.

## Summary

The host's slots are taken by some callers of the module pool, not by the pool. Three routes start up to 18 modules at once and hold nothing, so a full gate that holds every slot still shares the cores with another suite. The pool now takes its own slots by how many modules run at once, and the one caller's hold that this replaces goes.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/concurrent_test_run.py` `run_modules` and its `--module` and `--depth` routes; `tools/wave_driver.py` `_run_wave_reach`; `tools/lifecycle_gate_dispatch.py` `targeted_gate`, `_full_targeted_gate` | a second suite beside a full gate: one wave close ran 138 modules, 5,807 tests, for 838 s with no slot (R-1) | nothing: the same tests run, some fewer at a time; a pool no wider than one slot still takes none. First found by: review — `plumbrule-p2` read the callers. Class: singular — `run_modules` is the one pool, and the runner's routes, the reach steps and the targeted gate all start through it | `docs/diagnostics/20260929-1500-writer-environment-checks-and-host-gate-lock.md` leaves shallower depths, single modules and targeted readings outside the lock on purpose, and names "shallow depths were serialized" as a mistake it repaired. It counts gate blocks, not cores. The reason stands for a short check and that stays free; it does not hold for 138 modules | one owner: `run_modules` holds the slots, and `_full_targeted_gate` goes |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v189.md#CR-01` | whether a pool wider than one slot waits for a whole gate while a short one runs beside it | `python3 -m unittest tests.test_host_gate_lock.ModulePoolTests.test_a_wide_pool_waits_for_a_whole_gate_and_a_short_one_does_not` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |

## Readings

- **R-1 (load).** Reach steps of recorded wave closes, none with a slot: `srp1-r1-w1` 138 modules, 838 s, then 9 modules, 317 s; `srp1-r1-w2` 4 modules, 12 s.
- **R-2 (rule).** On this host a slot stands for 3 modules at once. Up to 3 takes no slot, 4 to 6 is medium, more is the whole host. By default a set of fewer than 18 modules runs 6 at a time.
- **R-3 (price of fewer jobs).** An estimate from the recorded module times: the 9-module set takes 475 s with 6 jobs and 440 s with 18, because one module takes 440 s; the 4-module set takes 19 s either way.
- **R-4 (new waiting).** A wave close like `srp1-r1-w1` now waits for the whole host before its 138 modules. Both reach halves run under one hold, so it waits once. A targeted gate or `--module` run of 4 or more modules waits while a whole gate runs. In return a whole gate has the cores to itself.
- **R-5 (holders).** Under a holder a default pool fits its jobs to that holder's slots, so it neither waits nor is refused, and the same modules run. An explicit `--jobs` above the holder's share takes free slots at once or is refused by name; it never waits, so two holders cannot block each other.
- **R-6 (sandbox).** Where the lock files cannot be opened the pool runs and prints a `HOST_GATE_UNHELD` line. A whole gate still refuses there, as before.
- **R-7 (controls).** Without the pool's hold, four of the six new pool tests fail; without the fitting, the holder test fails; with a hold per step, the reach test fails.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The runner's own hold at `--depth full` | one call | it is the whole host whatever `--jobs` says, it covers the coverage step after the pool, and it refuses where the lock cannot be taken | `test_a_sandbox_without_the_lock_files_runs_the_check_and_says_so` |
| The holds of the integration block, a declared gate, Node, `gate-run` and protected measurements | five calls | each covers commands that are not this pool | `git grep -n 'host_gate_lock.hold\|host_gate_lock.call' -- tools` |

## Known limits

- Several short runs at once are not counted: each takes no slot.
- A module started without the runner, as `python3 -m unittest`, takes no slot.
- The change adds 31 statements in `tools/`: 18 for the share rule and the pool's hold, 7 in the lock, 11 for one hold over a close's neighbouring steps, less 5 in the dispatcher.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `8090647d27fdfd41e6fa05960266d82436ce0716`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v189.md`, then the fix through `references/inline-repair.md` P1
