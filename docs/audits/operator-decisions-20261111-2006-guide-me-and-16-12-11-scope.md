# Operator decisions — guide-me after 16.12.10, and the 16.12.11 scope

**Generated:** 2026-11-11 20:06:00
**Source:** Mateusz's answers in this session's chat on 2026-11-11, quoted verbatim: "D4-A", "D5-B", "Reszta all-recommended", confirmed through AskUserQuestion as "D1-A, D2-A, D3-A (Recommended)"; the standing instructions G-162 ("rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje") and G-175 ("zeby nie mnozyc releasow")
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `20c6469ba7d9f103734b816c23e857c0a61b20ae`

## Context

16.12.10 was released at `2b87930b` and its cycle completed. The guide-me walkthrough that followed put five items to the operator. D1 and D2 were `docs/audits/pragmatic-review-report-v78.md` questions 1 and 2; v78 comes from consumer `Flutter app UI finalization`, whose cycle runs on a scratch toolkit carrying v78's prototype. D3 asked whether the 16.12.10 verifier's refused gate reuse should take a review into the same next release. D4 asked to push the three closing outcome commits. D5 asked whether to run `/session-wrap-up`. D3-A produced `docs/audits/pragmatic-review-report-v79.md` (`20c6469b`). D4-A was carried out (`b61bfd60` pushed), and D5-B records that no wrap-up was run.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-217 | v78 CR-02's absent-run release cannot see a native Codex launch whose run was deleted by hand (v78 Q1, guide-me D1) | D1-A: accept the bound | `docs/audits/pragmatic-review-report-v78.md#CR-02` as proposed, with one sentence in `references/execution-cost-controls.md` naming the limit; no Codex rollout reading | Mateusz ("D1-A, D2-A, D3-A (Recommended)", 2026-11-11) | approved |
| G-218 | Resolve `initial` for every dispatch of a target-IV replan guide's first pass (v78 Q2, guide-me D2) | D2-A: keep the behaviour; the v78 refusal hints name `--verification` and `abandons` | No change to `_initial_target_iv_feedback` | Mateusz ("D1-A, D2-A, D3-A (Recommended)", 2026-11-11) | approved |
| G-219 | The verifier's refused gate reuse over the recorded `git` path (guide-me D3) | D3-A: a scoped pragmatic review, delivered in the same next release as v78 | `docs/audits/pragmatic-review-report-v79.md` | Mateusz ("D1-A, D2-A, D3-A (Recommended)", 2026-11-11) | approved |
| G-220 | Admission and route of v78 and v79 | one 16.12.11 guide over v78 and v79 | `/add-to-cycle` admission of v78 CR-01, CR-02, CR-03 and v79 CR-01 into one guide, delivered, verified and released under G-162 and G-175; the consumer stays on its scratch toolkit until 16.12.11 is installed | Mateusz (G-219 and G-162, G-175, 2026-11-11) | approved |

## Handoff
- Source: `Mateusz's answers of 2026-11-11 in this session's chat`
- Scope: none — this register decides no finding; it settles v78 Q1 and Q2 and scopes 16.12.11
- State: `reviewed`
- Evidence: `20c6469ba7d9f103734b816c23e857c0a61b20ae`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v78.md docs/audits/pragmatic-review-report-v79.md low --goal`
