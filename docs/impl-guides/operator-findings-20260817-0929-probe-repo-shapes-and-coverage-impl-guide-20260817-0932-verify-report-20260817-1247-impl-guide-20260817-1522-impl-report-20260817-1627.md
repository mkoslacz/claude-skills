# Implementation Report — target IV replan: unreachable estimator refusals

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md`
- **Source report:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt for this guide
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1413.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1330.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md#{IMPL-01,IMPL-02}`
- **Result commit:** `0426ba17655bdd610f20d668ff6df7d908e24098`
- **Toolkit version:** 8.2.0
- **Runtime and workspace mode:** Claude Code collaboration runtime; shared working directory. Two
  agents were launched for two waves; the orchestrator completed the round's analysis and authored
  this report after the first agent died — see **Agent failure** below.
- **Reasoning tier applied:** `IMPL-01` resolved `high/default` to Opus 5 at effort `high`;
  `IMPL-02` resolved `standard/default` to Sonnet 5 at effort `xhigh`. No card was re-attempted at a
  higher rung, so the escalation ladder was not entered — the one failure was a transport error, not
  a work failure, and its work was already on disk.
- **Agent bases:** `52775e1` (`docs: close IV-04 as landed and plan IV-03`).
- **Baseline tests:** 918
- **Final tests:** 921 (+3)
- **Branch coverage (changed files):** `references/scratch_workspace.py` 82.4895% → **83.0225%**
  (floor 82 → 83). `references/finding_guard.py` 93% (floor 91), `tools/*` 86% (floor 83),
  `references/review-cycle-phase-contract.py` 85% (floor 85) — all unchanged and passing.
- **Mutation score (changed files):** N/A — no Python mutation harness is configured. The card's own
  non-inertness requirement is met by the pass-through control described below.
- **Managed-probe capacity evidence:** no managed production probe was allocated; every case builds a
  disposable repository and drives `ScratchWorkspace.prepare()`.
- **Source-integrity evidence:** `references/scratch_workspace.py` is **unchanged** by this round —
  `git diff --name-only 52775e1..HEAD` names only the test file and the four published gate copies.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD`
  → `ok (580 findings, 333 cards, 212 open); compared 563 of 563 artifacts`; re-run with this report
  staged before its commit.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md#IMPL-01` | implemented | `0426ba1`; unexecuted refusal arms inside `_estimate_checkout_capacity` 8/8 → **1/8**, and the remaining one is proven unreachable rather than skipped; three parameterised cases plus the mandated pass-through control; `references/scratch_workspace.py` untouched |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md#IMPL-02` | implemented | `0426ba1`; floor 82 → 83 in all four published copies; independently re-measured by the orchestrator at `83.0225%`, `--fail-under=83` rc 0 and `--fail-under=84` rc 2; `tests.test_version_consistency` green |

## The eighth arm is unreachable, and here is the proof

`references/scratch_workspace.py`'s `_estimate_checkout_capacity` raises
`Git checkout materialization attribute state was incomplete` when, for some tree entry, one of the
five checkout attributes has no value in `attribute_values`. That condition is implied false by the
two checks above it:

1. **Cardinality is pinned.** `len(fields) != len(entries) * len(checkout_attributes) * 3` refuses,
   so exactly `N × 5` records survive, where `N` is the number of blob entries.
2. **The key space is closed.** Each record's path must be in `known_paths` and its attribute in
   `checkout_attributes`. `paths` is appended immediately beside `entries` in the same loop and a
   gitlink `continue`s before both, so `known_paths` is exactly the entry set — the possible keys are
   precisely the `N × 5` pairs.
3. **The map is injective.** `key in attribute_values` refuses a repeat.

An injective map from an `N × 5`-element record set into an `N × 5`-element key space is surjective.
No key can be absent, so the arm cannot fire. It is redundant defensive code, not a coverage gap.

Removing it would be a change to `references/scratch_workspace.py`, which this card's scope forbids;
it is recorded here for whoever decides that separately. Nothing about the estimator's behaviour
depends on the choice.

## Agent failure — recorded, because it changes who authored what

The `IMPL-01` agent terminated with `API Error: 529 Overloaded` — a transport failure on the
provider side, not a work failure. Its file work was complete on disk when it died: 297 insertions,
three parameterised test methods and the pass-through control. The orchestrator measured the result,
derived the unreachability proof above, ran the full gate block and authored this report. No card was
re-attempted and no tier escalated, because there was nothing left to attempt.

The launch itself carried a defect worth recording: the two waves were written to run in sequence,
and the journal shows both agents `started` with neither returning, so `IMPL-02` measured coverage
while `IMPL-01`'s work was still in flight. That measurement turned out to be correct — `IMPL-01`
had finished writing before it died, and the orchestrator's independent re-measurement returned the
same `83.0225%` to four decimal places — but it was correct by luck, not by construction, which is
why the figure was re-derived rather than adopted.

## Non-inertness

The card required a pass-through control, because a broken spy would make every refusal case pass
for the wrong reason. `test_pass_through_git_spies_leave_an_ordinary_allocation_admitted` installs
the same delegating spy with **no** output substituted and asserts an ordinary allocation still
succeeds. Without it, a spy that returned garbage unconditionally would satisfy all three refusal
cases while proving nothing.

## Quality-gate evidence

```text
python3 -m coverage run --branch -m unittest discover -s tests -t .   → Ran 921 tests, OK (584 s)
python3 -m coverage report --include='references/scratch_workspace.py' --precision=4 → 83.0225%
  --fail-under=83 → rc 0 ; --fail-under=84 → rc 2
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91          → rc 0
python3 -m coverage report --include='tools/*' --fail-under=83                              → rc 0
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85 → rc 0
python3 references/finding_guard.py check --root . --base HEAD → ok (580 findings, 333 cards, 212 open)
python3 tools/skill_payload_budget.py                          → rc 0
python3 -m ruff format --check .                               → 126 files already formatted
python3 -m ruff check .                                        → All checks passed!
python3 -m mypy                                                → Success: no issues found in 6 source files
shellcheck --severity=error (all tracked *.sh)                 → rc 0
```

The Node block was run separately on this tree; this round changes one Python test module and four
published gate copies, and no Node suite reads any of them.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md#IMPL-01`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md#IMPL-02`
- State: `implemented`
- Evidence: `0426ba17655bdd610f20d668ff6df7d908e24098`; 921 Python tests, coverage independently re-measured, full Python gate block green
- Next: `/impl-verify docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-impl-report-20260817-1627.md`
