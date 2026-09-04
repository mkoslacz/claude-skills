*plumbrule v12.0.1*

# Terminal ledger — review-cycle delivery 20260904-2130

**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Terminator:** `stall` — `K = 2` consecutive admissible ledger observations with an empty `left(n)`
**Terminal state:** `BLOCKED`
**Written:** 2026-09-04 23:55:00 CEST, exactly once, and never appended to again
**Mode:** continuous, entered by explicit operator instruction on 2026-09-04 21:28

This is the accumulated ledger the cycle plan reserves. The live records it was accumulated in stay
under `docs/cycle-state/` with this plan's own stem: the iteration ledger, the decision register,
the stage table and the failure register. All four exist and none is absent.

## Iteration ledger

`Iter` is the `O(n)` observation, never the delivery-round counter. `R14/P1`: an `O(n)` taken after
an implementation and before its fresh verification is inadmissible and was not written.

| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | Current guide | Round cost | Progress | Terminator |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 (bootstrap) | intake | `7106a9537fd8b20dea53adec47d9a98d2c86e515487906a66d94514c12968f07` · 177 | — first observation | — first observation | not yet emitted | 0 | baseline | none |
| 1 | 1 | verify (blocked) | `7106a9537fd8b20dea53adec47d9a98d2c86e515487906a66d94514c12968f07` · 177 | **empty** | **empty** | `…-2115-session-close-impl-guide-20260904-2155.md` | 3 sessions | none | stall observation 1 of 2 |
| 2 | 2 | verify (blocked) | `72d1d38a3c7488ae0e4bd24ff90250ab8820aef209c308fcdff971caf9e574be` · 179 | **empty** | `…-2255-writer-evidence-is-unreachable.md#OP-01`, `#OP-02` | `…-2255-writer-evidence-impl-guide-20260904-2300.md` | 3 sessions | none | **stall fired** |

## Why the set would not move

Both rounds delivered. Neither could be admitted.

| Round | Cards | Result commit | Whole-tree verdict | Verification |
|---|---|---|---|---|
| 1 | `IMPL-1`, `IMPL-2` of `…-2155.md` | `8669d92` | `Ran 2735 tests in 294.8s across 55 modules (2 failed)` — both operator-reserved | `blocked`, `pre-admission-blocked-v1`, missing `admitted_writer_owners` |
| 2 | `IMPL-1`, `IMPL-2` of `…-2300.md` | `3bb6811` | `Ran 2746 tests in 277.1s across 55 modules (2 failed)` — both operator-reserved | `blocked`, `pre-admission-blocked-v1`, missing `admitted_writer_owners` |

A verification that is refused before it measures a card records `not checked`, which is an
abstention: it closes nothing, contradicts nothing, and leaves every ref exactly where it was. Two
green trees therefore moved the open set by zero. **That is not a stalled repository; it is a
stalled closure path**, and the distinction is the whole content of this terminator.

## The exact refs that would not move

Nothing left the open set across either observation. The target subset, all still open:

| Ref | Severity | State |
|---|---|---|
| `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-01` | high | verification open — implemented, verification refused |
| `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-02` | high | verification open — implemented, verification refused |
| `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03` | high | unplanned — uncarded by decision `D-04` |
| `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-04` | medium | unplanned — a proposed decision row, `D-03` |
| `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01` | high | not verified — inherited stage debt |
| `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02` | medium | not verified — inherited stage debt |
| `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-01` | critical | verification open — implemented, verification refused |
| `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-02` | high | verification open — implemented, verification refused |

## What the cycle nevertheless established, measured and independently confirmed

- **Delegated implementation runs.** The grant, `references/runtime-execution.md`,
  `references/baseline-allowlist.md`, `start-impl/SKILL.md` and `CLAUDE.md` now state one
  task-class rule; round 2's cards were executed end to end by `codex exec --cd . --sandbox
  workspace-write` at `gpt-6-astra`/`xhigh`, inside the granted prefix.
- **The blocker on delegation was never the sandbox grant.** `codex-cli 0.151.0` could not reach the
  only model the account offers, and eight other model names were refused by the account. Two
  artifacts named the grant as the sole blocker and neither named the runtime (`F-02`).
- **`tier_honouring` agreed for the first time**, on the delegated runtime: `gpt-6-astra` / `xhigh` /
  `agree`. The harness's own launch record carries the model and not the effort — 0 of 1,539 records
  (`F-04`, and `OP-02` of the second source report).
- **Round 2's fix reproduces under independent measurement.** Round 1's preserved wave-gate inputs
  exit 1 against the pre-change tool extracted from `ace79f7` and exit 0 against the delivered one,
  emitting a canonical `worker-terminal-receipt-v1`; a commit no writer produced is still refused by
  name. The independent verifier re-measured both directions before its admission determination
  closed its walk.
- **The whole-tree run stayed the verdict and stayed honest.** 2,728 → 2,735 → 2,746 tests, and at
  every reading exactly two failing modules, both operator-reserved, neither widened, narrowed nor
  baselined.

## What this cycle got wrong, recorded rather than tidied

- **`F-01`** — the parked-delivery read at `O(0)` used a zsh `for` loop over an unquoted variable,
  which does not word-split, and reported 14 branches as carrying unlanded work. Re-read correctly:
  zero. Caught by a control that had to move and did not.
- **`F-05`** — the round-2 wave-gate record named the expected base as `final_head`, the pre-change
  semantics, and the committed implementation report drew a `## Warnings` entry from that refusal
  claiming the provenance fix rejects a non-committing writer. **That claim is false.** With
  `final_head` naming the commit whose tree the writer produced, the same gate exits 0. The
  independent verification found it; the report is committed and immutable, so the correction lives
  here and in the failure register.
- **A tier-resolution record carried a mistyped `declared_at`**, refused correctly by the tool, and
  corrected to the file's own recorded write time rather than to a value that would pass.

## Durable records — present, per `references/continuous-mode.md` `## Durable run state`

| Record | Path | Entries |
|---|---|---|
| iteration ledger | `docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md` | 3 observations |
| decision register | `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md` | 6 |
| stage table | `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` | 3 lifecycles |
| failure register | `docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md` | 6 |

No named record is absent, so the terminal step does not refuse. The stage table still shows
`impl-verify` and `outcome-review` owed on all three lifecycles: `R3` makes reporting **completion**
illegal while a stage is owed, and this run reports `BLOCKED`, not completion.

## Cost

| Round | Executor | Sessions | Wall clock |
|---|---|---|---|
| bootstrap | orchestrator | 1 guide session | ~30 min including the six-reader research fan-out |
| 1 | harness worker, tier `high` | 3 | agent 19 min, integration and re-measurement ~14 min |
| 2 | **delegated Codex**, tier `high` | 3 | delegated run ~21 min, integration and re-measurement ~15 min |

Two of five delivery rounds were spent. The bound did not fire; the stall did.

## Terminal state

`BLOCKED` — `stall`. The next step is the `guide-me` walkthrough, per
`references/continuous-mode.md` `R9`, which `guide-me/SKILL.md` owns.
