# Operator findings — the comment-layer round carried into `design-prototype`, and what the carry created

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 07:50
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `design-prototype/` at HEAD `c8c8255` plus the uncommitted working tree

## Why this report exists

The review graph is derived **per repository** — `finding_guard.py` walks one `--root` and reads only
the Markdown tracked under it. Nineteen defects below were found by driving the comment layer against
a live backend in a *different* repository, and the fixes and three new page templates were carried
here by hand. Everything about that round therefore lives in the other repository's graph and nothing
in this one: this repository holds 46 reports and 320 guide artifacts, and against that corpus an
uncommitted 271-line change to `templates/proto-comments.js`, `templates/index.html` and `SKILL.md`
plus four new files reads as a change with no provenance. The next `/redo-code-review` would have
nothing to attach it to.

This report mints **this repository's own identities** for what was measured about *these* artifacts.

**Deliberately unresolved:** the same defect now has two identities in two graphs, and no tool joins
them. `finding_guard.py` derives one root at a time by design, and manufacturing a shared identity —
a cross-repository ref, a copied ID, a registry — is exactly the persisted state the lifecycle
contract refuses. Coherence rests on the cross-citations below and nowhere else.

## Source round, cited in full

Both artifacts are in a repository outside this root, so no ref below is a lifecycle ref — the
checker cannot resolve them and must not. They are citations.

- Findings: `/Users/mkoslacz/Workspaces/claude/litoralul_nop_designs/desktop-redesign/docs/audits/operator-findings-20260805-2235.md`
  (its `OP-01`…`OP-09`)
- Independent verification of the round that fixed them:
  `/Users/mkoslacz/Workspaces/claude/litoralul_nop_designs/desktop-redesign/docs/impl-guides/operator-findings-20260805-2235-impl-guide-20260805-2242-verify-report-20260806-0042.md`
  (its `IV-01`…`IV-14`)
- Prototype HEAD at measurement: `c85e402`, implementation uncommitted on top.

Mapping, so a reader can travel in either direction:

| This report | Source ref | Subject here |
|---|---|---|
| `OP-01` | source findings `#OP-01` | `templates/proto-comments.js` |
| `OP-02` | source findings `#OP-02` | `templates/proto-comments.js` |
| `OP-03` | source findings `#OP-03` | `templates/proto-comments.js` |
| `OP-04` | source findings `#OP-04` | `templates/proto-comments.js` |
| `OP-05` | source findings `#OP-05` | `templates/proto-comments.js` |
| `OP-06` | source findings `#OP-06`, `#OP-09` | `SKILL.md`, missing `templates/changelog.html` |
| `OP-07` | source findings `#OP-07`, `#OP-09` | `SKILL.md`, missing `templates/usecases.html` |
| `OP-08` | source findings `#OP-08`, `#OP-09` | `SKILL.md`, missing `templates/comments.html` |
| `OP-09` | verification `#IV-01` | `templates/comments.html`, `SKILL.md` PHASE 11 |
| `OP-10` | verification `#IV-02` | `templates/proto-comments.js` |
| `OP-11` | verification `#IV-03` | `templates/proto-comments.js`, `templates/comments.html` |
| `OP-12` | verification `#IV-04` | `templates/index.html` |
| `OP-13` | verification `#IV-07` | `templates/proto-review.css` |
| `OP-14` | verification `#IV-08` | `templates/comments.html` |
| `OP-15` | verification `#IV-09` | `templates/proto-comments.js` |
| `OP-16` | verification `#IV-10` | `templates/proto-comments.js` |
| `OP-17` | verification `#IV-11` | `templates/index.html` |
| `OP-18` | verification `#IV-05` | `templates/comments.html` |
| `OP-19` | verification `#IV-12` | `templates/proto-comments.js` |

Source rows with no row here, and why: `#IV-06` and `#IV-13` are defects of the prototype's own
`proto.js` and its generated Romanian copy, neither of which this skill ships; `#IV-14` names a
selector this skill's `templates/proto-review.css` already has right, and the source report says so.

