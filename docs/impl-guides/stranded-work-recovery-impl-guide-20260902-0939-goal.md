# Goal — stranded work recovery and plan integrity

**Toolkit version:** 12.0.1
**Generated:** 2026-09-02 11:57:57 CEST
**Goal doc:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-goal.md`
**First guide:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-1157.md`
**Adopted guide:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
**Severity floor:** low
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
**Source reports:** `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md`, `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md`, `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md`, `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md`, `docs/audits/operator-findings-20260902-0830-plan-dry-run.md`

## Why this package is an adoption in place

`references/goal-loop.md` → `## Adopt-in-place continuation` governs and all four conditions hold.
The guide is exactly one, named by the operator. Its chain replays from committed evidence alone —
vacuously, because it is unattempted: `git ls-files` matches no implementation or verification
report against its stem, its `State` is `planned`, and its `Next` is still a `/start-impl`. Its
source refs, severity floor `low`, target scope and criteria copy without reinterpretation. No Goal
package exists for it.

No successor guide is minted and no committed artifact is edited, so the hazard the migration route
guards — two guides carrying one card — does not arise. The guide's own predecessor
`docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0849.md` is the first attempt this one
already replaces, by that guide's own Handoff; it is history and is not executed.

Unlike the preceding cycle, this package **can** carry a Goal doc, and the difference is measured
rather than assumed. Its derived path is 72 bytes. The preceding cycle's was 174, which pushed the
published `/goal` condition template to 4,036 characters against its 4,000-character ceiling and
reddened
`tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_filled_condition_template_stays_under_the_bound`.
`IMPL-7` of this very guide is the fix for the defect behind that, which is why it runs first.

## Goal

A delivery round can no longer silently lose work or assert a state it never reached: lifecycle
artifact names stay bounded instead of chaining toward `NAME_MAX`, a target-IV replan cannot strand
the parent guide's dirty cards, a verification-chain head cannot be seeded onto a machine that has
spent no round, a multi-admission plan can be replayed before its guide is committed, and the
recorded test baseline and guide-header sweep are read rather than trusted.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is
verified by `impl-verify`; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | No active instruction prescribes a chained lifecycle stem, and the rule lives once in the shared contract. | The source's own reader returns `{'docs_prescribing_a_chained_stem': 0, 'code_sites_deriving_lineage_from_a_filename': 0}`; the placeholder sweep over `tracked_instruction_markdown()` returns `0 []`; `references/review-lifecycle.md` carries the stem rule and no skill restates its definition. |
| BC-2 | A newly minted artifact's name is bounded by its scope stem, not by its lineage. | A successor minted from the 150-byte `…-impl-guide-20260901-2232` chain computes to a name whose basename is under the 229-byte `PATH_COMPONENT_CEILING_BYTES`, and `_exact_markdown_path`, `REPORT_STAMP` and both role-shape regexes still admit and parse that name. |
| BC-3 | A target-IV replan can no longer strand the parent guide's dirty cards. | `accept_target_iv_guide` refuses before `_reset_for_replanned_guide` when the parent guide still carries `partial`/`failed`/`blocked` target cards, and a repair-before-replan path is reachable; `tests.test_review_cycle_phase_contract` green including its non-vacuity control. |
| BC-4 | A delivery state cannot be asserted instead of reached. | Constructing `PhasePointers` with a `verification_chain_head` that does not belong to its `current_guide`, or on a machine that has spent no delivery round, is refused. |
| BC-5 | A proposed multi-admission sequence is replayable against the phase machine before its guide is committed, and it inherits the check `BC-4` installs. | The dry-run entry point accepts a proposed admission sequence, returns the machine's own verdict for each step, writes no lifecycle artifact and no state, and a seeded fabricated head is rejected by it. |
| BC-6 | The recorded test baseline and the guide-header sweep are read, not trusted. | The baseline reader resolves a guide's recorded count/command/commit with a live-wins rule when they disagree; the guide-header sweep's corpus includes a guide staged for its own commit; the gate-depth recall admission has run and any declared shallower depth carries it. |
| BC-7 | Nothing regressed. | `python3 tools/concurrent_test_run.py` shows no failing module absent from the round's re-measured baseline; five coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy`, `shellcheck` each rc 0; the Node block rc 0 on both halves. |

