# Implementation Guide — Scope B: the review surface, and the toolkit rules this session found

**Source:** `docs/audits/operator-findings-20260806-1300.md`, `docs/audits/operator-findings-20260806-1400.md`, `docs/audits/operator-findings-20260806-1433.md`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md`
**Generated:** 2026-08-06 15:17:00
**Commit:** `df007fd` — plan: BC-9..BC-14 for a Scope B that outgrew its own title
**Severity filter:** none — every finding the operator triaged into scope becomes a card, down to 💡 low
**Toolkit version:** 6.0.1
**Goal mode:** the loop is already running under `docs/impl-guides/review-loop-20260806-1305-goal.md`; BC-6…BC-14 live there and are not restated here

---

## Scope, and how it was triaged

Twenty findings across four reports. **Seventeen become thirteen cards** (four merges on shared root
cause) and **three are proposed for rejection** — proposals only: `impl-guide` never writes a
`## Finding decisions` row, and until the operator confirms one in conversation those three stay
**open** and are reported as open.

| Finding | Report | Card | Kind of work |
|---|---|---|---|
| `OP-01` | `…-1300` | IMPL-1 | new capability + the structural byte decision |
| `OP-02` | `…-1300` | IMPL-2 | retroactive probes |
| `OP-03` | `…-1300` | IMPL-3 | repair |
| `OP-01` | `…-1400` | IMPL-4 | new rule + guard |
| `OP-02` | `…-1400` | IMPL-5 | repair |
| `OP-03` | `…-1400` | IMPL-3 | new capability *(merged — same file)* |
| `OP-04` | `…-1400` | IMPL-6 | repair |
| `OP-05` | `…-1400` | IMPL-7 | new capability |
| `OP-01` | `…-1433` | IMPL-8 | rule repair |
| `IV-01` | `…-1416` | IMPL-9 | confirm — the repair is already measured present |
| `IV-02` | `…-1416` | IMPL-10 | guard repair |
| `IV-03` | `…-1416` | IMPL-11 | wording repair |
| `IV-04` | `…-1416` | IMPL-11 | wording repair *(merged — same file, same class)* |
| `IV-05` | `…-1416` | IMPL-12 | coverage repair |
| `IV-06` | `…-1416` | IMPL-8 | rule repair *(merged — same sentence, same file)* |
| `IV-07` | `…-1416` | IMPL-10 | guard repair *(merged — same root cause)* |
| `IV-08` | `…-1416` | IMPL-13 | documentation of a measured limit |
| `IV-09` | `…-1416` | *(none — proposed rejection)* | — |
| `IV-10` | `…-1416` | *(none — proposed rejection)* | — |
| `IV-11` | `…-1416` | *(none — proposed rejection)* | — |

### The four merges, and why each is one root cause rather than two cards

- **`…-1400#OP-03` into IMPL-3 with `…-1300#OP-03`.** Both are `design-prototype/templates/comments.html`.
  One removes the `history.replaceState` stub in favour of `loadDetail`; the other mounts entry-level
  discussion on that same page. Two agents in one file is the merge-conflict case the execution plan
  exists to prevent, and the second change wants the first's cleaner read path.
- **`IV-06` into IMPL-8 with `…-1433#OP-01`.** `IV-06` says neither skill states that `not checked` is
  an abstention outside the branch; `OP-01` needs exactly that vocabulary to say what a
  non-re-measured card records. `BC-14` requires them together. Two cards writing about `not checked`
  in one file, separately, is how a file acquires two half-answers.
- **`IV-07` into IMPL-10 with `IV-02`.** Identical shape — a guard iterating a constant whose
  membership nothing asserts or derives (`CLAUDE.md` shape 4), once in
  `tests/test_runtime_execution_contract.py` and once in `tests/test_skill_behaviour.py`. One fix
  pattern, applied twice.
- **`IV-04` into IMPL-11 with `IV-03`.** Both are false-or-overreaching statements in the comments of
  `design-prototype/tools/test/review-pages/comments-overview.test.js`, both about the same coercion.

### Three proposed rejections, for the operator to confirm

Each names a reason and a `Revisit when`. **None is written as a decision row here**, and all three
remain open until confirmed in conversation and saved to a
`docs/audits/operator-decisions-YYYYMMDD-HHMM.md` report.

**`…-1416.md#IV-09` — Surface 2 does not reach template-owned external scripts.**
The class sweep scans inline `<script>` blocks and skips `src=` scripts, so a class applied only from
`proto-comments.js`, `proto-discussion.js` or `proto-tools.js` would be invisible.
*Reason to offer:* the finding's own measurement is that **none of the three files references any
`rp-*` class**, so the blind spot is empty, and the limit matches `IMPL-6`'s own declared scope
("quoted class strings inside the templates' own `<script>` blocks") rather than falling short of it.
Widening the sweep now guards a call site that does not exist — the same argument the operator
accepted when rejecting `IV-05` of the `…-0935` report.
*Revisit when:* any `rp-*` class token appears in `proto-comments.js`, `proto-discussion.js` or
`proto-tools.js`.

**`…-1416.md#IV-10` — IMPL-3's evidence row names `PROBE-07` but not `PROBE-10`.**
*Reason to offer:* the substance is not in doubt — both probes ran at the same commit against the same
tree state and both are recorded in the same table. The row that would be repaired lives in
`…-impl-report-20260806-1342.md`, a **committed, immutable** artifact: no tree change can repair it,
and the only thing left to card is a general instruction about future reports, which is a rule with
no defect behind it. That is thinner than the finding reads.
*Revisit when:* a second round records a card's required probe under a sibling card without
cross-referencing it, making the practice a pattern rather than one instance.

**`…-1416.md#IV-11` — IMPL-7's DoD said `measured_max_bytes` is "still 79,750" and it is 79,828.**
*Reason to offer:* the finding's own analysis concludes the outcome is substantively correct — the
+78 B is sibling card `IMPL-5`'s legitimate change to a file on `delivery`'s mandatory path,
`measured_max_skill` genuinely stayed `start-impl`, and the fixture's rationale attributes the move
correctly. The finding's own recommendation opens "No corrective action needed on the shipped tree".
What remains is guide-writing advice, and `IMPL-8` of this guide already touches the neighbouring
rule; folding a second, weaker instruction in beside it dilutes both.
*Revisit when:* a DoD bullet pinning a shared cross-card invariant causes an actual hand-back or a
wrong outcome, rather than a literal-reading discrepancy resolved correctly at integration.

