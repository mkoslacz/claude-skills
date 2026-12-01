# Operator decisions — lifecycle path types cycle: IMPL-1's step-table claim and IMPL-6's repair route

**Generated:** 2026-12-01 07:58:26
**Source:** two decisions taken in continuous mode (Mateusz asleep: "pracuj w trybie ciaglym bo ide spac", 2026-11-30), each following the producer's recommended option and recorded here for his review. The planner of `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md` raised IMPL-1's question. The round-1 verification `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344-verify-report-20261201-0430.md` left IMPL-6 partial, which raised the repair constraint.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f0f31446ba1a53914df4c14a2826fab3b76a08b5`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-419 | How does `review-cycle/SKILL.md`'s step table claim the new `tools/lifecycle_paths.py`, which `StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step` requires, when the source assumed no SKILL.md growth? | A: claim it byte-neutrally, falling back to B (+28 B, measured green) only if no wording keeps every reader green; C (exempting the module in the test) refused. Delivered as A at 47,764 B (commit `396e4e24`; verified in `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344-verify-report-20261201-0430.md`) | `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md#IMPL-1` | coordinator under continuous mode, for Mateusz's review | approved |
| G-419-Q2 | The read-source sandbox grant reads only `tools/context_packet.py`. How does IMPL-6's repair hold `read_source`'s Source-ref comparison in `LifecycleRef`? | Keep the grant unchanged. Match the exact bound spelling first, and call the owner's `canonical_ref` lazily only on the alias branch. Widening the grant in `tools/terminal_owner.py` was left outside the card. Delivered in `cbaf2a84`; verified in `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344-verify-report-20261201-0602.md`, cycle complete at `e427b7ce` | `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md#IMPL-6` | coordinator under continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md`
- Scope: none
- State: `reviewed`
- Evidence: `f0f31446ba1a53914df4c14a2826fab3b76a08b5`
- Next: `none`