`OP-01`…`OP-08` describe the state of these templates at HEAD `c8c8255`; the uncommitted working
tree already carries their repairs, which is the change this report gives provenance to.
`OP-09`…`OP-19` describe the working tree itself — defects the carry either brought along or created.

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ❌ crit. | `templates/proto-comments.js` | `linkBase()` returned `config.prototypeUrl` in preference to the current document URL, and every in-page consumer took it: `openThread` passed the result to `history.replaceState`, `needsRestore` compared against it, and the `needsRestore` branch handed it to `location.assign`. On any origin other than the configured one the write throws `SecurityError: … cannot be created in a document with origin …`, which aborts `openThread` mid-method, so the pin renders and then does nothing. Reproduced in the source round at `proto-comments.js:880` on `http://localhost:8080` with `prototypeUrl` pointing at the published site; the `location.assign` half walks a reviewer off their own copy onto that site, where the layer may not even be configured. At HEAD `c8c8255` this template had 3 `linkBase` occurrences and no separation between an in-page base and a shareable one. |
| OP-02 | ⚠️ med. | `templates/proto-comments.js` | `showError()` took a message and nothing else, and 8 call sites discarded the cause — `.catch(() => this.showError('This comment could not be opened.'))` among them. A rules rejection, an absent document and a cross-origin `SecurityError` all surfaced as one sentence, so `OP-01` could not be diagnosed until a call site was widened by hand. |
| OP-03 | ⚠️ med. | `templates/proto-comments.js` | `showError()` set `popover.hidden = false` and never positioned the popover, so it kept whatever coordinates the last opened thread left behind. Measured in the source round at `rect top=8941` — roughly 9 000 px below the fold on a 1512×812 viewport. The reviewer saw neither the thread nor the error explaining its absence, and there was no close control. |
| OP-04 | ⚠️ med. | `templates/proto-comments.js` | `renderThreads()` skipped a thread only when `elementFor(thread.anchor)` failed to resolve and never compared `anchor.page` against the page being viewed. Language siblings are separate files with identical structure, so a selector written on one resolves on the other. Measured in the source round: **1 pin rendered on `listing-c.html` for a thread anchored in `listing-c-en.html`**. |
| OP-05 | ⚠️ low | `templates/proto-comments.js` | `positionPopover()` clamped the *anchor point* to `innerWidth - 18` without subtracting the popover's own width (`min(350px, 100vw - 36px)`), so a comment anchored in the right-hand third of a 1440 px screen put most of the popover past the right edge. |
| OP-06 | ⚠️ med. | `SKILL.md`, `templates/` | The skill shipped no reviewer-facing changelog page and PHASE 12 described only the floating panel's sheet — 25 entries in a ~280 px column, no way to read the whole history, filter it, or follow an entry to the screens it changed. At HEAD `c8c8255` `templates/` held 9 files and no `changelog.html`. |
| OP-07 | ⚠️ med. | `SKILL.md`, `templates/` | Same shape for the use cases, and worse: ten scenarios, twelve state axes and twenty-nine documented options compressed into the same narrow sheet, with `docs/usecases.md` the only alternative — developer-facing Markdown, no styling, no state links, no captures. No `usecases.html` at HEAD. |
| OP-08 | ⚠️ med. | `SKILL.md`, `templates/` | Stakeholder comments had no overview at all. A thread was reachable only by finding its pin on the screen it was written on, so nobody could see how many threads are open, what they say, or which screens carry them — the question a workshop round opens with. No `comments.html` at HEAD, and PHASE 11 described only pins and the tray. |
| OP-09 | ❌ crit. | `templates/comments.html`, `SKILL.md` | The overview's row link is built with `layer.shareLink(thread)` (`templates/comments.html:132`), which resolves against `config.prototypeUrl`. A reviewer reading the overview on their own origin is therefore sent to the configured site by every row — the exact mirror of `OP-01`, reintroduced through the API created to contain it, at the one call site on the one page whose whole job is linking to other pages. Measured: on `https://proto.example.test/proto/comments.html` with a configured `prototypeUrl`, a thread anchored to `listing.html` links to `https://canonical.example.test/p/listing.html#c=t1` while `deepLink` gives `https://proto.example.test/proto/listing.html#c=t1`. `SKILL.md:512` writes the wrong half into the skill contract — "each with the layer's `shareLink` to its pin" — so the defect is documented as the design. |
| OP-10 | ⚠️ med. | `templates/proto-comments.js` | `loadThreads()` does `this.setThreads(await this.store.list())` (`:622`), which resolves the `setThreads` property **before** awaiting. A page that patches `setThreads` after `init()` resolves — which is exactly what `templates/comments.html`'s `wire()` does — is bypassed for the initial delivery. Measured with a store whose `list()` settles after the patch: **0** patched calls where 1 is expected, leaving the overview on "Loading comment threads…" with no cards. Production wins the race only by the backend's scheduling. |
| OP-11 | ⚠️ med. | `templates/proto-comments.js`, `templates/comments.html` | The read-only overview mounts the full layer and hides its UI in CSS, so `renderThreads()` still runs on a page that owns no anchors: every thread reaching `elementFor` fails, takes the detached branch, and issues `privateOrphanUpdate(…, true)` — a backend **write** from a page framed as read-only. The rules permit it, so this is not an authorisation hole; it is a page doing the opposite of what it says. There are 2 unguarded `privateOrphanUpdate(this.store, …)` call sites inside `renderThreads`, and 0 ways to mount the layer without pin rendering (`grep -c "overview\|renderPins" templates/proto-comments.js` → 0). |
| OP-12 | ⚠️ med. | `templates/index.html` | The review-pages section uses 13 `.rp-*` classes and the template's `<head>` links no stylesheet at all (`grep -c 'rel="stylesheet"' templates/index.html` → 0), while all three sibling page templates link `proto-review.css` on their line 20–24. A hub generated from this template renders three unstyled `div` stacks where the cards should be. |
| OP-13 | ⚠️ med. | `templates/proto-review.css` | `.rp-nav` (`:122`) and `.rp-toolbar` (`:155`) set `display: flex` at class specificity, which beats the UA sheet's `[hidden] { display: none }`. Both are toggled through `hidden` by the pages that use them, so both render while hidden: measured in the source round at 36.9 px of nav on the changelog page and 34.9 px of live filter chips on the signed-out comments page. `grep -c 'rp-nav\[hidden\]\|rp-toolbar\[hidden\]'` → 0. |
| OP-14 | ⚠️ med. | `templates/comments.html` | `hydrate()` swaps `history.replaceState` for a no-op and restores it in `.finally()` (`:254`, `:256`, `:263`). Two overlapping batches — an initial delivery and a subscription update — make the second capture the *stub* as `originalReplaceState`, so the restore installs the stub permanently and the browser loses its native method for the life of the page. Reproduced in the source round. `hydrating[thread.id]` is also set before the call and cleared nowhere on failure, so a thread whose detail fetch rejects is never retried. |
| OP-15 | ⚠️ low | `templates/proto-comments.js` | `belongsToThisPage()` resolves the anchor to a URL and then compares only `fileNameOf(url.pathname)` against `pageName()` (`:699`), so any two same-named files in different directories are one page. Measured: an anchor of `docs/listing.html` returns `true` on `/listing.html`. The shipped test covers only the non-colliding direction (`'flows/checkout.html'` → `false`), so the collision has no guard. |
| OP-16 | ⚠️ low | `templates/proto-comments.js` | A thread with no `anchor.page` returns `true` from `belongsToThisPage()` (`:695`), so it belongs to **every** page. Measured: the same page-less thread returns `true` on `/listing.html` and on `/checkout.html`. It therefore reaches `elementFor` everywhere, and its `orphaned` flag flaps `true`/`false` as the reviewer navigates — one backend write per navigation, and precisely the behaviour page-scoping was added to stop. |
| OP-17 | ⚠️ low | `templates/index.html` | The review-pages section tells the reader to run `node tools/serve.js` (`:123`). This skill ships no such file; the two sibling templates that face the same `file://` problem both say `npx serve .` / `python3 -m http.server`. A generated hub therefore publishes an instruction that cannot be followed. |
| OP-18 | ⚠️ low | `templates/comments.html` | `safeLink()` (`:130-136`) wraps the link build in `try`/`catch`, but the layer's link builders never throw — an unresolvable or hostile `anchor.page` falls back to `pageName()`, which **on this page is `comments.html`**. So the `catch → null` branch is dead code, the "No link could be built" sentence it guards can never render, and a thread with a broken anchor gets a live-looking link back to the overview itself. |
| OP-19 | ⚠️ low | `templates/proto-comments.js` | The rewritten `positionPopover()` clamps with `Math.max(0, …)` (`:892-893`) where the layer's chrome gutter is 18 px everywhere else, so a corner-anchored popover sits flush against the viewport edge; and it measures `global.innerWidth`, which includes a classic scrollbar, rather than `document.documentElement.clientWidth`. |

