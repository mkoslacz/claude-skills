# Operator decisions — 16.7.0 cycle: routing pragmatic review v11 into this release

**Generated:** 2026-10-23 23:03:00
**Source:** Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v11.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `3b629a00`

## Context

Wave 1 of `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md` closed at `ceb356f2` (IMPL-1, IMPL-2). Its writer reported prose that still states the scoped-admission rule IMPL-2 replaced; the scoped pragmatic review v11 confirmed three findings. The cycle is mid-round (phase `implement`), so `add-to-cycle` would queue them; this cycle's mandate instead admits defects found on the way into the release being built, by the 16.6.0 route (G-58, G-65): the fix goes to the writer owning the file as an approved criterion, an unowned path is adopted by the integration owner, and each finding closes by a `landed` row carrying a differential reading at its delivery commit.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-81 | How do pragmatic review v11's findings enter 16.7.0? | each through the owner of its files, closed `landed` at its delivery commit | `docs/audits/pragmatic-review-report-v11.md#CR-02` goes to wave 2's Agent 3 as an approved criterion of IMPL-12 (`review-cycle/SKILL.md`) through `wave_driver.py prepare --decisions`; `docs/audits/pragmatic-review-report-v11.md#CR-01` is an integration-owner edit of `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/continuous-mode.md` and `references/prototype-implementation-package.md`, committed after wave 2 integrates and before the context-figure re-record; `docs/audits/pragmatic-review-report-v11.md#CR-03` goes to a native re-delivery of IMPL-2 (`prepare 1 --cards IMPL-2 --decisions`) after wave 2 closes. Each closes by a `landed` row whose reading is v11's own `Read how` at the delivery commit. `CLAUDE.md`'s "explicitly verified subset" sentence is corrected in the release commit. | Mateusz (cycle rule quoted above; standing instruction) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-81 routes v11's three findings into this cycle's delivery
- State: `reviewed`
- Evidence: `3b629a00`
- Next: `wave_driver.py prepare docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md 2 <head> --decisions <json>`
