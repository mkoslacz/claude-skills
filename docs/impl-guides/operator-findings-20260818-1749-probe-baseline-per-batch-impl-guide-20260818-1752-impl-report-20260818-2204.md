# Implementation Report — probe baseline repair, provenance on the silent refusals

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- **Source report:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2001.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- **Result commit:** `3a5a9e54b80ca7a904de4de7b1f341b59da20886`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, `Workflow` launch call, isolated Git worktree, orchestrator integrating by cherry-pick.
- **Reasoning tier applied:** `standard`/`default` → **Sonnet 5**, effort **`xhigh`**, per-agent. No degradation, uplift or escalation.
- **Agent bases:** the agent read the expected base `307ac0d` directly; no fast-forward needed.
- **Baseline tests:** Python 1019
- **Final tests:** Python **1024** (+5 across both round-2 repairs); `tests.test_probe_runner` 83
- **Branch coverage (changed files):** `tools/*` **87.4510%** against a floor of 83
- **Mutation score (changed files):** N/A; non-inertness measured by revert probe.
- **Managed-probe capacity evidence:** `not applicable`.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured at the result commit: `0` worktrees beyond the primary checkout (`git worktree list &#124; tail -n +2 &#124; wc -l`); `0` `impl-save` tags (`git tag -l 'impl-save/*' &#124; wc -l`); `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*' &#124; wc -l`). `git status --porcelain` empty.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `ok (604 findings, 353 cards, 170 open)`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | implemented | `3a5a9e5`; both silent refusal paths now carry baseline provenance, the missing `baseline-uncollected` scenario has a test, and this round's probes carry byte-exact payloads |

Fix level: inline (1 occ.).

## The three gaps, and what the repair did with each

**1. The visibility hole.** `measure()`'s `payload-inert:` and `mutation-failed:` returns passed
neither `baseline_source` nor `restore_verified`, so a probe that inherited a baseline and then
refused printed no provenance at all. Both now pass `baseline_source` explicitly.

**`restore_verified` was deliberately left `False` on those paths, with the reason stated in the
code** rather than flipped to make the field look complete. Neither path ever independently confirms
the restored bytes, and `_carry_forward`'s own docstring already lists "a stale or inert payload" and
"a failed write" among the cases that correctly hand nothing on. Setting it `True` would have been a
regression wearing the shape of a fix. The `Result.baseline_source` field comment, which claimed the
value is empty only on "a validation or containment refusal", was wrong and is corrected.

**2. The missing scenario.** The card asked for both `uncollected` refusals under a carried baseline;
only the probed half had a test. The `baseline-uncollected` half now has one.

**3. The unreproducible probe in the previous report.** `PROBE-H1` there recorded two reddened tests
where re-execution measures four, and its payload cell was prose rather than the byte-exact payload
the contract requires. **That report is committed and immutable, and this repair does not touch it.**
What it does instead is specify this round's probe with a byte-exact payload and a measured reddened
set, so the defect is not repeated. The earlier report's row stands as the record of what was
claimed, and the verification report stands as the record of what was measured.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-R2a` | `…#IMPL-01` | `tools/probe_runner.py` | `                baseline_source=baseline_source,\n` → `` (the provenance argument removed from the `mutation-failed:` return) | `python3 -m unittest tests.test_probe_runner` | match | the provenance test for the `mutation-failed:` path |

## Warnings

- **The tool measures itself.** A revert probe of the probe runner is the tool under test producing
  the reading. The card's behavioural tests count real `_run` invocations through a wrapped spy
  rather than through the runner's verdict, and those are the half that does not depend on the tool
  being correct. The independent verification went further and drove hand-built batches on disposable
  roots outside the repository, with a counter the runner never reads; that is the strongest evidence
  this property has, and it is the verifier's, not this report's.

## Deviations from plan

None beyond the third gap, which is unrepairable by construction and is recorded rather than worked
around.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2204.md`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- State: `implemented`
- Evidence: `3a5a9e54b80ca7a904de4de7b1f341b59da20886`; Python `Ran 1024 tests`, `OK`; `tools/*` coverage 87.4510% against a floor of 83; guard ok (604 findings, 353 cards, 170 open)
- Next: `/impl-verify docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2204.md`
