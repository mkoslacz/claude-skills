# Operator decisions — 16.12.4: pragmatic review v58 CR-01 closed landed

**Generated:** 2026-11-04 15:10:00
**Source:** the direct message and standing instructions cited by the admission `docs/audits/operator-decisions-20261104-1455-v58-inline-admission.md#G-180`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `12134a07d551bc183c1e5cb21b4ab78944435ba1`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-181 | Route for v58 `CR-01` | repaired inline under G-180 and closed `landed` | The fix commit below and its `landed` row; released with 16.12.4 after the full gate | Mateusz (direct message 2026-11-04, standing instructions G-162, G-175 and G-64; admission `docs/audits/operator-decisions-20261104-1455-v58-inline-admission.md#G-180`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v58.md#CR-01` | landed | Mateusz (direct message 2026-11-04, standing instructions G-162, G-175 and G-64; admission `docs/audits/operator-decisions-20261104-1455-v58-inline-admission.md#G-180`) | landed (G-181): the writer brief's `## Test scope` sentence no longer claims the final close's full gate runs an importer closure of the changed files; it now says the full gate runs every other test | a writer again reports selecting only tests that import its changed files and a path-reading project test refuses its change at integration | `12134a07d551bc183c1e5cb21b4ab78944435ba1` | `grep -c "module importing a changed file" tools/wave_driver.py` — from the repository root; proxy: the literal stale qualifier in `render_brief`'s `## Test scope` sentence, its only occurrence in the file; negative control: `references/execution-cost-controls.md` → `0` | ``1`` at `12134a07d551bc183c1e5cb21b4ab78944435ba1^`; ``0`` at `12134a07d551bc183c1e5cb21b4ab78944435ba1`; negative control ``0`` (2026-11-04) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v58.md`
- Scope: `docs/audits/pragmatic-review-report-v58.md#CR-01`
- State: `reviewed`
- Evidence: `12134a07d551bc183c1e5cb21b4ab78944435ba1`
- Next: the 16.12.4 release; a closing outcome re-reads the row
