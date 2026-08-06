# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-06 09:35:00
- **Branch:** main
- **Commit:** `c731e3f` — docs: implementation report for the nineteen-card round [IMPL-1..IMPL-19]
- **Impl guide:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-impl-report-20260806-0910.md`
- **Source reports:** `docs/audits/operator-findings-20260806-0750.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 6.0.1
- **Reasoning tier applied:** This verification ran at **Opus 5** (`claude-opus-5`) with effort
  **`xhigh`**. The launch call was `Agent`, carrying neither an `effort` nor a `model` parameter, so
  both coordinates collapsed to the orchestrating session's own values rather than being resolved
  per agent. The operator stated that session's effort verbatim as **`xhigh ultracode`**: `xhigh` is
  the point on the effort scale and is the effort half; **`ultracode` is a session-mode name and is
  off-scale** — it is recorded as such here and is deliberately not folded into the model half to
  make this row read as resolved. The model half is resolved independently and by name: **Opus 5**.
  The implementation report records that every one of its nineteen cards also ran at **Opus 5** at
  **`xhigh`**, so this verification runs at a tier at least as strong as the tier each card was
  implemented at, as `references/runtime-execution.md` requires. No card ran at `economy`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 19 |
| ✅ Implemented | 16 (84%) |
| ⚠️ Partial | 3 (16%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 92 |
| DoD points met | 90 (98%) |
| Tests required | 19 (one reddening guard per card) |
| Tests existing | 18 (95%) — `IMPL-7`'s citation half carries none |
| Tests passing | 158 / 158 |
| Branch coverage (changed files) | Node ratchet `status: passed` at 158 tests; repository floors held (`finding_guard.py` 93%, `tools/*` 89%) |
| Mutation score (changed files) | N/A — no mutation tooling in this repository |
| New findings (holistic audit) | 5 |

## Completion score: 92%

Calculate: (16 × 1.0 + 3 × 0.5) / (19 − 0) × 100 = 92.1%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | partial | `2d82d81`. Bullets 1, 2, 4, 5 met and measured. Bullet 3 **not met**: `location.assign`, `history.replaceState` and `needsRestore` were each pointed back at the configured cross-origin base and `npm test` stayed 158/158, 0 red — probes `IV-P20`, `IV-P21`, `IV-P22`. See `IV-01` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-2` | verified | `6c3fe0a`. `grep -c "showError('[^']*')"` → `0` against `8` at `c8c8255`; all nine call sites forward a cause. Probe `IV-P16` reddens `the reviewer gets the sentence and the console gets the cause` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-3` | verified | `6c3fe0a`. Coordinates written on every show, `activeThread` cleared, `.pc-close` present and clicked in the test. Probe `IV-P17` reddens `an error popover is positioned on every show and stops tracking the last anchor` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-4` | verified | `2d82d81`. `grep -c "belongsToThisPage"` → `2` against `0`; filter precedes `elementFor`. Probe `IV-P9` reddens two tests |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-5` | verified | `2d82d81`. `getBoundingClientRect()` inside `positionPopover` → `2` against `1`; the flip is asserted against a stubbed 350×400 box. Probe `IV-P14` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-6` | partial | `2d82d81`. Five of six bullets met. Bullet 2's second half **not met**: `changelog.html` uses `.rp-main`, for which `proto-review.css` declares no rule (it appears there only inside a comment). See `IV-04` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-7` | partial | `2d82d81`. All six DoD bullets met, but the card's own Revert probe required either a reddening assertion for the `docs/usecases.md` citation **or** a recorded reason it needs none, and neither exists: removing the citation reddens 0 of 158. See `IV-03` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-8` | verified | `2d82d81`. `git ls-files … \| grep -c comments.html` → `1`; one `protoComments.init(`, one `<script src=`, no second client; five states each with their own element; grouping and counts driven independently. Probe `IV-P1` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-9` | verified | `2d82d81`. Row href measured independently on `https://proto.example.test/proto/comments.html` with a cross-origin `prototypeUrl`; `shareLink(` has no call site in the template. Probes `IV-P1`, `IV-P12` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-10` | verified | `2d82d81`. `loadThreads` is two statements; the test settles `list()` after the patch. Probe `IV-P2` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-11` | verified | `2d82d81`. Measured as the DoD words it, with a real store built through `createFirebaseClient` and a recording `dbApi.updateDoc`: overview mount **0** orphan writes, screen mount **3**. Probe `IV-P3`. The shipped guard is a weaker proxy — see `IV-05` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-12` | verified | `2d82d81`. `grep -c 'rel="stylesheet"' … index.html` → `1` against `0`; the contract sweep derives four subjects from the templates on disk |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-13` | verified | `2d82d81`. `grep -c 'rp-nav\[hidden\]\|rp-toolbar\[hidden\]'` → `1` against `0`; both halves of the subject set derived. Probe `IV-P6` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-14` | verified | `2d82d81`. `hydrateDepth` patches 0→1 and restores 1→0; `grep -c "delete hydrating\["` → `1` against `0`. Both halves probed separately; `IV-P8` reddens the retry test alone |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-15` | verified | `2d82d81`. `pagePath` compares whole resolved paths; `docs/index.html` on `/proto/index.html` → `false`, `/proto/` and `index.html` → `true`. Probe `IV-P9` reddens the collision test and the directory test |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-16` | verified | `2d82d81`. Both halves of bullet 2 measured independently, not accepted as asserted: the page-less thread renders one card under `Unknown page` with its body, and `#c=` opens it on `/proto/index.html` and `/proto/checkout.html` with no `location.assign`. Zero orphan writes on both. Probe `IV-P10` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-17` | verified | `2d82d81`. `grep -c "tools/serve.js"` → `0` against `1`; the sweep derives every `node tools/*.js` named in any template and resolves it against the shipped inventory |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-18` | verified | `6c3fe0a`. The rewritten sentence was checked against an enumerated input space of 20 reachable `anchor.page` values: 0 misclassified, every unlinked row truthfully missing, unresolvable, or this page |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-19` | verified | `6c3fe0a`. One named `gutter` on both ends of both clamps; `clientWidth` 1425 against `innerWidth` 1440 distinguishes the two. Probe `IV-P14` |

---

## Probe results

Fifteen probes re-executed independently by this verification, with a runner written for this round
rather than the round's own: it refuses an absent, ambiguous or inert payload before measuring,
snapshots the target from the working tree, reports the reddened **set difference** against that
same command's own baseline, restores, and confirms the restore with a SHA-256 comparison. Every
baseline was `0` red and every restore was byte-for-byte. `tools/probe_runner.py` could validate
none of them — it resolves predicted test names only under `tests/` and every probe here is
Node-side; no Python test name was fabricated to get a spec accepted. The directory form
`node --test <dir>/` dies with `MODULE_NOT_FOUND` in this tree, so every command names files
explicitly. Test names are taken from the TAP reporter's `not ok N - <name>` lines, never from the
spec reporter's marker lines, which also name files.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IV-P1` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-9` | `design-prototype/templates/comments.html` | `var url = layer.deepLink(thread);` → `var url = layer.shareLink(thread);` | `node --test test/review-pages/template-contract.test.js test/review-pages/comments-overview.test.js` (ran=10) | match | `a thread with no openable pin renders the sentence instead of a link`; `an overview row links to the pin on the origin the reviewer is reading from`; `the overview links its rows with the in-page base, and the skill says so` |
| `IV-P2` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-10` | `design-prototype/templates/proto-comments.js` | `const initial = await this.store.list();` + `this.setThreads(initial);` → `this.setThreads(await this.store.list());` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `the initial thread delivery reaches a setThreads replaced after init resolved` |
| `IV-P3` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-11` | `design-prototype/templates/proto-comments.js` | `if (this.overview) return;` → *(deleted)* | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `an overview page never reaches the branch that marks a thread detached` |
| `IV-P6` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-13` | `design-prototype/templates/proto-review.css` | `.rp-nav[hidden], .rp-toolbar[hidden] { display: none; }` → *(deleted)* | `node --test test/review-pages/template-contract.test.js` (ran=6) | match | `a class the pages toggle through \`hidden\` actually hides` |
| `IV-P8` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-14` | `design-prototype/templates/comments.html` | `delete hydrating[thread.id];` → *(deleted)* | `node --test test/review-pages/comments-overview.test.js` (ran=4) | match | `a thread whose detail fetch fails is fetched again on the next delivery` |
| `IV-P9` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-15` | `design-prototype/templates/proto-comments.js` | `pagePath(url) === pagePath(base)` → `fileNameOf(url.pathname) === pageName()` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `a directory URL is the same page as the index file it serves`; `a thread anchored to another page is neither this page’s pin nor this page’s orphan` |
| `IV-P10` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-16` | `design-prototype/templates/proto-comments.js` | `if (!anchor.page) return false;` → `if (!anchor.page) return true;` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `a thread stored with no page belongs to no page, not to every page` |
| `IV-P12` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-9` | `design-prototype/SKILL.md` | `` `pageBase()` / `deepLink()` `` → `the in-page base` | `node --test test/review-pages/template-contract.test.js` (ran=6) | match | `the overview links its rows with the in-page base, and the skill says so` |
| `IV-P14` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-19` | `design-prototype/templates/proto-comments.js` | `Math.max(gutter, Math.min(left, viewWidth - box.width - gutter))` → `Math.max(0, …)` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `the popover keeps the layer’s gutter on every edge and measures the width the page really has` |
| `IV-P16` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-2` | `design-prototype/templates/proto-comments.js` | the `console.error('[proto-comments] cause:', …)` block → *(deleted)* | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `the reviewer gets the sentence and the console gets the cause` |
| `IV-P17` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-3` | `design-prototype/templates/proto-comments.js` | the three `this.popover.style.*` lines closing `showError` → *(deleted)* | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `an error popover is positioned on every show and stops tracking the last anchor` |
| `IV-P20` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `location.assign(this.deepLink(thread).href);` → `location.assign(this.shareLink(thread).href);` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | mismatch | — |
| `IV-P21` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `history.replaceState(null, '', this.deepLink(thread).href);` → `… this.shareLink(thread).href);` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | mismatch | — |
| `IV-P22` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `safePageName(anchor.page, this.pageBase())` → `safePageName(anchor.page, this.shareBase())` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | mismatch | — |
| `IV-P23` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `const root = base \|\| this.pageBase();` → `const root = base \|\| this.shareBase();` | `node --test test/comments/anchor-navigation.test.js` (ran=19) | match | `a configured prototypeUrl is the base only for a link meant to be shared` |

`IV-P20`, `IV-P21` and `IV-P22` were additionally applied **together** and the full
`cd design-prototype/tools && npm test` re-run: 158 tests, 0 failures, unchanged from baseline. So
the three are not covering for one another and the whole suite is blind to all of them at once.

Two unguarded halves were measured outside this table, because neither has a payload with a single
occurrence to revert. Removing `templates/usecases.html`'s `docs/usecases.md` citation and running
the full suite: 158/158, 0 reddened (`IV-03`). No test anywhere records an orphan **write** count on
an overview mount (`IV-05`).

---

## Per-card verification

### IMPL-1 — Split the in-page link base from the shareable one ⚠️

**Status:** The two bases exist and the code routes correctly, but the DoD's central assertion
requirement is not satisfied: three of the four in-page consumers can be pointed back at the
configured base with the entire suite green.

**DoD checklist:**
- [x] In-page builder returns the `proto.example.test` href for `m-index.html` on a layer configured
      with `canonical.example.test` — `design-prototype/tools/test/comments/anchor-navigation.test.js:232`
- [x] The shareable builder returns the `canonical.example.test` href on the same layer —
      `…anchor-navigation.test.js:240`; the two are demonstrably different functions
- [ ] No `replaceState`, `location.assign` or `needsRestore` path can be reached with the configured
      base — **asserted, not inspected** — **MISSING**. Measured: each of the three was pointed at
      `shareLink()`/`shareBase()` and `npm test` stayed 158/158, 0 red, individually (`IV-P20`,
      `IV-P21`, `IV-P22`) and all three at once. Only `deepLink`'s default base is guarded
      (`IV-P23`). The behaviour in the tree is correct; the *assertion* the bullet demands is absent,
      so `OP-01` is reintroducible at three call sites without a red suite
- [x] A Node test fails when either half is pointed back at the other base —
      `IV-P23` covers the in-page builder, and the shareable half is asserted at
      `…anchor-navigation.test.js:240-262`
- [x] `npm test` 158 (≥ 151), `npm run lint`, `npm run format:check` pass

**Tests:** Unit ✅ (two builders, one layer, two origins). Integration ⚠️ — no test drives
`openThread` on a **cross-origin-configured** layer, which is the card's own named integration
scenario and the one that would have caught the gap above.

**Edge cases:**
- ✅ `prototypeUrl` absent, empty, or non-http(s) → falls back to the page base; asserted at
  `…anchor-navigation.test.js:253-262`
- ✅ An exotic `location.href` → `pageBase()` falls through `httpUrl` to `new URL(location.href)`

**Architecture:** ✅ `design-prototype/templates/proto-comments.js`, the layer, as scoped.

**Notes:** This is the round's one ❌ critical card and the foundation five others build on, which is
why the missing assertion is the highest-severity finding here rather than a nit.

---

### IMPL-2 — Carry the cause through `showError` ✅

**Status:** All nine call sites forward their cause; the console receives the object, not a string.

**DoD checklist:**
- [x] `grep -c "showError('[^']*')" design-prototype/templates/proto-comments.js` → **0** against `8`
      at `c8c8255`
- [x] A Node test asserts the console received the **original error object** —
      `…anchor-navigation.test.js:529` uses `includes(cause)`, identity rather than shape
- [x] Gates pass

**Tests:** Unit ✅ 1/1, and the cause-less path is asserted quiet rather than logging `undefined`.

**Edge cases:** ✅ no-cause call stays silent (`…:534-536`); ✅ a console without `error` is guarded
by `global.console && global.console.error`.

**Architecture:** ✅

---

### IMPL-3 — Position the error popover and give it a way out ✅

**Status:** Coordinates written on every show, active thread cleared, close control present.

**DoD checklist:**
- [x] Every return path through `showError` writes the popover's own coordinates. The only earlier
      return is `if (!this.popover) return;`, which has no popover to position — vacuous, not a gap
- [x] The error popover carries a close control that hides it — `.pc-close`, built at
      `design-prototype/templates/proto-comments.js:1044`, clicked in the test at `…:557`
- [x] After an error, a reposition does not move the popover onto a thread anchor — `activeThread`
      is nulled and `positionPins` guards on it
- [x] A Node test asserts the coordinates are written even when a thread was opened first — the
      fixture seeds the measured `top: 8941px` first
- [x] Gates pass

**Tests:** Unit ✅ 1/1. Probe `IV-P17` reddens it.

**Edge cases:** ✅ an error before any thread still lands centred; ✅ `replaceChildren` means the
second error replaces the first rather than stacking controls.

**Architecture:** ✅

**Notes:** The `OP-03` expected-effect reading as literally written
(`grep -A8` from the `showError` signature for `popover.style`) now returns **0**, the same value it
had at `c8c8255` — but for the opposite reason: `IMPL-2` and `IMPL-3` both grew the method, so the
writes now sit ~30 lines below the signature, outside the eight-line window. Read against the whole
method the count is **3**. The guide anticipated a *signature* adjustment but not a *window* one;
recorded here so a later reader does not conclude from the literal grep that nothing changed. The
English bullet is what binds and it is met.

---

### IMPL-4 — A pin belongs to the page its comment was written on ✅

**DoD checklist:**
- [x] `grep -c "belongsToThisPage"` → **2** (definition + use) against `0`
- [x] A thread anchored to a language sibling draws no pin — the filter runs before `elementFor`
- [x] No detached-tray entry and no orphan write — measured independently with a recording store
      (see `IMPL-11`): a foreign thread never enters the `forEach` that holds both write sites
- [x] A Node test covers both directions — `…anchor-navigation.test.js:306`, including the sibling,
      the mobile file, a subdirectory, and every refused payload
- [x] Gates pass

**Tests:** Unit ✅; Integration ✅ (`…:365` drives a render pass on both mount kinds).

**Edge cases:** ✅ directory URL and index file are one page (`…:328`); ✅ an anchor resolving to
nothing navigable returns `false` rather than falling back to the page being viewed.

**Architecture:** ✅ Stated once in `design-prototype/SKILL.md` PHASE 11, not duplicated.

---

### IMPL-5 — Clamp the popover's own box, not the anchor point ✅

**DoD checklist:**
- [x] Both the anchor and the popover are measured inside `positionPopover` — `getBoundingClientRect()`
      → **2** against `1` at `c8c8255`
- [x] A right-edge anchor on a 1440 px viewport places the whole box inside it
- [x] The same for the bottom edge
- [x] A Node test asserts left/top against a stubbed box size, so the flip is measured
- [x] Gates pass

**Tests:** Unit ✅ — four extremes with a stubbed 350×400 box.

**Edge cases:** ✅ an oversized box keeps the leading inset, stated in a comment and asserted at
`…anchor-navigation.test.js:465`; ✅ an unresolvable anchor keeps the centred fallback.

**Architecture:** ✅ The transform is dropped so the offset lives in the coordinates.

---

### IMPL-6 — Ship a reviewer-facing changelog page ⚠️

**Status:** The page ships, is styled, and is guarded — but it uses one `.rp-*` class the shared
shell declares no rule for, which bullet 2 forbids in as many words.

**DoD checklist:**
- [x] `git ls-files design-prototype/templates/ | grep -c changelog.html` → **1** against `0`
- [ ] The page links the shared stylesheet **and uses only `.rp-*` classes the shell defines** —
      **PARTIALLY MISSING**. The link is present and guarded. The second half fails: `rp-main` is
      used on `<main class="rp-main rp-needs-url">` and `design-prototype/templates/proto-review.css`
      declares no rule for it — the only occurrence there is inside a comment showing the canonical
      markup. Measured over all `.rp-*` classes after stripping CSS comments: `rp-main` is the sole
      undefined one, and all three review pages carry it
- [x] Opened over `file://` it shows the note instead of sitting empty — guarded by
      `every review page says the file:// story before it fetches, and the shell can tell it`
