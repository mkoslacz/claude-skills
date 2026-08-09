# Outcome Review — operator-findings-20260808-2137-comment-controls

## Review moment

- **Date:** 2026-08-09 05:47:37 +0200
- **Branch:** main
- **Commit:** `7eae5f4abedd5d78e52f95ed5a292c7fbcbed09e` — docs: verify comment controls IV repair
- **Source report:** `docs/audits/operator-findings-20260808-2137-comment-controls.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md`
- **Guide:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`
- **Findings:** 2 in source — 1 measured, 1 excluded (paired closing report marks its card `partial`: 1)
- **Reviewer:** Codex (outcome-review skill, fresh independent session)
- **Toolkit version:** 7.2.0

## Reconciliation

| Source finding | Guide card | Paired closing outcome | Disposition |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01` | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-01` | `verified` | measured |
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02` | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-02` | `partial` | excluded: this paired closing report does not close the card |

`python3 references/finding_guard.py open --root .` reported 200 open findings out of 511 and did
not list either source finding at the current commit. That current global state does not replace the
pair-specific eligibility check: a later closure of OP-02 is outside this run, and the authorized
closing report above marks IMPL-02 `partial`.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01` | achieved | A rendered Firestore rules artifact admits a verified reviewer from a configured exact domain case-insensitively, denies the stated boundary and malformed cases, and preserves exact verified-email owner-only deletion authority. | `comments.rules` embeds `your-company.example\|partner.example`; config domains never reach the deployed rule and no domain-admission renderer/emulator suite exists. | Domain-admission test: 5 tests, 5 passed, 0 failed. Owner suite against the generated emulator fixture: 10 tests, 10 passed, 0 failed. | From `design-prototype/tools`: `node --test test/comments/domain-admission.test.js`; `npm run test:comments-owner` with JDK 21 available on `PATH`. |

The value moved in the expected direction: the exact source-report commands now pass the configured
domain renderer/admission boundary and the exact-owner server-side deletion boundary. The measured
finding is therefore `achieved` and emits no `EFF-nn` row.

## Measurement evidence

- `node --test test/comments/domain-admission.test.js` — exit 0; `tests 5`, `pass 5`, `fail 0`.
  The passing cases name deterministic rendering into the deploy artifact, closed behavior for
  missing/empty lists, refusal of malformed and injected domains, and failures for anchor,
  wildcard, template-bypass, and stale-output mutations.
- `PATH=/opt/homebrew/opt/openjdk@21/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin npm run test:comments-owner`
  — exit 0; `tests 10`, `pass 10`, `fail 0`. The suite launched the Firestore emulator against the
  generated fixture rules and passed the server-side owner authorization and deletion matrix.
- The first owner-suite attempt did not collect a measurement because Java was absent from the
  default executable path. A sandboxed retry with JDK 21 reached the emulator but could not bind
  localhost ports (`EPERM`). The final read above ran with JDK 21 and local emulator ports available;
  only its completed 10/10 result is the measured value.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02` | The card is `partial` in this run's closing report, so it is not a closure and has no effect claim eligible for measurement in this pair. | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md` → `## Card verification` → IMPL-02 `partial` |

## Findings

No `EFF-nn` finding is emitted. The only eligible finding, OP-01, achieved its expected effect.

## Expected effects

No rows. This report emits no finding identity.

## Legacy historical-only EFF proposals (proposal only)

This block creates no lifecycle state and stays outside Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Handoff

- Source: `docs/audits/operator-findings-20260808-2137-comment-controls.md`, `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md`
- Scope: none
- State: reviewed
- Evidence: `7eae5f4abedd5d78e52f95ed5a292c7fbcbed09e`; `node --test test/comments/domain-admission.test.js` — 5/5 passed; `npm run test:comments-owner` with JDK 21 on `PATH` — 10/10 passed
- Next: none
