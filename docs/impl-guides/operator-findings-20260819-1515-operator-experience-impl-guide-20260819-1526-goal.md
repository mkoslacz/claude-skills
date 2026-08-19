# Goal — the toolkit explains itself, resumes what it started, and stops paying for paperwork

**Toolkit version:** 9.0.0
**Generated:** 2026-08-19 15:26:00
**Goal doc:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
**Parent cycle:** none — standalone goal
**Severity floor:** low
**Start profile:** default
**Review Cycle pipeline:** none
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20260819-1515-operator-experience.md`

## Goal

An operator who does not remember this toolkit can use it: ask what exists and get an answer, hand it
an unfinished guide and have it finish the job without a second prompt, be walked through the
decisions only they can make, and move the session to another machine. The shared memory reaches the
skills that should read it and is curated rather than accumulated. And the flow stops charging for
work nobody reads — an aged finding is re-measured instead of rotting, the cost estimate says what it
costs in bytes, and the code review finally asks whether the code should exist at all.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is
verified by `impl-verify`; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A guide that already has an implementation report and carries no Goal identity row has a documented continuation that is not `BLOCKED`, and the orchestrator's own file names both that route and the launched no-history executor that runs each fresh step | Read `references/goal-loop.md` and `review-cycle/SKILL.md`; `grep -c "no-history" review-cycle/SKILL.md references/runtime-execution.md` is non-zero for both |
| BC-2 | An operator can ask one question and learn which skills exist, what each does, and what OP, IV, EFF, CR, LCR and IMPL mean — from an invocable skill that derives its answer rather than restating it | Invoke the documentation skill and read its answer; confirm the finding-class table exists in `references/review-lifecycle.md` and the skill reads it rather than copying it |
| BC-3 | A naming and namespace proposal exists covering discoverability, family naming, finding classes and a package name, each with a recommendation, a rejected alternative and the blast radius — and nothing has been renamed | Read the document under `docs/proposals/`; `git log --diff-filter=R --name-only` shows no skill directory renamed by this delivery |
| BC-4 | `guide-me`, `handover`, `pragmatic-review` and `progress-status` exist, each is the expected winner of at least one measured routing brief or carries a recorded routing gap, and the code review reaches the pragmatic pillar | `ls -d guide-me handover pragmatic-review progress-status`; the routing tests pass; `grep -ci "pragmatic" extended-code-review/SKILL.md` is non-zero |
| BC-5 | The shared vault is reachable from more than the two files that name it today, through the shared memory reference and with a stated byte bound, and a curation capability exists whose trigger policy is written down | `grep -rl "vault_root" --include="SKILL.md" .` plus `references/memory-schema.md`; read the bound and the recorded trigger |
| BC-6 | The three ROI defects are closed: the lifecycle names a re-measurement step for an aged finding that closes nothing by age, the cost estimate carries a byte term, and `impl-verify` records its zero-downgrade decision | `grep -ci "re-measure" references/review-lifecycle.md`, `grep -ci "bytes" review-cycle/SKILL.md`, and the recorded decision in `impl-verify/SKILL.md` are all non-zero |
| BC-7 | The payload-target question is answered on the record — the target moved with its measurement, or the refactor was chosen and emitted as its own finding — and `HARD_CAP_BYTES` is unchanged | Read `tools/skill_payload_budget.py` and the implementation report; `grep -n "HARD_CAP_BYTES" tools/skill_payload_budget.py` still reads `50_000` |
| BC-8 | The whole tree is green in both languages on Node 22, and the lossless guard passes | Run the documented Python gate block and the Node gate block whole; `python3 references/finding_guard.py check --root . --base HEAD` passes |

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Outcome after clean, guide execution waves, workstreams, phases and `O(n)` observations do
   not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends
   none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and print its complete snapshot. Every `/impl-guide` IV, EFF or full re-plan
   copies this Goal doc, First guide, Parent cycle, severity floor and Start profile onto the new
   guide, and adds `--runtime-profile promoted` only if this goal-doc records `promoted`. It does
   not.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation
   attempt. Clean verification may enter outcome only with empty target OP/IV/EFF, complete global
   checks, and the supplied closing chain head.
5. In a fresh session run `/outcome-review docs/audits/operator-findings-20260819-1515-operator-experience.md {closing chain head}`.
   There is one root. Then drain effect branches in order: an emitted `EFF` replaces only its branch
   head; `achieved` emits nothing.
6. Run **Business-verify** for every BC and print the pass/fail table before success.
7. This is a standalone `delivery`-shaped package: no opening review and no closing
   `/redo-code-review`. Construct the oracle with `requires_closing_reaudit=False`.

**Ordering this delivery cannot reorder.** Wave 4 runs last by construction: `IMPL-29` re-derives the
routing corpus once for all seven new descriptions, and `IMPL-28` measures the payload target on the
post-round sizes. A repair that pulls either forward invalidates its own measurement.

## Surface every turn (so the evaluator can judge)

- The complete mandatory phase snapshot from `references/prototype-delivery-phase-machine.md`,
  including all pointers, pending implementation admission, queues, global sets, target subset and
  entering-ref accounting.
- The stable Goal doc, First guide, Parent cycle, severity floor and Start profile copied by the
  current guide and the newest implementation/verification evidence.
- The BC pass/fail table.
- Test count — it must not drop against the previous iteration.

## Guardrails

- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The fifth may
  reach its cumulative-clean outcome; a sixth `begin_implementation_attempt` is `BLOCKED` before
  agents or an implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates or holistic audit is `BLOCKED`. Both language
  blocks count — a Python-only gate run has already shipped a reddened Node contract test here.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; the test count must not drop between iterations.
- Scope, recurrence, material-decision and operator gates are `BLOCKED`, never success. `IMPL-28`
  carries a decision-needed marking and will fire one.
- Nothing in this delivery renames a skill, a directory or a finding class. `IMPL-10` proposes;
  adoption is a separate operator decision outside this goal.

## Iteration ledger (printed each turn; immutable handover artifact on stop)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Condition

Run until every card on
`docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
reaches an independently verified outcome or an operator-confirmed decision row, every BC above
passes its own verification, and no ref rooted in
`docs/audits/operator-findings-20260819-1515-operator-experience.md` remains open at any severity —
the floor is `low`, so success here is literal zero for this source. Stop earlier on any of: `K = 2`
consecutive open-set observations with an empty `left(n)`; an attempt to begin delivery round 6; or
an operator gate, of which `IMPL-28`'s decision is a known one. Every stop writes a report.