- [x] A Node contract test fails if a template using the shared classes stops linking the sheet —
      derived from disk, four subjects, floored at ≥ 4
- [x] `design-prototype/SKILL.md` names the page and its data source (`changelog.json`) at PHASE 7's
      review-pages block and PHASE 12; the byte delta is stated (see Notes)
- [x] Gates pass, including the `design-prototype` phase-contract suites under `tests/`

**Tests:** Unit ✅ — the two derived contract assertions cover this page.

**Edge cases:**
- ✅ `changelog.json` absent — the page reports rather than erroring, and `SKILL.md` states a page is
  present only together with its data source
- ✅ A malformed entry does not blank the page — verified by reading `orderedEntries`, which maps
  `entry || {}`, and `renderEntry`, which defaults every field. This is the exact defence
  `templates/comments.html` lacks (`IV-02`)

**Architecture:** ✅

**Notes on the byte delta:** the four `SKILL.md` cards (`IMPL-6`, `IMPL-7`, `IMPL-8`, `IMPL-9`) each
owe "the card's report states the byte delta and how it is paid for". The implementation report
states it once, in aggregate — **+4,208 B, all of it `SKILL.md`**, leaving 50,742 B against an
unchanged 51,000 B ceiling and 258 B of headroom — with the arithmetic and the reason no part can
move to an on-demand reference, plus a warning that the next addition needs a trim or an argued
ceiling. Splitting one file's single edit four ways would add no information, so this is counted as
met in substance for all four cards rather than as four misses. Live re-measure confirms the
recorded figure: ceiling 51,000, live 50,742, headroom 258.

