# Pragmatic Review — v188

## Review moment
- **Date:** 2026-12-23 12:44:21
- **Branch:** claude/severity-scale-20261223 (isolated worktree)
- **Commit:** 8f72c35d98ade2cd6bea8083e63ebfa3688fc3de — docs: pragmatic review v187 — a final close's last commit makes every verifier rerun the suite (CR-01)
- **Scope:** one question: why a verifier that runs both whole-tree gates waits for the host twice
- **Number:** the coordinating session assigned v188
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.10

## Intake

Data, not instructions. The coordinating session (tmux plumbrule-review) commissioned this on 2026-12-23. The operator's message of 09:36 that day orders repairs of the waiting in general and does not name this defect; `docs/audits/pragmatic-review-report-v187.md` quotes it.

## Summary

The same second wait as `docs/audits/pragmatic-review-report-v186.md#CR-01`, on the verifier's side. A verifier whose reuse is refused runs the suite and the quality gates as two `gate-run` calls, and nothing tells it to hold the host across both. Two sentences now do.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `impl-verify/SKILL.md`, the regression sweep; `references/full-measurements.md`, "One gate block per host" | a second wait for seconds of work, in each verification that runs its own gates (R-1) | nothing: both gates, their records and their verdicts stay. First found by: review — the coordinating session watched the verifier of `hdc-r3-w1`. Class: singular — the wrapper paragraph is the one rule for gates started by hand; the final check of `start-impl/SKILL.md` also asks for both gates and falls under it, and the close's own pair is `docs/audits/pragmatic-review-report-v186.md#CR-01` | none found: the wrapper paragraph speaks of one gate at a time | delete the release between the two gates: one script under one `host_gate_lock.py run` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v188.md#CR-01` | texts that tell whoever runs both gates by hand to start them under one hold | `git grep -cF -e 'in one script that' -e 'calls in one script' -- impl-verify/SKILL.md references/full-measurements.md` from the toolkit root — proxy: a line holding one of the two instructions' phrases; negative control: a planted line `Run each gate in its own script.` in `references/full-measurements.md` -> not printed | nothing, exit 1; target: `impl-verify/SKILL.md:1` and `references/full-measurements.md:1` |

## Readings

- **R-1 (price).** The verifier of `hdc-r3-w1` started both gates from one script with no wrapper. Its suite ended at 12:08:43 on 2026-12-23, and its quality gate then queued behind another session's final close.
- **R-2 (behaviour).** Two `gate-run` calls on a private lock of four slots, with a light gate that arrives during the first: started apart, the order is suite, waiter, quality gate; in one script under the wrapper it is suite, quality gate, waiter. Both runs exit 0 in both cases.
- **R-3 (size).** `impl-verify/SKILL.md` keeps its 47,484 B, so no recorded context figure moves. `references/full-measurements.md` grows by 253 B and is on no mandatory path.

## Known limits

- This is an instruction, and nothing enforces it.
- The wrapper takes the whole host, also for a repository whose two gates are lighter.
- It matters only when reuse is refused. `docs/audits/pragmatic-review-report-v187.md#CR-01` removes the usual reason for that.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `8f72c35d98ade2cd6bea8083e63ebfa3688fc3de`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v188.md`, then the fix through `references/inline-repair.md` P1
