# Operator decisions — 16.12.1: admission of pragmatic review v49 and standing release authority

**Generated:** 2026-11-04 00:40:00
**Source:** Mateusz's direct instruction in this session's chat, 2026-11-04 ~00:25 CET, quoted verbatim: "rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d1417a4393d7fdfb84bad9d4a1eb1e7f9df80676`

## Context

The consumer session "NOP Figma parity 1:1" asked for the route to a same-attempt successor of an implementation report committed before its `capture --unadmitted` acts. `docs/audits/pragmatic-review-report-v49.md` measured that the route already exists in 16.12.0 (report-kit facts render through `report_preflight.render_draft`, which keeps a `Superseded report` section, and `_same_attempt` proves it), and that the one defect is the refusal text: `add exactly one deviation line` reads the same for a report active at HEAD, which cannot take the line. Its fix (`tools/report_preflight.py` +13/−4 and one regression test) exceeds the inline-repair bound, so it takes the full route. Nothing is in flight: no wave, close-round or protected owner runs at this head.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-162 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v49.md`, and who releases the versions that follow 16.12.0 | admit v49 as its own delivery in 16.12.1; the coordinator releases 16.12.1 and later patch versions without asking again | v49 is planned by `/impl-guide docs/audits/pragmatic-review-report-v49.md medium`, delivered, verified and released as 16.12.1 (version bump, push to `main`, tag, GitHub release, primary checkout fast-forward, `install.sh`), then the consumer session is sent the version and route. Every other decision is deferred to the operator ("decyzje odkladaj na pozniej"); the 16.12.0 closing outcomes owed under G-161 continue | Mateusz | approved |

## Handoff
- Source: `Mateusz's direct instruction, 2026-11-04 ~00:25 CET`
- Scope: none — this register decides no finding; G-162 admits v49 into 16.12.1 and grants release authority
- State: `reviewed`
- Evidence: `d1417a4393d7fdfb84bad9d4a1eb1e7f9df80676`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v49.md medium`