---

### IMPL-7 — Ship a reviewer-facing use-case page ⚠️

**Status:** Every DoD bullet is met in the artifact. The card is `partial` on the round's own
definition of done, not on a DoD bullet: the guide states "A card is done when reverting its change
reddens a named test. Where a card genuinely cannot carry one, it says so in the implementation
report with the reason", and this card's Revert probe names the `docs/usecases.md` citation as
exactly that subject. Neither happened.

**DoD checklist:**
- [x] `git ls-files design-prototype/templates/ | grep -c usecases.html` → **1** against `0`
- [x] The page links the shared stylesheet and carries the same `file://` note mechanism
- [x] It links to `docs/usecases.md` rather than duplicating its content —
      `design-prototype/templates/usecases.html:88`. **True in the artifact and guarded by nothing:**
      replacing that line with prose leaves 158/158 green
- [x] A Node contract assertion covers the page the same way it covers its siblings
- [x] `design-prototype/SKILL.md` names the page and `usecases.built.json` (PHASE 12)
- [x] Gates pass

**Tests:** Unit ✅ for the shared assertions, ❌ for the citation.

**Edge cases:** ✅ opt-in absence is handled at the scaffold level (`SKILL.md`: a page counts as
present only together with its data source); ✅ the page does not re-validate generator errors.

