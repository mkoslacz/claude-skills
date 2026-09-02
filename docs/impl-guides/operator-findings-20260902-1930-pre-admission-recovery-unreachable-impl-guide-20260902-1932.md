*plumbrule v12.0.1*

# Implementation guide — make the pre-admission recovery route reach a repair round

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md`
**Generated:** 2026-09-02 19:32:04 CEST
**Severity filter:** low
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `e9be015`

## Why this guide exists

`docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01` has already
cost a cycle. `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md` sits with five
cards `verified`, two repaired and committed, and no admissible move to verify the repair, because
the documented escape from a blocked verifier admission guards itself with a condition only it can
satisfy.

---

### IMPL-1: Route a blocked repair verification without letting an accepted one be re-classified

**Source:** `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — pre-admission recovery reachability
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `python3 tools/concurrent_test_run.py` → `Ran 1964 tests in 309.1s across 47 modules (2 failed)`, measured at `3de7beae8725be39fabb84df37678e3e29b8ac20`. Command equality and commit reachability both hold from this guide's base, so the recorded baseline is admitted rather than re-measured. The two failing modules are `tests.test_skill_behaviour` (10, stale context-budget fixture) and `tests.test_dependency_contract` (1, host toolchain drift); neither is this card's.

#### Context

`recover_pre_admission_block` refuses when `self.pointers.verification_chain_head` is not `None` and
not in `self._pre_admission_blocked_heads`. That set is populated at exactly one site —
`self._pre_admission_blocked_heads.add(evidence.report)` inside the recovery function itself — so it
only ever holds reports a previous recovery already routed. Consequently the guard passes only when
the head is `None`, which is true for a guide's first verification and false forever afterwards.

The guard's **intent** is correct and must be preserved: a recovery must never re-classify a
verification that was accepted. But it tests the wrong value. The thing that must not be re-classified
is the report being routed; the accepted head is merely where that report would land.

The function already establishes everything needed for the narrower test: it requires
`evidence.guide == self.pointers.current_guide`, that `evidence.implementation_report` and
`implementation_order` equal the exact latest implementation, that `attempted_cards` match it, and
it calls `_require_fresh_artifact_path` on the report. A blocked report of the current latest
implementation is therefore already proven to be a new verification attempt, not a replay of an
accepted one.

#### Reading at guide time

**Copied verbatim from the source's `## Expected effects` row.**

*Read how:* `python3 -c "import re;t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();print({'guard_requires_blocked_head_membership':bool(re.search(r'not in self\._pre_admission_blocked_heads',t)),'sites_that_can_add_membership':len(re.findall(r'self\._pre_admission_blocked_heads\.add',t)),'such_sites_outside_the_recovery_itself':len([n for n in re.findall(r'def (\w+)\(',t) if n!='recover_pre_admission_block' and '_pre_admission_blocked_heads.add' in t.split('def '+n+'(')[1].split(chr(10)+'    def ')[0]])})"`

*Value at emission:* `{'guard_requires_blocked_head_membership': True, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}`

#### What to do

1. Replace the head-membership guard in `recover_pre_admission_block` with one that refuses exactly
   the case the intent names: the report being routed **is** the accepted verification-chain head.
   Everything the function already checks — same guide, exact latest implementation report and
   order, identical attempted-card set, fresh artifact path — is what makes the narrower test
   sufficient.
2. Keep `_pre_admission_blocked_heads` and keep adding to it. It still records which heads arrived
   by this route, and a repeat block on the same report must stay idempotent rather than becoming a
   second recovery.
3. Update the docstring and `references/prototype-delivery-phase-machine.md`'s pre-admission
   disposition so both state that the route serves a repair round as well as a first verification.
   The reference currently implies this without saying it; make it explicit, and say what is still
   refused.
4. Add tests covering **both** directions on the real shape: a blocked repair verification, after an
   earlier accepted head, routes to `verify dirty` and admits the next `/start-impl`; and a report
   that equals the accepted head is still refused with a message naming that.
5. Add a non-vacuity control: the earlier accepted verification's own outcomes must survive the
   recovery for cards outside the repair selection, so the route cannot quietly reset the guide.
6. Change no other transition, no fixture, and no committed artifact.

