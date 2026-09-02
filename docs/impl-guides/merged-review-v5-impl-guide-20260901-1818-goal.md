# Goal — flow-speed delivery, chapters 2 to 5

**Toolkit version:** 12.0.1
**Generated:** 2026-09-02 21:59:04 CEST
**Goal doc:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-goal.md`
**First guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-2159.md`
**Adopted guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
**Severity floor:** low
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
**Source reports:** `docs/audits/merged-review-v5.md`, `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md`, `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`

## Why this package is an adoption in place

`references/goal-loop.md` → `## Adopt-in-place continuation` governs and all four conditions hold.
The guide is exactly one, named by the operator. Its chain replays from committed evidence alone —
vacuously, because it is unattempted: `git ls-files` matches no implementation or verification
report against its stem for this guide's own `Source:` lineage, its `State` is `planned`, and its
`Next` is still a `/start-impl`. Its 75 source refs, severity filter `low`, target scope and
criteria copy without reinterpretation. No Goal package exists for it.

No successor guide is minted and no committed artifact is edited. The guide's stated precondition is
**met and was checked, not assumed**: it says the two target IVs chapter 1 emitted "must complete
first" because `IMPL-78` restores the guide corpus sweep, and
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`
records `IMPL-78` `verified` at `076a2db`. `IMPL-79` on that same guide is `partial` for a
recording gap the operator has ruled stranded; its substance was verified and it restores nothing
this guide depends on.

This package's Goal-doc path is 65 bytes, so the filled `/goal` condition template stays inside its
4,000-character ceiling with room to spare — the failure mode a 174-byte path produced two cycles ago.

## Goal

The toolkit's delivery loop stops paying for drag it can measure: a rung follows the task class
instead of defaulting upward, implementation work can leave the session under an operator-selected
delegation scope, every remaining medium-or-worse flow-speed finding is cleared, and the toolkit
gains the `/tests-review` capability it has no owner for.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is
verified by `impl-verify`; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The rung follows the task class, and the three plan-defect classes chapter 1 exposed are closed at the class rather than the instance. | Chapter 2's 11 cards all `verified`: the re-measure procedure names both task classes and bounds its own cost, `## Step 2` carries a downward-biasing rule scoped to implementation cards with `upward_bias_clauses` still exactly 5, a launched agent carrying no card resolves a rung, runtime detection carries a worked example per enumerated runtime, a Definition of Done is bound to a recorded reading, and a card's reader overlap is checkable at plan time. |
| BC-2 | Implementation work can leave the session with a delegation scope the operator selects. | Chapter 3's 6 cards all `verified`: the runtime executor axis names exactly two delegation scopes and the default in force when delegation is enabled without one, and `operator_selectable_delegation_scope` reads greater than zero. |
| BC-3 | No medium-or-worse flow-speed finding in the guide's target lineage remains open. | Chapter 4's 52 cards all `verified`, and `finding_guard.py open` lists no ref of this guide's 75 at or above `medium`. |
| BC-4 | The toolkit has a `/tests-review` capability with an owner. | Chapter 5's 6 cards all `verified`; the skill is discovered, carries its `references` symlink, and is inside the payload budget. |
| BC-5 | Every `context-budget.json` re-record is derived from the **final** tree of the wave group it closes, not from a mid-group one. | Within each chapter's wave group, the re-record is the last byte-changing action on any family's mandatory invocation path; `tests.test_skill_behaviour.ContextCostTests` is green at that group's result commit, with `test_the_recorded_family_maximum_matches_a_live_remeasure` byte- and skill-exact and `recorded_ceiling_defects` returning `[]`. |
| BC-6 | No committed artifact was edited and no name was chained. | `finding_guard.py check` reports no rewritten committed artifact on every round; every artifact this package mints uses the `{scope-stem}-{role}-YYYYMMDD-HHMM.md` form `references/review-lifecycle.md` → `## Artifact names` defines. |
| BC-7 | Nothing regressed. | `python3 tools/concurrent_test_run.py` shows no failing module absent from the round's re-measured baseline; the four coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck` each rc 0; the Node block rc 0 on both halves. |

`BC-5` is a goal-level criterion rather than a card's prose because the guide's own chapter-2
schedule violates it — see `## Wave order` below. The whole set is the terminal condition, not any
single chapter's.

## Why round 1 admits all 75 cards

The guide states each chapter is its own round. The phase machine cannot express that, and this was
measured rather than assumed. `DeliveryPhaseMachine.required_implementation_cards`
(`references/review-cycle-phase-contract.py:4074`) returns `self.target_cards` verbatim while
`latest_measured_outcomes` is empty; its only parameter, `changed_declared_scope`, is validated as a
subset and then discarded on that branch. `begin_implementation_attempt` with chapter 2's eleven
cards raises `ScopeViolation: implementation attempt must equal the repair selection; expected [75
refs], got [11]`. With all 75 it returns ACCEPTED at `delivery_round 1/12`.

Scoping a machine per chapter instead is structurally shut, not merely awkward:
`TerminalPackageContext.__post_init__` forces `goal_doc` to `{first_guide_stem}-goal.md`, so one
guide owns exactly one Goal doc, and four chapter-cycles would need four Parent cycles behind one
derived path.

