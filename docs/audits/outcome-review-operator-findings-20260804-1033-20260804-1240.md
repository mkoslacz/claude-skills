# Outcome Review — operator-findings-20260804-1033

## Review moment
- **Date:** 2026-08-04 12:40:15
- **Branch:** main
- **Commit:** `7bb8581` — *feat: round integration — budget re-measured, CLAUDE.md, implementation report [IMPL-4]*
- **Source report:** `docs/audits/operator-findings-20260804-1033.md`
- **Closing report:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
- **Guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
- **Findings:** 2 in source — 0 measured, 2 excluded (still open: 2)
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 5.10.0

## Measurements

None. Step 1.3 of this skill requires running `finding_guard.py open` before anything else, and
treating every finding it still lists as open and out of scope. Both `OP-01` and `OP-02` are on that
list at this commit, so the closed set for this source report is empty and no finding reached Step 3
(re-read the observable) or Step 4 (classify). No row belongs in this table.

```
$ python3 references/finding_guard.py open --root .
open findings: 10 / 123
| State | Finding | Evidence |
|---|---|---|
| verification open | `docs/audits/operator-findings-20260804-1033.md#OP-01` | docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md:partial, docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md:verified |
| verification open | `docs/audits/operator-findings-20260804-1033.md#OP-02` | docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md:partial |
| ... (8 further rows, neither of the two findings in scope here) |
```

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260804-1033.md#OP-01` | still open | `finding_guard.py open` → `verification open`; evidence cell cites both `…-1233.md:verified` (`IMPL-1`) and `…-1233.md:partial` (`IMPL-4`) |
| `docs/audits/operator-findings-20260804-1033.md#OP-02` | still open | `finding_guard.py open` → `verification open`; evidence cell cites `…-1233.md:partial` (`IMPL-3`) |

**Why `OP-01` reads open even though `IMPL-1` verified.** The guide's Scope table disposits `OP-01`
to `IMPL-1` alone, and the closing report marks that card `verified`. But `IMPL-4` — round
integration — also names `docs/audits/operator-findings-20260804-1033.md#OP-01` in its own
`**Source:**` field (inheriting `OP-01`'s severity, per the guide's `IMPL-4` header: *"inherited from
`OP-01`, the one card whose file grows on a mandatory invocation path"*), and the closing report marks
`IMPL-4` `partial`. `finding_guard.py`'s `open_findings()` groups every card that names a finding by
the guide that carries them (`references/finding_guard.py:1052-1076`) and only calls the group closed
when **every** card in it is `verified`. `OP-01`'s only group is `[IMPL-1, IMPL-4]`; one of the two is
`partial`, so the group fails and the finding stays open. This is a mechanical read of the same rule
`CLAUDE.md` documents for `IV-nn` downgrades — a card's outcome is not this skill's to second-guess —
and it is not an artifact of this review: two different cards in the same guide cited the same finding
ref, and the checker is doing exactly what it is built to do with that input. `OP-02`'s case is
simpler: its only claiming card, `IMPL-3`, is `partial` outright.

Per this skill's boundary ("A finding still open… `finding_guard.py open` is authoritative for what
is still open"), a still-open finding is excluded, not scored, and does not mint an `EFF-nn` row —
re-measuring it now would pre-empt whatever round eventually reconciles `IMPL-1`/`IMPL-4` for `OP-01`
or re-attempts `IMPL-3` for `OP-02`. Reconciliation: 2 findings in the source report, 0 measured,
2 excluded (both "still open") — no finding is unaccounted for.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|-----------------|------|---------|-----------------|

None. Nothing entered the measurable set, so no `EFF-nn` row is emitted this round. This is a
different outcome from "every observable moved" (the all-`achieved` case the skill's own closing note
describes) — it is "nothing was eligible to check yet." Re-run this skill, source report unchanged,
once `finding_guard.py open` no longer lists `OP-01` and `OP-02`.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

None — no findings were emitted this round, so there is nothing to give an expected effect to.

## Next step

None. Re-run `outcome-review` against this same pair once `OP-01` and `OP-02` leave
`finding_guard.py open`'s list — most directly, once a card resolves the `IMPL-1`/`IMPL-4` split for
`OP-01` and `IMPL-3` (or its successor) verifies for `OP-02`.

## Handoff
- Source: `docs/audits/operator-findings-20260804-1033.md`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
- Scope: none
- State: `reviewed`
- Evidence: `measured at 7bb8581 on a tree dirty only with this round's own untracked verify report; python3 references/finding_guard.py open --root . lists both docs/audits/operator-findings-20260804-1033.md#OP-01 and #OP-02 as verification open (10/123 total open); OP-01's evidence cites …-1233.md:verified (IMPL-1) and …-1233.md:partial (IMPL-4) in the same group; OP-02's evidence cites …-1233.md:partial (IMPL-3)`
- Next: `none`
