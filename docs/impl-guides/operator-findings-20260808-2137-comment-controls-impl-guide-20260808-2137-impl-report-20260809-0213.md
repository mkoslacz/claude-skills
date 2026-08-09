# Implementation Report — deployable reviewer-domain admission and panel-owned comment controls

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`
- **Source report:** `docs/audits/operator-findings-20260808-2137-comment-controls.md`
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02}`
- **Result commit:** `d249763cfe84ef6be4960dd1277dc94018be046b` — `fix: make comment domains deployable and panel-owned [IMPL-01, IMPL-02]`
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex collaboration `spawn_agent`; shared working directory; one sequential high-tier workstream, so the orchestrator integrated and committed the result.
- **Reasoning tier applied:** Workstream A (`IMPL-01`, `IMPL-02`) — `high`, resolved per agent to `gpt-5.6-sol` at `xhigh`; explicitly selected per-agent, not inherited.
- **Agent bases:** Workstream A reported and used `ee1ac720e4892e76791e9b0f212eeb10ab508e20`, matching the admitted base before any read or edit.
- **Baseline tests:** prior committed global baseline: Python 722/722; Node 288 total (285 passed, 3 intentional skips).
- **Final tests:** Python 724/724; Node 302 total (298 passed, 4 intentional emulator skips in ordinary discovery) and native coverage 302 total (297 passed, 5 intentional skips); explicit emulator matrices: anchors 8/8, reviewer domains 1/1, owner lifecycle 10/10; real Chrome panel suite 3/3 at desktop and 390 px.
- **Branch coverage (changed executable files):** all configured per-file floors pass; new `render-comments-rules.js` is 86.98% lines, 73.58% branches, and 92.31% functions. Native Node coverage receipt: `sha256:0ee6287cf721618e196fce5e169ab175510d90f2eb6d533f634cf722a40cc823`.
- **Mutation score (changed files):** N/A — the repository has no configured mutation-score runner for these files. Failure-oriented mutation probes cover raw-domain injection, unanchored rules, stale/template deploy input, missing renderer, body toolbar/fixed toolbar restoration, panel fetch, panel sheet markup, and DOM-host leakage.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none; the cards share one workstream because they touch the same review-control boundary, but retain independent DoD and evidence.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-01` | implemented | `d249763cfe84ef6be4960dd1277dc94018be046b`; `npm run test:comments-domain`; `npm run test:comments-owner`; config/renderer/domain-admission tests |
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-02` | implemented | `d249763cfe84ef6be4960dd1277dc94018be046b`; real-template `panel-controls` Chrome suite at 390 px; comment authoring, anchor navigation, overview, and panel-navigation tests |

Fix level: shared mechanisms. `allowedEmailDomains` now has one raw-value validator and a
deterministic config-to-rules rendering path; optional screen-comment controls now have one closed
panel capability instead of a second fixed surface.

## Architectural changes

- `comments.rules` is a marked non-deployable template. The renderer validates the same public
  JSON contract as browser and CLI code, produces `generated/comments.rules`, verifies it is fresh,
  and the Firebase configuration refuses any other deploy input. The emulator creates a physical
  fixture configuration and loads that exact output.
- Domain admission is exact and case-insensitive only at the reviewer-domain predicate. The
  `allowed/{verified-email}` owner record remains exact and case-sensitive; a domain reviewer has
  no delete or allowlist-write capability.
- `protoTools` exposes only the closed `comments` reviewer-control capability. It supplies the four
  fixed controls without leaking a panel node or accepting arbitrary HTML. The CommentLayer mounts
  only after normal panel initialization, removes all its chrome/listeners on destroy, and has no
  fallback toolbar.
- The detached comment overlays remain separate from the panel, reposition around its live bounds,
  and the panel itself scrolls within the available mobile height. `comments.html` remains a normal
  carried-state link and independent overview page.

## Warnings

None.

## CLAUDE.md Changes Made

None. The new reusable prototype conventions are recorded in `design-prototype/SKILL.md` and
`references/design-prototype-review-pages.md`; no repository-wide CLAUDE rule changed.

## Deviations from plan

Three tightly scoped files absent from the guide's initial file list were necessary to meet its
declared DoD: `design-prototype/tools/comments.js` for the real CLI validator,
`design-prototype/tools/test/comments/anchor-navigation.test.js` for the old standalone-toolbar
contract, and `design-prototype/tools/test/comments/owner-deletion.test.js` for the generated
emulator artifact. `package.json` and the executable-quality baseline changed only to register and
measure the new renderer; no existing floor was lowered.

## Failed / skipped cards

None.

## Phase snapshot and queue accounting

| Pointer / queue | Exact value after this implementation attempt |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2137-comment-controls.md`] |
| work source | `docs/audits/operator-findings-20260808-2137-comment-controls.md` |
| effect source / current effect source | `none` / `none` |
| closure guide / current guide | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md` / same |
| latest implementation report | this report |
| verification-chain head | `none — first verification is pending` |
| pending implementation attempt | `none — accepted pre-start admission is attached to this result` |
| outcome pending | [`docs/audits/operator-findings-20260808-2137-comment-controls.md`] |
| effect queue | `[]` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| target open refs / target subset | [`docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01`, `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02`] / same |

- `O(n)=202`; `left(n)=[]`; `entered(n)=[]`. The two target OP refs remain open only because their
  fresh independent verification has not yet measured the implementation.
- The implementation attempt is subject `comment-controls`, prior cycles/current-cycle cost `0/1`, and delivery
  round `1/5`. This is one implementation-attempt → fresh-verification round; guide waves,
  commits, and the future clean outcome do not add to it.
- This branch is separate from the closed original seven-source review cycle. It imports no legacy
  ref and has no target IV or EFF.

| Entering ref | Subject | Prior cycles | Current-cycle cost | Delivery round |
|---|---|---:|---:|---:|
| none | no ref entered during implementation | 0 | 1 | 1/5 |

## Follow-up

The invocation-interface gate is open. In a fresh session, print and open:

```text
Implementation report under test: docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md
```

Then run:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02}`
- State: implemented
- Evidence: `d249763cfe84ef6be4960dd1277dc94018be046b`; full Python and Node 22 gates; actual JDK 21 Firebase-emulator matrices; real Chrome mobile geometry test.
- Next: fresh `/impl-verify docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md`.
