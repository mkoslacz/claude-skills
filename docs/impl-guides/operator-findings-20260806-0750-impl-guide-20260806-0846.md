# Implementation guide — the comment layer and the three review pages, all nineteen refs

**Source:** `docs/audits/operator-findings-20260806-0750.md`
**Generated:** 2026-08-06 08:46
**Severity filter:** none — all 19 rows (`OP-01`…`OP-19`), including the two `💡 low` rows the
operator put in scope explicitly
**Toolkit version:** 6.0.1

## Scope and triage notes

Nineteen cards, one per finding, each bound to the exact `path#ID` ref it plans. No finding was
triaged into a proposed rejection: the operator named the whole table, and the two rows the source
report itself deferred (`OP-18`, `OP-19`) are in scope for this round by explicit instruction. That
instruction overrides the source report's own `## Scope of the repair this session performs`
paragraph, which is a record of what the report's own session did and never a scope for this guide.

### Read the DoDs as target state, not as a diff

The working tree is dirty and its state is **not** the state
`docs/audits/operator-findings-20260806-0750.md` describes. That report records values measured at
HEAD `c8c8255` and at a working tree that has since moved. So:

- **Every DoD below is a statement about the artifact when the card is done**, checkable by running
  its own measurement against the tree at that moment. None of them describes a change.
- **Do not assume a card's work has or has not already happened.** If a criterion already holds,
  the card's job is to *measure* that it holds by the DoD's own reading, and to add the missing
  guard — a card is not done because the code looks right, only because the criterion reads right
  **and** a test reddens when the behaviour is reverted.
- A criterion that already holds and already has a guard is a card that completes cheaply. That is a
  legitimate outcome and must be reported as implemented with the measurement, never as skipped.

### Every card carries its own guard, or records why it needs none

`CLAUDE.md`'s gotcha "text that ships with no guard at all" is the failure shape most of this round
is exposed to: eight of these cards change a **template** or a **`SKILL.md` sentence**, and neither
has a compiler. A card is done when reverting its change reddens a named test. Where a card
genuinely cannot carry one, it says so in the implementation report with the reason.

**Probe validation is Python-only.** `tools/probe_runner.py` resolves predicted test names only
under `tests/`, so every Node-side probe in this round is `refused` with `predicted-test-unknown`
and must be measured by hand: snapshot the file, apply the byte-exact payload, run the Node command,
record the **reddened set difference** against that command's own baseline, restore, and `cmp` the
restore. Say in the implementation report that the runner could not validate it. Do not fabricate a
Python test name to get a spec accepted, and never hand-roll a driver around `node --test`.

### Gates

From `design-prototype/tools`, for every card touching `design-prototype/`:

```bash
npm test          # 151 tests pass today; the count must not fall
npm run lint
npm run format:check
```

Two limitations to plan around rather than discover:

- **`npm run lint` and `npm run format:check` do not reach `design-prototype/templates/`.** Their
  globs are rooted at `design-prototype/tools` (`"*.js" "quality/*.js" "test/**/*.js"`), so
  `templates/proto-comments.js` is outside both. That is an open finding of its own
  (`docs/audits/code-review-report-v12.md#CR-14`, persisting) and is **not** in this round's scope —
  but it means a green lint run proves nothing about the template files. The tests are the only gate
  that reads them.
- Cards touching `design-prototype/SKILL.md` or `tests/` additionally owe the repository-wide gates
  in `CLAUDE.md` `## Quality gates`. Two of them bite here: the phase-scoped contract suites
  `tests/test_design_prototype_scaffold_contract.py` and
  `tests/test_design_prototype_stakeholder_loop.py` pin material inside named `## PHASE` sections,
  and `tests/test_skill_behaviour.py` measures the `design` context-budget family.

### The `design` context budget is a hard constraint on four of these cards

`tests/fixtures/skill-behaviour/context-budget.json` records the `design` family with a
`ceiling_bytes` of **51,000 B**; `design-prototype/SKILL.md` is essentially all of it. Four cards add
text to that file — `IMPL-6`, `IMPL-7`, `IMPL-8`, `IMPL-9` — and each states its byte delta and how
it is paid for. Read the LIVE headroom before writing a word, never a figure quoted from any
document including this one:

```bash
python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['design'];print(b['ceiling_bytes']-invocation_bytes('design-prototype'))"
```

The fixture's `on_failure` ranks **moving detail off the mandatory path** ahead of **recording a new
ceiling**. Ask which of the two you have: prose that can shrink without losing a rule takes the trim;
text that *is* the capability the card exists to add may argue for a re-floor, in the card's own
report, with the arithmetic. `design-prototype/SKILL.md` names no on-demand reference for its phase
material, so "move it to `references/`" is usually unavailable here — which makes the trim-elsewhere
route the realistic one.

`tests/fixtures/skill-behaviour/context-budget.json` is a **shared file and belongs to the
integrator**, not to any card: `test_the_recorded_family_maximum_matches_a_live_remeasure` compares
the recorded figure byte-exactly against a live re-measure, so it can only be settled once, after
every SKILL.md edit of the round has landed. Agents leave it alone and report their own delta.

`tools/skill_payload_budget.py` is unaffected in kind: `design-prototype` holds a
`TARGET_EXEMPTIONS` entry, so the file is `exempt-over-target` and the tool fails only if it ever
drops back **under** the 30,000 B target. The 50,000 B hard cap has no waiver and is nowhere near.

### Subject-recurrence counts (Step 1.6)

**`design-prototype/templates/proto-comments.js`, URL construction — 1 prior delivery cycle, closed
`verified`. Below the gate; recorded, not escalated.**

| Cycle | What it changed | What it emitted afterwards |
|---|---|---|
| 1 | `docs/audits/code-review-report-v11.md#CR-68` → `…-20260805-0805.md#IMPL-6`: added `httpUrl` / `navigableUrl` / `safePageName` so a hostile stored `anchor.page` cannot reach `location.assign` | `verified` on 2026-08-05 (24 independent payloads); no fresh finding about the subject |

`OP-01` is a **different** defect on the same lines: cycle 1 asked *what may this reference resolve
to*, `OP-01` asks *which base does it resolve against*. One cycle, verified, no recurrence — the
Step 1.6 gate (three cycles, or two each emitting a fresh finding) does not fire, and no operator
decision is owed.