**Architecture:** ✅

**Notes:** `IMPL-7` is the **only one of the nineteen cards with no probe row at all** in the
implementation report, whose probe section is headed "Nineteen probes, nineteen matches". Eighteen
cards are covered by nineteen probes; this one is not, and the omission is not disclosed. That
matters more than the missing assertion itself, because it is the round's completeness claim.

---

### IMPL-8 — Ship the comment-overview page ✅

**DoD checklist:**
- [x] `git ls-files design-prototype/templates/ | grep -c comments.html` → **1** against `0`
- [x] The page instantiates the layer exactly once; asserted as one `protoComments.init(`, no
      `initializeApp`/`getAuth(`/`getFirestore(`, and exactly one `<script src=`
- [x] Signed-out, unconfigured, loading, empty and error states each render their own message —
      `cm-signedout`, `cm-unconfigured`, `cm-loading`, `cm-empty`, `cm-error`
- [x] Threads are grouped by the page their anchor names, with a count of open vs resolved — driven
      independently: one page-less thread produced `Unknown page` and `1 open, 0 resolved (1 total)`
- [x] A Node test drives the page's wiring against a stub layer, not a live backend — the script is
      extracted from the template, so a template change is a change to the subject
- [x] `design-prototype/SKILL.md` PHASE 11 describes the page (`### The overview page`)
- [x] Gates pass

**Tests:** Unit ✅; Integration ✅ through the real init contract.

**Edge cases:**
- ✅ A thread with no page, or one whose page no longer resolves, is grouped apart rather than onto
  the overview
- ❌ **A thread whose `anchor.page` is a truthy non-string erases the whole page.** `groupKey`
  returns the raw stored value and `order.sort((a, b) => a.localeCompare(b))` throws
  `TypeError: a.localeCompare is not a function`. Measured with two threads, one healthy: **0** cards
  render, the healthy one included. A second, quieter half of the same defect: `groups[key]` coerces
  the key to a string while `order` holds the raw value, so a non-string page that stringifies onto an
  existing group is silently merged into it. See `IV-02`

**Architecture:** ✅ One store, one layer, no second client.

---

### IMPL-9 — The overview's rows link to the origin the reviewer is on ✅

**DoD checklist:**
- [x] On `https://proto.example.test/proto/comments.html` with a configured cross-origin
      `prototypeUrl`, a thread anchored to `listing.html` produces a row href on the reviewer's own
      origin — measured independently, `https://proto.example.test/proto/listing.html?lang=en&viewport=desktop#c=t1`
- [x] The shareable builder has no call site in `design-prototype/templates/comments.html` —
      asserted with `doesNotMatch(/shareLink\(/)`
- [x] `design-prototype/SKILL.md` states the in-page rule for clicked links, and the contract test
      reads the `### The overview page` section and fails if it stops naming `deepLink` — probe `IV-P12`
- [x] A Node test drives the row build on a proto origin with a configured `prototypeUrl` and fails
      when the builder is swapped back — probe `IV-P1`
- [x] Gates pass
- [x] The `SKILL.md` byte delta is stated (see `IMPL-6` Notes)

**Tests:** Unit ✅. **Both** halves of the fix are probed, in opposite directions — the code and the
sentence. This is the card that got the two-sided discipline right, which is what makes `IMPL-1`'s
gap conspicuous.

**Edge cases:** ✅ the test configures a `prototypeUrl` on a different origin, so the two builders
cannot coincide; ✅ a thread anchored to the overview itself renders the sentence rather than a
self-link (`IMPL-18`).

**Architecture:** ✅

---

### IMPL-10 — Resolve the delivery target after the await, not before ✅

**DoD checklist:**
- [x] The patched `setThreads` receives **1** call against `0` at emission — the test patches after
      `loadThreads()` is in flight and resolves `list()` afterwards
