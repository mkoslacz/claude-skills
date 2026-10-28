# Operator decisions — 16.9.0: part 3 (v31, v32) and the part 2 closing outcome

**Generated:** 2026-10-28 21:10:00
**Source:** `docs/audits/pragmatic-review-report-v31.md` and `docs/audits/pragmatic-review-report-v32.md`, beside `docs/audits/operator-decisions-20261028-2045-part-two-closure.md`.
- Mateusz, in session on 2026-10-28 about v31: "jako trzecia część 16.9.0".
- Mateusz, in session on 2026-10-28, after the subtraction measurement (`tools/wave_driver.py` 4,675 → 8,849 lines, refusal codes 58 → 69): "tak, zrób to co realnie nam poprawia".
- Mateusz, in session on 2026-10-28, answering the coordinator's question about the 8 remaining part 2 outcome sessions: "Część 3, potem release".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `aa63aa0e60183c3e20124e5bcba580a63291f08a`

## Context

The 16.9.0 cycle's second guide (`docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md`) is cumulatively clean after one delivery round. `round_close.py resume` reads `verify clean` with no dirty card at O(2), `88a9d4a2`. A closing outcome still owes one fresh session for each of its eight roots, v23 to v30. The independent verifier already read the effects of the 15 verified cards (`## Effect readings` of `…-verify-report-20261028-1951.md`).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| Q-05 | When do v31 and v32 enter 16.9.0? | admitted now as part 3: one guide over v31 and v32, subtractions only | The ordinary route: guide, standard cards under X-06, independent verification. No v32 fix cards: self-found close/admission defects feed this deletion review. Wave-machinery features are frozen after 16.9.0 unless a consumer reports a real failure. | Mateusz (in session, 2026-10-28, quoted above) | approved |
| G-124 | Run the closing outcome of the second guide's eight roots before release? | no: part 3 next, then release, as 16.6.0 was released without a closing outcome (G-67) | The second guide's verification and its `## Effect readings` are the delivery evidence for 16.9.0. The eight root outcomes stay owed and are not claimed achieved. | Mateusz (in session, 2026-10-28, quoted above) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-28`
- Scope: none. This register closes no finding: Q-05 admits v31 and v32, and G-124 defers the second guide's closing outcome.
- State: `reviewed`
- Evidence: `aa63aa0e60183c3e20124e5bcba580a63291f08a`
- Next: `/impl-guide` over v31 and v32 as part 3 of 16.9.0
