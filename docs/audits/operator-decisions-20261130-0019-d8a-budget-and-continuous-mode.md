# Operator decisions — D8-A round budget, the queued continuous-mode cycle, and the IMPL-2 sizing default

**Generated:** 2026-11-30 00:19:38
**Source:** Mateusz's messages in this coordinator session on 2026-11-29: "dodaje 10 rund, ustaw sobie jakis ping co godzine zeby nie zestallowac jak trafi limit 5h" and "i do kolejki dalszych cykli dodaj w ogole do definicji w skillach trybu ciaglego: zdjecie limitu rund, ping anty stall jak trafi limit 5h, i reszta jak bylo - deferowanie pytan, wybieranie bezpiecznych rekomendowanych wyborow przez guide me, utrzymywnaie niezestallowania cyklu, komunikowanie i oczekiwanie na fixy problemow toolkitu przez guardiana plumbrule"; plus the coordinator's continuous-mode default for the D8-A planner's one decision-needed card
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e743f232d24079797741ad62c51506ab190c57a2`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-404 | What round bound does the D8-A consumer-chain cycle (`docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md`) carry? | "dodaje 10 rund": the flat bound of 10 (`docs/audits/operator-decisions-20261129-0007-flat-budget-amendment.md#G-380`) plus 10, so 20 implementation → fresh-verification attempts; the coordinator reads the message as applying to the cycle it was driving | the D8-A package's `**Round bound:** 20` (Goal doc, first guide, parent plan) | Mateusz ("dodaje 10 rund", 2026-11-29) | approved |
| G-405 | Which cycle follows D8-A in the queue? | a direct-change cycle that writes continuous mode into the skills' definition: no round limit, an anti-stall hourly ping across a 5-hour usage limit, and as before deferring questions, taking safe recommended `/guide-me` options, keeping the cycle from stalling, and reporting toolkit defects to and awaiting fixes from the plumbrule guardian; queue order D8-A, then this cycle, then D8-B (G-391's removal review) | the queue only; the cycle's source report states how stall and the severity floor still terminate a run without a round limit, since `review-cycle` rejects an unlimited bound at intake today | Mateusz (2026-11-29, verbatim above); order D8-A → this → D8-B is the coordinator's default for his review | approved |
| G-406 | IMPL-2 of the D8-A first guide: how does the 150 s per-module bound bind? (A: a sizing rule; split every module holding a matrix cell until it measures ≤150 s, the DoD binds module set, test count, exit 0 and no failing records, and times are recorded; B: a hard DoD bullet; C: new modules only) | A — the planner's recommendation; B lets host load alone flip a verdict, which `impl-guide/SKILL.md` forbids in a DoD, and C leaves OP-02's own reading unreachable | IMPL-2's Scope and DoD as option A describes; `tests/test_delivery_flow_e2e_4.py` may be created | coordinator default in continuous mode, for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md`
- Scope: none
- State: `reviewed`
- Evidence: `e743f232d24079797741ad62c51506ab190c57a2`
- Next: `none`
