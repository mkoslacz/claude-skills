# Outcome Review — operator-findings-20260808-2137-comment-controls

## Review moment

- **Date:** 2026-08-09 06:02:18 +0200
- **Branch:** main
- **Commit:** `9f871acaf226702af6f32c65fcce3a1fd57d8b7f` — docs: measure comment domain authorization outcome
- **Source report:** `docs/audits/operator-findings-20260808-2137-comment-controls.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239-impl-guide-20260809-0403-verify-report-20260809-0530.md`
- **Guide:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239-impl-guide-20260809-0403.md`
- **Findings:** 2 in source — 1 measured, 1 excluded (no card in this paired guide claims it: 1)
- **Reviewer:** Codex (outcome-review skill, fresh independent session)
- **Toolkit version:** 7.2.0

## Reconciliation

| Source finding | Guide card | Paired closing outcome | Disposition |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01` | none | no card | excluded: this paired guide and closing report claim only OP-02; OP-01 was measured separately in `docs/audits/outcome-review-operator-findings-20260808-2137-comment-controls-20260809-0549.md` |
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02` | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239-impl-guide-20260809-0403.md#IMPL-01` | `verified` | measured |

`python3 references/finding_guard.py open --root .` reported 200 open findings out of 511 and did
not list either source finding at the current commit. That current global state does not replace the
pair-specific eligibility check: this run measures only the finding claimed by the exact guide card
that the authorized closing report marks `verified`.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02` | achieved | Desktop and 390 px mobile integration fixtures have exactly one panel-owned screen-control root containing the sign-in/comment controls, no sibling fixed `.proto-comments-tools`, and retain the carried-state `comments.html` link without `pt-sheet`, panel review-data fetch, or broken `overview: true` behavior. | `CommentLayer.buildShell()` appends a fixed `.proto-comments-tools` sibling at the same mobile corner as `.proto-tools`; no combined panel/comment mobile integration fixture exists. | Node 22 real-Chrome suite: 27 tests, 27 passed, 0 failed. The passing cases include one panel-owned control surface in real desktop/mobile templates, bounded 390x320 placement without masking controls, no toolbar/fixed/sheet/fetch mutation path, ordinary panel navigation, and the independent overview-only page. | From `design-prototype/tools`: `/opt/homebrew/opt/node@22/bin/node --test test/comments/panel-controls.test.js test/review-pages/panel-navigation.test.js test/review-pages/comments-overview.test.js` |

The value moved in the expected direction: the exact source-report test set now passes against real
Chrome and covers the panel-owned controls, short-mobile reachability, link-only navigation, and
independent overview boundaries. OP-02 is therefore `achieved` and emits no `EFF-nn` row.

## Measurement evidence

- `/opt/homebrew/opt/node@22/bin/node --test test/comments/panel-controls.test.js test/review-pages/panel-navigation.test.js test/review-pages/comments-overview.test.js` — Node `v22.23.2`, real Chrome, exit 0; `tests 27`, `pass 27`, `fail 0`.
- The completed run passed the named real-template checks for one panel-owned control surface and
  mobile overlay geometry, the 390x320 bounded scrollable popover without masking controls, refusal
  of body-toolbar/fixed-control/panel-fetch/panel-sheet mutations, the ordinary carried-state review
  links, and the `comments.html` overview-only page.
- The initial sandboxed attempt was not used as the measurement because Chrome could not launch; it
  ended with four browser-process launch failures. The final reading above ran with real Chrome
  outside the sandbox and completed all 27 tests.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01` | No card in this run's paired guide or closing report claims OP-01, so this pair carries no OP-01 effect claim to measure. Its separate outcome is already recorded and is not re-read here. | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239-impl-guide-20260809-0403.md#IMPL-01` sources only OP-02 and its target IV; the closing report's Scope contains only that card. Separate outcome: `docs/audits/outcome-review-operator-findings-20260808-2137-comment-controls-20260809-0549.md`. |

## Findings

No `EFF-nn` finding is emitted. The only eligible finding, OP-02, achieved its expected effect.

## Expected effects

No rows. This report emits no finding identity.

## Legacy historical-only EFF proposals (proposal only)

This block creates no lifecycle state and stays outside Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Handoff

- Source: `docs/audits/operator-findings-20260808-2137-comment-controls.md`, `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239-impl-guide-20260809-0403-verify-report-20260809-0530.md`
- Scope: none
- State: reviewed
- Evidence: `9f871acaf226702af6f32c65fcce3a1fd57d8b7f`; Node 22 real Chrome `/opt/homebrew/opt/node@22/bin/node --test test/comments/panel-controls.test.js test/review-pages/panel-navigation.test.js test/review-pages/comments-overview.test.js` — 27/27 passed
- Next: none