Every other subject in this round is a **first** cycle in this repository's graph:
`templates/comments.html`, `templates/changelog.html`, `templates/usecases.html` and
`templates/proto-review.css` do not exist at HEAD `c8c8255` and are named by no earlier report;
`templates/index.html` appears in no `## Findings` row before `OP-12` / `OP-17`.

The **source** round in the other repository is cited in full by the report itself and is not part of
this count: `finding_guard.py` derives one root at a time, those refs are citations rather than
lifecycle refs, and nothing here resolves them.

---

### IMPL-1: Split the in-page link base from the shareable one

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — comment-layer foundations
**Reasoning tier:** high

#### Context

One base served both jobs. In-page navigation — `history.replaceState`, `location.assign`, and the
`needsRestore` comparison that chooses between them — and a link a reviewer hands to somebody else
are not the same thing, and `config.prototypeUrl` belongs only to the second. On any origin other
than the configured one, `replaceState` throws `SecurityError` and **aborts its caller mid-method**,
so the pin renders and then does nothing; the `location.assign` half walks the reviewer off their own
copy onto a site where the layer may not even be configured. This card creates the distinction the
rest of the round depends on.

#### What to do

1. In `design-prototype/templates/proto-comments.js`, give `CommentLayer` two named bases: one
   derived from the document the reviewer is actually on, and one derived from
   `config.prototypeUrl` with the first as its fallback. Both go through the existing `httpUrl`
   guard, so a malformed configured URL degrades to the page base rather than throwing.
2. Route **every in-page consumer** at the in-page base: `openThread`'s `replaceState`, its
   `location.assign` branch, `needsRestore`, and the deep-link builder's default.
3. Keep exactly one caller of the shareable base — the builder whose result is meant to be pasted
   elsewhere. It must never reach `history` or `location`.
4. Make the deep-link builder take the base as a parameter so the two callers cannot drift.

Follow the existing `httpUrl` / `navigableUrl` / `safePageName` helpers rather than adding new URL
parsing; they already carry the scheme and origin rules a previous cycle verified.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] A layer built on `https://proto.example.test/proto/index.html` with
      `prototypeUrl: 'https://canonical.example.test/p/index.html'` returns an href on
      **`https://proto.example.test`** from the in-page builder for a thread anchored to
      `m-index.html` — the `OP-01` expected-effect reading, whose value at `c8c8255` was the
      `canonical.example.test` href
- [ ] The shareable builder on the same layer returns the `canonical.example.test` href, so the two
      are demonstrably different functions and not one renamed
- [ ] No `replaceState`, `location.assign` or `needsRestore` path can be reached with the configured
      base — asserted, not inspected
- [ ] A Node test fails when either half is pointed back at the other base
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- `prototypeUrl` absent, empty, or not http(s) → the shareable base falls back to the page base and
  nothing throws.
- A document whose `location.href` itself is exotic (`about:`, sandboxed) → the page base still
  resolves through `httpUrl`'s fallback path rather than throwing at construction.

#### Test scenarios

- **Unit:** the two builders on one layer, one thread, two different origins out.
- **Integration:** `openThread` on a cross-origin-configured layer opens the thread and writes
  history without throwing.

#### Revert probe

Point the in-page builder back at the configured base; predict the reddened Node test names and
measure the set difference by hand.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-8, IMPL-9, IMPL-11, IMPL-4

---

### IMPL-2: Carry the cause through `showError`

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — layer error surface and delivery ordering
**Reasoning tier:** economy

#### Context

`showError` took a message and nothing else, and every call site discarded the cause — a rules
rejection, an absent document and a cross-origin `SecurityError` all reached the reviewer as one
sentence. `OP-01` could not be diagnosed until a call site was widened by hand. The reviewer still
gets a sentence; the console gets the object.

#### What to do

1. Give `showError` a second parameter for the underlying error and log it to the console with a
   stable prefix, including any `code` the backend attached.
2. Update **every** call site in `design-prototype/templates/proto-comments.js` to forward what it
   caught — including the `.catch(() => …)` forms, which must become `.catch(error => …)`.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] `grep -c "showError('[^']*')" design-prototype/templates/proto-comments.js` — call sites
      passing a message and nothing else — returns **0**; the `OP-01` expected-effect value at
      `c8c8255` was `8`
- [ ] A Node test drives one failing path and asserts the console received the original error object,
      not a string built from it
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A call site with no cause to forward (a validation message the layer raised itself) passes nothing
  and must not log `undefined` as if it were a cause.
- A console without `error` (the test harness's minimal stub) must not throw.

#### Test scenarios

- **Unit:** a rejected store call surfaces its `code` in the console line and its sentence in the
  popover.

#### Revert probe

Drop the second parameter from one call site; predict the reddened test.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Position the error popover and give it a way out

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — layer error surface and delivery ordering
**Reasoning tier:** economy

#### Context

`showError` unhid the popover and never positioned it, so it kept whatever coordinates the last
opened thread left behind — measured on the source prototype at `rect top=8941`, roughly 9 000 px
below the fold on an 812 px-tall viewport. The reviewer saw neither the thread nor the error
explaining its absence, and there was no close control.

#### What to do

1. Make `showError` set the popover's own coordinates on **every** show — centred, like the
   new-comment composer — rather than inheriting them.
2. Render a close control in the error, with an accessible label.
3. Clear whatever thread was active, so the scroll/resize repositioner cannot drag the error popover
   back onto that thread's anchor.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] Every return path through `showError` has written the popover's own `style` coordinates —
      the `OP-03` expected-effect reading (`grep -A8` from the `showError` signature for
      `popover.style`), whose value at `c8c8255` was `0`. Read the grep against the **current**
      signature: `IMPL-2` adds a second parameter, so the anchor text moves; that is a reading
      adjustment, not a moved goalpost
- [ ] The error popover carries a close control that hides it
- [ ] After an error, a scroll/resize reposition does not move the popover onto a thread anchor
- [ ] A Node test asserts the coordinates are written even when a thread was opened first
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- An error raised before any thread was ever opened — the popover still lands centred.
- Two errors in a row — the second replaces the first rather than stacking controls.

#### Test scenarios

- **Unit:** open a thread (which positions the popover), then raise an error; assert the coordinates
  changed and the active thread is cleared.

#### Revert probe

Remove the coordinate writes from `showError`; predict the reddened test.

#### Dependencies

- Blocked by: none (coordinate with `IMPL-2` inside the same workstream — both edit `showError`)
- Blocks: nothing

---

### IMPL-4: A pin belongs to the page its comment was written on

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — page identity and popover geometry
**Reasoning tier:** standard

#### Context

Thread rendering skipped a thread only when its anchor failed to resolve, and never compared the
anchor's page against the page being viewed. Language siblings are separate files with identical
structure, so a selector written on one resolves on the other — measured on the source prototype as
one pin drawn on `listing-c.html` for a thread anchored in `listing-c-en.html`.

The subtle half is what a foreign thread must render as: **nothing**, and emphatically not
*detached*. Detached asserts that the anchor broke, which this page cannot establish about another
page's markup, and asserting it writes a false orphan marker to the store on every load.

#### What to do

1. Add a page-ownership predicate to `CommentLayer` and filter the render list through it before any
   anchor lookup happens.
2. Resolve `anchor.page` before judging it — it is store input — through the existing
   `navigableUrl` guard against the in-page base from `IMPL-1`.
3. A thread belonging to another page produces no pin, no detached-tray entry, and no store write.
4. Say the rule once in `design-prototype/SKILL.md` PHASE 11 only if it is not already stated there;
   if you add bytes, this card owes the `## Handoff` note the budget section above requires.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] The predicate exists and is used: the `OP-04` expected-effect reading
      (`grep -c "belongsToThisPage" design-prototype/templates/proto-comments.js`, or the name you
      chose) returns **≥ 2** — a definition and at least one use — against `0` at `c8c8255`
