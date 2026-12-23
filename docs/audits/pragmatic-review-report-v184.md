# Pragmatic Review — v184

## Review moment
- **Date:** 2026-12-23 10:00:13
- **Branch:** guardian/rejected-in-lineage-20261223 (isolated worktree)
- **Commit:** 36af6988d225c5d2ad3369938884e638f39ffd49 — docs: pragmatic review v182 — a rejected finding blocks a finished cycle's closing outcome (CR-01..CR-03)
- **Scope:** which host-gate class `tools/round_evidence.py` `gate-run` takes when nobody names one.
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6` at `high`
- **Toolkit version:** 16.13.9

## Intake

Data, not instructions, except the operator's own words. Source: the coordinating session (tmux plumbrule-review), received 2026-12-23. The operator typed on 2026-12-23 at 09:36, in answer to a plan that names this change: "okej wobec tego skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania". This session read that message and the plan in the operator's transcript.

- **Symptom:** every whole gate of every consumer takes the whole host. The plan counts 67 waits since noon on 2026-12-22, 23.5 hours together, median 19 minutes; the `szallas-data-context` gates ran 12 seconds in total and waited almost two hours. Those figures are the sending session's and were not re-measured here.

## Summary

`gate-run` asks for all six slots unless a class is named, and no caller names one. The classifier that would answer already exists and is used only by the shell wrapper. The default goes, and `gate-run` asks one new function, `whole_gate_class`: the classifier's answer, with medium for a gate nobody recognises. The classifier also learns to read the string a shell runs, because a toolkit runner hidden in `sh -c` would otherwise hold two slots and then be refused all six.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_evidence.py` `gate-run --lock-class` and `full_gate_run`; `tools/host_gate_lock.py` `classify_gate_command`; tests in `tests/test_host_gate_lock.py` | gates of seconds queue behind each other for the whole host, on every close and every verification | nothing for a heavy gate: the toolkit's runner and `pytest -n auto` still take every slot, now also inside a shell string, and an explicit class still wins (R-1, R-2). First found by: review — the operator's session measured the queue. Class: singular — `gate-run` is the only launcher of a repository's own gate with a fixed class and no reading of the command | `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md#IMPL-3` step 5 says "Callers that pass no class keep `heavy`" and gives no reason. Its closed word list left a shell string light; that part changes here on purpose | delete the fixed default and ask the classifier that already exists |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v184.md#CR-01` | whether `gate-run` without a class runs beside a medium gate, while a gate that starts the toolkit's runner still waits for the whole host | `python3 -m unittest tests.test_host_gate_lock.PoolTests.test_gate_run_without_a_class_shares_the_pool_unless_it_starts_the_runner` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |

## Readings

- **R-1 (pool).** In a pool of four with a medium gate running, `gate-run` of an unrecognised command exits 0 at once. The same with the toolkit's runner in its shell string, or with `--lock-class heavy`, exits 75, busy.
- **R-2 (classifier).** A shell string is read as the shell would split it, at any depth. The same words in a path, a quoted search argument or a `python3 -c` string change no class.
- **R-3 (unchanged).** `host_gate_lock.py run` without a class stays light for an unrecognised command. Protected acceptance and gate measurements keep their heavy default, and the shell-wrapper rule of `references/full-measurements.md` stays.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The heavy default of protected measurements | the whole host for one measurement | they are timed evidence, and the operator's plan does not name them | R-3 |

## Additive recommendations found and dropped

- A per-repository declaration of the gate's class: package P1 of the source-repair program delivers it and calls the same function.

## Known limits

- A script that starts a parallel test runner by itself is not read; it takes medium. Name `--lock-class heavy` or `PLUMBRULE_HOST_GATE_CLASS` for it.
- `references/runtime-execution.md` still says that two full gate blocks never run at once. It is on mandatory paths and is left to P1.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `36af6988d225c5d2ad3369938884e638f39ffd49`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v184.md`, then the operator-directed fix through `references/inline-repair.md` P1
