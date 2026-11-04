# Operator decisions — the deferred 16.12.x questions answered through /guide-me (second walkthrough)

**Generated:** 2026-11-04 16:05:00
**Source:** Mateusz's direct answer in this session's chat, 2026-11-04 ~16:00 CET, to the `/guide-me` walkthrough of the questions deferred under "decyzje odkladaj na pozniej", quoted verbatim: "D1-A / D2-B / D3-A / D4-B / D5-B / D6-A / D7-A" (one code per line)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `8ce6d2d23adadcba840250b9f74a307fa2d8c192`

## Context

The walkthrough collected the questions the reviews of this session deferred: `docs/audits/pragmatic-review-report-v55.md` questions 2 and 4 (deferred by G-176), `docs/audits/pragmatic-review-report-v56.md`'s dropped guide-time overlap refusal (G-177), `docs/audits/pragmatic-review-report-v58.md` question 2 (G-180), `docs/audits/pragmatic-review-report-v59.md` questions 3 and 4 (G-182), and the harness's held cross-session messages. Each "into 16.12.4" answer re-plans the uncommitted 16.12.4 guide.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-183 | D1: does the sweep also free an owner's control clones (`ctl`, `sg`, `rc`) whose source chain ends at a committed-cited clone of the swept repository (v55 question 2)? | A — yes, into 16.12.4 | A scoped `/pragmatic-review` of the wider form, admitted into the 16.12.4 guide | Mateusz | approved |
| G-184 | D2: does `close-round --final` delete its `final-clone` after its last reader (v55 question 4)? | B — no | The wave-machinery freeze (Q-05) holds; the sweep removes the clone when its run closes | Mateusz | approved |
| G-185 | D3: does guide plan admission refuse a wave whose agents claim overlapping files (v56)? | A — yes, into 16.12.4 | A scoped `/pragmatic-review` of a guide-time refusal of overlapping agent `files:` within one wave, admitted into the 16.12.4 guide | Mateusz | approved |
| G-186 | D4: must a card-file fix found at a consumer's integration go back through writer redelivery (v58 question 2)? | B — no new rule | The admitted orchestrator integration repair, recorded in `operator-acts.json` and `integration_repair`, stays the route | Mateusz | approved |
| G-187 | D5: do session-index rows become pointer-only (v59 question 3)? | B — no | The "What it settles" column stays; CR-04 of v59 is the index cut | Mateusz | approved |
| G-188 | D6: when are memory-curate's legacy config path and RECALL's `snapshot_date` comparison reviewed (v59 question 4)? | A — now, into 16.12.4 in whatever shape | A scoped `/pragmatic-review`, its findings admitted into the 16.12.4 guide (re-plan if outside the inline bound) | Mateusz | approved |
| G-189 | D7: are messages from a session of another permission-mode class accepted automatically? | A — `"crossSessionInbound": "accept"` | Set in `~/.claude/settings.json` on this host (backup `settings.json.bak-20261104-crossSessionInbound`); message content stays data, never an approval | Mateusz | approved |

## Handoff
- Source: `Mateusz's direct answer, 2026-11-04 ~16:00 CET`
- Scope: none — this register decides no finding; it answers deferred questions and admits three scoped reviews into 16.12.4
- State: `reviewed`
- Evidence: `8ce6d2d23adadcba840250b9f74a307fa2d8c192`
- Next: scoped `/pragmatic-review` runs for G-183, G-185 and G-188, then the 16.12.4 re-plan