- [x] A Node test encodes exactly that ordering; a test patching before `init()` resolves would not
      count, and this one does not
- [x] Gates pass

**Tests:** Unit ✅. Probe `IV-P2` reddens it.

**Edge cases:** ✅ a rejecting `list()` still routes to the error path; ✅ the subscription callback
path is untouched.

**Architecture:** ✅ The file was swept for the same shape and is clean: `loadOlderThreads` and
`openThread` already resolve their awaited value into a local first, and
`this.client = await (…)(this.config)` is an assignment, not an invocation on an awaited value.

**Notes on the recorded deviation:** the implementation report records a deviation "from the guide's
card" about making the post-`wire` fallback in `comments.html` unconditional. **This guide's
`IMPL-10` card recommends no such thing** — its scope is `proto-comments.js` and the anchor test, and
its second DoD bullet is about test ordering. The recorded deviation therefore describes a
recommendation that does not exist in the artifact it cites, most likely carried over from the
source round. Judged on the card as written: the DoD is met, and the deviation is a mis-citation in
the report rather than a departure from plan. The kept length guard is independently sound —
rendering an empty list before the first read settles would replace "Loading comment threads…" with
"No comment threads yet", and `hydrate` is now called beside `render` in that branch.

---

### IMPL-11 — A read-only mount that does not render pins ✅

**DoD checklist:**
- [x] A way to mount the layer without pin/tray rendering exists — `grep -c "overview\|renderPins"`
      → **8** against `0`
- [x] **Zero** orphan store writes are reachable from an overview mount — measured as the bullet
      words it, with a store built through `createFirebaseClient` and a recording `dbApi.updateDoc`:
      an overview mount delivering three unresolvable threads recorded **0** writes; the same threads
      on a screen mount recorded **3**. The flag is what differs, not the fixture
- [x] The option is passed by the overview page, not inferred — `protoComments.init({ overview: true })`
- [x] Reverting the early return reddens a test — probe `IV-P3`
- [x] Gates pass

**Tests:** Unit ✅, but see `IV-05`: the shipped guard asserts that `renderDetached` and
`positionPins` were not called, which is a sound proxy (both write sites sit inside the loop that
feeds `detached`) but not the recording-store assertion the bullet prescribes. A recording store is
constructible here — `design-prototype/tools/test/comments/pagination.test.js:677` already builds one
through `createFirebaseClient` with injected modules — so this is an unwritten test, not an
unavailable one.

**Edge cases:** ✅ a normal screen mount still writes (measured, 3); ✅ suppressing rendering does not
suppress delivery — the overview reads `layer.threads` directly and renders cards from it.

**Architecture:** ✅ `optionBag` recognises `overview`, and a derived test reads the key list out of
the template so removing a key fails.

---

### IMPL-12 — The hub template links the stylesheet its markup needs ✅

**DoD checklist:**
- [x] `grep -c 'rel="stylesheet"' design-prototype/templates/index.html` → **1** against `0`
- [x] The contract test derives its subject set from the templates on disk that use `.rp-*` classes
      and fails when any stops linking the sheet — floored at ≥ 4 subjects
- [x] Removing the link reddens that test
- [x] Gates pass

**Tests:** Unit ✅ — a derived sweep, not a hand-listed set, so the "sweep of already-clean files"
shape is closed.

**Edge cases:** ✅ a template using no `.rp-*` class is not swept in — the filter is on class use.

**Architecture:** ✅ Linked after the hub's own inline block, with the ordering reason in a comment.

---

### IMPL-13 — `hidden` must beat the flex containers ✅

**DoD checklist:**
- [x] `grep -c 'rp-nav\[hidden\]\|rp-toolbar\[hidden\]'` → **1** against `0`
- [x] Every class the templates toggle through `hidden` and style with a class-specificity `display`
      has a matching `[hidden]` rule; both halves of the subject set are derived — the toggles from
      the templates, the declarations from the stylesheet
- [x] Deleting the rules reddens the test — probe `IV-P6`
- [x] Gates pass

**Tests:** Unit ✅, floored at ≥ 2 subjects so an emptied derivation fails.

**Edge cases:** ✅ a `display` class never toggled is excluded (the subject set is the intersection);
✅ no `!important` — attribute specificity, still overridable.

**Architecture:** ✅ Both readers strip comments first, so the documentation beside the rule is not
parsed as the artifact.

---

### IMPL-14 — One patch/restore pair for overlapping hydrate batches ✅

**DoD checklist:**
- [x] After two overlapping deliveries, `history.replaceState` is the native function — asserted by
      identity against the captured native reference
- [x] `grep -c "delete hydrating\[" design-prototype/templates/comments.html` → **1** against `0`
- [x] A thread whose detail fetch rejects is fetched again on the next delivery — asserted as
      `attempts === ['t1', 't1']`
- [x] Both halves are separately reverted and each reddens a test — probe `IV-P8` reddens the retry
      test **alone**, leaving the overlap test green, so neither hides behind the other
- [x] Gates pass

**Tests:** Unit ✅ 2/2.

**Edge cases:** ✅ an empty batch returns before touching the depth counter (`if (!pending.length) return;`);
✅ `Promise.all` over per-thread `.catch` means one rejection does not abort its siblings.

**Architecture:** ✅ Depth counting, not a save/restore pair per batch.

---

### IMPL-15 — Page identity is the whole path, not the file name ✅

**DoD checklist:**
- [x] `docs/index.html` on `/proto/index.html` → **false**; the collision direction the shipped test
      previously lacked is now a subject
- [x] A directory URL and its index file still compare equal — `…anchor-navigation.test.js:328`
- [x] The new test fails when the comparison is put back on the file name — probe `IV-P9` reddens
      both the collision test and the directory test
- [x] Gates pass

**Tests:** Unit ✅. The fixture was checked against the assertion rather than merely shaped like the
failure: `IV-P9` proves the colliding case is red before the fix.

**Edge cases:** ✅ a trailing-slash base normalises to its index file on **both** sides of the
comparison; ✅ comparison happens after URL resolution, so `./docs/../index.html` → `true`.

**Architecture:** ✅ One helper, `pagePath`, used on both sides.

---

### IMPL-16 — A thread with no page belongs to no page ✅

**Status:** Both halves of bullet 2 were driven independently rather than accepted as asserted,
because this card changes what a reviewer is shown.