- [ ] A thread anchored to a language sibling draws **no** pin on the page being viewed
- [ ] The same thread produces **no** detached-tray entry and **no** orphan write
- [ ] A Node test covers both directions: the foreign thread is invisible, a native thread still pins
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A directory URL (`/proto/`) and the index file it serves are the **same** page.
- An anchor page that resolves to nothing navigable is nobody's pin — it must not fall back to
  "the page being viewed", which would re-create the bug.

#### Test scenarios

- **Unit:** the predicate against a sibling, the same file, a directory form, and a refused value.
- **Integration:** a render pass with one native and one foreign thread — one pin, zero writes.

#### Revert probe

Remove the filter from the render pass; predict the reddened tests.

#### Dependencies

- Blocked by: IMPL-1 (the in-page base the predicate resolves against)
- Blocks: IMPL-15, IMPL-16

---

### IMPL-5: Clamp the popover's own box, not the anchor point

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-05`
**Severity/Priority:** 💡 low
**Workstream:** B — page identity and popover geometry
**Reasoning tier:** standard

#### Context

`positionPopover` clamped the *anchor point* to the viewport width minus a small inset, without
subtracting the popover's own width (`min(350px, 100vw - 36px)`). An 18 px inset on a point says
nothing about the ~320×400 box hung off it, so a comment anchored in the right-hand third of a
1440 px screen put most of the popover past the right edge.

#### What to do

1. Position the popover, then **measure it**, then correct the position — a box has no layout to
   measure until it has one.
2. When the side the box normally opens towards has run out, open it towards the other side rather
   than sliding it over its own pin.
3. Drop any transform that would move the measured result back out of the viewport; the offset
   belongs in the coordinates.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] Inside `positionPopover`, both the anchor **and** the popover are measured: the `OP-05`
      expected-effect reading (`getBoundingClientRect()` occurrences inside that method) returns
      **2**, against `1` at `c8c8255`
- [ ] A thread anchored near the right edge of a 1440 px viewport places the whole box inside it
- [ ] The same for the bottom edge
- [ ] A Node test asserts the resulting left/top against a stubbed box size, so the flip is measured
      rather than reasoned about
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A box taller or wider than the viewport has no good side — it must land inside the viewport rather
  than off the opposite edge.
- A thread whose anchor element no longer resolves keeps the existing centred fallback.

#### Test scenarios

- **Unit:** anchors at each of the four extremes, with a stubbed popover box, asserting the box stays
  inside the viewport.

#### Revert probe

Remove the popover measurement and clamp the anchor point again; predict the reddened tests.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-19

---

### IMPL-6: Ship a reviewer-facing changelog page

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — the changelog and use-case review pages
**Reasoning tier:** standard

#### Context

The skill shipped no changelog page. The floating panel's sheet is a preview — 25 entries in a
~280 px column — with no way to read the whole history, filter it, or follow an entry to the screens
it changed. A workshop round needs the page, not the sheet.

#### What to do

1. Add `design-prototype/templates/changelog.html` over the shared `proto-review.css` shell: the
   same back-link, nav strip and look as the other two review pages, so hub and pages read as one
   family.
2. It reads the sibling `changelog.json` the existing generator writes. `file://` forbids that
   fetch, so the page must **say so before it fetches** — reuse the boot-line `data-origin="file"`
   stamp and the `.rp-file-note` / `.rp-needs-url` classes the shell already defines rather than
   inventing a second mechanism.
3. Entries newest first, grouped by round, with the whole body — not just the subject — touched
   screens as links, and the commit linking out.
