# Operator decisions — debloat orchestration-code ceiling margin

**Generated:** 2026-12-07 18:42:11
**Source:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md#IMPL-4` (its `**Decision needed:**`), raised by the planning owner, answered by Mateusz in session `claude-code:aa1047af-f842-49bb-b513-3f7c6bb4b6db`.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-debloat`, branch `claude/debloat-rare-mechanisms-20261207`, at `95affcb335c2f8d7f4368f59a34c80d0fa3d25e2`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-451 | Which rule sets `ORCHESTRATION_CODE_CAP_BYTES` after the removals, given that OP-05's × 1.05 lowers the 4,420,000 B ceiling only when more than 209,552 B are removed and the planned removals measure 157,190 B, so × 1.05 would raise it to about 4,475,000 B | (c) a smaller margin: the ceiling is the post-removal `measure_orchestration_code` bytes × 1.02, rounded up to the next 1,000 B, computed in integers as `-(-M*102//100000)*1000`; it always lowers the ceiling and leaves about 85 KB for the queued Package B work | `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-05`, carried out by IMPL-4; OP-05's recorded target ratio 1.05–1.06 is replaced by a ratio between 1.02 and 1.03, with the ceiling lower than 4,420,000 B | Mateusz, in session `claude-code:aa1047af-f842-49bb-b513-3f7c6bb4b6db`, by selected option | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`
- Scope: none
- State: `reviewed`
- Evidence: `95affcb335c2f8d7f4368f59a34c80d0fa3d25e2`
- Next: `none`
