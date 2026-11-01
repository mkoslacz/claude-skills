# Divergent ledger dispatch

## Divergent blocked ledger

Divergent: `DeliveryPhaseMachine.rehydrate_continuation` before `/start-impl`:
caller-derived `ContinuationResumeScope` (package tuple/roots/bound/cards/findings) + fresh `O(0)`;
cost-only, no head/outcomes/IVs/checks. Cycle A 19-card
`docs/impl-guides/session-learnings-impl-guide-20260819-1620.md` is attempt 7/12; manual/direct refused;
serial paths replay; scope/Goal unchanged.

## Combined projection

For dispatch, a combined projection closes through original refs: pass the guide's ordered original
`root_sources` to the phase machine. It is initial work only, never a root, and it is never an effect
source. After one clean common head, the
harness accounts for each root in a fresh closing session, with fresh readings or valid reused achievements. An `EFF-nn` replaces only its branch; `achieved`
emits none. Carry the phase reference's printout and blocked ledger.