4. Describe the page in `design-prototype/SKILL.md` where the review pages are already described
   (PHASE 7's review-pages block and the scaffold inventory), not in a new section.

#### Scope

- Files: `design-prototype/templates/changelog.html` (new),
  `design-prototype/templates/proto-review.css`, `design-prototype/SKILL.md`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`
- Dependencies: none

#### Definition of Done

- [ ] `git ls-files design-prototype/templates/ | grep -c changelog.html` returns **1** — the `OP-06`
      expected-effect reading, whose value at `c8c8255` was `0`
- [ ] The page links the shared stylesheet and uses only `.rp-*` classes the shell defines
- [ ] Opened over `file://` it shows the "use the published URL" note instead of sitting empty
- [ ] A Node contract test fails if a template using the shared classes stops linking the shared
      stylesheet
- [ ] `design-prototype/SKILL.md` names the page and its data source; the card's report states the
      **byte delta** on that file and how it is paid for (a trim elsewhere in the file, or an argued
      re-floor with the arithmetic) — see the budget section above
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass, and the
      `design-prototype` phase-contract suites under `tests/` still pass

#### Edge cases

- `changelog.json` absent — the page says the prototype generates no changelog rather than erroring;
  a page is present only together with its data source, and an absent opt-in is not a gap.
- A malformed entry must not blank the whole page.

#### Test scenarios

- **Unit:** the template-contract assertions (stylesheet link, no command this skill does not ship).
- **Integration:** none — the page is static markup plus a fetch the tests do not drive.

#### Revert probe

Delete the stylesheet link from the new page; predict the reddened contract test.

#### Dependencies

- Blocked by: IMPL-8 (the shared `proto-review.css` shell the page is built on)
- Blocks: IMPL-12, IMPL-13 (they read the shell this card also writes into)

---

### IMPL-7: Ship a reviewer-facing use-case page

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-07`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — the changelog and use-case review pages
**Reasoning tier:** standard

#### Context

Same shape as `IMPL-6`, and worse: ten scenarios, twelve state axes and twenty-nine documented
options compressed into the same narrow panel sheet, with `docs/usecases.md` — developer-facing
Markdown, no styling, no state links, no captures — as the only alternative.

#### What to do

1. Add `design-prototype/templates/usecases.html` over the same shared shell, reading the
   `usecases.built.json` payload the existing generator writes.
2. Each declared case with its story, rules, resolved state, per-screen deep links and its capture,
   then the complete state reference.
3. It **cites** `docs/usecases.md` rather than restating it — two documents that repeat each other
   diverge by the second round, and only one of them is generated.
4. Describe it in `design-prototype/SKILL.md` PHASE 12, beside the generator that produces its data.

#### Scope

- Files: `design-prototype/templates/usecases.html` (new),
  `design-prototype/templates/proto-review.css`, `design-prototype/SKILL.md`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`

#### Definition of Done

- [ ] `git ls-files design-prototype/templates/ | grep -c usecases.html` returns **1** — the `OP-07`
      expected-effect reading, whose value at `c8c8255` was `0`
- [ ] The page links the shared stylesheet and carries the same `file://` note mechanism
- [ ] It links to `docs/usecases.md` rather than duplicating its content
- [ ] A Node contract assertion covers the page the same way it covers its siblings
- [ ] `design-prototype/SKILL.md` names the page and its payload; the card's report states the byte
      delta and how it is paid for
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass, and the
      `design-prototype` phase-contract suites under `tests/` still pass

#### Edge cases

- Use cases are opt-in: without `usecases.json` there is no payload, and the page must say that
  rather than render an empty scaffold.
- A state option documented but used by no case is already a generator error — the page does not
  need to re-validate it.

#### Test scenarios

- **Unit:** the template-contract assertions.

#### Revert probe

Remove the `docs/usecases.md` citation; predict the reddened assertion, or record that this half
carries no guard and why.

#### Dependencies

- Blocked by: IMPL-8 (the shared shell)
- Blocks: IMPL-12, IMPL-13

---

### IMPL-8: Ship the comment-overview page

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-08`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — comment-layer foundations
**Reasoning tier:** high

#### Context

Stakeholder comments had no overview at all. A thread was reachable only by finding its pin on the
screen it was written on, so nobody could see how many threads are open, what they say, or which
screens carry them — the question a workshop round opens with. This card also establishes the shared
`proto-review.css` shell the other two review pages sit on, which is why it is here rather than in
the cheaper round: no finding mints that stylesheet separately, and three pages depend on it.

#### What to do

1. Add `design-prototype/templates/comments.html`: every thread in one place, grouped by page,
   filterable open/resolved, with a count, each row linking to its pin.
2. It goes through the **same** `protoComments.init()` entry point, the same configuration and the
   same store. Never a second backend client — two clients mean two auth states and the reviewer
   gets to watch them disagree.
3. Handle the states the page can actually be in: unconfigured layer, signed out, error, loading,
   empty.
4. Add the shared `design-prototype/templates/proto-review.css` shell the three review pages share —
   back-link, nav strip, cards, chips, the `file://` note classes — scoped so that the hub's own
   styles are untouched by it.
5. Describe the page in `design-prototype/SKILL.md` PHASE 11 as its own subsection.

#### Scope

- Files: `design-prototype/templates/comments.html` (new),
  `design-prototype/templates/proto-review.css` (new), `design-prototype/SKILL.md`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`

#### Definition of Done

- [ ] `git ls-files design-prototype/templates/ | grep -c comments.html` returns **1** — the `OP-08`
      expected-effect reading, whose value at `c8c8255` was `0`
- [ ] The page instantiates the comment layer exactly once; a test asserts no second client is
      constructed
- [ ] Signed-out, unconfigured, loading, empty and error states each render their own message
- [ ] Threads are grouped by the page their anchor names, with a count of open vs resolved
- [ ] A Node test drives the page's wiring against a stub layer, not against a live backend
- [ ] `design-prototype/SKILL.md` PHASE 11 describes the page; the card's report states the byte
      delta and how it is paid for
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass, and the
      `design-prototype` phase-contract suites under `tests/` still pass

#### Edge cases

- A thread stored with no page, or one whose page no longer resolves, is grouped apart rather than
  guessed onto whatever page the overview happens to be — the overview owns no anchors at all.
- Opened over `file://` the page says so and never reaches the layer.

#### Test scenarios

- **Unit:** grouping, counting, and the filter chips against a fixed thread list.
- **Integration:** the page's wiring against a stub layer through the real init contract.

#### Revert probe

Delete the page; predict the reddened contract and overview tests.

#### Dependencies

- Blocked by: IMPL-1 (the in-page base its rows resolve against)
- Blocks: IMPL-6, IMPL-7, IMPL-9, IMPL-11, IMPL-14, IMPL-18

---

### IMPL-9: The overview's rows link to the origin the reviewer is on

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-09`
**Severity/Priority:** ❌ critical
**Workstream:** A — comment-layer foundations
**Reasoning tier:** high

#### Context

The overview's row link was built with the **shareable** builder, which resolves against
`config.prototypeUrl`. A reviewer reading the overview on their own origin is therefore sent to the
configured site by every row — the exact mirror of `OP-01`, reintroduced through the API created to
contain it, at the one call site on the one page whose whole job is linking to other pages. Worse,
`design-prototype/SKILL.md` wrote the wrong half into the skill contract ("each with the layer's
`shareLink` to its pin"), so the defect was documented as the design.

#### What to do

1. Build every overview row link with the **in-page** builder from `IMPL-1`. A row is clicked, not
   pasted.
2. Fix the `SKILL.md` sentence so the contract states the rule rather than the defect: in-page
   consumers — `replaceState`, `location.assign`, the restore comparison, and **any `<a href>` a
   reviewer clicks, including every overview row** — take the page base; the shareable builder is
   for a link pasted somewhere else and nothing more.
3. Add a contract assertion that reads both the template and `SKILL.md`, so the sentence and the
   code cannot drift apart again.

#### Scope

- Files: `design-prototype/templates/comments.html`, `design-prototype/SKILL.md`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`

#### Definition of Done

- [ ] On `https://proto.example.test/proto/comments.html` with
      `prototypeUrl: 'https://canonical.example.test/p/index.html'`, a thread anchored to
      `listing.html` produces a row href of `https://proto.example.test/proto/listing.html#c=t1` —
      the `OP-09` expected-effect reading, whose value at emission was the `canonical.example.test`
      href
- [ ] The shareable builder has **no** call site inside `design-prototype/templates/comments.html`
- [ ] `design-prototype/SKILL.md` states the in-page rule for clicked links; a test fails if the
      sentence names the shareable builder for a row
- [ ] A Node test drives the row build on a proto origin with a configured `prototypeUrl` and fails
      when the builder is swapped back
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass, and the
      `design-prototype` phase-contract suites under `tests/` still pass
- [ ] The card's report states the `SKILL.md` byte delta and how it is paid for

#### Edge cases

- No `prototypeUrl` configured at all — the two builders coincide, and the test must therefore
  configure one, or it proves nothing.
- A thread anchored to the overview page itself still links somewhere sensible.

#### Test scenarios

- **Unit:** row href on a configured layer, against both builders, asserting they differ and the row
  took the page one.

#### Revert probe

Swap the row builder back to the shareable one; predict the reddened test. Separately revert the
`SKILL.md` sentence; predict the reddened contract assertion.

#### Dependencies

- Blocked by: IMPL-1, IMPL-8
- Blocks: nothing

---

### IMPL-10: Resolve the delivery target after the await, not before

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-10`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — layer error surface and delivery ordering
**Reasoning tier:** economy

#### Context

`loadThreads` did `this.setThreads(await this.store.list())`, which resolves the `setThreads`
property **before** awaiting. A page that replaces `setThreads` after `init()` resolves — which is
exactly what the overview page does to learn about deliveries — is bypassed for the initial delivery.
Measured with a store whose `list()` settles after the patch: **0** patched calls where 1 is
expected, leaving the overview on "Loading comment threads…" with no cards. Production won that race
only by the backend's scheduling.

#### What to do

1. Split the expression into two statements — await the store, then dispatch — so the method is
   resolved at call time.
2. Sweep the file for the same shape anywhere else a replaceable method is invoked on an awaited
   value.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] Driving the initial load against a store whose `list()` settles **after** the patch, the
      patched `setThreads` receives **1** call — the `OP-10` expected-effect reading, whose value at
      emission was `0`
- [ ] A Node test encodes exactly that ordering; a test that patches before `init()` resolves does
      not count, because it passes either way
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A store whose `list()` rejects still routes to the error path unchanged.
- The subscription callback path must keep working; it was never the racing half.

#### Test scenarios

- **Unit:** deferred-settling store, patch applied after `init()` resolves, assert the patched
  function saw the initial delivery.

#### Revert probe

Restore the single-expression form; predict the reddened test.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-11: A read-only mount that does not render pins

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-11`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — comment-layer foundations
**Reasoning tier:** high

#### Context

The overview mounts the full layer and hides its UI in CSS, so the render pass still runs on a page
that owns no anchors: every thread fails to resolve, takes the detached branch, and issues an orphan
**write** — a backend write from a page framed as read-only. The rules permit it, so this is not an
authorisation hole; it is a page doing the opposite of what it says. Hiding a pin does not stop the
write that failing to place it issues; only not rendering it does.

#### What to do

1. Give the layer a mount option that suppresses pin and tray rendering entirely, set from the page
   that owns no anchors.
2. The render pass returns before any anchor lookup when that option is set, so no orphan write can
   be reached from an overview mount.
3. Pass the option from `design-prototype/templates/comments.html`, and keep the CSS that hides the
   layer's chrome — it addresses a different problem (chrome visible on a page that has no use for
   it) and is not a substitute for the option.
