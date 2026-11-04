# Operator decisions — 16.12.4: pragmatic review v56 CR-01 repaired inline

**Generated:** 2026-11-04 12:40:00
**Source:** Mateusz's standing instructions in this session's chat, 2026-11-04, quoted verbatim: "rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje" (G-162) and "ale to dodaj od razu 53 i 54 do 16.12.4 zeby nie mnozyc releasow" (G-175); the consumer report of the NOP Figma parity session, 2026-11-04 (data)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `ee388edff7935ddfbd3ffc7ec8769d7a09ba583d`

## Context

`docs/audits/pragmatic-review-report-v56.md` judges the consumer's two `launch-verify` reports. CR-01 (`tools/wave_driver.py` `launch_verify` compares a report's zero-padded card spelling with the normalised exemption set) fits `references/inline-repair.md`'s bound: one code file, +3/−1, plus one test file that only adds lines. D2 (sibling per-card collections) is priced and kept with no change. The review's two open questions (the route for CR-01; a guide-time refusal of overlapping `files:` within one wave) are taken as the review's own default and deferred respectively. `/add-to-cycle` read its conditions at this head: nothing staged, no wave, close-round or protected owner in flight; the 16.12.4 planner works off-tree and owns none of `tools/wave_driver.py`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-177 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v56.md` | admit into 16.12.4, CR-01 repaired inline | One inline commit through `lifecycle_gate_dispatch.py --commit-index --inline-repair docs/audits/pragmatic-review-report-v56.md#CR-01`, closed by a `landed` row in a later register; released with 16.12.4 under G-162 and G-175 after the full gate. Deferred, not decided: a guide-time refusal of overlapping agent `files:` within one wave | Mateusz (G-162, G-175, G-64) | approved |

## Handoff
- Source: `the standing instructions G-162, G-175 and G-64`
- Scope: none — this register decides no finding; G-177 admits v56 into 16.12.4
- State: `reviewed`
- Evidence: `ee388edff7935ddfbd3ffc7ec8769d7a09ba583d`
- Next: `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v56.md#CR-01`