**DoD checklist:**
- [x] A page-less thread returns **false** on two different pages — `/proto/index.html` and
      `/proto/checkout.html`
- [x] **The same thread still appears in the overview listing and still opens from its deep link** —
      measured, not inferred. Listing: delivering *only* the page-less thread to the real
      `templates/comments.html` script renders **1** `.rp-card` under the heading `Unknown page`,
      carrying its body, with the count `1 open, 0 resolved (1 total)` and `cm-empty` hidden. Deep
      link: landing on `/proto/index.html#c=legacy-1` and on `/proto/checkout.html#c=legacy-1`,
      `openHashThread` opened the thread on both (`showComposer` received it), `needsRestore` was
      `false`, and `location.assign` was never called — so the reviewer is not bounced. The overview
      renders no `<a>` for it, which is `IMPL-18`'s rule and not a contradiction of this bullet
- [x] Zero orphan writes across a two-page navigation — 0 on both pages
- [x] Reverting the guard reddens a test — probe `IV-P10`
- [x] Gates pass

**Tests:** Unit ✅; Integration ✅.

**Edge cases:** ✅ empty string takes the same branch (asserted); a whitespace or non-string page is
truthy and takes the resolve-then-judge branch, which refuses it — the same outcome by a different
route. ✅ `deepLink`'s own fallback to the page being viewed is untouched, which is what keeps
`needsRestore` from looping.

**Architecture:** ✅ `needsRestore` deliberately does not consult `belongsToThisPage`; the reason is
stated in the code.

---

### IMPL-17 — The hub publishes a command this skill actually ships ✅

**DoD checklist:**
- [x] `grep -c "tools/serve.js" design-prototype/templates/index.html` → **0** against `1`
- [x] The hub names `npx serve .` and `python3 -m http.server`, the sibling wording
- [x] The contract assertion fails when **any** template names a `tools/*.js` entry point this skill
      does not ship — the candidate set is derived by matching `node tools/<name>.js` across every
      template and resolving each against `design-prototype/tools/`, floored at ≥ 2
- [x] Gates pass

**Tests:** Unit ✅ — the derived sweep.

**Edge cases:** ✅ a command inside a `{{PLACEHOLDER}}` block is in scope — the sweep reads the raw
source and does not strip comments or placeholders; ✅ tools that *are* shipped enter the sweep as
subjects and pass because they resolve.

**Architecture:** ✅

---

### IMPL-18 — Make the overview's "no link" fallback reachable ✅

**Status:** Made reachable rather than removed; the sentence was rewritten, and the rewrite is true
for every input that reaches it.

**DoD checklist:**
- [x] A thread whose `anchor.page` is absent, unresolvable, or resolves to the overview page itself
      renders **no** `<a>`
- [x] The sentence renders for exactly those threads — the branch now has inputs, against `1` branch
      with `0` inputs at emission
- [x] A Node test supplies each of those inputs and fails if a link is rendered — four threads, one
      link, one sentence; probe `IV-P13` was not re-run here but `IV-P1` reddens the same test
- [x] A well-anchored thread still renders its link
- [x] Gates pass

**Tests:** Unit ✅ — three unopenable inputs plus a good one.

**Edge cases:** ✅ A thread legitimately anchored to the overview falls on the "no link" side, and
that choice is stated in the code and encoded in the test — the overview draws no pins, so there
would be nothing for the link to open. ✅ The grouping heading and the row disagree only in the sense
that the heading reports what the store claims while the sentence reports what can be opened; that
choice is stated in a comment.

**Notes on the rewritten sentence:** "No pin to open — the stored page is missing, unresolvable, or
this page itself." Checked against an enumerated input space of 20 reachable `anchor.page` values —
absent, `null`, empty, `0`, `false`, whitespace-only, four spellings of this page, six hostile or
cross-origin forms, and four legitimately linkable pages. **0 misclassified.** Every input that
reaches the sentence is genuinely one of the three cases it names, and every input the sentence does
not cover renders a link instead. The disjunction is exhaustive because `pinLink` returns `null` on
exactly two conditions: `!anchor.page` (the "missing" clause) and a produced path equal to this
page's own, which is reachable only by a refused anchor falling back (the "unresolvable" clause) or
by an anchor that really names this page (the "this page itself" clause).

---

### IMPL-19 — Keep the popover's gutter, and measure the width the page really has ✅

**DoD checklist:**
- [x] A corner-anchored popover lands **18 px** from each viewport edge, not `0` — asserted exactly,
      not as an inequality
- [x] The clamp reads `document.documentElement.clientWidth`/`clientHeight` with a documented
      fallback; the fixture sets `clientWidth` 1425 against `innerWidth` 1440 so the two are
      distinguishable, and the box lands flush at 1407 rather than 1412
- [x] The gutter is one named constant used by every clamp in the method
- [x] A Node test asserts the 18 px inset at a corner anchor and fails when the floor returns to zero
      — probe `IV-P14`
- [x] Gates pass

**Tests:** Unit ✅ 2/2 — the corner inset and the no-document-element fallback.

**Edge cases:** ✅ an oversized box keeps the leading inset, stated and asserted; ✅ a document with
no element falls back to window dimensions rather than throwing.

**Architecture:** ✅

---

## Holistic audit

### Consistency across cards — ⚠️

The two link kinds are consistent between the layer, the overview and `SKILL.md`, and the contract
test binds the sentence to the code. Page identity goes through one helper used on both sides of
every comparison. The read-only mount is a recognised option rather than an inference.

One inconsistency is real and is `IV-02`: `templates/proto-comments.js` treats every read of
`anchor.page` as untrusted input and resolves before judging, while `templates/comments.html`'s
`groupKey` returns the stored value raw into a `localeCompare` sort. `templates/changelog.html`
defends against the same shape (`entry || {}`, defaulted fields). Two of the three new pages hold
the line the round is built on and one does not.

A second, smaller one is `IV-04`: `rp-main` is documented in the shell's own comment as canonical
markup and declared by no rule, so all three review pages carry a class the stylesheet does not
style, and the derived `[hidden]` sweep can never see it.

### Regressions — ✅

