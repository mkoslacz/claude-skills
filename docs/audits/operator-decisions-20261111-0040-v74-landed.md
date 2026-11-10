# Operator decisions — pragmatic review v74 CR-01 repaired inline and closed landed

**Generated:** 2026-11-11 00:40:00
**Source:** the standing instructions G-162 ("rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje") and G-175 ("zeby nie mnozyc releasow"); the consumer session `Flutter app UI finalization`'s report of 2026-11-10, sent at Mateusz's request; the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a2dfbb59601365d73fe1665b552f35ad4f741390`

## Context

`docs/audits/pragmatic-review-report-v74.md` CR-01 (❌ crit.): `DeliveryPhaseMachine.resume_global_gate` refused every global-gate resumption once any verification of the guide had been accepted, so a `GLOBAL_GATE` stop on a guide's second verification could never resume. The consumer's cycle is blocked on it. `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner of this repository in flight; 16.12.8 is released. The fix deletes one condition and adds one test, inside `references/inline-repair.md`'s bound, and was committed with an `Inline-repair:` trailer after a passing targeted gate (`Ran 1235 tests in 1430.2s across 32 modules (0 failed)`). The consumer's `RESUME-01` act stays valid (v74 readings). v74 Q2 (how the consumer proceeds before 16.12.9 is installed) is answered by releasing 16.12.9.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-206 | `/add-to-cycle` verdict and route for `docs/audits/pragmatic-review-report-v74.md#CR-01` (v74 Q1) | repaired inline and closed `landed`; released as 16.12.9 | The inline commit below and its `landed` row | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v74.md#CR-01` | landed | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-206): `resume_global_gate` no longer refuses an act because the guide already has an accepted verification; `tests/test_global_gate_resumption.py` gains `test_a_stop_after_an_accepted_dirty_verification_resumes` | a global-gate act for a later verification of a guide is refused as stale although its report, attempt, bound and failed checks match | `a2dfbb59601365d73fe1665b552f35ad4f741390` | From the repository root: `python3 -c "from tests import test_review_cycle_phase_contract as p;C=p.CONTRACT;m=p.machine(round_bound=5);a=p.admit_and_accept_implementation;v=p.verification;a(m,p.implementation(p.IMPL_1,1,p.CARDS,None));m.accept_verification(v(report=p.VERIFY_1,implementation_report=p.IMPL_1,implementation_order=1,previous=None,outcomes={p.CARD_A:'verified',p.CARD_B:'partial'},checks=C.GlobalChecks(True,True,True)));a(m,p.implementation(p.IMPL_2,2,frozenset({p.CARD_B}),p.VERIFY_1));print(m.accept_verification(v(report=p.VERIFY_2,implementation_report=p.IMPL_2,implementation_order=2,previous=p.VERIFY_1,outcomes={p.CARD_A:'not checked',p.CARD_B:'verified'},checks=C.GlobalChecks(False,False,True))).stop_reason);r=m.resume_global_gate(C.GlobalGateResumption(decision='docs/audits/operator-decisions-20260101-1200-resume.md#RESUME-01',guide=p.GUIDE,report=p.VERIFY_2,implementation_report=p.IMPL_2,implementation_order=2,round_bound=5,failed_global_checks=('full regression','quality gates')));print(r.phase.name,[c.rpartition('#')[2] for c in sorted(r.required_implementation_cards())])"`. This is an exact reading of the exit status, the stdout lines and the last stderr line | At `a2dfbb59601365d73fe1665b552f35ad4f741390^`: exit 1, stdout `global gate`, last stderr line `review_cycle_phase_contract.EvidenceViolation: global-gate resumption is stale or differs from the exact blocked attempt`. At `a2dfbb59601365d73fe1665b552f35ad4f741390`: exit 0, stdout `global gate` then `VERIFY_DIRTY ['IMPL-02']` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v74.md`
- Scope: `docs/audits/pragmatic-review-report-v74.md#CR-01`
- State: `reviewed`
- Evidence: `a2dfbb59601365d73fe1665b552f35ad4f741390`
- Next: `none`