So the chapters survive as **ordered wave groups inside one admitted attempt**, which preserves the
guide's actual engineering reason — each group runs on the toolkit the previous one improved — and
costs only the per-chapter verification, which the operator has already chosen to spend at round
granularity rather than per wave. Waves, commits and retries consume no round, so this is the
machine's designed shape rather than a workaround. The mismatch between the guide's written round
structure and the machine's rule is recorded as an operator candidate; it is not repaired here,
because the guide is immutable and the machine's rule is deliberate.

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. **Round 1 admits all 75 cards**, and the four chapters run as ordered wave groups inside
   it — see `## Why round 1 admits all 75 cards`. Every dirty exact repair → fresh verify is the
   next round. Outcome after clean, guide execution waves, workstreams, phases, and `O(n)`
   observations do not consume a round. Before agents, `begin_implementation_attempt` admits that
   exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. Every
   `/impl-guide` IV or EFF re-plan copies this Goal doc, First guide, Parent cycle, severity floor
   `low`, and Start profile `default` onto the new guide, and never passes `--runtime-profile promoted`.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument, written by a terminal writer that is not the
   still-running orchestrator.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation
   attempt. Clean verification may enter outcome only with empty target OP/IV/EFF, complete global
   checks, and the supplied closing chain head.
5. In a fresh session, measure each ordered original root separately with
   `/outcome-review {root} {closing chain head}` against that same head, then drain effect branches
   in order.
6. Run Business-verify for `BC-1`..`BC-7` and persist the complete pass/fail table in the
   authoritative terminal ledger before success.
7. `Review Cycle pipeline` is `delivery`, so the oracle is constructed with
   `requires_closing_reaudit=False` and no closing `/redo-code-review` is owed.

## Wave order, and why chapter 2 departs from the guide's own plan

The guide schedules chapter 2 as **seven waves of one agent each**, and schedules `IMPL-13` — the
chapter's single owner of the `tests/fixtures/skill-behaviour/context-budget.json` re-record — in
wave 4 of those 7. That placement is a measured plan defect, and this package corrects the order
rather than the guide, which is immutable.

`tests/test_skill_behaviour.py`'s `test_the_recorded_family_maximum_matches_a_live_remeasure`
asserts **byte-exact** equality between that fixture and a live `invocation_bytes()` remeasure, so
any byte added to a family's mandatory invocation path after the re-record reddens it.
`IMPL-13`'s `Blocked by` names `IMPL-8, IMPL-9, IMPL-10, IMPL-11`. Three further chapter-2 cards
change bytes on such a path, and two of them are scheduled **after** wave 4:

| Card | File it grows | Family maximum it moves | Guide's wave | In `IMPL-13`'s blockers |
|---|---|---|---|---|
| `IMPL-80` | `references/runtime-execution.md` | review, delivery | 4 | no — but its own card records the edge, and it shares wave 4's agent |
| `IMPL-82` | `start-impl/SKILL.md` | delivery — `start-impl` **is** that family's max owner | 5 | no |
| `IMPL-85` | `references/review-lifecycle.md` | review, delivery, experience, memory | 7 | no |

Executed as committed, chapter 2 therefore ends with `ContextCostTests` red and no card owning the
repair — the exact shape `IMPL-13`'s own Integration scenario describes as proof its figure came
from the chapter's final tree. This is the class
`docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-01` names: a sibling card
invalidates an observable through a file neither card declares sharing. It is that class's fifth
measured instance and the first caught before it cost a round.

This package runs `IMPL-13` **last**, and collapses the chapter's seven single-agent waves into
three by composing on the guide's own declared file ownership and dependencies instead of on tier:

- Wave 1 — `IMPL-8` | `IMPL-11`→`IMPL-80` | `IMPL-12` | `IMPL-81` | `IMPL-82` (five agents, pairwise disjoint owned paths)
- Wave 2 — `IMPL-9`→`IMPL-10`→`IMPL-85` | `IMPL-83` (two agents; the first chains the three cards that share `references/review-lifecycle.md`)
- Wave 3 — `IMPL-13` alone, re-recording the fixture from the chapter's final tree

Every ordering constraint the guide states is preserved: `IMPL-8`→`IMPL-9`→`IMPL-10`, both feeds
into `IMPL-13`, `IMPL-83` after workstream B releases `tests/test_runtime_execution_contract.py`,
and `IMPL-85` after workstream A releases `references/review-lifecycle.md`. The tier split the
guide used to separate waves is not a constraint under a launch call with per-agent selectors, which
is the second finding of that same report (`#OP-02`).

## Business-verify

This package has no runnable UI. Every BC above is a command or a code-owned behavioural check, so
Business-verify is the library/CLI path: run each `How to verify` cell and record its exact output
in the terminal ledger's BC table.

## Guardrails

- Max delivery rounds: 12 executable implementation → fresh-verification attempts. Four chapters are
  four rounds at best; the remaining eight are the repair budget. The 12th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 13 is `BLOCKED` before
  agents or an implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; the test count must not drop between iterations. No
  coverage floor and no payload budget may be raised to accommodate a card.
- The chapter's `context-budget.json` re-record is one action after every byte-changing card of that
  chapter has landed. Re-recording per card, or before the chapter's last such card, writes a figure
  that is stale on the next merge.
- No path under `docs/` may be renamed or rewritten. The naming rule is forward-only.
- `tests.test_skill_behaviour` (10 failures) and `tests.test_dependency_contract` (1 failure) are
  the operator-declared known-red baseline carried into this cycle. Anything red beyond those two
  belongs to this cycle and is not admissible as pre-existing.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
| 0 | 0 | package | guide adopted in place; 75 cards, 4 chapters, 0 attempted | none yet | not run | planned |