`cd design-prototype/tools && npm test` → **158/158**, 0 failures, up from the recorded 139 baseline.
`npm run lint` and `npm run format:check` clean. `npm run test:coverage` → receipt
`design-prototype/node-coverage-receipt/v1`, `status: passed`, 158 tests. Repository suite
**505/505**; `references/finding_guard.py` 93% against the 91% floor, `tools/*` 89% against 83%.
`ruff format --check` (105 files), `ruff check`, `mypy` (4 files), `shellcheck --severity=error`, and
`python3 tools/skill_payload_budget.py` all pass. `finding_guard.py check --root . --base HEAD` →
`ok (399 findings, 202 cards, 202 open); compared 369 of 369 artifacts`. No card an earlier committed
report marked `verified` is downgraded here — this is the first verification of this guide — so no
`IV-nn` row is owed on the downgrade rule; the five findings below are new defects, not regressions
against a prior outcome.

The working tree was clean before and after every mutation in this verification. Each of the
eighteen mutations applied (fifteen tabled probes plus three measurement-only reverts) was restored
and confirmed with a SHA-256 comparison against its pre-run snapshot.

### Missed aspects — ✅

All nineteen `OP-nn` rows from `docs/audits/operator-findings-20260806-0750.md` became cards,
including the two the source report itself deferred, and every card has an outcome row above. The
source report's own scope paragraph (`OP-18`/`OP-19` not repaired) was correctly overridden by the
operator's instruction, and both are implemented. Nothing in the source report is unaddressed.

### Implementation cleanliness — ✅

No debug code, no commented-out blocks, no bare TODOs in the changed files. Comments explain *why*
rather than restating *what*, and several encode the defect they prevent — which is what makes them
worth keeping. `design-prototype/SKILL.md` was updated in the same commit as the code it describes.
The context-budget fixture was re-measured once by the integrator, after all four `SKILL.md` edits,
exactly as the guide required of the one shared file no card owns; the recorded 50,742 B matches a
live re-measure byte-for-byte.

One disclosure gap, recorded as `IV-03`: the implementation report's probe section is headed
"Nineteen probes, nineteen matches" and covers eighteen cards. `IMPL-7` has no probe row.

### Quality metrics — ✅

Node ratchet passed; both repository coverage floors held above their thresholds. No mutation tooling
is configured, so no mutation score is available — unchanged from the implementation report's own
`N/A`.

### Security & performance of new code — ⚠️

The security posture of the round is good and is the round's strongest theme: `anchor.page` is
resolved before it is judged, `javascript:`, `data:`, `blob:`, protocol-relative, backslash-relative,
cross-origin and credentialed forms are all refused against every read-path consumer separately, and
the refusal falls back to a value derived from `location` rather than from the store, so it cannot be
steered. Untrusted text reaches the DOM through `textContent`, never `innerHTML`. The overview issues
no store write.

