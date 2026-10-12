# Goal — toolkit defects that block delegated and native Review Cycles

**Toolkit version:** 15.5.0
**Generated:** 2026-10-09T11:37:00
**Goal doc:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261009-1137.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 10
**Budget state:** approved
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md`

## Goal

Every toolkit defect the Litoralul and spacz_web cycles reported, and every gap the routing cycle observed or left `partial`, is repaired on this branch: a Claude-orchestrated Review Cycle runs its delegated and native waves, wave closes, readiness, repair selection and termination through toolkit commands, without host adapters, independently verified and measured.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A Claude-orchestrated delegated Codex wave launches through an npm `codex.js` launcher, survives an early launcher return and a transient rollout disconnect, and closes per workstream, with stage briefs that state delivery, workspace, attribution and setup, and no host adapter. | The OP-01 to OP-11 readings at the final head, plus this cycle's own delegated wave records after wave 4. |
| BC-2 | One `wave_driver.py close` pass closes a wave at its integrated head: native writers are provisioned and retained by the toolkit, integration captures carry per-wave owners, a declared `--skip` is honoured, and a repair subset is collected. | The OP-12 to OP-22 readings at the final head. |
| BC-3 | An attempt with a lost writer, a never-dispatched card or a parked decision-needed card reaches readiness and repair selection by named routes; per-card readings are checked while the report is a draft; an unlaunched reservation costs no repair cycle. | The OP-23 to OP-27 readings at the final head. |
| BC-4 | The staged gates and readers work on foreign target repositories (binary documents, foreign failure registers, PHP), and package intake, progress and stage rows read what the package records. | The OP-28 to OP-33 readings at the final head. |
| BC-5 | Claude model evidence refreshes by command, a session effort override is recorded and never silently replaces a requested effort, and the terminal owner attests a committed transfer decision as `BLOCKED`. | The OP-34 to OP-36 readings at the final head. |
| BC-6 | A delegated executor act binds to the dispatching session, and a signed report is judged by the contract it was signed under; the routing cycle's IMPL-3 and IMPL-7 remainders close. | The OP-37 and OP-38 readings and the `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `#OP-04`, `#OP-09` and `#OP-10` readings at the final head. |
| BC-7 | The published gate block is green at the final head, measured by the round's integration run and re-run by the independent verifier. | `round_evidence.py gate-run` records in the implementation report and the verifier's own global checks. |

## Loop playbook (what each turn does)

Follow `references/goal-loop.md` → Goal-doc template `## Loop playbook` steps 1–6 for the `direct-change` pipeline: one delivery round is one `/start-impl` attempt plus its fresh independent verify; dirty cards repair on this guide first; scoped and closing outcome-review run in fresh no-history sessions, one per root; Business-verify writes the BC pass/fail table into the terminal ledger before success.

## Durable turn evidence and compact transcript surface

Complete snapshots, routing/admission facts, gate results, target deltas and cost rows live in the authoritative report or ledger; a reply after a committed artifact carries only the eight-field compact projection, and only the protected terminal owner's frozen v1 attestation ends the Goal.

## Guardrails

- Max delivery rounds: 10 implementation → fresh-verification attempts; `begin_implementation_attempt` for attempt 11 is `BLOCKED` before agents or a report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; the test count must not drop between iterations.
- Scope, recurrence, material-decision and operator gates are `BLOCKED`, never success.
