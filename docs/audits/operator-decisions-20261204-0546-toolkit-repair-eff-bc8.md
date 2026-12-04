# Operator decisions — toolkit-repair EFF-01 round: IMPL-4's site in references/finding_guard.py and BC-8's two byte-pinned clauses

**Generated:** 2026-12-04 05:46:39
**Source:** `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md` (`EFF-01`) and the effect guide `docs/impl-guides/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406-impl-guide-20261204-0415.md` (`IMPL-4`'s **Decision needed:**); Mateusz's continuous mode ("pracuj w trybie ciaglym") and his order to finish the toolkit repair before the consumer fix ("najpierw toolkit repair a potem naprawa tego za pomocą już toolkit repair"). Coordinator defaults, recorded for Mateusz's review.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, at `a7371e34`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-445 | `IMPL-4` of the effect guide: BC-8 of the Goal doc requires `git diff --quiet 0edd972e5c7f35846134ccc9488b48c1b11164a1 HEAD -- … references/finding_guard.py` to exit 0, and `EFF-01`'s fourth site (`_reader_visible`) is in that file. Repair now (A) or defer with a re-plan and a `rejected` row (B)? | A: repair `_reader_visible` in round 4 as `IMPL-4` plans. BC-8's `references/finding_guard.py` clause is met by `IMPL-4`'s independently verified change, read against BC-8's own criterion ("lands without regressions and without moving anything off a mandatory path"): the planner's stand-in left the guard's derived graph identical over 2,039 artifacts (1,971 findings, 68 open, 0 errors), and no changed file is on a mandatory path. Every other file BC-8's `git diff --quiet` lists stays byte-unchanged; a change to any of them still fails BC-8. | `docs/impl-guides/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406-impl-guide-20261204-0415.md#IMPL-4` and BC-8's `references/finding_guard.py` clause at this cycle's closing head | coordinator under continuous mode, for Mateusz's review | approved |
| G-446 | BC-8's other clause, `wc -c < review-cycle/SKILL.md` printing `47791`: the file reads 47,788 B since `ed375a6d` (round 1's verified wave-5 integration repair for `OP-03`). Restore three bytes, or rule on the clause? | Ruled, not restored: the clause is read against BC-8's criterion. `review-cycle/SKILL.md` is at or below its recorded figure, `python3 tools/skill_payload_budget.py` and `tests.test_skill_behaviour` must pass at the closing head, and padding the file to hit a byte count is the reward-hacking the Goal doc's integrity rule forbids. Any growth above 47,791 B still fails BC-8. | BC-8's `review-cycle/SKILL.md` byte clause at this cycle's closing head | coordinator under continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md`
- Scope: none
- State: `reviewed`
- Evidence: `a7371e34`
- Next: `none`