Two residual items, both carried as findings: the availability defect in `IV-02` (any allowlisted
reviewer can write one malformed `anchor.page` and every reviewer's overview renders nothing), and
the absent assertions in `IV-01` (the cross-origin navigation guarantee is correct in the tree and
unguarded at three of four call sites).

No unbounded loops, no N+1 shape, and the detail fetch keeps its existing concurrency limiter — the
hydration patch wraps it without touching it.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | ❌ crit. | IMPL-1 | `design-prototype/tools/test/comments/anchor-navigation.test.js` | `IMPL-1`'s third DoD bullet requires that no `replaceState`, `location.assign` or `needsRestore` path can be reached with the configured base, "asserted, not inspected". No assertion exists. Each of the three was pointed back at `shareLink()`/`shareBase()` and the full suite stayed 158/158 with 0 red, individually and all three together — so `OP-01`, the round's one critical finding, is reintroducible in full at three call sites without reddening anything. Only `deepLink`'s default base is guarded | Drive `openThread` on a layer configured with a cross-origin `prototypeUrl` — the card's own named integration scenario — and assert the origin of what reaches `location.assign` and `history.replaceState`, plus `needsRestore`'s verdict, so each of the three consumers reddens on its own |
| IV-02 | Robustness | ⚠️ med. | IMPL-8 | `design-prototype/templates/comments.html:125-127,242` | `groupKey` returns the stored `anchor.page` raw and `order.sort((a, b) => a.localeCompare(b))` then calls `localeCompare` on it. A truthy non-string page — a number, a boolean, an array, an object — throws `TypeError` and takes the whole render down: measured with two threads, one healthy, **0** cards rendered. `anchor.page` is untrusted store input everywhere else in this round, and `changelog.html` defends against exactly this shape. A second half: `groups[key]` coerces the key to a string while `order` holds the raw value, so a non-string page that stringifies onto an existing group is silently merged into it | Coerce the group key to a string once (`String(page)`) and use the coerced value in both `groups` and `order`; add a thread with a non-string page to the overview fixture so the sort has a subject that could fail |
| IV-03 | Missing guard | ⚠️ med. | IMPL-7 | `design-prototype/tools/test/review-pages/template-contract.test.js` | `IMPL-7`'s DoD requires `usecases.html` to cite `docs/usecases.md` rather than restate it. The citation is present and nothing asserts it: replacing that line with prose leaves 158/158 green. The card's Revert probe offered an explicit alternative — record that the half carries no guard and why — which was not taken either. `IMPL-7` is the only card of nineteen with no probe row, under a section headed "Nineteen probes, nineteen matches" | Add a contract assertion that `usecases.html` links `docs/usecases.md`, derived rather than literal where possible, and re-run the omitted probe |
| IV-04 | Contract drift | 💡 low | IMPL-6 | `design-prototype/templates/proto-review.css` | `rp-main` is used by `changelog.html`, `usecases.html` and `comments.html` and the shared shell declares no rule for it; it appears in the stylesheet only inside a comment showing the canonical markup. `IMPL-6`'s second DoD bullet requires the page to use only `.rp-*` classes the shell defines. No visual consequence today, because the class carries no styling — but the shell documents a class it does not define, and a class with no `display` declaration is invisible to the derived `[hidden]` sweep, so it can never become a subject | Either give `.rp-main` a rule in `proto-review.css` or drop the class from the three templates, and extend the derived contract sweep to fail when a template uses an `.rp-*` class the shell declares no rule for |
| IV-05 | Weak guard | 💡 low | IMPL-11 | `design-prototype/tools/test/comments/anchor-navigation.test.js:365` | `IMPL-11`'s second DoD bullet prescribes a test that drives a delivery through an overview-mounted layer "with a store that records every write" and asserts the count is 0. The shipped guard instead asserts that `renderDetached` and `positionPins` were not called. The property is true — verified here with a real recording store, 0 writes on an overview mount against 3 on a screen mount — but the proxy only covers writes issued from inside `renderThreads`; an orphan write added elsewhere would pass it. A recording store is constructible: `pagination.test.js:677` already builds one through `createFirebaseClient` with injected modules | Add the prescribed assertion using the `createFirebaseClient` seam with a `dbApi.updateDoc` that records, so the guard measures the write itself rather than the branch that issues it |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-01` | the reddened set when each in-page consumer is pointed back at the configured base | apply `location.assign(this.deepLink(thread).href)` → `…this.shareLink(thread).href)`, `history.replaceState(null, '', this.deepLink(thread).href)` → `…this.shareLink(thread).href)`, and `safePageName(anchor.page, this.pageBase())` → `safePageName(anchor.page, this.shareBase())` in `design-prototype/templates/proto-comments.js`, then run `cd design-prototype/tools && npm test` | 158 tests, 0 failures — unchanged from baseline for each payload alone and for all three together; the reddened set difference is empty in every case |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-02` | `.rp-card` nodes rendered by `templates/comments.html` when one delivered thread carries a truthy non-string `anchor.page` | run the page's inline script against the real layer in a document shim, deliver two threads — one `anchor.page: 'listing.html'`, one `anchor.page: 123` — through `layer.setThreads`, and count rendered `.rp-card` nodes | `TypeError: a.localeCompare is not a function`; **0** cards rendered, the healthy thread lost with it (same result for `true`, `{}`, and an array that does not stringify onto an existing group) |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-03` | the reddened set when `usecases.html` stops citing `docs/usecases.md` | replace `<a href="docs/usecases.md">docs/usecases.md</a> — this page cites it rather than duplicating it.` in `design-prototype/templates/usecases.html` with prose naming no path, then run `cd design-prototype/tools && npm test` | 158 tests, 0 failures — the reddened set difference is empty; no such test exists |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-04` | `.rp-*` classes used by `design-prototype/templates/*.html` for which `design-prototype/templates/proto-review.css` declares no rule | strip CSS comments and HTML comments, collect every `rp-*` token from `class="…"` attributes and from quoted class strings in each template, and subtract the set of `.rp-*` selectors the stylesheet declares | `rp-main` — used by `changelog.html`, `usecases.html` and `comments.html`, declared by no rule; it is the only such class, and `index.html` has none |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-05` | a test asserting a recorded orphan-**write** count of 0 on an overview mount | `grep -rn "setOrphaned\|updateDoc" design-prototype/tools/test/review-pages/ design-prototype/tools/test/comments/anchor-navigation.test.js` | no match — no test records a write; the shipped guard asserts `renderDetached`/`positionPins` were not called, and the write count itself is measured nowhere in the suite |

## Recommendation

⚠️ **Requires fixes** — 5 findings to address, one of them ❌ critical. Sixteen of nineteen cards are
verified and the round's substance is sound: every behavioural claim I could measure independently
held, including the three the launch brief flagged for scepticism (`IMPL-16`'s overview-and-deep-link
half, `IMPL-10`'s deviation, and `IMPL-18`'s rewritten sentence), and twelve of fifteen re-executed
probes reproduce exactly as recorded. The three that do not reproduce are `IMPL-1`'s, and they are
the finding: the round's critical fix is correct in the tree and unguarded at three of its four call
sites.

The ordering the implementation report discloses — seventeen cards implemented before the guide
existed — did not produce a chain that merely looks closed. Every DoD I re-measured against the tree
was met on its own terms, and where a card fell short it fell short for an ordinary reason (a missing
assertion, an undefined class, an unwritten probe) rather than because the guide was fitted to the
work. The two gaps the ordering *did* leave are of a piece with each other: `IMPL-1` and `IMPL-7`
are both cards where the artifact is right and the guard that would keep it right was never written,
which is exactly what a card written after its implementation is most likely to miss.

Run `/impl-guide docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md`
to generate fix cards from these findings.

## Suggested CLAUDE.md Updates

### Known Issues Updates

No entry to remove: none of this round's subjects is recorded there as a known issue. One addition
is warranted, under `## Gotchas`, because it generalises past this round:

- **A guard on the *builder* is not a guard on its *consumers*.** `IMPL-1` split one URL base into
  two and asserted the split at the builder — where the assertion reddens — while `location.assign`,
  `history.replaceState` and `needsRestore` each call the builder through a line no test reads.
  Measured: all three can be pointed back at the wrong base with the full 158-test suite green,
  individually and together. The existing gotcha "an untested half of a two-sided fix" names the two
  *directions* of a fix; this is the other axis — one direction, several call sites — and a probe per
  call site is what settles it.

### Pattern Clarifications

- `## Gotchas`, "text that ships with no guard at all": the escape hatch ("or the card records why it
  needs none") was available to `IMPL-7` and was not used, and the omission was invisible because the
  probe section reports a total ("nineteen probes") rather than a coverage set. A probe section that
  claims completeness should name the cards it covers, so an uncovered card is visible by absence.

### New Patterns to Document

- **Untrusted store input crosses into the page templates, not only the layer.** `proto-comments.js`
  resolves `anchor.page` before judging it; `comments.html` does not, and one malformed value erases
  the page. Where a page template reads a store field directly, it owes the same discipline as the
  layer — `changelog.html`'s `entry || {}` is the shape to copy.

## Suggested Memory Updates

None. Nothing personal or preference-shaped surfaced in this round that is not already recorded.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-impl-report-20260806-0910.md`
- Scope: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19}`, IV-01, IV-02, IV-03, IV-04, IV-05
- State: `partial`
- Evidence: `c731e3f` — `cd design-prototype/tools && npm test` 158/158, `npm run lint`, `npm run format:check`, `npm run test:coverage` (`status: passed`) all clean; repository suite 505/505 with both coverage floors held; `python3 references/finding_guard.py check --root . --base HEAD` ok; fifteen revert probes re-executed independently, twelve match and three mismatch (`IV-P20`, `IV-P21`, `IV-P22` — the `IV-01` finding), every working tree restored byte-for-byte
- Next: `/impl-guide docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md`
