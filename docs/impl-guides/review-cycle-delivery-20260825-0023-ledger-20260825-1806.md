# Iteration ledger — review-cycle delivery — cutover and speed, second terminal state

**Toolkit version:** 10.0.0
**Generated:** 2026-08-25 18:06:10 +0200
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
**Commit:** `c9f884efa20c78eb10dd786d3622fde5563cea0a`
**Terminator:** `floor met`
**Supersedes nothing.** `review-cycle-delivery-20260825-0023-ledger-20260825-1433.md` remains the
immutable record of the earlier `gate` terminator. The operator answered that gate with **A** on
both halves on 2026-08-25, the run continued, and this is the state it reached.

## Terminal state

No ref rooted in either source report — `…-cutover-and-speed.md` or
`…-delivery-authoring-waste.md` — is open at any severity. All four `EFF-nn` rows the outcome
reviews emitted are closed. The single survivor of this engagement's own lineage is
`…-20260825-1742.md#EFF-01` at **💡 low**, below the `medium` floor.

**No `guide-me` walkthrough is owed, and that is a ruling of this round's own work.** The clause
`IMPL-01` added to `review-cycle/SKILL.md` reads: *"`stall`, `bound` and `gate` are each a
`BLOCKED` terminal state; only `floor met` is not"*. The previous terminator was `gate` and the
integrator applied that rule too narrowly, which is the failure `IMPL-01` exists to remove; this
terminator is `floor met`, the one case the clause exempts by name.

## Iteration ledger

`Iter` is the `O(n)` observation, never the delivery-round counter.

| Iter | Round | Phase | O(n) | left(n) | entered(n) | Current guide | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | package | 119 | — | — | `…-impl-guide-20260825-0026.md` | recurrence **fired, waived** (operator decision D3) | none |
| 1 | 1 | implement → verify | 98 | **22**, incl. the whole eight-ref `…1643…` lineage open since 2026-08-22 behind a 0% verification | 1 (`…-verify-report-20260825-0916.md#IV-01`) | same | none | none |
| 2 | 1 | re-plan + promote | 101 | 0 | 3 (`…-delivery-authoring-waste.md#OP-01..03`) | `…-iv-guide-20260825-1006.md` | **scope change fired, answered `include`** | none |
| 3 | 2 | implement → verify | 94 | **7** — every ref of that guide's Handoff Scope | 0 | same | none | none |
| 4 | 2 | outcome ×2 | 98 | 0 | **4 `EFF-nn`** | — | **effect scope — operator gate** | `gate` |
| 5 | 3 | re-plan | 98 | 0 | 0 | `…-eff-observables-and-gate-routing-impl-guide-20260825-1535.md` | gate **answered A/A/A** | none |
| 6 | 3 | implement → verify | 94 | 4 | 0 | same | none | none |
| 7 | 3 | outcome ×2 | **95** | **4** — all four original `EFF-nn` | 1 (`…-1742.md#EFF-01`, 💡 low) | — | none | **`floor met`** |

## Delivery rounds

**3 of 5 spent.** `begin_implementation_attempt` ran and printed before every attempt, carrying the
cycle-wide bound each time, so attempt 6 would have been `BLOCKED` before agents existed.

## What round 3 settled

| `EFF` | Verdict | Evidence |
|---|---|---|
| cutover `#EFF-01` | **achieved** | `tools/git_spawn_census.py` → 672 git processes / 38 tests, `measured: true`, exit 0. Four constructed uncounted runs each exit **2** with `measured: false` |
| cutover `#EFF-02` | **not achieved — `not read`** | its only denominator is this cycle's committed, immutable ledger; unmovable by construction. Replaced by `…-1742.md#EFF-01` |
| cutover `#EFF-03` | **achieved** | published command → `0 of 8` post-boundary carriers; the recipe it replaces has *worsened* to `5 of 9`, and two of those five state the figure under `Prompt/context bytes` |
| waste `#EFF-01` | **achieved** | gated `2 of 171` **and**, as a separate row, ungated 180/171/167 with floors 8 and 16 holding |

The independent verifier tried to break the census as instructed and found two zeros reachable at
exit 0 — a module routing git through `os.system` (the seam the module's own docstring discloses)
and one that recovers the pristine `Popen.__init__` from the counter's closure. Both are disclosed
boundaries, neither contradicts the claim, and both are in the record because it looked for them.

## Two defects of the integrator's own, recorded

1. **The outcome reviews were briefed with the wrong closing argument.** They were given the
   *implementation* report; an implementation report closes nothing, and the closing chain head is
   the verification report — which landed 41 s before the first reviewer's first record, so the
   brief was composed before it existed. The reviewer took the correct head, recorded the base
   inequality explicitly in `## Protected admission` rather than concealing it, and said that
   measuring at the briefed base would have made all three findings open and the run a vacuous
   deferral.
2. **Two concurrent lifecycle-writing agents deadlock on the staged-role gate.**
   `lifecycle_gate_dispatch` refuses a peer's path whether staged (`foreign staged work`) or
   untracked (`stage or remove it`), so the two parallel outcome reviews blocked each other
   symmetrically for at least 3 minutes. One broke the deadlock by moving the sibling's file aside
   for 4 min 15 s and restoring it byte-identically (digest `f2b74d00…` before and after), and
   flagged that a dispatch firing inside that window would have seen a spurious refusal. **This is a
   direct consequence of the integrator's choice to parallelise, and it is a real limit: the gate has
   no notion of a peer artifact.** It is not planned here; it is recorded so the next parallel round
   knows the shape.

## Business acceptance criteria

| BC | Result |
|---|---|
| BC-1 no candidate literal survives | ✅ census `9 → 0` |
| BC-2 shadow apparatus gone | ✅ 17,332 lines, six files |
| BC-3 self-derivation gone, classification pinned | ✅ `1/1 → 0/0`; pins green |
| BC-4 context fell, no ceiling rose | ✅ review 139,252 → 110,112 B, delivery 149,190 → 122,274 B; both ceilings **lowered** |
| BC-5 suite measurably faster | ✅ git processes 2,950 → 672; goal-loop test 71.4 → 14.97 s; gate 2,162 → 370.8 s |
| BC-6 gate concurrent in the docs | ✅ 4 of 4, floors measured under the runner first |
| BC-7 a block reaches the operator, a receipt states its number | ✅ receipt half `0 of 8`; routing half now stated for all three BLOCKED terminators, with the ledger half unmovable until a future blocked turn |
| BC-8 the graph moved the right way, independently verified | ✅ 95 open against a 115 baseline; three fresh verifications at 100%, 100% and 95.8% |

## Open, deliberately

- `…-20260825-1742.md#EFF-01` — 💡 low, below the floor, and **structurally unmovable** until a
  future driven turn terminates `BLOCKED` and its own ledger names `guide-me`.
- Five pre-2026-08-22 `EFF` rows and the wider legacy backlog, untouched by this engagement.
- `2348#OP-11`/`#OP-12` (gate tiering, lane declarations) — open by operator decision D2.
- `impl-verify/SKILL.md` at 9 B and `review-cycle/SKILL.md` at 28 B of margin to the 33,000 B
  target; the operator chose no action on 2026-08-25.
- CI red since 2026-08-07 for an unconfirmed Actions-billing reason; **every gate figure in this
  ledger is local**, nothing is pushed.