Follow the pattern in: the function's existing precondition ladder, which raises a distinct
`TransitionViolation`/`EvidenceViolation`/`ScopeViolation` per failure rather than one blanket error.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The source's `Read how`, re-run unchanged, reports `guard_requires_blocked_head_membership` as `False`.
- [ ] A blocked repair verification — an accepted head from an earlier round, then a new implementation, then a blocked report of it — routes to `verify dirty`, asserted by a test.
- [ ] After that routing, `begin_implementation_attempt` admits the exact repair selection, asserted in the same test.
- [ ] A report equal to the accepted verification-chain head is still refused, asserted by a test whose message assertion names the accepted-head case rather than only the exception type.
- [ ] Cards outside the repair selection keep the outcome the earlier accepted verification gave them, asserted by a test.
- [ ] `_pre_admission_blocked_heads` still exists and is still populated, and a repeat recovery of the same report does not double-count a round.
- [ ] `references/prototype-delivery-phase-machine.md` states that the route serves a repair round and what it still refuses.
- [ ] `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` exits `0`.
- [ ] `python3 tools/concurrent_test_run.py` shows no failing module beyond the two in the recorded baseline.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD`, `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` each exit `0`.
- [ ] No path under `docs/` is modified except `references/prototype-delivery-phase-machine.md` is **not** under `docs/`; no committed report or guide changes.

#### Edge cases

- **A repair round's blocked verification routes, where it previously could not.** Falsifiable by the source's reader and by the new routing test; this is the whole finding.
- **An accepted verification can still never be re-classified as blocked.** A report equal to the current head is refused. Without this the repair retires the guard's real intent, which is the failure mode to avoid.
- **A first verification's block still routes**, unchanged. The fix must not trade one reachable case for another.
- **Outcomes outside the repair selection survive.** The earlier accepted verification's `verified` cards keep that outcome across the recovery; only the attempted cards become blocked.
- **A repeat recovery of the same blocked report is idempotent** and does not spend a second delivery round.
- **A blocked report naming a different guide, a stale implementation report, or a different attempted-card set is still refused** by the checks already in place, which this card does not touch.
- **Not testable, and why:** that no *other* guard in this module is self-satisfying in the same way. This card fixes the one that blocked a cycle; a census of the shape is separate work and is deliberately not claimed.

#### Test scenarios

- **Unit:** a machine replayed through accept-verification, a second implementation, then `recover_pre_admission_block` on a fresh blocked report reaches `verify dirty`; before this card the same sequence raises `pre-admission recovery cannot replace an accepted verification head`.
- **Unit:** `recover_pre_admission_block` with `evidence.report` equal to the accepted head raises, and the test asserts on the message substring naming that case.
- **Unit:** after the routing, `begin_implementation_attempt(guide, repair_selection)` returns `None` and the delivery round advances by exactly one.
- **Unit:** a card verified by the earlier accepted verification and outside the repair selection still reads `verified` in the cumulative fold after recovery.
- **Integration:** `python3 -m unittest tests.test_review_cycle_phase_contract` is green, and the module's test count does not drop.

#### Dependencies
- Blocked by: none
- Blocks: the stranded-work-recovery cycle, which has no admissible move until this lands

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one agent, one
wave. The card is `high` because it widens a guard on the toolkit's central phase machine, and a
widening that goes too far silently retires a real constraint — the exact failure this session has
already measured once.

**This card MUST be implemented by a launched agent, not inline by the orchestrator.** Protected
verification admission requires every writer terminal before admission, and an orchestrator that is
still running can never be terminal. An inline round therefore cannot be verified at all — measured
in `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`, which is the blocked
report this guide exists to make routable.

### Guide execution wave 1 — `high` (sequential)
- **Agent 1 — Workstream A: pre-admission recovery reachability** — IMPL-1 — files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential) — Integration
- Run the full gate block once and resolve conflicts

The lane cells are fail-closed: this repository declares no `fast` or `wave` lane, and
`docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md` records the measured recall
admission that keeps every gate point at `full`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 0 | S | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md`
- Scope: `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01`
- State: `planned`
- Evidence: `e9be015` — one card over the single operator finding; the card carries the finding's own `Read how` and `Value at emission` verbatim, and its DoD pins both directions so the widening cannot retire the guard's real intent
- Next: `/start-impl docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md IMPL-1`
