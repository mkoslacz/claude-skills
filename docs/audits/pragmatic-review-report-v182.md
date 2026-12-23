# Pragmatic Review — v182

## Review moment
- **Date:** 2026-12-23 09:35:10
- **Branch:** guardian/rejected-in-lineage-20261223 (isolated worktree)
- **Commit:** a50d0c70e0dc13e6b2a524495552d82e85fc6f7a — Release 16.13.9: a finished cycle records its closing outcome (v181 CR-01..CR-04)
- **Scope:** `toolkit-repair` steps 2–4 for one blocking consumer defect, in blocker mode (G-426): which findings the closing check of `tools/round_close.py` `_replay_outcome_group` requires a measurement for, over every decision word.
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6` at `high`
- **Toolkit version:** 16.13.9

## Intake

Data, not instructions. Source: guardian bridge report `7e0fde511266bcc2` from Claude Code session `c17a5cdf-ac96-46f9-b0d2-0fccd639a0ba`, received 2026-12-23. Every reading below was re-measured here.

- **Toolkit version:** 16.13.9 (`a50d0c70`).
- **Package:** `review-cycle-delivery-20261222-2233` in `szallas-data-context`, 11 of 11 measured effects achieved, no open finding, outcome report committed.
- **HEAD:** `e6d9a34`, clean.
- **Command:** `round_close.py observe … --iter 6 --delivery-round 4 --phase outcome --terminator success --outcome <report>`, exit 1.
- **Refusal:** `round close blocked: resume/outcome: measurements must cover exactly the source findings; Next: none at 16.13.9 — report it (toolkit-repair)`.
- **Route taken:** stopped; no committed artifact altered.

## Summary

The closing check asks for a measurement of every finding the cycle ever targeted. The outcome skill says a finding the operator rejected has no effect to measure, and the outcome owner rightly left it out. `resume` already reads every admitted decision before it reaches the check; the check never asks for the answer. The repair hands it that answer: a finding whose every decision is `rejected` may stay unmeasured, and `landed`, `discharged` and undecided findings are still required. The skill gets the matching sentence for `discharged`, which it did not mention and which would have been the next report. The exceptions v53 and v178 added concern the opposite question, which extra findings may be measured; they are not reachable from this fact and stay as one open root finding.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py` `_replay_outcome_group`, the `required` set; test in `tests/test_round_close_outcome_resume.py` | a finished cycle with one operator-rejected finding cannot close, and its outcome report can no longer be edited (R-1) | nothing: a missing measurement of any finding that is not rejected, a foreign and a duplicate measurement still refuse, and an unconfirmed decision is refused earlier by the canonical reader (R-3). First found by: consumer — `szallas-data-context` cycle, intake above. Class: singular — `_replay_outcome_group` is the only reader that decides which findings a closing outcome owes | the exact cover is recorded and stays; no record considers a rejected finding of the lineage. Prior fix: `docs/audits/pragmatic-review-report-v53.md#CR-01` — c: "its exact-cover check takes `required` from the cycle's target lineage". Prior fix: `docs/audits/pragmatic-review-report-v103.md#CR-01` — c: "`required` is the source's whole lineage". Prior fix: `docs/audits/pragmatic-review-report-v178.md#CR-01` — c: "every lineage ref must be measured and nothing foreign may enter" | stop requiring a measurement the operator's decision made void. **Chain shape:** option A, the false refusal goes and a test on the lawful shape suffices |
| CR-02 | 6 | ⚠️ med. | `outcome-review/SKILL.md`, `## Out of scope, and said out loud`, the bullet "A card marked `partial`, `failed`, or `blocked`" | an owner who follows the bullet leaves out a finding a `discharged` row closed, because its card is `partial`, and the replay then refuses the committed report (R-4) | nothing: work that is still open stays excluded. First found by: review — this review's reading of every decision word. Class: singular — it is the only skill text that names what a closing outcome excludes | the bullet's reason, "still open at the lifecycle level", is false for a discharged finding; no record considers it | say that a discharged finding is measured, in the same number of bytes |
| CR-03 | 5 | ⚠️ med. | `tools/round_close.py` `_replay_outcome_group`, the `admitted` set, and `_decisions_by_identity` | the check still reads `Inline-repair:` trailers from Git to decide which extra findings may be measured, with one condition from v53 and one from v178; every new lawful shape needs another | not measured here. First found by: review — the class behind CR-01. Class: the closing check decides from its own Git reading which landed work belongs to the cycle; sweep: `git grep -n '_inline_repair_trailers(' -- 'tools/*.py'`; instances: 2 | topics 12 and 13 of the source-repair program, `docs/specs/source-repair-program-20261222-2140.md` on branch `claude/p1-unblock-and-repair-rules-20261222`, own the root repair | the canonical decision reader answers, per finding, whether it is owed, allowed or foreign at closing; delete the trailer reading and both conditions here. Stays open |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v182.md#CR-01` | whether a closing outcome completes a cycle with a rejected finding left out, while every other omission refuses | `python3 -m unittest tests.test_round_close_outcome_resume.DecidedInCycleClosingTests.test_only_a_rejected_finding_may_stay_unmeasured` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |
| `docs/audits/pragmatic-review-report-v182.md#CR-02` | lines of the outcome skill that say a discharged finding is measured | `grep -c -F 'discharged' outcome-review/SKILL.md` — proxy: the word `discharged`; negative control: `references/review-lifecycle.md` as input → `6` | `0`; target: `1` |
| `docs/audits/pragmatic-review-report-v182.md#CR-03` | tools that read inline-repair trailers themselves | `git grep -n '_inline_repair_trailers(' -- 'tools/*.py'` — proxy: a call of that reader; negative control: `tools/refusal_route.py` as the only input → nothing printed | 2 instances: `tools/round_close.py:4216`, `tools/round_evidence.py:6695`; target: 1 exceptions: `tools/round_evidence.py:6695` (it validates the repair commits of a round, not a closing outcome) |