## Scope of the repair this session performs

`OP-01`…`OP-08` are already repaired in the working tree — that change is what this report gives
provenance to. `OP-09`…`OP-17` are repaired in this session.

`OP-18` and `OP-19` are recorded and **not repaired**. They were not in the operator's named scope,
and both are open in the source repository too, so repairing them only here would put the template
ahead of the prototype it must stay comparable with. They stay open, with evidence, for a round that
moves both.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-0750.md#OP-01` | the base an in-page link resolves against, with a `prototypeUrl` configured | `node -e` a `CommentLayer` on `https://proto.example.test/proto/index.html` with `prototypeUrl: 'https://canonical.example.test/p/index.html'`, read `layer.deepLink({anchor:{page:'m-index.html'},id:'t'}).href` | at `c8c8255`: `https://canonical.example.test/p/m-index.html#c=t` (cross-origin; `replaceState` refuses it) |
| `docs/audits/operator-findings-20260806-0750.md#OP-02` | `showError` call sites that forward the underlying error | `grep -c "showError('[^']*')" design-prototype/templates/proto-comments.js` (sites passing a message alone) | at `c8c8255`: `8` |
| `docs/audits/operator-findings-20260806-0750.md#OP-03` | the error popover is positioned on every show | `grep -A8 "showError(message)" design-prototype/templates/proto-comments.js \| grep -c "popover.style"` | at `c8c8255`: `0`; measured on the source prototype as `rect top=8941` |
| `docs/audits/operator-findings-20260806-0750.md#OP-04` | pins drawn for a thread anchored to a language sibling | `grep -c "belongsToThisPage" design-prototype/templates/proto-comments.js` | at `c8c8255`: `0`; measured on the source prototype as 1 pin on `listing-c.html` for a `listing-c-en.html` thread |
| `docs/audits/operator-findings-20260806-0750.md#OP-05` | the popover's own box is measured before it is clamped | `grep -c "getBoundingClientRect()" design-prototype/templates/proto-comments.js` inside `positionPopover` | at `c8c8255`: `1` (the anchor only; the popover is never measured) |
| `docs/audits/operator-findings-20260806-0750.md#OP-06` | the skill ships a reviewer-facing changelog page template | `git ls-tree --name-only c8c8255 -- design-prototype/templates/ \| grep -c changelog.html` | `0` |
| `docs/audits/operator-findings-20260806-0750.md#OP-07` | the skill ships a reviewer-facing use-case page template | `git ls-tree --name-only c8c8255 -- design-prototype/templates/ \| grep -c usecases.html` | `0` |
| `docs/audits/operator-findings-20260806-0750.md#OP-08` | the skill ships a comment-overview page template | `git ls-tree --name-only c8c8255 -- design-prototype/templates/ \| grep -c comments.html` | `0` |
| `docs/audits/operator-findings-20260806-0750.md#OP-09` | the origin an overview row link points at | build a layer on `https://proto.example.test/proto/comments.html` with `prototypeUrl: 'https://canonical.example.test/p/index.html'` and run the builder `templates/comments.html:132` names on a thread anchored to `listing.html` | `https://canonical.example.test/p/listing.html#c=t1` (`deepLink` gives `https://proto.example.test/proto/listing.html#c=t1`) |
| `docs/audits/operator-findings-20260806-0750.md#OP-10` | initial-delivery calls reaching a `setThreads` patched after `init()` | drive `loadThreads()` against a store whose `list()` settles after the patch; count patched calls | `0` (expected `1`) |
| `docs/audits/operator-findings-20260806-0750.md#OP-11` | ways to mount the layer without pin/tray rendering | `grep -c "overview\|renderPins" design-prototype/templates/proto-comments.js`, and `privateOrphanUpdate(this.store` call sites inside `renderThreads` | `0` suppression options; `2` unguarded write sites |
| `docs/audits/operator-findings-20260806-0750.md#OP-12` | stylesheets the hub template links | `grep -c 'rel="stylesheet"' design-prototype/templates/index.html` (against 13 `.rp-*` class uses) | `0` |
| `docs/audits/operator-findings-20260806-0750.md#OP-13` | a rule making `hidden` win over the flex containers | `grep -c 'rp-nav\[hidden\]\|rp-toolbar\[hidden\]' design-prototype/templates/proto-review.css` | `0`; measured on the source prototype as 36.9 px and 34.9 px of rendered height while hidden |
| `docs/audits/operator-findings-20260806-0750.md#OP-14` | `history.replaceState` after two overlapping hydrate batches | read `String(history.replaceState)` after the second delivery; also `grep -c "delete hydrating\[" design-prototype/templates/comments.html` | the stub, not the native function; `0` deletions |
| `docs/audits/operator-findings-20260806-0750.md#OP-15` | `belongsToThisPage('docs/listing.html')` while on `/listing.html` | build a layer with `location.pathname = '/listing.html'` and call it | `true` (should be `false`) |
| `docs/audits/operator-findings-20260806-0750.md#OP-16` | `belongsToThisPage({})` on two different pages | build a layer on `/listing.html` and one on `/checkout.html`; call each with a page-less thread | `true` on both |
| `docs/audits/operator-findings-20260806-0750.md#OP-17` | the serve command the hub template publishes | `grep -c "tools/serve.js" design-prototype/templates/index.html` | `1` (a file this skill does not ship) |
| `docs/audits/operator-findings-20260806-0750.md#OP-18` | whether the overview's "no link" fallback is reachable | `grep -c "return null" design-prototype/templates/comments.html` against a link builder that never throws | `1` branch, `0` inputs that reach it |
| `docs/audits/operator-findings-20260806-0750.md#OP-19` | the popover's inset at a corner anchor, and the width it clamps against | `grep -n "Math.max(0, Math.min(left\|global.innerWidth - box.width" design-prototype/templates/proto-comments.js` | `0` px gutter (18 px elsewhere) and `innerWidth`, which includes a classic scrollbar |

## Handoff
- Source: `operator request`; cited round `/Users/mkoslacz/Workspaces/claude/litoralul_nop_designs/desktop-redesign/docs/audits/operator-findings-20260805-2235.md` and its verification report of 2026-08-06 00:42
- Scope: `OP-01, OP-02, OP-03, OP-04, OP-05, OP-06, OP-07, OP-08, OP-09, OP-10, OP-11, OP-12, OP-13, OP-14, OP-15, OP-16, OP-17, OP-18, OP-19`
- State: `reviewed`
- Evidence: `uncommitted` — measured against HEAD `c8c8255` and the working tree; `OP-01`, `OP-09`, `OP-10`, `OP-15`, `OP-16` driven through the template in a `node:vm` harness, the rest by grep against the named lines; runtime figures for `OP-01`, `OP-03`, `OP-04`, `OP-13` are the source round's measurements, cited rather than re-run
- Next: `/impl-guide docs/audits/operator-findings-20260806-0750.md`