`BC-1`, `BC-2` and `BC-7` are the criteria `IMPL-7` alone must satisfy; the rest belong to the other
six cards. The whole set is the terminal condition, not any single card's.

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1 and **all seven cards are admitted inside it**; every
   dirty exact repair → fresh verify is the next round. Outcome after clean, guide execution waves,
   workstreams, phases, and `O(n)` observations do not consume a round. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends
   none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   that artifact is staged-role checked, committed, and digested, return only the eight-field
   compact projection. Every `/impl-guide` IV or EFF re-plan copies this Goal doc, First guide,
   Parent cycle, severity floor `low`, and Start profile `default` onto the new guide, and never
   passes `--runtime-profile promoted`.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation
   attempt. Clean verification may enter outcome only with empty target OP/IV/EFF, complete global
   checks, and the supplied closing chain head.
5. In a fresh session, measure each of the six ordered original roots separately with
   `/outcome-review {root} {closing chain head}` against that same head, then drain effect branches
   in order.
6. Run Business-verify for `BC-1`..`BC-7` and persist the complete pass/fail table in the
   authoritative terminal ledger before success.
7. `Review Cycle pipeline` is `delivery`, so the oracle is constructed with
   `requires_closing_reaudit=False` and no closing `/redo-code-review` is owed.

## Wave order, and why it departs from the guide's own plan

The guide schedules `IMPL-7` last, in wave 6. That ordering is **file-conflict serialization, not
dependency**: `IMPL-7` shares `start-impl/SKILL.md` with `IMPL-1` and `IMPL-2`, and
`references/review-lifecycle.md` and `impl-verify/SKILL.md` with `IMPL-4`. Its own card records
`Blocked by: none`.

This package runs `IMPL-7` first and alone, because the defect it fixes is live and is already
costing delivery: the preceding cycle could not mint a Goal package at all, and the
`…-2232` lineage measured 150 B → 176 B → 204 B → 230 B against a 229 B ceiling, leaving it one
round from unwritable names. Running it alone preserves every file-conflict constraint the guide's
colouring encodes, because no other agent is running.

The guide's one genuine dependency is preserved exactly: `IMPL-5` still runs before `IMPL-6`,
because `IMPL-6`'s dry run must inherit the check `IMPL-5` installs on a seeded verification-chain
head, or the replay becomes the fabrication route `IMPL-5` exists to close. Resulting order:
`IMPL-7`, then `IMPL-5`, then `IMPL-2`, `IMPL-3`, then `IMPL-1` and `IMPL-4`, then `IMPL-6`.

## Business-verify

This package has no runnable UI. Every BC above is a command or a code-owned behavioural check, so
Business-verify is the library/CLI path: run each `How to verify` cell and record its exact output
in the terminal ledger's BC table.

## Guardrails

- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The 5th may reach
  its cumulative-clean outcome; `begin_implementation_attempt` for attempt 6 is `BLOCKED` before
  agents or an implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; the test count must not drop between iterations. No
  coverage floor and no payload budget may be raised to accommodate a card — `IMPL-7` in particular
  has 18 bytes of headroom on `impl-guide` and 2 on `impl-verify`, and the fix is required to fit
  inside them rather than to move them.
- `IMPL-7` must not edit retained `DELIVERY_REMEASUREMENT_HISTORY` or
  `B0_CONTEXT_REMEASUREMENT_HISTORY` rows to green a pre-existing arithmetic failure; that would be
  fabricated evidence, and the pre-existing failure is explicitly not its to close.
- No path under `docs/` may be renamed or rewritten. The naming rule is forward-only and rescues no
  existing lineage.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
