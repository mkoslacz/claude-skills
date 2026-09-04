*plumbrule v12.0.1*

# Goal — a delegated runtime that may write, and a gate that decides

**Toolkit version:** 12.0.1
**Generated:** 2026-09-04 21:58:00 CEST
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`

## Goal

Delegated implementation becomes a shape this toolkit can actually run — the permission, the
contract and both readers agreeing on one set of admissible sandboxes and on who commits — and the
gate that decides after a wave is named in the two files an integrator reads, so a round can no
longer ship on five green quick gates while three modules are red.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A delegated launch that produces artifacts is admitted by a checked-in grant, and no admitted grant names `danger-full-access` or omits its sandbox | run the `#OP-01` `Read how` verbatim: it returns `any_can_write: True` with `read-only` still among the pinned sandboxes; `python3 -m unittest tests.test_lightweight_contract` exits 0 |
| BC-2 | The grant, `references/runtime-execution.md`, `start-impl/SKILL.md`, `references/baseline-allowlist.md` and `CLAUDE.md` state the same admissible set, and none still asserts a single pinned value | `grep -rn -- "--sandbox" .claude/settings.json references/ */SKILL.md CLAUDE.md` shows no surviving single-value claim; `delegated_execution_defects(references/runtime-execution.md)` returns `[]` |
| BC-3 | Deleting the whole-tree-decides sentence from **either** `start-impl/SKILL.md` or `references/worker-execution-protocol.md` reddens a named test | mutate each copy in a scratch string and run the new reader; both must return a non-empty defect list naming the file |
| BC-4 | No open ref rooted in the source report sits at or above `medium` without an operator-confirmed decision row | `python3 references/finding_guard.py open --root .` filtered to `operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md` |
| BC-5 | The whole-tree run reports no failing module beyond the two operator-reserved ones | `python3 tools/concurrent_test_run.py` — `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract` only |

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh
   independent verify. The initial guide prepares round 1; every dirty exact repair → fresh verify
   is the next round. Outcome after clean, guide execution waves, workstreams, phases and `O(n)`
   observations consume none. Before agents, `begin_implementation_attempt` admits that exact
   attempt and its cards.
2. Derive the current state with `references/review-cycle-phase-contract.py`; execute only its legal
   next phase and persist its complete snapshot in the authoritative report. After that artifact is
   staged-role checked, committed and digested, return only the eight-field compact projection.
   Every `/impl-guide` IV, EFF or full re-plan copies this Goal doc, First guide, Parent cycle,
   severity floor and Start profile onto the new guide, with no `--runtime-profile promoted`.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation attempt.
5. In a fresh session run `/outcome-review {source report} {closing chain head}`.
6. Run Business-verify for BC-1..BC-5 and persist the complete pass/fail table in the terminal
   ledger before success.

**Execution ownership for this package.** The orchestrating session authors every guide, commits,
and verifies. A delegated Codex runtime executes cards and authors neither the plan nor its
verification. Its returned values are a claim set the orchestrator re-measures locally before any
figure enters an artifact.

## Guardrails

- Max delivery rounds: 5. `begin_implementation_attempt` for attempt 6 is `BLOCKED`.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken a test; the test count must not drop between iterations. The two
  operator-reserved red modules are never widened, baselined or narrowed.
- **No silencing.** A red gate stays red and is reported red.
- Scope, recurrence, material-decision and operator gates are `BLOCKED`, never success — except
  where `references/continuous-mode.md` defers them into this cycle's decision register.

## Iteration ledger

Accumulated durably in `docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md`
and emitted once at a terminator.
