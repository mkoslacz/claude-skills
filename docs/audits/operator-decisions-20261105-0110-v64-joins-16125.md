# Operator decisions — 16.12.5: pragmatic review v64 joins v63

**Generated:** 2026-11-05 01:10:00
**Source:** Mateusz's direct messages in this session's chat, quoted verbatim: "rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje" (G-162), "zeby nie mnozyc releasow" (G-175), and, 2026-11-04 23:17, "ide spac, nie blokuj sie na decyzjach i odkladaj je na potem, nie blokuj sie na braku miejsca na dysku tylko czysc za pomoca prune z toolkitu lub sam rozsadnie, zgloszenia z innych sesji przepuszczaj przez pragmatic review i wrzucaj przez add to cycle"; `docs/audits/operator-decisions-20261105-0031-v63-routing-and-iv01-landed.md#G-191`; the consumer report of the NOP Figma parity session, 2026-11-05 (data)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c2ca66fac71251e72e5f47d081ab677eb0cb1c00`

## Context

`docs/audits/pragmatic-review-report-v64.md` judges six subjects: four notes the consumer orchestrator `nop-parity-session2` sent after its round 3, the delivery-flow e2e module running at its 1,800 s bound, and a suspected missing script-mode shim. Three subjects are working as designed. Three findings remain: CR-01 (⚠️ med., split `tests/test_delivery_flow_e2e.py` into a `_2` shard), CR-02 (💡 low, `launch-verify` filters an explicit `--cards` as it filters the derived selection) and CR-03 (💡 low, `observe`'s contradiction refusal names its refs). CR-01 and CR-02 are outside `references/inline-repair.md`'s bound; CR-03 fits it, but it joins the guide with the others, because the 16.12.5 round is owed anyway and one route costs less than two. `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner in flight. A release gate runs in a separate clone at this head.

The review asked two content questions. Under the overnight instruction they are not waited on. The guide takes the reviewer's proposal for each, and each is listed for the operator's morning review: CR-02 drops a receiptless card from an explicit `--cards` silently, as the derived path does; CR-01 moves `test_full_flow` and `test_failed_card_no_bytes` together (390 s and 399 s alone).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-195 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v64.md` | admit v64 into the one 16.12.5 guide of G-191 beside v63 | `CR-01`, `CR-02` and `CR-03` carded in the 16.12.5 guide rooted in v63 and v64, delivered, verified and released as 16.12.5 under G-162. CR-02 uses a silent drop and CR-01 moves two tests, per the reviewer's proposals, both open to the operator's revision | Mateusz (G-162, G-175, the overnight instruction of 2026-11-04 23:17) | approved |

## Handoff
- Source: `the standing instructions G-162 and G-175, and the overnight instruction of 2026-11-04 23:17`
- Scope: none — this register decides no finding; G-195 admits v64 into 16.12.5
- State: `reviewed`
- Evidence: `c2ca66fac71251e72e5f47d081ab677eb0cb1c00`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v63.md docs/audits/pragmatic-review-report-v64.md low --goal`