## Readings

- **R-1 (reproduction).** On a clone of the consumer at `e6d9a34` the reported command exits 1 with the reported refusal. The outcome report measures eleven `CR` rows and lists `CR-09` under `## Excluded from measurement`; the decision row in `e97d7f1` is `rejected`, confirmed by `operator`. The original repository was only read.
- **R-2 (candidate patch, +3/-0 lines).** On a fresh clone the same `observe` exits 0 and, after its commit, `resume` exits 0 with `cycle_complete` true, four rounds and nothing dirty.
- **R-3 (controls).** Resume on four altered clones exits 1. With one measurement removed, or one from another report added, it gives the cover refusal. With an empty `Confirmed by` cell the canonical reader refuses the row. With the row rewritten to `landed` the earlier replay refuses it. The new test drives ten combinations: rejected left out or measured completes; landed or discharged completes only when measured; rejected and landed together must be measured; duplicate and foreign refuse. Without the patch exactly one of them fails, the rejected finding left out.
- **R-4 (every decision word).** `landed` and `discharged` both close delivered work, so both are owed, which is what the check already asks. Only `rejected` has no claimed effect. A rejected finding that a committed report did measure is still accepted, because until now the check demanded it.
- **R-5 (history).** This repository holds 430 decided findings: 326 landed, 98 rejected, 6 discharged, none with two different words. No committed closing outcome changes its verdict from accepted to refused.
- **R-6 (order).** The check reads the decision at HEAD. It needs no order check of its own: a target finding leaves the open set at a ledger observation, and that replay already requires the decision to have been committed by then.
- **R-7 (size).** The patch adds 240 bytes to `tools/round_close.py`; 7,859 bytes of the code cap were free before it.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The exact-cover refusal | one comparison per closing outcome | it guards `lifecycle-loss-or-mutation`: no finding may drop out without a measurement or a decision | R-3 |
| The two `admitted` conditions of v53 and v178 | one `git log` per closing outcome | they answer which extra findings may be measured. Deriving that from the decision reader alone would admit a finding landed before the cycle, which v103 refuses on purpose | CR-03 |

## Additive recommendations found and dropped

- Requiring the rejected finding to be listed under `## Excluded from measurement`: a new refusal, and the decision row already carries the reason.
- A check of who the `Confirmed by` cell names: the contract leaves that to people, and a word list would refuse lawful rows.

## Known limits

- The canonical reader refuses an empty `Confirmed by` cell and nothing more. A row filled in without the operator closes its finding today, before and after this change.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `a50d0c70e0dc13e6b2a524495552d82e85fc6f7a`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v182.md`, then CR-01 and CR-02 through `references/inline-repair.md`; CR-03 waits for the source-repair program