4. Say in `design-prototype/SKILL.md` PHASE 11 that hiding the pins in CSS is not the same thing, so
   the next author does not "simplify" the option away.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/templates/comments.html`, `design-prototype/SKILL.md`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`

#### Definition of Done

- [ ] A way to mount the layer without pin/tray rendering exists — the `OP-11` expected-effect
      reading (`grep -c "overview\|renderPins" design-prototype/templates/proto-comments.js`)
      returns **≥ 1**, against `0` at emission
- [ ] **Zero** orphan store writes are reachable from an overview mount: a Node test drives a full
      delivery through an overview-mounted layer with a store that records every write, and asserts
      the recorded write count is 0
- [ ] The option is passed by the overview page, not inferred from the URL or the document
- [ ] Reverting the early return reddens that test
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A normal screen mount is unaffected — its orphan writes are the mechanism the detached tray needs.
- The overview still reads `threads` directly; suppressing rendering must not suppress delivery.

#### Test scenarios

- **Unit:** overview-mounted layer + recording store + threads whose anchors resolve nowhere →
  0 writes, and the same threads on a normal mount → the writes still happen.

#### Revert probe

Remove the early return from the render pass; predict the reddened test.

#### Dependencies

- Blocked by: IMPL-1, IMPL-8
- Blocks: IMPL-14

---

### IMPL-12: The hub template links the stylesheet its markup needs

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — the hub template and the shared review stylesheet
**Reasoning tier:** economy

#### Context

The hub's review-pages section uses 13 `.rp-*` classes and the template's `<head>` linked no
stylesheet at all, while all three sibling page templates link the shared sheet. A hub generated from
this template renders three unstyled `div` stacks where the cards should be.

#### What to do

1. Link `proto-review.css` from `design-prototype/templates/index.html`, after the hub's own inline
   block, and say in a comment why the order matters — where the two overlap, the shared sheet wins,
   and the hub's own card styles must stay untouched by it.
2. Extend the existing template-contract assertion so **any** template using the shared classes is
   swept, not a hand-listed set — a sweep listing only already-clean files has no subject that can
   fail.

#### Scope

