*plumbrule v12.0.1*

# Operator findings — the pre-admission recovery route cannot reach a repair round

**Generated:** 2026-09-02 19:30:11 CEST
**Toolkit version:** 12.0.1
**Source:** operator decision after cycle 2's repair verification returned `pre-admission-blocked-v1` and the documented recovery route refused every way out, leaving the cycle with no admissible move
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader is a static read of the guard and of every site that can satisfy it, which is what the
defect is about: a condition whose only satisfier is the function the condition guards. It
discriminates — replacing the guard expression moves its first cell.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | critical | `references/review-cycle-phase-contract.py` — `recover_pre_admission_block`'s head guard against `_pre_admission_blocked_heads`, and `references/prototype-delivery-phase-machine.md`'s pre-admission disposition | **The documented escape from a blocked verifier admission is unreachable for every round after the first, because its guard requires membership in a set only that same function can populate.** `recover_pre_admission_block` refuses when `verification_chain_head` is not `None` and not in `self._pre_admission_blocked_heads`; measured, that set has exactly **1** site that can add to it and **0** such sites outside the recovery function itself, so the only heads it ever contains are ones a previous recovery already routed. A guide whose *first* verification blocks has `verification_chain_head is None` and passes; a guide whose *repair* verification blocks has an accepted head from the earlier round and can never pass. There is then no admissible move at all: the phase is `verify`, `begin_implementation_attempt` is legal only from `implement` or `verify dirty`, and `accept_verification` needs a semantic result the blocked verifier never produced. `references/prototype-delivery-phase-machine.md` states the intent the code does not deliver — "Its immutable `pre-admission-blocked-v1` report is nevertheless the exact feedback head for the same-guide repair" — without qualifying it to first verifications. Measured live and at cost: `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md` blocked with `Missing admission coordinate: admitted_writer_owners`, and `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md` reached a state where five cards are `verified`, two are repaired and committed, and no route exists to verify the repair. The guard's intent is sound and must survive: recovery may not re-classify a verification that was *accepted*. What it actually blocks is broader than that intent, because it tests the head rather than the report being routed. Outcome: a blocked verification report of the current latest implementation report routes into `verify dirty` whether or not an earlier verification was accepted, while a report that **is** the accepted head is still refused, so an accepted verification can never be re-classified as blocked. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01` | the recovery guard's satisfiability: whether it demands membership in the blocked-head set, and how many sites outside the recovery itself can grant that membership | `python3 -c "import re;t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();print({'guard_requires_blocked_head_membership':bool(re.search(r'not in self\._pre_admission_blocked_heads',t)),'sites_that_can_add_membership':len(re.findall(r'self\._pre_admission_blocked_heads\.add',t)),'such_sites_outside_the_recovery_itself':len([n for n in re.findall(r'def (\w+)\(',t) if n!='recover_pre_admission_block' and '_pre_admission_blocked_heads.add' in t.split('def '+n+'(')[1].split(chr(10)+'    def ')[0]])})"` — run from the repository root on a clean tracked tree | `{'guard_requires_blocked_head_membership': True, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}` |

## Handoff
- Source: `operator decision` — the operator chose to repair the route rather than close the cycle blocked or hand it over
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `e9be015a` — the reader above run at that commit returns the recorded triple. The unreachability was additionally confirmed behaviourally by replaying the exact shape through the shipped machine: a first-verification block routes (`True`), and the same block after an accepted head refuses with `pre-admission recovery cannot replace an accepted verification head` (`False`). The live cost is `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`, whose `## Card verification` records all seven cards `not checked` with "Admission facts unavailable"
- Next: `/impl-guide docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md low`
