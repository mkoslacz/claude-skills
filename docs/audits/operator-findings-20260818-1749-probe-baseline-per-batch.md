# Operator findings — a probe batch re-measures the same baseline once per probe

**Generated:** 2026-08-18 17:49:00
**Source:** operator observation in session, 2026-08-18 — asked whether a running probe batch was hung; the measurement showed it was not, and showed why it takes as long as it does. Operator then directed that the finding be added to the running cycle.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` — `tools/probe_runner.py`

## What happened

`tools/probe_runner.py::_run_probe` is documented as *"Run the baseline, mutate, run again, restore,
and verify the restore"*, and `measure()` calls it once per probe:

```python
for index, probe in enumerate(spec.probes):
    result = _run_probe(probe, root, validate_only, timeout)
```

So a batch of **N** probes performs **2N** runs of the probe command.

Measured live during this cycle's wave 2. Workstream B's spec carried **6 probes**, with **one
distinct command** (`python3 -m unittest tests.test_finding_guard`) and **one distinct target**. That
module is 200 tests at roughly 163 s, so the batch performs **12 runs ≈ 33 minutes**, where **7**
(one baseline plus six mutated) would answer the same question in ≈ 19 minutes.

The per-probe baseline is deliberate and its reason is stated at `tools/probe_runner.py:138-141`:
*"a scoped command (one module rather than the suite) is measured against its own baseline"*. That
reason is sound when probes carry **different** commands. It does not hold when consecutive probes
share one command and the tool has already verified the tree was restored byte-identically between
them — which `_run_probe` does, and which is the condition that makes the second baseline provably
equal to the first.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | 6. Performance | `measure()` runs a fresh baseline for every probe in a spec, so a batch of N probes costs 2N runs of the probe command even when every probe shares one command and every restore was verified byte-identical. Measured: a 6-probe batch over `tests.test_finding_guard` (200 tests, ~163 s) performs 12 runs ≈ 33 minutes where 7 ≈ 19 minutes would answer the same question. Requested outcome: reuse a baseline across consecutive probes in one spec **only** when the command is identical and the preceding probe's restore was verified byte-identical, and re-measure it the moment either condition fails. The reuse must be visible in the result — a probe whose baseline was inherited says so — so a reader can tell a measured baseline from a reused one, and `restore-failed` must continue to abandon the remainder as it does today. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` | the number of probe-command runs a same-command batch performs, and whether a reused baseline is visible in the result | Build a two-probe spec whose probes share one command and one target, run `python3 tools/probe_runner.py --spec {spec} --root .`, and count the command's invocations (instrument the command, or read each result's reported `ran=` and baseline provenance) | `4` runs for 2 probes — one baseline per probe — and no result records whether its baseline was measured or inherited |

## Boundary

This asks for baseline reuse under two conditions that the tool already checks, and for the reuse to
be visible. It does **not** ask to weaken the restore verification, to reuse a baseline across
different commands or targets, to change the set-difference semantics, or to alter the
`restore-failed` abandonment path. A probe's verdict must remain exactly as trustworthy as it is
today; only the redundant measurement goes.

## Handoff

- Source: `operator observation in session, 2026-08-18`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `60d5f0b`; wave-2 workstream B's live spec measured at 6 probes / 1 distinct command / 1 distinct target, its `probe_runner` parent at 0.62 s CPU over 19:51 while its child `unittest` ran at 1:16 CPU in 2:15 — the batch was computing, not hung, and the cost is the per-probe baseline
- Next: `/impl-guide docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md medium`
