# Implementation Report — reuse a probe batch's baseline when it is provably the same

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- **Source report:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- **Result commit:** `610c40f3928318886ffd5b4ef7a08c63989a8323`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, `Workflow` launch call, isolated Git worktree, orchestrator integrating by cherry-pick.
- **Reasoning tier applied:** `standard`/`default` → **Sonnet 5**, effort **`xhigh`**, per-agent. No degradation, uplift or escalation.
- **Agent bases:** the agent read the expected base `59e44736…` directly; no fast-forward was needed.
- **Baseline tests:** Python 985
- **Final tests:** Python **1019** across both guides of this round; `tests.test_probe_runner` alone rose by the card's new cases
- **Branch coverage (changed files):** `tools/*` **87.1895%** against a floor of 83
- **Mutation score (changed files):** N/A; non-inertness measured by a revert probe (`## Probe results`).
- **Managed-probe capacity evidence:** `not applicable` — no managed production probe was allocated.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured at the result commit, not asserted: `0` worktrees beyond the primary checkout (`git worktree list | tail -n +2 | wc -l`); `0` `impl-save` tags (`git tag -l 'impl-save/*' | wc -l`); `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*' | wc -l`). `git status --porcelain` empty. No shared or local Git configuration, hooks, or object maintenance modified.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `ok (603 findings, 353 cards, 221 open); compared 589 of 589 artifacts against the base`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | implemented | `f868d29`; two probes sharing a command and target cost **3** command runs instead of 4, each result records `baseline measured` or `baseline inherited`, and both `uncollected` refusals still fire under a carried baseline |

Fix level: inline (1 occ.).

## What landed

`_CarriedBaseline`, `_reuse_eligible(probe, carried)` and `_carry_forward(probe, result)` in
`tools/probe_runner.py`. `measure()` takes an optional carried baseline and skips the baseline command
entirely when reuse is eligible; `_run_probe` and `execute()` thread it across the batch loop, and
`_carry_forward` is never called after `restore-failed` because the loop breaks there. `Result` gained
`baseline_source` (`"measured"`/`"inherited"`) and `restore_verified`, both with defaults so
pre-existing hand-built `Result(...)` fixtures are unaffected. `report()` prints
`baseline measured` / `baseline inherited` in the Detail column.

Reuse requires **three** conditions, not the two the source finding's prose states: identical command,
identical target, and a byte-verified restore of the preceding probe. The third was added by the
workstream because the guide's own "What to do" names a differing target as forcing a fresh baseline
while `OP-01`'s prose lists only two conditions; it said so rather than silently widening or narrowing.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-H1` | `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | `tools/probe_runner.py` | `_reuse_eligible` forced to return `False` | `python3 -m unittest tests.test_probe_runner` | match | `BaselineReuseTests.test_two_probes_sharing_a_command_and_target_cost_three_runs`, `BaselineReuseTests.test_the_reused_baseline_is_visible_in_the_printed_table` |

**The recursion is real and is stated rather than glossed.** This card changes the probe runner, so a
revert probe of it is the tool measuring itself. That proves the new tests fail without the change; it
does **not** independently prove the runner's own measurement machinery is sound, because the same
machinery produced the reading. The card's behavioural tests — which count real `_run` invocations
through `mock.patch.object(probe_runner, "_run", wraps=probe_runner._run)` rather than through the
runner's own verdict — are the half that does not depend on the tool being correct, and they are what
a verifier should weigh most.

## Architectural changes

Baseline carry-forward across consecutive probes of one spec, with provenance recorded per result.
No new mechanism beyond that; the mutation window, restore verification and refusal vocabulary are
unchanged.

## Warnings

- **`uncollected` is the property most at risk from this change** and the card treated it as such: a
  carried baseline is the simplest way to let a non-measurement pass as a measurement, and this
  repository has already been burned by five probes reporting `mismatch` while measuring nothing.
  `test_an_inherited_baseline_still_refuses_a_probed_side_collapse` drives exactly that path.
- **The saving is real but bounded.** It applies only to consecutive same-command, same-target probes
  in one spec. A batch mixing commands pays the old cost, correctly.

## Deviations from plan

- The third reuse condition (differing target) is not in `OP-01`'s prose, only in the guide's "What to
  do". The workstream implemented it and flagged the discrepancy.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2001.md`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- State: `implemented`
- Evidence: `610c40f3928318886ffd5b4ef7a08c63989a8323`; two probes sharing a command cost 3 runs not 4, measured by wrapping `_run` and counting real invocations; `tools/*` coverage 87.1895% against a floor of 83; guard ok (603 findings, 353 cards, 221 open)
- Next: `/impl-verify docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2001.md`
