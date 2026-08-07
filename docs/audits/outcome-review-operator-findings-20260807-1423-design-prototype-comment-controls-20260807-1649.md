# Outcome Review — operator-findings-20260807-1423-design-prototype-comment-controls

## Review moment

- **Date:** 2026-08-07 16:49:31
- **Branch:** main
- **Commit:** `1736ec0e4459800df4e8f64080853b0a83b478c6` — feat: add Review Cycle briefs and comment controls
- **Source report:** `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`
- **Guide:** `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
- **Findings:** 2 in source — 2 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 7.1.1

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-01` | `achieved` | comment placement has a selection-only state and no invalid anchor reaches a write | command fails because `test/comments/comment-authoring.test.js` does not exist; the current selection state exposes a working composer with `anchor: null` | TAP `6/6` passed, exit `0`; the suite exercises selection before composition, one anchored composer, cleanup convergence, browser/Admin validation parity, rejected invalid-anchor writes, and the desktop/mobile selection-state contract | `cd design-prototype/tools && node --test --test-reporter=tap test/comments/comment-authoring.test.js` |
| `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-02` | `achieved` | exact owners can delete a whole thread while non-owners are denied and all live views remove it | command fails because `test:comments-owner` does not exist; `comments.rules` denies every delete and the client exposes no owner capability | Node test runner `10/10` passed, emulator script exit `0`; the live Firestore emulator exercised the owner authorization/deletion matrix and a second authenticated client removing a beyond-page-one thread only after document nonexistence | `cd design-prototype/tools && npm run test:comments-owner` |

This table mints no identity. Both findings classified `achieved`, so no `EFF-nn` row is owed.
The owner suite was read with the installed OpenJDK 21 runtime made visible to the command and with
localhost emulator ports available; the first restricted run stopped before tests and was not used
as the measurement.

## Excluded from measurement

None. Both source findings are absent from `finding_guard.py open`, map respectively to verified
cards `IMPL-04` and `IMPL-05`, and were measured.

## Findings

None. Both measured findings classified `achieved`.

## Expected effects

None emitted this round — no `EFF-nn` row exists to carry one.

## Next step

None — every observable moved as expected.

## Handoff

- Source: `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md`, `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`
- Scope: none
- State: `reviewed`
- Evidence: commit `1736ec0e4459800df4e8f64080853b0a83b478c6`; `python3 references/finding_guard.py open --root .`; `cd design-prototype/tools && node --test --test-reporter=tap test/comments/comment-authoring.test.js` — 6/6 passed; `cd design-prototype/tools && env PATH=/opt/homebrew/Cellar/openjdk@21/21.0.12/libexec/openjdk.jdk/Contents/Home/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin npm run test:comments-owner` — 10/10 passed against the local Firestore emulator
- Next: none
