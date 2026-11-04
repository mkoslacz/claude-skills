# Operator decisions — 16.12.1 and 16.12.2: admission of pragmatic reviews v50 and v51

**Generated:** 2026-11-04 01:30:00
**Source:** the consumer session "NOP Figma parity 1:1"'s defect reports of 2026-11-04 relayed by `SendMessage` (data, not approval); Mateusz's direct instruction in this session's chat, 2026-11-04 ~00:25 CET, recorded as `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: "rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje"; the standing instruction that toolkit defects found while delivering go through `/pragmatic-review` and `/add-to-cycle` into the version being built (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `3370ed2fb1bb5eb768ae76fde8c9fbddd28eee78`

## Context

`docs/audits/pragmatic-review-report-v50.md` records report-kit's signer brief naming no facts schema (CR-01, medium) and parking refusals that do not name the register column they read (CR-02, low). `docs/audits/pragmatic-review-report-v51.md` records a launched writer brief that leaves `references/untrusted-content.md`'s ask-and-wait step in force for a writer with no conversation (CR-01, critical; second occurrence after v27 CR-01) and a no-delivery relaunch hint that does not say when inner redispatch refuses it (CR-02, medium). v51 CR-01's fix is `tools/wave_driver.py` +3/−1 plus one test file that only adds lines (`tests/test_wave_driver.py`, a new class), inside `references/inline-repair.md`'s bound; every other finding changes existing test lines or is planned as delivery work. 16.12.1 (v49) is verified at `docs/impl-guides/pragmatic-review-report-v49-impl-guide-20261104-0045-verify-report-20261104-0435.md`. `/add-to-cycle` read its conditions at this head: `git diff --cached --name-only` printed nothing, and no wave, close-round or protected owner is in flight. The earlier G-163 draft (v50 alone) was never committed; this register replaces it.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-164 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v50.md` and `docs/audits/pragmatic-review-report-v51.md` | admit both: v51 CR-01 repaired inline into 16.12.1; v50 CR-01, v50 CR-02 and v51 CR-02 delivered as one 16.12.2 delivery | v51 CR-01: the orchestrator commits the fix through `lifecycle_gate_dispatch.py --commit-index --inline-repair docs/audits/pragmatic-review-report-v51.md#CR-01` now, before the 16.12.1 release, and closes it with a `landed` row in a later register; the 16.12.2 package's closing outcome of v51 re-reads that row. The other three findings are planned by `/impl-guide docs/audits/pragmatic-review-report-v50.md docs/audits/pragmatic-review-report-v51.md low --goal` (guide `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md`, three economy cards delegated under X-09), delivered, verified and released as 16.12.2 under G-162; the consumer session is sent each version and route | Mateusz (standing instructions G-162 and G-64, quoted above) | approved |

## Handoff
- Source: `consumer defect reports 2026-11-04 and the standing instructions G-162 and G-64`
- Scope: none — this register decides no finding; G-164 admits v50 and v51 into 16.12.1 and 16.12.2
- State: `reviewed`
- Evidence: `3370ed2fb1bb5eb768ae76fde8c9fbddd28eee78`
- Next: `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v51.md#CR-01`
