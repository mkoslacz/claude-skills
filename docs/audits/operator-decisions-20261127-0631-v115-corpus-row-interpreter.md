# Operator decisions — pragmatic review v115: the delegated close's corpus row on the recorded interpreter

**Generated:** 2026-11-27 06:31:51
**Source:** the standing G-162 and G-175 and Mateusz's continuous mode; coordinator defaults, for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `65a2f2971aece6ebbb85f467f54530d9c4cda498`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-328 | How does run `c30-hi-w1` close, when its `close-round --final` refuses the integrator's corpus row on the recorded interpreter (`docs/audits/pragmatic-review-report-v115.md#CR-01`) and no commit may land before close | route (i) of `docs/audits/pragmatic-review-report-v115.md`: the close ran from an off-tree clone at `3d7291a0` plus `fix.patch` (SHA-256 `0d39b33dcdba6c1a1b8f76a8df549f73560631b73ec00c0d6cf7d7ae44489c84`), recorded as a deviation in `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340-impl-report-20261127-0610.md`; route (iii), IMPL-2 `blocked` and redelivered, was weighed and costs one of five rounds | that one close; it committed no toolkit source | coordinator in continuous mode; Mateusz's answer pending | proposed |
| G-329 | Route for `docs/audits/pragmatic-review-report-v115.md#CR-01` (+5/−3 in `tools/workflow_codex.py`, one add-only test; over the inline-repair bound) | proposed: land it as an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`) before the 16.12.29 release; until Mateusz confirms, it stays open and any delegated close that meets it uses the G-328 route | no commit and no `landed` row by this row | coordinator in continuous mode; Mateusz's answer pending | proposed |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v115.md`
- Scope: `docs/audits/pragmatic-review-report-v115.md#CR-01`
- State: `reviewed`
- Evidence: `65a2f2971aece6ebbb85f467f54530d9c4cda498`
- Next: `none`