- Files: `design-prototype/templates/index.html`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`

#### Definition of Done

- [ ] `grep -c 'rel="stylesheet"' design-prototype/templates/index.html` returns **≥ 1** — the
      `OP-12` expected-effect reading, whose value at `c8c8255` was `0`
- [ ] The contract test derives its subject set from the templates on disk that use `.rp-*` classes,
      and fails when any of them stops linking the sheet
- [ ] Removing the link from `index.html` reddens that test
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A template that uses no `.rp-*` class is not required to link the sheet and must not be swept in.

#### Test scenarios

- **Unit:** the derived sweep over `design-prototype/templates/*.html`.

#### Revert probe

Delete the `<link>` from the hub template; predict the reddened test.

#### Dependencies

- Blocked by: IMPL-8 (the shared stylesheet the link points at)
- Blocks: nothing

---

### IMPL-13: `hidden` must beat the flex containers

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-13`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — the hub template and the shared review stylesheet
**Reasoning tier:** economy

#### Context

`.rp-nav` and `.rp-toolbar` set `display: flex` at class specificity, which beats the UA sheet's
`[hidden] { display: none }`. Both are toggled through the `hidden` attribute by the pages that use
them, so both render while hidden — measured on the source prototype at 36.9 px of nav on the
changelog page and 34.9 px of live filter chips on the signed-out comments page.

#### What to do

1. Add attribute-qualified rules in `design-prototype/templates/proto-review.css` so a hidden
   container is not displayed, and say in a comment why the rule exists.
2. Make the guard a **rule about the class of defect**, not about these two selectors: derive the set
   of classes the pages toggle through `hidden` and assert each one has a rule that wins.

#### Scope

- Files: `design-prototype/templates/proto-review.css`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`

#### Definition of Done

- [ ] `grep -c 'rp-nav\[hidden\]\|rp-toolbar\[hidden\]' design-prototype/templates/proto-review.css`
      returns **≥ 1** — the `OP-13` expected-effect reading, whose value at emission was `0`
- [ ] Every class the review-page templates toggle through `hidden` **and** style with a `display`
      rule at class specificity has a matching `[hidden]` rule; the test derives that set from the
      files rather than listing it
- [ ] Deleting either `[hidden]` rule reddens the test
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A class styled with `display` but never toggled through `hidden` is not swept in.
- `!important` is not the fix here; attribute specificity is enough and stays overridable.

#### Test scenarios

- **Unit:** the derived sweep over the templates and the stylesheet.

#### Revert probe

Delete the `[hidden]` rules; predict the reddened test.

#### Dependencies

- Blocked by: IMPL-8 (the stylesheet), IMPL-6 and IMPL-7 (the pages whose toggles the sweep derives
  its subject set from)
- Blocks: nothing

---

### IMPL-14: One patch/restore pair for overlapping hydrate batches

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-14`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — overview hydration lifecycle
**Reasoning tier:** standard

#### Context

The overview hydrates thread bodies by borrowing the layer's own thread-opening method, which is
written for a pin on the page it belongs to — so the page neutralises two of its defaults for the
duration of the call. It swapped `history.replaceState` for a no-op and restored it in `.finally()`
**per batch**. Two overlapping batches — an initial delivery and a subscription update — make the
second capture the *stub* as the original, so the restore installs the stub permanently and the
browser loses its native method for the life of the page. Separately, the in-flight marker was set
before the call and cleared nowhere on failure, so a thread whose detail fetch rejects is never
retried.

#### What to do

1. Patch on the 0 → 1 transition and restore on 1 → 0, counting depth — never a save/restore pair per
   batch.
2. Clear the in-flight marker when a thread's detail fetch rejects, so the next delivery retries it,
   and log the cause.

#### Scope

- Files: `design-prototype/templates/comments.html`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`

#### Definition of Done

- [ ] After two overlapping deliveries, `history.replaceState` is the **native** function — the
      `OP-14` expected-effect reading, whose value at emission was the stub
- [ ] `grep -c "delete hydrating\[" design-prototype/templates/comments.html` returns **≥ 1**,
      against `0` at emission
- [ ] A thread whose detail fetch rejects is fetched again on the next delivery — asserted by a test,
      not by inspection
- [ ] Both halves are separately reverted and each reddens a test; neither may hide behind the other
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A batch with nothing pending must not touch the depth counter at all.
- A rejection inside one thread must not abort the sibling fetches in the same batch.

#### Test scenarios

- **Unit:** two batches started before either settles; assert the restored function identity.
- **Unit:** a rejecting detail fetch followed by a second delivery; assert a second attempt.

#### Revert probe

Two probes, one per half: restore per-batch save/restore, and remove the marker deletion. Predict
each reddened set separately.

#### Dependencies

- Blocked by: IMPL-8, IMPL-11
- Blocks: nothing

---

### IMPL-15: Page identity is the whole path, not the file name

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-15`
**Severity/Priority:** 💡 low
**Workstream:** E — layer error surface and delivery ordering
**Reasoning tier:** economy

#### Context

The page-ownership predicate resolved the anchor to a URL and then compared only the file name
against the page being viewed, so any two same-named files in different directories are one page:
an anchor of `docs/listing.html` returns `true` on `/listing.html`. The shipped test covered only the
non-colliding direction (`'flows/checkout.html'` → `false`), so the collision had no guard — the
fixture was shaped like the failure without being it.

#### What to do

1. Compare the resolved **paths**, normalising a directory URL to the index file it serves so
   `/proto/` and `/proto/index.html` stay one page.
2. Add the colliding case as its own test. Check the fixture against the assertion: a case that
   passes before the fix proves nothing.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] With `location.pathname = '/listing.html'`, the predicate returns **false** for an anchor of
      `docs/listing.html` — the `OP-15` expected-effect reading, whose value at emission was `true`
- [ ] A directory URL and its index file still compare equal
- [ ] The new test fails when the comparison is put back on the file name
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A trailing-slash base and a same-page absolute URL must both still be the page being viewed.
- Percent-encoded and non-ASCII path segments compare after URL resolution, not before.

#### Test scenarios

- **Unit:** `docs/listing.html` on `/listing.html` → false; `/proto/` vs `/proto/index.html` → true.

#### Revert probe

Restore the file-name comparison; predict the reddened test — and confirm it was red before the fix.

#### Dependencies

- Blocked by: IMPL-4
- Blocks: nothing

---

### IMPL-16: A thread with no page belongs to no page

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-16`
**Severity/Priority:** 💡 low
**Workstream:** E — layer error surface and delivery ordering
**Reasoning tier:** economy

#### Context

A thread with no `anchor.page` returned `true` from the page-ownership predicate, so it belonged to
**every** page: the same page-less thread returns `true` on `/listing.html` and on `/checkout.html`.
It therefore reached the anchor lookup everywhere, and its orphan flag flapped `true`/`false` as the
reviewer navigated — one backend write per navigation, and precisely the behaviour page-scoping was
added to stop.

#### What to do

1. Make an absent page mean "no page", not "this page".
2. Keep such a thread whole elsewhere: the overview lists it and its `#c=` deep link still opens it.
   The anchor writer has always stored a page, so this only reaches threads written by an older
   layer.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] A page-less thread returns **false** from the predicate on two different pages — the `OP-16`
      expected-effect reading, whose value at emission was `true` on both
- [ ] The same thread still appears in the overview listing and still opens from its deep link
- [ ] Zero orphan writes are issued for a page-less thread across a two-page navigation
- [ ] Reverting the guard reddens a test
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- An empty-string page, a whitespace page and a non-string page all take the same branch as absent.
- The deep-link builder's own fallback to the page being viewed is a different rule and stays.

#### Test scenarios

- **Unit:** the predicate on two pages with one page-less thread.
- **Integration:** a render pass on each page with a recording store → 0 writes.

#### Revert probe

Return `true` for an absent page again; predict the reddened tests.

#### Dependencies

- Blocked by: IMPL-4
- Blocks: nothing

---

### IMPL-17: The hub publishes a command this skill actually ships

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-17`
**Severity/Priority:** 💡 low
**Workstream:** F — the hub template and the shared review stylesheet
**Reasoning tier:** economy

#### Context

The hub's review-pages section told the reader to run `node tools/serve.js`. This skill ships no such
file. The two sibling templates facing the same `file://` problem both say `npx serve .` /
`python3 -m http.server`. A generated hub therefore publishes an instruction that cannot be followed.

#### What to do

1. Replace the instruction with the same wording the sibling templates already carry, so all three
   say one thing.
2. Extend the existing "a template names no command this skill does not ship" assertion so it derives
   the candidate commands from the templates rather than matching one literal string.

#### Scope

- Files: `design-prototype/templates/index.html`,
  `design-prototype/tools/test/review-pages/template-contract.test.js`

#### Definition of Done

- [ ] `grep -c "tools/serve.js" design-prototype/templates/index.html` returns **0** — the `OP-17`
      expected-effect reading, whose value at emission was `1`
- [ ] The hub names the same serve commands as the sibling page templates
- [ ] The contract assertion fails when any template names a `tools/*.js` entry point this skill does
      not ship, not only this one filename
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A command named inside a `{{PLACEHOLDER}}` block is still published to the reader and is in scope
  for the sweep.
- Tools this skill *does* ship (`tools/refresh.js`, `tools/comments.js`, …) must not be swept in.

#### Test scenarios

- **Unit:** the derived sweep over `design-prototype/templates/*.html` against the shipped
  `design-prototype/tools/` inventory.

#### Revert probe

Put `node tools/serve.js` back in the hub; predict the reddened test.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-18: Make the overview's "no link" fallback reachable, or remove it

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-18`
**Severity/Priority:** 💡 low
**Workstream:** G — the overview's fallback branch
**Reasoning tier:** economy

#### Context

The overview wraps its link build in `try`/`catch`, but the layer's link builders never throw — an
unresolvable or hostile `anchor.page` falls back to the page being viewed, which **on this page is
`comments.html`**. So the `catch → null` branch is dead code, the "No link could be built" sentence
it guards can never render, and a thread with a broken anchor gets a live-looking link back to the
overview itself. The operator put this row in scope for this round; the source report had deferred
it.

#### What to do

1. Decide the no-link case rather than catching it: build the row link only when the thread's stored
   page resolves to a page **other than this overview**; otherwise render the sentence and no anchor
   element.
2. Drive that input in a test. A branch with no input that reaches it is the defect, so the test is
   the fix's proof, not decoration.
3. If you conclude the sentence should go instead of becoming reachable, that is a legitimate answer
   — but then the row must not render a link either, and the report must say why the reader is better
   served by silence.

#### Scope

- Files: `design-prototype/templates/comments.html`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`

#### Definition of Done

- [ ] A thread whose stored `anchor.page` is absent, unresolvable, or resolves to the overview page
      itself renders **no** `<a>` in its row
- [ ] The "no link could be built" sentence renders for exactly that thread — the `OP-18`
      expected-effect reading, whose value at emission was `1` branch with `0` inputs that reach it
- [ ] A Node test supplies each of those inputs and fails if a link is rendered
- [ ] A well-anchored thread still renders its link
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A thread anchored to the overview page **legitimately** (a comment written on it) — say which side
  of the line it falls on and encode that choice in a test.
- The grouping key already handles an unknown page; the row link and the group heading must agree.

#### Test scenarios

- **Unit:** three rows — good anchor, missing page, hostile page — asserting the presence or absence
  of an anchor element in each.

#### Revert probe

Restore the `try`/`catch` form; predict the reddened test.

#### Dependencies

- Blocked by: IMPL-8, IMPL-9
- Blocks: nothing

---

### IMPL-19: Keep the popover's gutter, and measure the width the page really has

**Source:** `docs/audits/operator-findings-20260806-0750.md#OP-19`
**Severity/Priority:** 💡 low
**Workstream:** E — layer error surface and delivery ordering
**Reasoning tier:** economy

#### Context

The rewritten `positionPopover` clamps with a zero floor where the layer's chrome gutter is 18 px
everywhere else, so a corner-anchored popover sits flush against the viewport edge; and it measures
`global.innerWidth`, which includes a classic scrollbar, rather than the document element's client
width. The operator put this row in scope for this round; the source report had deferred it.

#### What to do

1. Use the layer's existing 18 px gutter on **both** ends of the clamp — the floor as well as the
   ceiling — rather than a zero floor, and name the constant once instead of repeating the literal.
2. Clamp against `document.documentElement.clientWidth` / `clientHeight`, falling back to the window
   dimensions when the document element is unavailable (the test harness's minimal document is
   exactly that case).

#### Scope

- Files: `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Definition of Done

- [ ] A corner-anchored popover lands **18 px** from each viewport edge, not `0` — the `OP-19`
      expected-effect reading, whose value at emission was a 0 px gutter
- [ ] The clamp reads the document element's client width/height, with a documented fallback; a page
      with a classic scrollbar does not push the box under it
- [ ] The gutter is one named constant used by every clamp in the method
- [ ] A Node test asserts the 18 px inset at a corner anchor and fails when the floor returns to zero
- [ ] `npm test` (count ≥ 151), `npm run lint`, `npm run format:check` pass

#### Edge cases

- A box wider than `clientWidth - 2 * gutter` cannot satisfy both insets — state which one wins and
  test it.
- A document element absent from the harness must not throw.

#### Test scenarios

- **Unit:** a corner anchor with a stubbed box and a stubbed `clientWidth` smaller than
  `innerWidth`, asserting both the inset and which width was used.

#### Revert probe

Restore the zero floor and `innerWidth`; predict the reddened test.

#### Dependencies

- Blocked by: IMPL-5
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Two link bases — an in-page base for anything navigated or clicked, a shareable base for a link pasted elsewhere | IMPL-1 | `design-prototype/templates/proto-comments.js` | IMPL-4, IMPL-8, IMPL-9, IMPL-11, IMPL-18 |
| A read-only mount mode that suppresses pin/tray rendering, and with it the orphan writes | IMPL-11 | `design-prototype/templates/proto-comments.js`, `design-prototype/templates/comments.html` | IMPL-8, IMPL-14 |
| The shared review-page shell — `proto-review.css`, the `.rp-*` classes, the `file://` note mechanism | IMPL-8 | `design-prototype/templates/proto-review.css` | IMPL-6, IMPL-7, IMPL-12, IMPL-13 |
| A page-ownership predicate deciding which threads belong to the page being viewed | IMPL-4 | `design-prototype/templates/proto-comments.js` | IMPL-15, IMPL-16 |
| A measure-then-place popover clamp with a named gutter | IMPL-5 | `design-prototype/templates/proto-comments.js` | IMPL-19 |
| Derived contract sweeps over `design-prototype/templates/*.html` rather than hand-listed subjects | IMPL-12 | `design-prototype/tools/test/review-pages/template-contract.test.js` | IMPL-13, IMPL-17 |

**Note:** Cards that CREATE patterns are implemented BEFORE cards that USE them. The execution plan
below reflects this, which is why the round order is not the usual cheapest-first.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round — then split by file ownership inside each round.
Each agent below owns exactly the files listed for it; no path is owned by two agents **within a
round**, and no agent line carries a tier range.

**Round order is dependency-driven, not cheapest-first, and that is a deliberate departure.**
`IMPL-1` (two link bases), `IMPL-8` (the overview page and the shared shell), `IMPL-11` (the
read-only mount) and `IMPL-9` (the contract sentence that documents the first) are the foundations
every other card resolves against, and all four are `high`. Putting them last would leave blockers in
a later round than the cards they block, which the composition rules forbid outright. So: `high`,
then `standard`, then `economy`. Every round is single-tier — there is no mixed bundle and no uplift
to account for.

**Ownership across rounds.** `design-prototype/SKILL.md`,
`design-prototype/templates/proto-review.css` and the two review-page test files are each owned by
different agents in different rounds. That is legal because rounds serialize; it is **not** legal
within a round, and no round below does it.

**`tests/fixtures/skill-behaviour/context-budget.json` belongs to the integrator only.** Four cards
change `design-prototype/SKILL.md` across two rounds; the recorded family maximum can only be
re-measured once, after all of them. Agents report their byte delta and never touch the fixture.

### Round 1 — `high` (single agent)
- **Agent 1 — Workstream A: comment-layer foundations** — IMPL-1, IMPL-8, IMPL-11, IMPL-9 — files:
  `design-prototype/templates/proto-comments.js`, `design-prototype/templates/comments.html`,
  `design-prototype/templates/proto-review.css`, `design-prototype/SKILL.md`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`,
  `design-prototype/tools/test/review-pages/template-contract.test.js` — complexity: L — reasoning:
  high

  One agent, not several: all four cards land on the same three source files and IMPL-8, IMPL-9 and
  IMPL-11 each depend on IMPL-1, so there is no independent split to make.

### Round 2 — `standard` (parallel; after Round 1)
- **Agent 2 — Workstream B: page identity and popover geometry** — IMPL-4, IMPL-5 — files:
  `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js` — complexity: M — reasoning:
  standard
- **Agent 3 — Workstream C: the changelog and use-case review pages** — IMPL-6, IMPL-7 — files:
  `design-prototype/templates/changelog.html`, `design-prototype/templates/usecases.html`,
  `design-prototype/templates/proto-review.css`, `design-prototype/SKILL.md`,
  `design-prototype/tools/test/review-pages/template-contract.test.js` — complexity: M — reasoning:
  standard
- **Agent 4 — Workstream D: overview hydration lifecycle** — IMPL-14 — files:
  `design-prototype/templates/comments.html`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js` — complexity: S — reasoning:
  standard

### Round 3 — `economy` (parallel; after Round 2)
- **Agent 5 — Workstream E: layer error surface, delivery ordering, page-identity edges, popover
  inset** — IMPL-2, IMPL-3, IMPL-10, IMPL-15, IMPL-16, IMPL-19 — files:
  `design-prototype/templates/proto-comments.js`,
  `design-prototype/tools/test/comments/anchor-navigation.test.js` — complexity: M — reasoning:
  economy
- **Agent 6 — Workstream F: the hub template and the shared review stylesheet** — IMPL-12, IMPL-13,
  IMPL-17 — files: `design-prototype/templates/index.html`,
  `design-prototype/templates/proto-review.css`,
  `design-prototype/tools/test/review-pages/template-contract.test.js` — complexity: S — reasoning:
  economy
- **Agent 7 — Workstream G: the overview's fallback branch** — IMPL-18 — files:
  `design-prototype/templates/comments.html`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js` — complexity: S — reasoning:
  economy

### Round 4 (sequential) — Integration
- Re-measure the `design` family and record it in `tests/fixtures/skill-behaviour/context-budget.json`
  — the one shared file no card owns.
- Run the full repository gate block from `CLAUDE.md` `## Quality gates`, plus the three
  `design-prototype/tools` gates, with the round's report **staged** (`git add`) before the final
  run: `tracked_markdown_records()` reads `git ls-files`, so an unstaged report is invisible to the
  content-level gates.
- Execute every card's revert probe. The probes belong to whoever integrates the round, not to
  whoever wrote the fixture; each is Node-side, so each is measured by hand and recorded as a
  reddened **set difference** against that command's own baseline, never a raw total.
- `python3 references/finding_guard.py check --root . --base HEAD`.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | 4 | L | high | none |
| 2     | 3 | 5 | M | standard | Round 1 |
| 3     | 3 | 10 | M | economy | Round 2 |
| 4     | 1 sequential | integration | M | standard | Round 3 |

## Handoff
- Source: `docs/audits/operator-findings-20260806-0750.md`
- Scope: `docs/audits/operator-findings-20260806-0750.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12,OP-13,OP-14,OP-15,OP-16,OP-17,OP-18,OP-19}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md`
