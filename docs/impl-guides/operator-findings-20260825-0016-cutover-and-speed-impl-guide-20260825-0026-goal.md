# Goal — the V3 work ends in defaults or deletions, and the suite is measurably faster

**Toolkit version:** 10.0.0
**Generated:** 2026-08-25 00:33:16 +0200
**Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
**Severity floor:** medium
**Start profile:** promoted
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`

## Goal

Every V3 optimization mechanic ends as the executed default or is deleted with its harness; the gate
that bounds per-invocation cost can fail on growth; the suite is measurably faster; and a correct
`BLOCKED` reaches the operator as something they can act on.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is
verified by `impl-verify`; these verify the emergent outcome. Each is a **census or count** except
BC-8: necessary, not sufficient. BC-8's independent verifier is what checks that the enabled routes
actually dispatch.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | No candidate literal survives in shipped code. | The census command recorded in `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04` prints `0`. The non-route refusal reason is renamed by IMPL-03, so a non-route may not wear the prefix to reach this number. |
| BC-2 | The shadow apparatus is gone. | `for f in tools/optimization_shadow.py tools/review_shadow_evidence.py tools/node_gate_evidence.py tests/test_optimization_shadow.py tests/test_review_shadow_evidence.py tests/test_node_gate_evidence.py; do test -e "$f" && echo EXISTS "$f"; done` produces no output. |
| BC-3 | The cost gate's self-derivation is gone and the classification is pinned. | `grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` and `grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` both print `0`; the membership-shape pins for `runtime-execution.md` (five skills) and `review-lifecycle.md` exist and are green. |
| BC-4 | Mandatory context fell and no ceiling rose. | The live derivation recorded in `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05` reports `review` ≤ `124,252` B and `delivery` ≤ `134,190` B, with ceilings ≤ `154,000` / `165,000`. |
| BC-5 | The suite is measurably faster on three independent measures. | `tests.test_context_packet` spawns ≤ `1,000` git processes by the counting recipe in `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md`; the named goal-loop test runs < `60` s standalone quiet; the published Python gate runs < `1,700` s quiet and green. Every timing carries its own load context with `uptime` beside it; only quiet values enter records. |
| BC-6 | The gate is concurrent in the docs. | The concurrent invocation is present in `CLAUDE.md`, `AGENTS.md`, `README.md` and `.github/workflows/tests.yml` — 4 of 4, the three docs byte-identical, mirror tests green — and only after the four coverage floors were measured under the concurrent runner. |
| BC-7 | A block reaches the operator, and a receipt states its number. | Every blocked ledger written after the promotion commit `2e5e687` names `guide-me` by path and carries the question, why it cannot be answered here, and one row per option with its cost; the `#OP-02` command of `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md`, restricted to reports whose adding commit descends from `2e5e687`, reports `0` violators; the contract test exists. |
| BC-8 | The graph moved the right way and an independent verifier says so. | `python3 references/finding_guard.py open --root .` shows none of the 25 refs in this guide's Handoff Scope, and an open count below `115` (the pre-package baseline reading); the final fresh `/impl-verify` reports 100%, or the session ends `BLOCKED` with the operator walkthrough. |

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Outcome after clean, guide execution waves, workstreams, phases and `O(n)` observations do
   not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   staged-role check, commit and digest, return only the eight-field compact projection. Every
   `/impl-guide` IV, EFF or full re-plan copies Goal doc, First guide, Parent cycle, severity floor
   and Start profile onto the new guide, and includes `--runtime-profile promoted` because this
   goal-doc records `promoted`.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation attempt.
5. In a fresh session run `/outcome-review` on the root against the closing chain head, then drain
   effect branches in order.
6. Run Business-verify for every BC above and persist the complete pass/fail table in the terminal
   ledger before success.
7. Pipeline is `delivery`: no opening review and no closing re-audit.

## Guardrails

- Max delivery rounds: **5** executable implementation → fresh-verification attempts.
  `begin_implementation_attempt` for attempt 6 is `BLOCKED` before agents or a report.
- Stall: **two** consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates or holistic audit is `BLOCKED`. Gates run
  whole, in **both** languages — the two suites read each other's files.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; the test count must not drop between iterations **except**
  by exactly the tests contained in the modules IMPL-02 deletes, which is a planned deletion and is
  recorded as such with its per-module count.
- **No third state.** No card may reach a terminal implemented/verified state for "candidate
  prepared". Every mechanic card ends in *default in code* or *deleted*; an honest `failed` or
  `blocked` carrying its measurement is the third acceptable ending. No new `candidate-*` route,
  shadow arm or opt-in flag may be introduced among the optimization routes.
- Scope, recurrence, material-decision and operator gates are `BLOCKED`, never success. The
  subject-recurrence gate for the candidate subject already **fired** and is recorded as waived by
  the operator's prior explicit authorization (specification decision D3); a *new* recurrence is a
  fresh gate.
- A terminal `BLOCKED` ends the driven turn by producing the `guide-me` walkthrough in the reply —
  the exact question, why it cannot be answered here, one row per option with its cost — and copies
  it into the ledger naming `guide-me` by path. This binds from turn one, before IMPL-10 lands.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
