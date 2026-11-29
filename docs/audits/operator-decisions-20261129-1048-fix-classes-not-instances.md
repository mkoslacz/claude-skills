# Operator decisions — fix classes, not instances: the order of the flattening work

**Generated:** 2026-11-29 10:48:13
**Source:** Mateusz's answer in this coordinator session on 2026-11-29 to a /guide-me walkthrough (D8) about why 143 toolkit reviews have not flattened: "D8-C, potem A, potem B", and his follow-up "Jak zmienić w ogóle w skillu aby naprawiał całe klasy błędów nie tylko tutaj ale w ogóle w każdym repo?"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f2a2c64aec58890058b44b8e2be2406c9b6f5de0`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-391 | Which change to the way of working comes first: (A) a consumer-chain end-to-end suite before release, (B) a removal-oriented pragmatic review of the round machinery, (C) fix classes, not instances, or (D) nothing? | "D8-C, potem A, potem B": C first — every review brief measures the whole class and every fix is checked on all its shapes, applied by the coordinator at once and built into the skills for every repository (a class field and population sweep on findings, class-wide cards, a writer re-sweep, a verifier negative control); then A; then B | the coordinator's review briefs from now on, and one direct-change cycle building the class contract into the review, impl-guide, start-impl and impl-verify skills; A and B follow as later cycles | Mateusz | approved |

## Handoff
- Source: `none`
- Scope: `none`
- State: `reviewed`
- Evidence: `f2a2c64aec58890058b44b8e2be2406c9b6f5de0`
- Next: `none`
