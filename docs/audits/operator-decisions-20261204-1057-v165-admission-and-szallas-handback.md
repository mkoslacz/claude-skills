# Operator decisions — v165 admission, the package roots, and the szallas hand-back shape

**Generated:** 2026-12-04 10:57:10
**Source:** `docs/audits/pragmatic-review-report-v165.md` (committed `a7262739`; its Handoff Next `/add-to-cycle`), the queued `D-01` entry of `docs/cycle-state/review-cycle-direct-change-20261203-1447-decisions-20261204-0058.md` (its re-test now reads `cycle_complete`), and Mateusz's order "najpierw toolkit repair a potem naprawa tego za pomocą już toolkit repair". Coordinator defaults under continuous mode, for Mateusz's review; `/toolkit-repair` step 5.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, at `a7262739`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-447 | `/add-to-cycle` verdict for v165 `CR-01`..`CR-06`, and whether v164's still-open rows join the same package | admit: no cycle is in flight (the toolkit-repair cycle reads `cycle_complete` at `f3ab71b6`, index empty), so v165 enters one new `delivery` package; `D-01`'s queue fires at the same boundary, so v164 `CR-01`..`CR-07` are its second root (CR-01..CR-04 and CR-07 read at target at `48302773` per v165's readings and are carded for re-measurement only; CR-05 and CR-06 still reproduce); floor `low`, round bound 20 | `docs/audits/pragmatic-review-report-v165.md` CR-01..CR-06 and `docs/audits/pragmatic-review-report-v164.md` CR-01..CR-07, one package, release 16.12.69 | coordinator under G-162 and continuous mode, for Mateusz's review | approved |
| G-448 | szallas: is the booking money-path `…-verify-report-20261201-2305.md#IV-01` (low, below the cycle's `medium` floor) target work to restore into O(1), or a below-floor IV the resumed cycle should have classified? | below-floor, per v165 `CR-01` and the cycle's own floor: the fix makes `resume_global_gate` classify the blocked verification's IVs by the floor, so the consumer's committed O(1) at `9d9ff299` stays valid and the hand-back is a plain `resume` from its HEAD on 16.12.69, with no correction row. Mateusz may instead decide IV-01 is target work; then the hand-back adds the `correct-observation --restore` route v165 `CR-02` delivers | the szallas hand-back after 16.12.69 | coordinator under continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v165.md`
- Scope: none
- State: `reviewed`
- Evidence: `a7262739`
- Next: `none`