### Subject-recurrence count (Step 1.6)

No subject reaches the operator gate. One is close enough to name.

| Subject | Prior cycles | What each one did |
|---|---|---|
| `design-prototype/SKILL.md`'s documentation capacity | 1 (+1 partial) | the round that added `## Expected effects` took `design` to 50,742 B / 258 B headroom; the `81839d8` discussion round took it to **50,976 B / 24 B** and this session cut 517 B of restatement to fit. `…-1300#OP-01` is the first *finding* emitted about the capacity itself. **One prior cycle with a fresh finding — below the two-cycle gate, and the nearest thing to it in this round.** A second fresh finding about this ceiling reaches the gate, and IMPL-1 is written to make that unnecessary rather than to postpone it |
| `design-prototype/templates/comments.html` | 1 | `81839d8` shipped the page; `…-1300#OP-03`, `…-1400#OP-03` and `IV-04` all name it. Three findings, **one** prior cycle — not a recurrence, a single round's residue |
| the class sweep's width | 1 | `IMPL-6` of the `…-1025` guide widened it and `IV-08`/`IV-09` immediately commented on the widening. Watch it: a *third* fresh finding about this sweep reaches the gate |
| the re-measurement branch | 0 | shipped this round by `IMPL-7`; `…-1433#OP-01` and `IV-06` are its first findings |
| everything else | 0 | first appearance |

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| An on-demand reference the `design-prototype` phases cite, so documentation stops competing for mandatory-path bytes | IMPL-1 | `references/design-prototype-review-pages.md` (name is the card's to choose) | IMPL-1, IMPL-4, IMPL-7 |
| A guard constant asserts its own membership, both directions | IMPL-10 | `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py` | IMPL-10, and every later guard iterating a constant |

**IMPL-1 runs before IMPL-4 and IMPL-7 and is the reason they have anywhere to write.** That ordering
overrides the cheapest-first round rule — the dependency graph wins (Step 4.3).

---

### IMPL-1: Documentation capacity for `design-prototype`, and the inline-discussion module it must carry

**Source:** `docs/audits/operator-findings-20260806-1300.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — documentation capacity
**Reasoning tier:** high

#### Context

An operator building a prototype from this skill gets `templates/proto-discussion.js`,
`proto-discussion.css` and two pages that already call them, and learns none of it from `SKILL.md`:
not that the module exists, not that it mounts on `data-c`, not that `data-c` must come from the data
because both pages are regenerated, not that the layer is mounted `overview: true` beside it.

**The blocking constraint is measured and this card owns the decision.** `design-prototype` is at
**50,976 B against a 51,000 B ceiling — 24 B** — and this session already cut 517 B of restatement out
of that file. `…-1300#OP-01` states in as many words that there is no trim of that kind left to fund
another addition. Two more cards in this guide (IMPL-4, IMPL-7) also need to write there.

So this card makes the **structural** choice, once, for all three: move material off the mandatory
invocation path into an on-demand `references/` file the phase cites, which is what the budget
fixture's own `on_failure` ranks above recording a new ceiling. Do **not** discover the answer by
trying edits until the gate passes; choose, then state the choice and what you rejected.

#### What to do

1. Create an on-demand reference under `references/` carrying the review-pages and inline-discussion
   material. Cite it from the phase that owns those pages, **conditionally** — a mention whose
   sentence carries no condition marker counts as mandatory and buys nothing.
2. Move existing review-page prose out of `SKILL.md` into it, enough that the file has real headroom
   for IMPL-4 and IMPL-7, not 24 B of it.
3. Document the inline-discussion module in the new reference: that it exists, that `mount()` takes
   elements carrying `data-c`, **why `data-c` must come from the data** (both pages are regenerated,
   so a positional identity breaks silently), and that the layer is mounted `overview: true` beside it.
4. Add a contract assertion so the documentation cannot silently disappear, and so the reference stays
   reachable from the phase that cites it.
5. Re-record `design`'s figure in `tests/fixtures/skill-behaviour/context-budget.json` byte-exactly.
   If — and only if — the structural move genuinely cannot buy the room, argue the ceiling on its own
   merits and write the argument into the fixture's rationale in your own words, naming what you
   rejected. That is the last resort, not the first.

Follow the pattern in: the existing on-demand `references/{skill}-areas-*.md` files and how their
skills cite them.

#### Scope

- Files: `design-prototype/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`,
  `tests/test_skill_behaviour.py` *(the contract assertion)*
- New files: one `references/design-prototype-*.md`
- Dependencies: none

#### Definition of Done

- [ ] `grep -c "proto-discussion" design-prototype/SKILL.md` together with the reference it cites →
      **≥ 1** (`0` at emission), and the reference states all four facts: the module exists, it mounts
      on `data-c`, `data-c` comes from the data because both pages are regenerated, and the layer is
      mounted `overview: true`.
- [ ] `invocation_bytes('design-prototype')` ≤ the recorded `ceiling_bytes`, measured after the edit,
      **with meaningful headroom** — state the figure. 24 B is the problem, not the target.
- [ ] The new reference is cited **conditionally**, so it does not itself enter the mandatory path —
      verify by re-measuring, not by reading the sentence.
- [ ] A contract assertion in `tests/test_skill_behaviour.py` fails when the documentation or the
      citation is removed; **specify** its revert probe.
- [ ] The `design` family's figure is re-recorded byte-exactly; if the ceiling moved, the fixture
      rationale says why in its own words and names what was rejected.
- [ ] `python3 tools/skill_payload_budget.py` passes; full repository suite ≥ 506 with 0 failures;
      `ruff format --check`, `ruff check`, `mypy` clean; `finding_guard.py check` exits 0.

#### Edge cases

- A `references/` file this skill reads **unconditionally** costs the same bytes in a new place and
  buys nothing. The mandatory-path rule strips emphasis before sentence-splitting; check the measure,
  not the prose.
- `design-prototype/SKILL.md` carries a recorded `TARGET_EXEMPTIONS` entry. Moving mass out may make
  that entry **stale**, and `tools/skill_payload_budget.py` fails on a stale exemption. Re-measure and
  update the recorded figure in the same change.
- Two contract-test suites pin material inside named phase sections of this file. Moving a pinned
  section reddens them; move unpinned mass, or move the pin with it deliberately.

#### Test scenarios

- **Unit:** the documentation facts are present; removing any one reddens the contract assertion.
- **Integration:** the payload budget passes and `design`'s live figure equals its recorded one.

#### Revert probe

- Target: the new `references/design-prototype-*.md`
- Payload: the `data-c`-comes-from-the-data sentence → *(deleted)*
- Command: `python3 -m unittest tests.test_skill_behaviour`
- Predicted reddened set: the new contract assertion (named by the implementer)

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4, IMPL-7

---

### IMPL-2: Nine revert probes for the mechanisms `81839d8` shipped unguarded

**Source:** `docs/audits/operator-findings-20260806-1300.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — retroactive probes
**Reasoning tier:** standard

#### Context

`81839d8` shipped nine mechanisms with a test each and a probe for none: the four seam methods, the
entry-scoped filter, the non-optimistic write, the signed-out branch, the once-per-thread hydration,
and the vm harness's absolute-path requirement. Every one has a test; not one has been shown to
**fail** when its mechanism is removed. `CLAUDE.md` records seven measured shapes of a guard that
could not fail, and the round that introduced this discipline ran 31 probes over 22 mechanisms.

The absolute-path fix is the most exposed: it was found by accident, and a bare filename would
silently restore `COVERAGE_SCOPE_MISSING` on a file that reads as fully tested.

#### What to do

1. For each of the nine mechanisms, **specify** a probe: target path, byte-exact payload old → new
   (old verified present verbatim and exactly once in the file as it now stands), the command, and the
   predicted reddened set. No prose inside a payload.
2. Get the direction right — a revert probe **deletes the fix**, so `payload_old` is the current
   (fixed) text and `payload_new` is the pre-fix form. The reverse spelling is refused
   `payload-absent`; it happened twice in the previous round.
3. These are Node probes. `tools/probe_runner.py` resolves predicted names only under `tests/` and
   will refuse them `predicted-test-unknown` — that refusal is **correct**. Do not fabricate a Python
   test name to get a spec accepted; say in the card's notes that they are measured by hand.
4. Where a mechanism turns out to have **no** test that reddens, that is the finding: say so, and add
   the assertion rather than weakening the probe.

#### Scope

- Files: none modified unless step 4 applies
- Read and probe only: `design-prototype/templates/proto-discussion.js`,
  `design-prototype/templates/changelog.html`, `design-prototype/templates/usecases.html`,
  `design-prototype/tools/test/**`
- New files: a probe spec file for the integrator

#### Definition of Done

- [ ] Nine probe specifications, one per mechanism, each with target, byte-exact payload, command and
      predicted reddened set; each `payload_old` verified present verbatim and exactly once.
- [ ] The integrator executes all nine and records **9 rows, 9 `match`** in `## Probe results`, each
      carrying the reddened **set difference** against that command's own baseline — never a raw total.
- [ ] Any mechanism whose removal reddens **nothing** is reported as such and gets an assertion.
- [ ] `cd design-prototype/tools && npm test` ≥ 176 with 0 failures.

#### Edge cases

- A probe whose baseline is not fully green is a **non-measurement**, not a mismatch — report it
  refused.
- Probes mutate the tree; they run serialised in an isolated `git clone --local` at the commit under
  test, never concurrently with another writer. That rule is now a property of the checkout.

#### Test scenarios

- **Unit:** each mechanism's removal reddens at least one named test.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-3: The overview page reads through `loadDetail` and takes entry-level discussion

**Source:** `docs/audits/operator-findings-20260806-1300.md#OP-03`, `docs/audits/operator-findings-20260806-1400.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — the overview page
**Reasoning tier:** standard

#### Context

Two findings, one file, and the second wants the first's cleaner read path.

`loadDetail` exists as the fetch without the navigation, and `comments.html` still borrows
`openThread` — which scrolls, rewrites history and opens a popover — by stubbing
`history.replaceState` under an in-flight counter and restoring it. That machinery exists only to
neutralise behaviour the new method does not have. The counter and its guards are correct today; the
finding is that they are load-bearing for no reason.

Separately, `changelog.html` and `usecases.html` each load `proto-discussion.js` and carry `data-c`;
`comments.html` carries **0** of each. So a reviewer can discuss a changelog entry and a use case, but
cannot discuss a thread from the page that exists to list threads. The module already ships and is
mounted the same way on both existing pages — this is a third caller, not a new capability.

#### What to do

1. Route the overview's body reads through `loadDetail` and remove the `history.replaceState` stub and
   the in-flight counter that exists to support it.
2. Mount `proto-discussion` on this page, choosing what carries the entry identity. **`data-c` must
   come from the data**, not from position — this page's rows are regenerated exactly like the other
   two, and a positional identity breaks silently.
3. Replace the two existing tests that pin the counter with tests of the new route. **Replace, never
   delete**: the count must not drop.

Follow the pattern in: `changelog.html` and `usecases.html`'s existing mount, and their `data-c`
sourcing.

#### Scope

- Files: `design-prototype/templates/comments.html`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js`
- New files: none

#### Definition of Done

- [ ] `grep -c "history.replaceState = " design-prototype/templates/comments.html` → **0** (`1` at
      emission); `grep -c "loadDetail" design-prototype/templates/comments.html` → **≥ 1** (`0`).
- [ ] `grep -c "data-c"` and `grep -c "proto-discussion.js"` in that file → **≥ 1** each (`0` and `0`).
- [ ] The entry identity comes from the delivered data — asserted with a fixture whose rows are
      re-ordered, so a positional identity fails.
- [ ] The two counter tests are **replaced** by tests of the new route, not deleted; `npm test` ≥ 176.
- [ ] `npm run lint`, `npm run format:check` clean. Revert probes specified for both halves.

#### Edge cases

- `?nopanel=1` is export mode here too: the early return must still precede every discussion-UI effect,
  or a thread appears in an exported Figma frame.
- The overview is mounted `overview: true` so the layer builds no pin chrome; discussion must not
  reintroduce a write from a read-only page.

#### Test scenarios

- **Unit:** `loadDetail` returns the body without touching history or scroll.
- **Integration:** a delivered thread renders a discussion section keyed by its own data.

#### Revert probes

Two — a two-sided change, so neither half may be the untested one.

- **A:** `loadDetail` call → the `openThread` borrow. Predicted: the new route's test.
- **B:** the `data-c` source → a positional index. Predicted: the re-ordered-fixture test.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Reviewer-facing chrome is English by rule, and something asserts it

**Source:** `docs/audits/operator-findings-20260806-1400.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — documentation capacity
**Reasoning tier:** standard

#### Context

The language policy has two buckets and the reviewing apparatus falls in neither.
`design-prototype/SKILL.md:35-37` keeps "prototype code, comments, documentation, reports, and handoff
material" in English and preserves "the product language for user-visible copy". The demo panel, the
sign-in surface, the redesign landing page and the three review pages are **user-visible but are not
product copy** — they are read by an operator and by engineers, and the second clause pulls them the
wrong way.

Measured: the shipped templates carry no Polish diacritics, so this repository's own copies are English
**by accident of authorship, not by rule** — nothing states it and **0** tests assert it. A prototype
generated for a Polish, Hungarian or Romanian product has nothing to stop its chrome being translated.

#### What to do

1. Add the third category where the skill's language rule already lives: reviewer-facing chrome —
   panel, sign-in surface, review landing, and the three review pages — is English regardless of the
   product's language, while product copy keeps the product language.
2. Guard it. A contract assertion over the shipped templates that fails when a chrome string is
   translated. Derive the subject set from the artifacts rather than listing files, so a fourth review
   page added later is covered the moment it exists.
3. Write the prose into the reference IMPL-1 created, not onto the mandatory path, unless the rule
   itself belongs beside the existing two-bucket sentence — in which case say why and pay for it from
   IMPL-1's headroom.

#### Scope

- Files: `design-prototype/SKILL.md`, the reference IMPL-1 created,
  `tests/test_design_prototype_scaffold_contract.py` *(or the suite that already reads these templates)*
- New files: none
- Dependencies: IMPL-1

#### Definition of Done

- [ ] A rule naming the panel, the sign-in surface and the three review pages places them in English
      independently of the product language.
- [ ] A test fails when a chrome string in a shipped template is translated — **0** such tests at
      emission. Derive the file set; do not hardcode it.
- [ ] The guard does not fire on product copy or on a language-switch fixture that asserts the product
      language deliberately.
- [ ] `invocation_bytes('design-prototype')` still ≤ the recorded ceiling after the edit.
- [ ] Full repository suite ≥ 506 with 0 failures; a revert probe specified.

#### Edge cases

- The prototype ships `-en.html` siblings and a language switch; the rule is about **chrome**, not
  about those siblings, and the guard must not read a translated *product* screen as a violation.
- A guard that greps for diacritics only catches Polish/Hungarian/Romanian accidentally — a
  translation into English-alphabet text passes it. State what the guard actually proves.

#### Test scenarios

- **Unit:** a translated panel label reddens; a translated product-copy string does not.

#### Revert probe

- Target: a shipped template
- Payload: one chrome label → its Polish translation
- Command: the suite that owns the new assertion
- Predicted reddened set: the new assertion

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

---

### IMPL-5: A use-case capture opens from a thumbnail instead of being one

**Source:** `docs/audits/operator-findings-20260806-1400.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — use-case page
**Reasoning tier:** standard

#### Context

Every use case renders its capture inline at full container width — `.uc-shot { display: block;
width: 100%; height: auto; }`, one `<img>` per case — so a page of use cases is a column of full-bleed
screenshots and the stories between them stop being scannable. Measured: **zero** dialogs, lightboxes,
thumbnail classes or anchors wrapping the image. There is no way to see a capture at full size other
than having it at full size always. The image is already lazy-loaded, so the cost this addresses is
layout, not bytes.

#### What to do

1. Render the capture as a thumbnail that opens the full image on click.
2. Keep the missing-capture fallback (`.uc-shot-missing`) working — a capture set is often incomplete
   in a clone and a miss is expected rather than an error.
3. Keep export mode intact: `?nopanel=1` must not produce a frame containing an opened overlay.

#### Scope

- Files: `design-prototype/templates/usecases.html`,
  `design-prototype/tools/test/review-pages/` *(the suite that owns this page)*
- New files: none

#### Definition of Done

- [ ] A thumbnail affordance opens the full capture; asserted, not argued.
- [ ] The `.uc-shot-missing` fallback still renders when the capture file is absent.
- [ ] Under `?nopanel=1` no overlay is built — asserted.
- [ ] Keyboard-reachable and dismissible, with the focus returned to the trigger.
- [ ] `npm test` ≥ 176, lint and `format:check` clean; a revert probe specified.

#### Edge cases

- A capture that 404s must fall through to the fallback rather than opening an empty overlay.
- The page is one of the three that will carry entry-level discussion; the overlay must not swallow a
  click meant for a discussion control.

#### Test scenarios

- **Unit:** thumbnail present; overlay absent until activated; absent entirely under `nopanel=1`.

#### Revert probe

- Target: `design-prototype/templates/usecases.html`
- Payload: the thumbnail/overlay wiring → the bare inline `<img>`
- Command: the page's own test file
- Predicted reddened set: the new thumbnail test

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-6: The demo panel sends the reviewer to the page, instead of re-rendering it in-panel

**Source:** `docs/audits/operator-findings-20260806-1400.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — the demo panel
**Reasoning tier:** standard

#### Context

`sheetConfig` builds `pt-sheet` toggles that lazily fetch `changelog.json` and `usecases.built.json`
and render them **inside the panel**, and `proto-tools.js` contains **no** reference to
`changelog.html`, `usecases.html` or `comments.html` — the panel cannot reach any of the three review
pages. The reviewer meets a cramped second rendering of content that has a dedicated page, and that
page's own affordances — discussion under an entry, captures, grouping — are unreachable from the panel.

#### What to do

1. Make the panel entry navigate to the page built for it.
2. Preserve the carried query string (`withCarryQS`) across the hop, so the demo state the reviewer
   set survives.
3. Decide what becomes of the in-panel renderers — removed, or kept for a case you name — and **state
   the decision**. Do not leave two renderings with no stated reason.

#### Scope

- Files: `design-prototype/templates/proto-tools.js`, its own test file
- New files: none

#### Definition of Done

- [ ] `grep -c "changelog.html\|usecases.html\|comments.html" design-prototype/templates/proto-tools.js`
      → **≥ 1** (`0` at emission).
- [ ] The carried query string survives the hop — asserted with a non-default demo state.
- [ ] The report states what happened to the in-panel renderers and why.
- [ ] `?nopanel=1` still returns before the panel is built at all.
- [ ] `npm test` ≥ 176, lint and `format:check` clean; a revert probe specified.

#### Edge cases

- A page opened from `file://` has no fetchable JSON; the panel already treats that as an intentional
  no-op and navigation must not turn it into an error.
- A generated deep link may carry `nopanel=1` from capture time; `withoutQueryParam` exists for exactly
  that and must not be bypassed.

#### Test scenarios

- **Unit:** the entry is a link to the page, carrying the current demo state.

#### Revert probe

- Target: `design-prototype/templates/proto-tools.js`
- Payload: the navigation → the in-panel sheet render
- Command: the panel's own test file
- Predicted reddened set: the new navigation test

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-7: The route from prototype comments to a release, named as a procedure

**Source:** `docs/audits/operator-findings-20260806-1400.md#OP-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — documentation capacity
**Reasoning tier:** standard

#### Context

The boundary is sound and stated: a comment dump "is **not** a review and opens no case… a dump is not
an `/impl-guide` source". A dump is unreviewed third-party text, and letting it mint cards would put
reviewer prose into the lifecycle with no finding IDs and no severity.

What is missing is the route. Reconstructing "dump comments from Firebase into the agent flow" end to
end requires reading `usage()`, `serviceAccountPath` (the `FIREBASE_SERVICE_ACCOUNT` path-not-inline-
JSON contract), the config schema, the text the dump generates about itself, and PHASE 11 — five
places, none of which is the answer. An operator holding a round of comments and asking how to get
them into a release finds the prohibition and not the route.

#### What to do

1. Write the end-to-end procedure into the reference IMPL-1 created: one-time Firebase setup →
   `FIREBASE_SERVICE_ACCOUNT` as a **path** to a service-account file (inline JSON is refused) →
   `node tools/comments.js dump` and its bounded-by-default retrieval → reading it under
   `references/untrusted-content.md` → `comments/replies.json` and `apply` with its staleness guard →
   **the bridge**: a review skill turns the published prototype into findings → `/impl-guide` → the
   loop → `verified` or a decision row.
2. Keep the boundary in the same breath as the route. The reason a dump is not an `/impl-guide` source
   must travel with the instruction, or the procedure reads as a licence.
3. Add a contract assertion that both the route and its boundary are present, checked separately, so a
   half-stated procedure fails.

#### Scope

- Files: the reference IMPL-1 created, `design-prototype/SKILL.md` *(the citation only)*,
  `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: IMPL-1

#### Definition of Done

- [ ] The procedure exists as one continuous passage naming every hop from a Firebase dump to a closed
      finding.
- [ ] The boundary — a dump is not a review and opens no case — is stated with it, not elsewhere.
- [ ] A contract assertion fails if either the route or the boundary is removed, checked separately.
- [ ] `invocation_bytes('design-prototype')` still ≤ the recorded ceiling.
- [ ] Repository suite ≥ 506 with 0 failures; a revert probe per half.

#### Edge cases

- Do **not** reword `design-prototype`'s `description:` frontmatter. The routing sweep thresholds on a
  ratio to the winner, so a description edit moves unrelated skills' scores through document-frequency
  compression alone. If a description must change, expect to need a named `allowances` entry, never a
  threshold change.
- The measured routing weakness recorded in `…-1400#OP-05` is **synthetic** and does not satisfy
  condition (2) of `families.json`'s `routing_escalation_trigger`. This card must not cite it as
  justification for building a model-in-the-loop golden set.

#### Test scenarios

- **Unit:** route present; boundary present; either one removed reddens its own assertion.

#### Revert probes

- **A:** the bridge sentence → *(deleted)*. Predicted: the route assertion.
- **B:** the boundary sentence → *(deleted)*. Predicted: the boundary assertion.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

---

### IMPL-8: One scope for a re-measurement pass, with the regression sweep exempted from it

**Source:** `docs/audits/operator-findings-20260806-1433.md#OP-01`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — the re-measurement branch
**Reasoning tier:** standard

#### Context

`impl-verify/SKILL.md` contradicts itself inside one file. Line 63, shipped last round, says
re-measurement re-measures "**the card's** own DoD" — singular. Line 77, the procedure that branch
hands the reader to, says "For **EVERY** IMPL-{N} card from the guide, perform verification." The
expensive reading wins because it is the procedure. Measured: ten agents and 1,377,957 subagent tokens
to close a guide in which six of seven cards were already `verified`.

The cheap reading is **already legal** and unstated: `not checked` is an allowed outcome, closure is an
optimistic union so an earlier committed `verified` still closes its card, and `not checked` is
explicitly an abstention outside the downgrade rule. `IV-06` records that neither file says so.

**The half a naive fix gets wrong** is the regression sweep. The `IV-nn` downgrade rule exists because
a card an unchanged committed report marked `verified` can be regressed by the very repair made for the
`partial` one. Scope the per-card walk and you are faster; scope the regression audit too and you are
blind.

This branch has already been run scoped, once, by hand — see
`…-1025-verify-report-20260806-1511.md`, which applied exactly the rule below and recorded that it was
applying an unwritten one.

#### What to do

1. State the scope of a re-measurement pass where the branch already lives, and remove the
   contradiction with `### Step 2` — either by scoping Step 2 for this mode or by saying plainly which
   cards it walks.
2. State the selection rule: re-measure a card when it is **not** `verified`, **or** when any file in
   its declared `#### Scope` changed since the commit its verifying report names. Everything else
   abstains.
3. State that `not checked` is what an abstaining card records, and that it is an abstention rather
   than a `partial` — `IV-06`'s missing sentence, and the vocabulary this rule needs.
4. State that the holistic regression audit, the full suite and the full gate block run **whole**,
   every time, and why.
5. Give `review-cycle`'s `delivery` pipeline the same scope, so the loop does not re-derive it.
6. Guard all of it: an assertion that fails when the scoping is present without the regression
   exemption. Both halves, separately, per file.

#### Scope

- Files: `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_skill_behaviour.py`
- New files: none

#### Definition of Done

- [ ] `impl-verify/SKILL.md` no longer says "the card's own DoD" and "For EVERY IMPL-{N} card" in
      conflict; the mode's scope is stated once and unambiguously.
- [ ] The selection rule is stated with both clauses, and needs no state beyond the verifying report's
      own recorded commit — **no manifest, cache or sidecar**.
- [ ] Both files state that `not checked` is the abstention a non-re-measured card records, and that
      it is outside the downgrade rule.
- [ ] Both files state that the regression audit is **not** scoped.
- [ ] A contract assertion fails when either half is missing, checked **per file**.
- [ ] `python3 tools/skill_payload_budget.py` passes; repository suite ≥ 506; `finding_guard.py check`
      exits 0. Revert probes specified per half.

#### Edge cases

- The scoping half without the regression half is a **worse** outcome than shipping neither: it makes
  the toolkit faster and blinder in one commit. If only one can be written, write neither and say so.
- A card `partial` because its DoD names text inside a committed immutable report can never converge;
  that boundary already exists and must not be blurred by the new scope sentence.
- `delivery` family headroom is ~6,100 B and neither file is the family maximum, so this addition moves
  no recorded figure — but re-measure rather than trusting that sentence.

#### Test scenarios

- **Unit:** each file states scope, selection rule, `not checked`, and the regression exemption;
  removing any one from either file reddens that file's own subtest.

#### Revert probes

- **A:** the regression-exemption sentence in `impl-verify/SKILL.md` → *(deleted)*.
- **B:** the scope sentence in `review-cycle/SKILL.md` → *(deleted)*.
- Command for both: `python3 -m unittest tests.test_skill_behaviour`, scoped on purpose.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-9: Confirm `IMPL-2`'s two report-only bullets are stated

**Source:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** G — confirmation
**Reasoning tier:** standard

#### Context

**The work appears to be present already.** `IV-01` recorded that the round's implementation report
never stated whether the use-case citation assertion was literal or derived, and never noted that
`IV-03`'s disclosure half sits in an immutable report. A second pass wrote
`…-1025-impl-report-20260806-1452.md` carrying both, and
`…-1025-verify-report-20260806-1511.md` re-measured `IMPL-2` at **5/5, `verified`**.

This card exists because the finding is still open — **no guide ever planned it** — not because the
statements are thought to be missing. `finding_guard.py open` lists it as unplanned. **Measure; do not
rebuild.** "Nothing changed; measurement recorded" is a valid and expected outcome and must be written
in those words if it is the outcome.

#### What to do

1. Read `…-impl-report-20260806-1452.md` and confirm both statements are present **in substance**, not
   in gesture.
2. Confirm from git that the immutable report named in the second statement really is untouched
   (`git log <commit>..HEAD -- <path>` empty).
3. If either is absent, the card falls back to repair — write a further second-pass report, never an
   edit of a committed one.

#### Scope

- Files: none expected
- Read only: the two implementation reports and the two verification reports
- New files: none

#### Definition of Done

- [ ] Both statements confirmed present with the sentences quoted, or repaired and said so.
- [ ] The immutability claim re-checked against git rather than trusted.
- [ ] "Nothing changed; measurement recorded" written in those words if that is the outcome.
- [ ] `finding_guard.py check` exits 0.

#### Edge cases

- The reports are immutable. A repair is a **new** minute-stamped report, never an edit.

#### Test scenarios

- **Unit:** both statements present in the named report.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-10: A guard constant asserts its own membership, in both directions

**Source:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-02`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-07`
**Severity/Priority:** ⚠️ medium
**Workstream:** H — guard constants
**Reasoning tier:** standard

#### Context

Two guards, one shape — `CLAUDE.md`'s shape 4, "the same, relocated into a constant".

`PROBE_CONCURRENCY_LABELS` is a 4-tuple iterated by `subTest`, and nothing asserts its length or
derives its membership. Only the **fourth** entry distinguishes the corrected probe-concurrency text
from the measured-false original — the other three occur verbatim in the old wording too. Dropping that
one entry silently removes the only coverage of `IV-06`'s repair from the previous round.

`ReMeasurementBranchTests` iterates the inline tuple `("impl-verify", "review-cycle")`; emptying it
leaves the test green with zero subtests.

#### What to do

1. Assert the membership of both constants, **both directions**: trimming an entry fails, and adding
   one without its recorded case fails.
2. Prefer deriving the discriminating label from the artifact over asserting a bare length — a length
   check catches a trim but not a swap.
3. Note that `IMPL-8` of this guide also writes `tests/test_skill_behaviour.py`; they are in different
   rounds for that reason.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`
- New files: none

#### Definition of Done

- [ ] Trimming an entry from either constant reddens a named test; **measured**, not argued.
- [ ] Adding an entry with no corresponding case also reddens.
- [ ] The existing exactly-once and governing-heading assertions still pass.
- [ ] Repository suite ≥ 506 with 0 failures; a revert probe per constant.

#### Edge cases

- A bare `assertEqual(len(...), 4)` is the weakest form that satisfies the letter of the finding. If
  that is what ships, say why the derived form was rejected.

#### Test scenarios

- **Unit:** emptied constant fails; trimmed constant fails; extra unrecorded entry fails.

#### Revert probes

- **A:** delete the fourth entry of `PROBE_CONCURRENCY_LABELS`. Predicted: the new membership assertion.
- **B:** empty `ReMeasurementBranchTests`' skill tuple. Predicted: its membership assertion.

#### Dependencies

- Blocked by: none *(scheduled after IMPL-8 for file ownership, not for logic)*
- Blocks: nothing

---

### IMPL-11: Two claims in the overview tests that are wider than the truth

**Source:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-03`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-04`
**Severity/Priority:** 💡 low
**Workstream:** I — overview test commentary
**Reasoning tier:** economy

#### Context

Two comments in `comments-overview.test.js`, both about the same coercion, both saying more than is
true.

`IV-03`: the comment asserts "no input to `groupKey` is fatal" and the round's probe row called the
coercion "total". Both are false as general JS claims — `Object.create(null)` and an object whose
`toString` throws each kill the render, verified by executing the shipped function. The Symbol
reasoning is correct; the generalisation from it is not.

`IV-04`: the collision test's comment reads as a guard, and it is not one. `groups[key]` stringifies
its key on property access regardless of what `groupKey` returns, and `order` never receives a second
entry for a colliding key — so the test passes identically with and without the fix. Reproduced twice
independently.

#### What to do

1. Narrow the totality claim to the value space that can actually reach the function — what the
   Firestore SDK can return for a document field — rather than an unqualified universal.
2. Restate the collision test's comment so it reads as **documentation of intended behaviour**, not as
   a guard, so a later reader does not count it toward revert coverage.
3. Change no assertion and no behaviour. This card edits comments only.

#### Scope

- Files: `design-prototype/tools/test/review-pages/comments-overview.test.js`
- New files: none

#### Definition of Done

- [ ] No unqualified universal about `String()` remains; the claim names its value space.
- [ ] The collision test's comment says it documents behaviour rather than guarding the coercion.
- [ ] Test count unchanged at ≥ 176 with 0 failures — **no assertion changed**.
- [ ] `npm run lint`, `npm run format:check` clean.
- [ ] The card records that it specifies **no** revert probe, and why: a comment-only change reddens
      nothing by construction, which is the honest answer rather than a manufactured probe.

#### Edge cases

- Do not "fix" the collision test into a real guard. The behaviour it describes is correct and its
  three sibling tests carry the coercion's revert coverage; turning it into a guard would duplicate
  them.

#### Test scenarios

- **Unit:** the suite is unchanged and still green — this card's effect is on a reader, not a runner.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-12: `belongsToThisPage` is a fourth in-page consumer with no cross-origin assertion

**Source:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-05`
**Severity/Priority:** 💡 low
**Workstream:** J — anchor coverage
**Reasoning tier:** standard

#### Context

`design-prototype/templates/proto-comments.js:772`'s `belongsToThisPage` uses `this.pageBase()` to
decide whether a stored thread's anchor belongs to the page being viewed — which controls pin
rendering and the orphan-flag **write**. No test configures a cross-origin `prototypeUrl` against it,
so pointing that line at `shareBase()` reddens nothing.

This is the same shape as the round's critical finding at the three navigation call sites, at lower
severity: it decides which page a pin and its write land on rather than a URL handed to
`location.assign`. `IV-01` enumerated only four consumers and this was not among them, so the card's
own "every consumer" framing is not yet literally true.

#### What to do

1. Add one assertion driving `belongsToThisPage` on a layer with a cross-origin `prototypeUrl` and an
   anchor that resolves to the current page under `pageBase()` but not under `shareBase()`.
2. Keep it a distinct route from the three existing consumer assertions — the point is that this one
   reddens on its own.

#### Scope

- Files: `design-prototype/tools/test/comments/anchor-navigation.test.js`
- Read and probe only: `design-prototype/templates/proto-comments.js`
- New files: none

#### Definition of Done

- [ ] Pointing `belongsToThisPage`'s base at `shareBase()` reddens at least one named test — measured,
      with the reddened set difference recorded.
- [ ] The existing three consumer assertions still redden **separately**; the new one does not absorb
      them.
- [ ] `npm test` ≥ 176 with 0 failures; a revert probe specified.

#### Edge cases

- The orphan-flag write is the real consequence; a test that only checks pin placement misses half of
  it. Say which half the assertion covers.

#### Test scenarios

- **Integration:** a cross-origin-configured layer, an anchor same-page under `pageBase()` only.

#### Revert probe

- Target: `design-prototype/templates/proto-comments.js`
- Payload: `belongsToThisPage`'s `this.pageBase()` → `this.shareBase()`
- Command: `cd design-prototype/tools && node --test --test-reporter=tap test/comments/anchor-navigation.test.js`
- Predicted reddened set: the new assertion

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-13: Record Surface 2's measured limits where the derivation lives

**Source:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#IV-08`
**Severity/Priority:** 💡 low
**Workstream:** K — class sweep commentary
**Reasoning tier:** economy

#### Context

The Surface-2 quoted-string extraction in `template-contract.test.js` pairs any quote character with
the next one regardless of type, and is not JS-comment-aware — while the templates' inline scripts do
contain possessive apostrophes inside JS comments ("the shell's CSS", "this page's own"). It is
**measured harmless today**: stripping JS comments first yields byte-identical token sets on all three
templates. The guard is correct by luck of content rather than by construction, and nothing says so.

#### What to do

1. Record the limit in the test's own comment: what the extraction does and does not handle, and that
   the equality with a comment-stripped derivation was measured rather than assumed.
2. Do **not** rewrite the extraction. The finding's own measurement is that it produces the right
   answer; a rewrite is a change with no defect behind it and would need its own probe.
3. If a future card widens the derivation further, the comment is where it learns to strip JS comments
   first — say that.

#### Scope

- Files: `design-prototype/tools/test/review-pages/template-contract.test.js`
- New files: none

#### Definition of Done

- [ ] The comment names both limits — quote-type-agnostic pairing, and no JS-comment awareness — and
      records the measured equality.
- [ ] The derivation itself is unchanged; the worn set is still 29 and `undeclared` still ∅.
- [ ] `npm test` ≥ 176 with 0 failures.
- [ ] The card records that it specifies no revert probe and why — a comment-only change.

#### Edge cases

- Adding an apostrophe-bearing JS comment to a template later could break the equality. Say what a
  future reader should re-measure rather than implying the limit is permanently harmless.

#### Test scenarios

- **Unit:** the suite is unchanged and green; the derived numbers are the same.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. Rounds
are composed by tier — cheapest first — then split by file ownership, **except** where the dependency
graph overrides it: IMPL-1 is `high` and blocks two `standard` cards, so it moves up (Step 4.3).

**No implementing agent runs a probe.** Every card specifies; the integrator executes, serialised
through one runner in an isolated `git clone --local` at the commit under test.

### Round 1 — `economy` (parallel)
- **Agent 1 — Workstream I: overview test commentary** — IMPL-11 — files:
  `design-prototype/tools/test/review-pages/comments-overview.test.js` — complexity: S — reasoning: economy
- **Agent 2 — Workstream K: class sweep commentary** — IMPL-13 — files:
  `design-prototype/tools/test/review-pages/template-contract.test.js` — complexity: S — reasoning: economy

### Round 2 — `high` (after Round 1) — the foundation
- **Agent 3 — Workstream A: documentation capacity** — IMPL-1 — files: `design-prototype/SKILL.md`,
  the new `references/design-prototype-*.md`, `tests/fixtures/skill-behaviour/context-budget.json`,
  `tests/test_skill_behaviour.py` — complexity: L — reasoning: high

### Round 3 — `standard` (parallel; after Round 2)
- **Agent 4 — Workstream B: retroactive probes** — IMPL-2 — files: a probe spec only — complexity: M — reasoning: standard
- **Agent 5 — Workstream C: the overview page** — IMPL-3 — files:
  `design-prototype/templates/comments.html`,
  `design-prototype/tools/test/review-pages/comments-overview.test.js` — complexity: M — reasoning: standard
- **Agent 6 — Workstream D: use-case page** — IMPL-5 — files:
  `design-prototype/templates/usecases.html` and its test file — complexity: M — reasoning: standard
- **Agent 7 — Workstream E: the demo panel** — IMPL-6 — files:
  `design-prototype/templates/proto-tools.js` and its test file — complexity: M — reasoning: standard
- **Agent 8 — Workstream F: the re-measurement branch** — IMPL-8 — files: `impl-verify/SKILL.md`,
  `review-cycle/SKILL.md`, `tests/test_skill_behaviour.py` — complexity: M — reasoning: standard
- **Agent 9 — Workstream G: confirmation** — IMPL-9 — files: none (measurement only) — complexity: S — reasoning: standard
- **Agent 10 — Workstream J: anchor coverage** — IMPL-12 — files:
  `design-prototype/tools/test/comments/anchor-navigation.test.js` — complexity: S — reasoning: standard

### Round 4 — `standard` (parallel; after Round 3)
- **Agent 11 — Workstream A: documentation capacity** — IMPL-4, IMPL-7 — requires: Workstream A of
  Round 2 — files: `design-prototype/SKILL.md`, the new `references/design-prototype-*.md`, the
  template-contract suite — complexity: M — reasoning: standard
- **Agent 12 — Workstream H: guard constants** — IMPL-10 — files:
  `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py` — complexity: S — reasoning: standard

### Round 5 (sequential) — Integration
- Execute every specified revert probe, one runner, isolated `git clone --local` checkout.
- Run the full repository gate block and the `design-prototype` gates.
- Re-measure every context-budget figure once, after all edits.
- Stage the implementation report and re-run the suite with it staged before committing.

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed.

**Why IMPL-10 is not in Round 3:** it writes `tests/test_skill_behaviour.py`, which Agent 8 owns in
Round 3. The split is file ownership, not logic — IMPL-10 depends on nothing.
**Why IMPL-4 and IMPL-7 share one agent:** both write `design-prototype/SKILL.md` and the reference
IMPL-1 creates. Same tier, same files, so one workstream rather than two rounds.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 2 | 2 | S | economy | none |
| 2 | 1 | 1 | L | high | Round 1 |
| 3 | 7 | 7 | S–M | standard | Round 2 |
| 4 | 2 | 3 | S–M | standard | Round 3 |
| 5 | 1 sequential | integration | M | standard | Round 4 |

### Gates

Repository, from the root — the block in `CLAUDE.md` `## Quality gates`, in full. Node, from
`design-prototype/tools`:

```bash
npm test            # 176 at df007fd; must not drop
npm run lint
npm run format:check
npm run test:coverage
```

### Operator gate before Round 2

IMPL-1 makes a **structural decision about `design-prototype/SKILL.md`** that IMPL-4 and IMPL-7 then
depend on, against 24 B of headroom. If its measurement shows the on-demand move cannot buy meaningful
room, that is an operator decision about the ceiling, not an implementer's — stop and report rather
than raising it silently.

## Handoff
- Source: `docs/audits/operator-findings-20260806-1300.md`, `docs/audits/operator-findings-20260806-1400.md`, `docs/audits/operator-findings-20260806-1433.md`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md`
- Scope: `docs/audits/operator-findings-20260806-1300.md#{OP-01,OP-02,OP-03}`, `docs/audits/operator-findings-20260806-1400.md#{OP-01,OP-02,OP-03,OP-04,OP-05}`, `docs/audits/operator-findings-20260806-1433.md#OP-01`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md#{IV-01,IV-02,IV-03,IV-04,IV-05,IV-06,IV-07,IV-08}`
- State: `planned`
- Evidence: `df007fd` — `cd design-prototype/tools && npm test` 176/176 at plan time; `python3 -m unittest discover -s tests -t .` 506/506; `python3 references/finding_guard.py check --root . --base HEAD` ok
- Next: `/start-impl docs/audits/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
