# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-09 02:39:23 +0200
- **Branch:** main
- **Commit:** `679f7cf4f08b192fceebe1c07f3522b92129f6f4` — docs: record comment controls implementation
- **Impl guide:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02}`
- **Source reports:** `docs/audits/operator-findings-20260808-2137-comment-controls.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent session
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** verifier: `gpt-5.6-sol` at `xhigh`; implementation read from the exact implementation report: `gpt-5.6-sol` at `xhigh` for IMPL-01 and IMPL-02.

**Source:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`; `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md`; previous verification-chain head: none.

`Implementation report under test: docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md`

The interface gate is open, so this fresh verification used the required exact invocation:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md
```

Input lineage is valid. The guide was committed at
`012c8e56a83435bdc4b7c343824be4b001bf5074` on 2026-08-08 21:43:54 +0200, the result commit is
`d249763cfe84ef6be4960dd1277dc94018be046b` on 2026-08-09 02:13:23 +0200, and the exact
implementation report was committed later at `679f7cf4f08b192fceebe1c07f3522b92129f6f4` on
2026-08-09 02:23:04 +0200. Git ancestry proves that ordering. The report names exactly both guide
cards, with no duplicate or out-of-guide card, and correctly records a first verification chain.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 2 |
| ✅ Verified | 1 (50.0%) |
| ⚠️ Partial | 1 (50.0%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 12 |
| DoD points met | 10 (83.3%) |
| Targeted Node tests | 64 / 64 passing after the real-Chrome retry |
| Explicit emulator matrices | 19 / 19 passing: reviewer domains 1, owner lifecycle 10, anchors 8 |
| Full Python discovery | 724 / 724 passing |
| Full Node discovery | 302 total: 298 passed, 4 intentional emulator skips, 0 failed |
| Native Node coverage | 302 total: 297 passed, 5 intentional skips, 0 failed; all configured floors pass |
| Branch coverage (changed executable files) | `render-comments-rules.js`: 86.98% lines, 73.58% branches, 92.31% functions; `proto-comments.js`: 88.47% lines, 77.66% branches, 81.58% functions |
| Mutation score (changed files) | N/A; no mutation-score runner is configured. Named renderer/source mutations and independent adversarial browser probes were run instead. |
| New target findings (holistic audit) | 1 (`IV-01`) |

## Completion score: 75.0%

`(1 × 1.0 + 1 × 0.5) / 2 × 100`. IMPL-02 remains partial, so the chain is not cumulative clean
and outcome measurement is not legal.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-01` | verified | `d249763cfe84ef6be4960dd1277dc94018be046b`; raw browser/CLI contract parity; deterministic generated rules; exact-domain and exact-owner emulator matrices; deploy/predeploy and fixture-load inspection. |
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-02` | partial | The closed panel boundary, ordinary control behavior, export/missing/overview paths, link-only overview, and no-toolbar/no-sheet/no-fetch mutations pass, but a delayed old initialization resurrects listeners after destroy and a real 390×320 popover overlaps active panel controls. `IV-01` carries both gaps. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md`
- Attempted set: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02}`
- Re-measured set: the full initial set
- Cumulative verified set: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-01`

---

## Per-card verification

### IMPL-01 — Render configured reviewer domains into deployable server rules

**Status:** ✅ Verified. Browser, CLI, renderer, Firebase CLI configuration, emulator fixture, and
Rules authorization all consume the same inert public domain contract. The generated artifact is
deterministic and fail-closed, while exact-email owner authority stays distinct from domain reviewer
authority.

**DoD checklist:**

- [x] Browser and CLI accept the same raw domain inputs: literal DNS labels only, canonicalized to lowercase; missing and empty lists grant no domain access; whitespace, empty labels, wildcard/regex/address inputs, unknown schema, and canonical duplicates fail before rendering.
- [x] A configured `acme.example` admits a verified exact-domain reviewer and its email-case variant, while the real emulator denies subdomain, suffix, lookalike, unverified, anonymous, and malformed/injected cases.
- [x] Rendering is deterministic and fully anchored. Tests reject dropped anchors, wildcard payloads, the nondeployable template, stale generated output, a missing renderer, and Firebase-config bypasses.
- [x] Exact per-email reviewer records remain available. Only `allowed/{verified-email}.user == 'owner'` at the exact case-sensitive document path grants deletion; a domain reviewer cannot delete or write the allowlist.
- [x] Documentation records the one render → deploy → owner-record → smoke-test order and the no-grant meaning of missing/empty domains.
- [x] Anchor, pagination, authoring, owner, config, full Node/Python, coverage, format, lint, and audit gates pass.

**Independent evidence:**

- `config-contract.test.js` and `domain-admission.test.js` cover browser/CLI parity, missing/empty/schema/malformed behavior, deterministic rendering, and stale/template/bypass resistance.
- Installed Firebase CLI source was inspected to confirm the Firestore `predeploy` hook in
  `firebase.json` executes from the configured project directory and the deploy input is
  `generated/comments.rules`.
- The emulator harness was traced end to end: it writes a physical fixture
  `comments.config.json`, copies the schema/template, invokes the renderer, and launches Firebase
  with a fixture config that loads the resulting `generated/comments.rules`.
- Node 22 with JDK 21: `npm run test:comments-domain` — 1 / 1 passing;
  `npm run test:comments-owner` — 10 / 10 passing; `npm run test:comments-anchor` — 8 / 8 passing.

**Edge cases:**

- ✅ A parent domain is never suffix or subdomain permission.
- ✅ Reviewer-domain comparison is case-insensitive without normalizing the owner-record path.
- ✅ Missing configuration never falls back to the template or prior generated output.

**Architecture:** ✅ One validator/rendered-artifact boundary now connects public configuration to
server enforcement. No credential path, client-only authorization source, or second deploy state
store was introduced.

### IMPL-02 — Host screen-comment controls inside the debug panel

**Status:** ⚠️ Partial. The ordinary panel-owned surface is correct, including its closed capability,
quiet paths, behavior, selection cleanup, overview link, and absence of a standalone toolbar.
However, lifecycle cancellation stops before the asynchronous client seam, and collision avoidance
has no satisfiable fallback when a short viewport leaves neither the above nor beside candidate.

**DoD checklist:**

- [x] Ordinary `protoTools.init()` then `protoComments.init()` creates exactly one descendant
  `.pt-comments-controls` root and no `.proto-comments-tools` sibling. The capability exposes only
  `bounds`, `destroy`, `setLoadOlderVisible`, and `setSignedIn`; it leaks no host/control DOM or
  arbitrary HTML boundary.
- [ ] Sign-in, add, pagination, resolved filtering, error recovery, selection cancellation, and
  ordinary destroy/re-init behavior pass, but an old initialization destroyed while awaiting
  `createFirebaseClient` resumes and registers auth/authoritative/resize/scroll/pagehide listeners.
- [ ] The 390×844 fixture clears the active controls, but at 390×320 the real popover and controls
  overlap because `positionPopover()` has no fallback after both the above and beside candidates fail.
- [x] `?nopanel=1`, missing configuration, `file://`, overview, and pre-panel initialization are
  quiet/no-fallback paths with no control, toolbar, pin, tray, instruction, or popover leak.
- [x] `comments.html` remains a carried-state ordinary link and an independent `overview: true`
  page; there is no panel fetch, sheet markup, second client, or in-panel overview rendering.
- [x] No SPA/framework, product-control, or generic review-page behavior changed; global quality
  gates pass.

**Independent adversarial browser reproductions:**

1. Delay the first layer in `createFirebaseClient`, start a second layer, then release the first.
   The real-template Chrome probe returned:

   ```json
   {"firstReturned":true,"firstDestroyed":true,"secondReturned":true,"zombieResize":true,"zombiePagehide":true,"controlRoots":1}
   ```

   `init()` checks `screenInitGeneration` before constructing the layer
   (`proto-comments.js:1630-1647`) but never after `await layer.start()`. The old layer is destroyed
   before its delayed client resolves; `start()` then resumes at lines 813-828 and registers
   listeners after `destroy()` has already become an idempotent no-op at lines 947-975.

2. Open the real anchored thread popover at 390×320. The measured rectangles were:

   ```text
   controls: left=194 right=366 top=174 bottom=296 width=172 height=122
   popover:  left=22  right=372 top=104 bottom=282 width=350 height=178
   panel:    left=182 right=378 top=12  bottom=308 width=196 height=296
   overlap=true
   ```

   `positionPopover()` detects overlap, but lines 1439-1444 move only if the entire box fits above
   or beside. Neither candidate fits at this height, so the already-overlapping clamped position is
   retained. The delivered browser test sets 390×844 only (`panel-controls.test.js:218-262`) and
   therefore does not exercise this state.

**Passing boundaries:**

- The real Chrome panel suite passes 3 / 3 for existing desktop, 390×844, export, missing,
  overview, pre-panel, and ordinary destroy/re-init scenarios.
- Mutation tests reject a restored body toolbar, fixed control positioning, panel `fetch`, and
  panel sheet markup.
- Comment authoring, anchor navigation, overview, and panel navigation tests preserve selection,
  teardown, link-only, file-openable, and no-generic-panel behavior.

**Edge cases:**

- ✅ A closed panel extension cannot become a generic DOM/HTML injection surface.
- ❌ A stale asynchronous initialization can outlive destroy and retain new listeners.
- ❌ A short but valid mobile viewport can leave active controls masked by the popover.

**Architecture:** ⚠️ The panel boundary itself is narrow and coherent, but initialization ownership
is not cancellation-safe across the asynchronous client seam and overlay placement treats collision
avoidance as best-effort rather than a postcondition.

---

## Phase snapshot and queue accounting

| Pointer | Exact value at this verification boundary |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2137-comment-controls.md`] |
| work source | `docs/audits/operator-findings-20260808-2137-comment-controls.md` |
| effect source / current effect source | `none` / `none` |
| closure guide / current guide | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md` / same |
| pending implementation attempt | `none` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md` |
| verification-chain head | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md` |
| outcome pending | [`docs/audits/operator-findings-20260808-2137-comment-controls.md`] |
| effect queue | `[]` |
| repair cards | `[]` — the emitted target IV requires its own replan before any new admission |
| invocation-interface cards | `[]` — the separately verified interface gate remains open |
| target open refs / target subset | [`docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02`, `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01`] / same |
| delivery round | `1/5` — this initial implementation → fresh verification is round 1; the IV guide itself spends no round before its admitted start |

The whole-repository observation after this report is `O(n)=202`: verified `OP-01` is
`left(n)=[docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01]`, while
`entered(n)=[docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01]`. The exact target subset is the still-open `OP-02` plus
the new target `IV-01`; unrelated global refs remain visible and out of scope.

| Entering ref | Subject | Prior cycles | Current-cycle cost | Delivery round |
|---|---|---:|---:|---:|
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01` | comment-controls | 1 | 1 | 1/5 |

The subject is `comment-controls`, with prior/current cycle accounting `1/1`; its first delivery
attempt remains round `1/5`. No EFF entered and no effect work is queued.

---

## Holistic audit

### Consistency across cards — ⚠️

The server authorization mechanism is internally consistent. The UI mechanism is coherent in the
ordinary path, but its claimed lifecycle and responsive invariants stop at two untested extremes:
a destroyed in-flight initializer and a viewport too short for either preferred collision candidate.

### Regressions and global quality gates — ✅

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` — 724 / 724 passing.
- Coverage floors: 93% `references/finding_guard.py` (floor 91%) and 89% `tools/*` (floor 83%).
- `python3 references/finding_guard.py check --root . --base HEAD` before this new report — passing:
  509 findings, 279 cards, 202 open, 482 / 482 artifacts compared.
- `python3 tools/skill_payload_budget.py`, Ruff format/check, MyPy, ShellCheck, and
  `git diff --check` pass.
- Node.js `v22.23.2` and OpenJDK `21.0.12`: `npm ci` passes; full `npm run test` passes with
  302 total, 298 passed, 4 intentional emulator skips; the three explicit emulator matrices pass
  19 / 19.
- `npm run test:coverage` passes with a byte-exact receipt
  `sha256:11d3bb1f5130a05674f6e447c2a67deed9b3aee1260a8988243594928913d717`:
  302 total, 297 passed, 5 intentional skips, global 88.99% lines / 82.12% branches / 88.65%
  functions, and every configured executable floor passes.
- `npm run format:check` and `npm run lint` pass.
- The sandbox audit service was unavailable. A fresh, read-only elevated `npm audit --json` run by
  the coordinating verifier on the same exact HEAD returned `auditReportVersion: 2`, 956
  dependencies, and zero vulnerabilities at every severity; the normalizer therefore has no
  advisory or exception path to discharge.

### Missed aspects — ⚠️

The delivered tests cover an ordinary sequential destroy/re-init and a tall 390 px viewport. They
do not hold the first initialization open across the second generation, and they do not reduce
height until both preferred popover placements become impossible. Both omissions are executable
production states, not assertions inferred from a mocked implementation.

### Implementation cleanliness — ✅

The result commit changes exactly the 26 declared implementation/code/test/documentation files.
All were inspected against its parent. It does not touch SPA CZ Admin, a consumer Firebase project,
or any prior immutable lifecycle artifact. The worktree was clean before this report was written.

### Quality metrics — ⚠️ only for IV-01

All configured quality floors and source mutations pass. There is no configured mutation-score
runner. The two independent browser probes establish gaps beyond the green suite and are carried as
one exact target IV rather than being hidden by the aggregate pass counts.

### Security and performance — ✅ for IMPL-01; ⚠️ for IMPL-02

Domain admission is server-enforced, exact, and separated from delete/allowlist authority. The UI
gap is a lifecycle/resource-integrity defect: repeated in-flight initialization can accumulate
window/auth listeners, and short-mobile geometry can make an active reviewer control inaccessible.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | DoD gap | ⚠️ medium | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#IMPL-02` | `design-prototype/templates/proto-comments.js:810-829,947-975,1394-1450,1622-1653`; `design-prototype/tools/test/comments/panel-controls.test.js:218-288` | A destroyed initialization can resume after its asynchronous client creation and register listeners that its already-consumed destroy cannot remove. Separately, a 390×320 popover overlaps active panel controls when neither the above nor beside candidate fits; the current integration test uses 390×844 only. | Make initialization generation/cancellation a post-await invariant before any subscription/listener registration, and require destroy to release every resource even when cancellation races startup. Make collision avoidance a placement postcondition at short mobile heights, using a bounded alternate layout/scroll treatment when no preferred candidate fits. Add real-template Chrome regressions for delayed stale init and the measured 390×320 rectangles. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01` | A destroyed delayed first initialization returns no live layer and registers no auth/authoritative/window listeners after a second generation starts; at 390×320 every visible pin/tray/popover bounding rectangle is disjoint from the active panel-control rectangle while all controls remain operable. | Add two real-template cases to `design-prototype/tools/test/comments/panel-controls.test.js`, then run Node 22 `node --test test/comments/panel-controls.test.js` and the full Node/Python gates. | No delayed-generation regression exists; the probe returns `firstReturned=true`, `firstDestroyed=true`, `zombieResize=true`, and `zombiePagehide=true`. The only geometry case uses 390×844; the 390×320 probe returns `overlap=true` for controls `[194,366]×[174,296]` and popover `[22,372]×[104,282]`. |

## Recommendation

⚠️ **New target IV planning required** — this report emits one `IV-01` for the two coupled
IMPL-02 lifecycle/responsive invariants. Do not run outcome review and do not treat the original
guide as cumulative clean. Replan the exact IV from this report before any further implementation
admission.

## Next step

```text
/impl-guide docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md low
```

No outcome review is legal until the resulting IV branch reaches a fresh cumulative clean
verification with every global gate green.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`, `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-impl-report-20260809-0213.md`, previous verification-chain head `none`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02}`, `IV-01`
- State: partial
- Evidence: `d249763cfe84ef6be4960dd1277dc94018be046b`; fresh 724-test Python and 302-test Node 22 gates; 19/19 explicit JDK 21 emulator rows; 0/956 audit vulnerabilities; two independent real-Chrome failure reproductions
- Next: `/impl-guide docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md low`
