# Implementation Verification Report

Re-measurement pass. This is the short closure path `CLAUDE.md` documents: three cards came out
`partial` in the first verification for reasons a later commit repaired, so `impl-verify` runs on the
**original** guide a second time and re-measures each card's own DoD against the current tree. It
writes this new minute-stamped file, edits nothing committed, and writes no decision row.

## Verification moment
- **Date:** 2026-08-06 10:05:00
- **Branch:** main
- **Commit:** `37b190a` — fix: close the three DoD gaps independent verification found [IMPL-1, IMPL-6, IMPL-7]
- **Impl guide:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-impl-report-20260806-0910.md`
- **Previous verification:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md`
- **Source reports:** `docs/audits/operator-findings-20260806-0750.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 6.0.1
- **Reasoning tier applied:** This verification ran at **Opus 5** (`claude-opus-5`) with effort
  **`xhigh`**. Runtime: Claude Code, detected from the launch call this session exposes. The call
  used was `Agent`, carrying neither an `effort` nor a `model` parameter, so **both** coordinates
  collapsed to the orchestrating session's own values rather than resolving per card. The operator
  stated that session's effort verbatim as **`xhigh ultracode`**. That answer carries two things:
  **`xhigh`** is a point on the effort scale and is the effort half; **`ultracode` is a session-mode
  name and is off-scale** — recorded verbatim as such, and deliberately not folded into the model
  half to make this row read as resolved. The model half is resolved independently and by name:
  **Opus 5**. The implementation report records every one of its nineteen cards as having run at
  **Opus 5** at **`xhigh`**, so this verification runs at a tier at least as strong as the tier each
  card was implemented at, and no card ran at `economy`. Workspace mode: single agent. **All
  measurement was taken in an isolated `git clone --local` checkout pinned at `37b190a`**, not in the
  shared working tree — see `## Measurement isolation` below, which is not a stylistic choice here
  but a response to a concurrent writer measured mid-run.
- **HEAD precondition:** expected base `37b190a`; `git rev-parse HEAD` reported
  `37b190aeab34f907c2247938c4b5620ad5b4f2d5` in both the shared tree and the isolated clone. No
  mismatch.

## Measurement isolation

The shared working tree was clean at `37b190a` when this verification began (09:49:42). A first
probe round was run there and **a concurrent writer modified two tracked files under it**:
`design-prototype/templates/comments.html` at 09:51:36 and
`design-prototype/templates/proto-comments.js` at 09:52:40 — the second timestamp is *after* this
verification's last probe restore in that tree (09:52:36), so it is not a restore of mine. The
symptom was unambiguous rather than inferred: the probe reverting `needsRestore`'s base was
**refused** with `payload-absent`, because `safePageName(anchor.page, this.pageBase())` — present at
`37b190a` and read by this session minutes earlier — had become `safePagePath(…)` under it. The
edits are substantive new work (a `safePagePath` helper, a `threadsDelivered` flag, the removal of
`comments.html`'s `display:none` block) and belong to a session other than this one.

Every subsequent measurement in this report was therefore taken in
`git clone --local` of this repository, checked out at `37b190a`, with `node_modules` symlinked in —
the checkout form `references/review-lifecycle.md` prescribes, and not a worktree, whose
`core.symlinks=false` checkout would break every `{skill}/references` link. The clone's
`design-prototype/references -> ../references` symlink was confirmed to materialise, and the clone
was clean before and after every probe.

Two disclosures this owes the operator, neither of which this report can resolve on its own:

1. **This verification's probes may have destroyed some of that concurrent session's uncommitted
   work.** A probe writes a mutation and then restores its own pre-run snapshot; a write landing
   inside that window is silently reverted, and the restore still verifies byte-for-byte against the
   snapshot, so nothing reports it. The shared-tree diff as it stood at 09:53:25 is preserved at
   `scratchpad/tree-snapshot/dirty-095325.patch` outside the repository. Both files carry later
   mtimes than any restore of mine, so the visible state is the other session's; what cannot be
   established is whether an earlier edit was overwritten.
2. **The generalisation is a finding, `IV-06`.** `references/review-lifecycle.md` already forbids
   concurrent probes against a shared tree, but scopes the rule to *a round whose agents re-execute
   probes* and explicitly excuses the implementing agent ("an implementing agent specifies and never
   runs, so it is already outside this"). That excuse is what fails here: an implementing session
   does not have to run a probe to be harmed by one, or to corrupt one.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 19 |
| ✅ Implemented | 19 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 92 |
| DoD points met | 92 (100%) |
| Tests required | 19 (one reddening guard per card) |
| Tests existing | 19 (100%) |
| Tests passing | 161 / 161 |
| Branch coverage (changed files) | Node ratchet `status: passed` at 161 tests; repository floors held (`finding_guard.py` 93%, `tools/*` 89%) |
| Mutation score (changed files) | N/A — no mutation tooling in this repository |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (19 × 1.0 + 0 × 0.5) / (19 − 0) × 100 = 100%

**No card is downgraded by this report.** Every card an earlier committed verification marked
`verified` is `verified` here, so the `IV-nn` downgrade rule in `references/review-lifecycle.md`
owes nothing. The three that moved are `IMPL-1`, `IMPL-6` and `IMPL-7`, and each moved
`partial` → `verified`. **An upgrade is not a downgrade and owes no `IV-nn` row** — stated here in
as many words so a later reader does not go looking for one that was never owed. The two findings
below are new defects measured now, not regressions against any prior outcome.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | verified | `37b190a`. Bullet 3 re-measured from the tree and now met: each of the three in-page consumers reverted to the share base **separately** reddens `no in-page consumer resolves against the configured prototype URL` — probes `P1` (`location.assign`), `P2` (`history.replaceState`), `P3` (`needsRestore`). `P4` re-confirms `deepLink`'s default base. Upgraded from `partial`; not a downgrade |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-2` | verified | `37b190a`. `grep -c "showError('[^']*')"` → **0** against `8` at `c8c8255`, re-measured at this commit |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-3` | verified | `37b190a`. Coordinates written on every show, `activeThread` cleared, `.pc-close` clicked in the test; `an error popover is positioned on every show and stops tracking the last anchor` green |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-4` | verified | `37b190a`. `grep -c "belongsToThisPage"` → **2** against `0`, re-measured |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-5` | verified | `37b190a`. `getBoundingClientRect()` inside `positionPopover` → **2** against `1`, re-measured |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-6` | verified | `37b190a`. Bullet 2's second half re-derived independently: classes worn by `design-prototype/templates/*.html` minus classes `proto-review.css` declares (CSS and HTML comments stripped) = **∅**, against `{rp-main}` at `fdf4cfc`. Probe `P5` deletes the new `.rp-main` rule and reddens `the shell declares every review class the pages wear`. Upgraded from `partial`; not a downgrade |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-7` | verified | `37b190a`. The citation now has a guard: probe `P6` replaces the `docs/usecases.md` anchor with prose and reddens `the use-case page cites the developer document instead of restating it`, against 0 reddened at `fdf4cfc`. All six DoD bullets re-measured and met. Upgraded from `partial`; not a downgrade |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-8` | verified | `37b190a`. `git ls-files … \| grep -c comments.html` → **1**; suite green, no assertion touching this card was changed by the repair |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-9` | verified | `37b190a`. `grep -c 'shareLink('` in `comments.html` → **0**; `the overview links its rows with the in-page base, and the skill says so` green |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-10` | verified | `37b190a`. `loadThreads` is still two statements with the reason in a comment; `the initial thread delivery reaches a setThreads replaced after init resolved` green |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-11` | verified | `37b190a`. `grep -c "overview\|renderPins"` → **8** against `0`; `an overview page never reaches the branch that marks a thread detached` green. The guard's strength is unchanged and remains the subject of the still-open `IV-05` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-12` | verified | `37b190a`. `grep -c 'rel="stylesheet"' … index.html` → **1** against `0` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-13` | verified | `37b190a`. `grep -c 'rp-nav\[hidden\]\|rp-toolbar\[hidden\]'` → **1** against `0`; the derived `[hidden]` sweep is green with `.rp-main` newly in its `display`-declared half |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-14` | verified | `37b190a`. `grep -c "delete hydrating\["` → **1** against `0`; both hydration tests green |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-15` | verified | `37b190a`. `a directory URL is the same page as the index file it serves` and the collision test both green and untouched by the repair |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-16` | verified | `37b190a`. `a thread stored with no page belongs to no page, not to every page` green |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-17` | verified | `37b190a`. `grep -c "tools/serve.js"` → **0** against `1` |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-18` | verified | `37b190a`. `a thread with no openable pin renders the sentence instead of a link` green |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-19` | verified | `37b190a`. `the popover keeps the layer's gutter on every edge and measures the width the page really has` green |

---

## Probe results

Seven probes, re-executed by this verification against the isolated `37b190a` clone. Every baseline
was `0` red, every restore was byte-for-byte SHA-256 identical to its pre-run snapshot, and every
spec was screened for a missing target, an absent payload, an ambiguous payload (more than one
occurrence) and an inert payload before anything was measured. `tools/probe_runner.py` could
validate none of them — it resolves predicted test names only under `tests/` and every probe here is
Node-side — so no Python test name was fabricated to get a spec accepted. The directory form
`node --test <dir>/` dies with `MODULE_NOT_FOUND` in this tree, so every command names its file and
pins `--test-reporter=tap`; reddened names are taken from the TAP `not ok N - <name>` lines, never
from the spec reporter's marker lines, which also name files. `ran=` is the TAP `# tests` count.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `P1` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `location.assign(this.deepLink(thread).href);` → `location.assign(this.shareLink(thread).href);` | `node --test --test-reporter=tap test/comments/anchor-navigation.test.js` (ran=20) | match | `no in-page consumer resolves against the configured prototype URL` |
| `P2` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `history.replaceState(null, '', this.deepLink(thread).href);` → `history.replaceState(null, '', this.shareLink(thread).href);` | `node --test --test-reporter=tap test/comments/anchor-navigation.test.js` (ran=20) | match | `no in-page consumer resolves against the configured prototype URL` |
| `P3` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `safePageName(anchor.page, this.pageBase())` → `safePageName(anchor.page, this.shareBase())` | `node --test --test-reporter=tap test/comments/anchor-navigation.test.js` (ran=20) | match | `no in-page consumer resolves against the configured prototype URL` |
| `P4` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-1` | `design-prototype/templates/proto-comments.js` | `const root = base \|\| this.pageBase();` → `const root = base \|\| this.shareBase();` | `node --test --test-reporter=tap test/comments/anchor-navigation.test.js` (ran=20) | match | `a configured prototypeUrl is the base only for a link meant to be shared`; `no in-page consumer resolves against the configured prototype URL` |
| `P5` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-6` | `design-prototype/templates/proto-review.css` | `.rp-main { display: block; }\n` → *(deleted)* | `node --test --test-reporter=tap test/review-pages/template-contract.test.js` (ran=8) | match | `the shell declares every review class the pages wear` |
| `P6` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-7` | `design-prototype/templates/usecases.html` | `<a href="docs/usecases.md">docs/usecases.md</a> — this page cites it rather than duplicating it.` → `the developer document — this page cites it rather than duplicating it.` | `node --test --test-reporter=tap test/review-pages/template-contract.test.js` (ran=8) | match | `the use-case page cites the developer document instead of restating it` |
| `P7` | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#IMPL-6` | `design-prototype/tools/test/review-pages/template-contract.test.js` | `matchAll(/class="([^"]*)"/g)` → `matchAll(/class="(zzz[^"]*)"/g)` | `node --test --test-reporter=tap test/review-pages/template-contract.test.js` (ran=8) | match | `the shell declares every review class the pages wear` |

`P7` is the vacuity probe, not a revert probe: it empties the new sweep's **derived subject set**
rather than reverting a fix, and the `worn.size >= 15` floor reddens. That closes the shape
`CLAUDE.md` names as "a sweep listing only already-clean files" and its relocated cousin — a guard
that iterates a derivation reports nothing when the derivation is empty.

`P1`, `P2` and `P3` are the three call sites `IV-01` measured as unguarded. Each reddens **on its
own**, so no half hides behind another, which is exactly what the first verification could not
find and the DoD's "asserted, not inspected" demands.

**A first probe round was run in the shared working tree before the concurrent writer was
discovered, and is not tabled here.** Its results are not admissible as measurements of `37b190a`:
`P3` was `refused` (`payload-absent`) there because the subject text had changed under it, and the
other six ran against `37b190a` plus another session's uncommitted edits. Every probe above was
re-run from scratch in the isolated clone.

---

## Per-card verification

Only the three re-measured cards carry a full section. The sixteen already `verified` are
re-measured in the table above; `37b190a` is `+90 −0` over three files (one CSS rule and two test
files) with no deletion anywhere, so no assertion any of them rests on could have weakened, and each
one's expected-effect reading was re-run at this commit and returned its recorded value.

### IMPL-1 — Split the in-page link base from the shareable one ✅

**Status:** `partial` → **`verified`**. The bullet the first verification refused is now met and
measured, from the tree, by reverting each of the three call sites separately.

**DoD checklist:**
- [x] The in-page builder returns the `proto.example.test` href for `m-index.html` on a layer
      configured with `canonical.example.test` — asserted at
      `design-prototype/tools/test/comments/anchor-navigation.test.js:232`, and `P4` reddens it
- [x] The shareable builder returns the `canonical.example.test` href on the same layer — the two
      are demonstrably different functions, `…anchor-navigation.test.js:240`
- [x] **No `replaceState`, `location.assign` or `needsRestore` path can be reached with the
      configured base — asserted, not inspected.** Now met. `no in-page consumer resolves against
      the configured prototype URL` (`…anchor-navigation.test.js:561`) drives all three on one layer
      carrying a cross-origin `prototypeUrl`, and each reverts red on its own: `P1`, `P2`, `P3`.
      I checked the three assertions are not one assertion wearing three hats — they are reached by
      three different routes. `location.assign` is reached with a `restoringThread`, whose `lang`
      makes `needsRestore` true. `history.replaceState` is reached with a `pageOnlyThread` on the
      page being viewed, where `needsRestore` is false. `needsRestore` itself is separated by the one
      input on which the two bases actually disagree — an anchor stored on the configured origin,
      which `pageBase()` refuses (so no navigation) and `shareBase()` accepts as a different page
      (so a spurious one). Without that third input the two bases agree and the assertion would pass
      either way; with it, `P3` is red
- [x] A Node test fails when either half is pointed back at the other base — `P4` reddens two tests
- [x] `npm test` **161** (≥ 151), `npm run lint`, `npm run format:check` pass

**Tests:** Unit ✅. Integration ✅ — the card's own named integration scenario ("`openThread` on a
cross-origin-configured layer opens the thread and writes history without throwing") is now the
test that exists, which is what the first verification recorded as missing.

**Edge cases:** ✅ `prototypeUrl` absent, empty or non-http(s) falls back to the page base
(`…anchor-navigation.test.js:253-262`); ✅ an exotic `location.href` still resolves through
`httpUrl`'s fallback.

**Architecture:** ✅ `design-prototype/templates/proto-comments.js`, unchanged by the repair — the
repair added only the assertion the bullet asked for. The behaviour was already correct; what was
missing was the guard, and that is what landed.

---

### IMPL-6 — Ship a reviewer-facing changelog page ✅

**Status:** `partial` → **`verified`**. `rp-main` is now declared.

**DoD checklist:**
- [x] `git ls-files design-prototype/templates/ | grep -c changelog.html` → **1** against `0`
- [x] **The page links the shared stylesheet and uses only `.rp-*` classes the shell defines.** Both
      sides derived independently of the shipped test, and deliberately more widely than it: the
      **used** side collects every `rp-*` token from `class="…"` attributes *and* from quoted class
      strings inside the inline scripts of all four templates, with HTML comments stripped; the
      **declared** side takes every `.rp-*` token from `proto-review.css` selectors with CSS
      comments stripped, so the canonical-markup comment at line 43 cannot be mistaken for a rule.
      Result: 29 classes worn, 30 declared, **undeclared = ∅**. At `fdf4cfc` the same derivation
      returned `{rp-main}`. `changelog.html`'s own 21 classes are all declared. `P5` deletes the new
      rule and reddens the guard
- [x] Opened over `file://` it shows the note instead of sitting empty
- [x] A Node contract test fails if a template using the shared classes stops linking the sheet
- [x] `design-prototype/SKILL.md` names the page and `changelog.json`; the byte delta is stated in
      the implementation report in aggregate for the four `SKILL.md` cards
- [x] Gates pass, including the `design-prototype` phase-contract suites under `tests/`

**Tests:** Unit ✅ — and the new sweep is not vacuous: `P7` empties its subject set and the
`worn.size >= 15` floor fires. Its live subject set is 24.

**Edge cases:** ✅ absent `changelog.json` reports rather than errors; ✅ a malformed entry does not
blank the page (`entry || {}`, defaulted fields).

**Architecture:** ✅ The new rule is `display: block` on an element that is already a block, so it
adds no appearance. The comment beside it states the two reasons it exists anyway, and the second is
load-bearing: a class with no `display` of its own can never enter the derived `[hidden]` sweep's
subject set, so declaring it is what makes it reachable by `IMPL-13`'s guard. The `[hidden]` sweep
stays green with `rp-main` newly in its `display`-declared half, which confirms no page toggles
`rp-main` through `hidden` today.

**Notes:** the new guard's subject set is derived from `class="…"` attributes only, so five classes
applied through the inline scripts sit outside it. That is a narrowness in the guard, not a failure
of this bullet — the bullet is about the artifact, and the artifact is clean on the wider
derivation. Carried as `IV-07`.

---

### IMPL-7 — Ship a reviewer-facing use-case page ✅

**Status:** `partial` → **`verified`**. The card's DoD was already met in the artifact; what was
missing was the round's own condition — "a card is done when reverting its change reddens a named
test", with the `docs/usecases.md` citation named by the card's own Revert probe as that subject.
It now reddens.

**DoD checklist:**
- [x] `git ls-files design-prototype/templates/ | grep -c usecases.html` → **1** against `0`
- [x] The page links the shared stylesheet and carries the same `file://` note mechanism
- [x] **It links to `docs/usecases.md` rather than duplicating its content — and is now guarded.**
      `design-prototype/templates/usecases.html:88`. `P6` replaces the anchor with prose naming no
      path and reddens `the use-case page cites the developer document instead of restating it`; at
      `fdf4cfc` the same payload reddened 0 of 158
- [x] A Node contract assertion covers the page the same way it covers its siblings
- [x] `design-prototype/SKILL.md` names the page and `usecases.built.json` (PHASE 12)
- [x] Gates pass

**Tests:** Unit ✅ 1/1 for the citation, plus the shared contract assertions.

**Edge cases:** ✅ opt-in absence is handled at the scaffold level; ✅ the page does not re-validate
generator errors.

**Architecture:** ✅

**Notes:** the assertion is literal (`/<a\s+href="docs\/usecases\.md"/`) rather than derived, where
`IV-03`'s recommendation preferred derived "where possible". A citation of one fixed path has no
second side to derive from, so literal is the honest form here and this is not carried as a finding.
The disclosure half of `IV-03` — the implementation report's "nineteen probes, nineteen matches"
heading covering eighteen cards — is a statement inside a committed, immutable report and is not
repairable by any change to the tree; it is noted, not re-minted.

---

## Holistic audit

### Consistency across cards — ✅

The repair is additive and touches no behaviour: one CSS rule that changes no appearance, and two
test files. The two link kinds remain consistent between the layer, the overview and `SKILL.md`, and
the contract test still binds the sentence to the code. Page identity still goes through one helper
used on both sides of every comparison.

`IV-02` (the `localeCompare` crash on a non-string `anchor.page`) and `IV-05` (the write-count proxy
in `IMPL-11`'s guard) were **not** re-measured as fixed and are **not** re-minted here under new
IDs — they remain open at their original refs and are the subject of a separate guide.

### Regressions — ✅

Measured in the isolated `37b190a` clone. `npm test` → **161/161**, 0 failures (158 at `fdf4cfc`,
+3 from the repair). `npm run lint` and `npm run format:check` clean. `npm run test:coverage` →
receipt `design-prototype/node-coverage-receipt/v1`, `status: passed`, 161 tests. Repository suite
**505/505**; `references/finding_guard.py` 93% against the 91% floor, `tools/*` 89% against 83%.
`ruff format --check` (105 files), `ruff check`, `mypy` (4 files), `shellcheck --severity=error` and
`python3 tools/skill_payload_budget.py` all pass. `finding_guard.py check --root . --base HEAD` →
`ok (404 findings, 202 cards, 191 open); compared 370 of 370 artifacts`. The same gates were re-run
in the shared tree with **this report staged** — `tracked_markdown_records()` reads `git ls-files`,
so an unstaged report is invisible to every content-level gate — and returned 505/505, the same two
coverage figures, and `ok (406 findings, 202 cards, 190 open); compared 371 of 371 artifacts`.

`git diff fdf4cfc 37b190a --stat` is `3 files changed, 90 insertions(+)` with **no deletions**, so no
existing assertion was weakened or removed. Every one of the nineteen cards' expected-effect readings
was re-run at this commit and returned its recorded value; none moved.

No card an earlier committed report marked `verified` is downgraded, so no `IV-nn` row is owed on
the downgrade rule. Three cards moved `partial` → `verified`, which is an upgrade and owes none
either.

### Missed aspects — ✅

All nineteen `OP-nn` rows remain covered by exactly one card each and every card has an outcome row
above. `OP-01`, `OP-06` and `OP-07` were the three still open on a `partial`; they close on this
report's `verified` rows, and `finding_guard.py open` no longer lists any of the three. Measured with
this report staged, the open set goes **191 → 190**: minus those three, plus the two findings below.
That is the progress measure `CLAUDE.md` calls for — the open **set**, not its count, because a round
can close as much work as it opens, and this one nearly does.

### Implementation cleanliness — ✅

No debug code, no commented-out blocks, no bare TODOs in the three changed files. Each addition
carries a comment stating the defect it prevents rather than restating what it does. The repair's
commit message names the three findings it closes and the suite delta.

### Quality metrics — ✅

Node ratchet passed at 161 tests; both repository coverage floors held. No mutation tooling is
configured, so no mutation score is available.

### Security & performance of new code — ✅

The repair adds no runtime code path. The one CSS rule is inert by construction. The security
property the round rests on — `anchor.page` resolved before it is judged, against a base derived
from `location` and never from the store — is now **asserted at every one of its four consumers**
rather than at one, which is a strict improvement in the guarantee's durability and the whole point
of `IV-01`.

### Process — ⚠️

A concurrent writer modified the shared working tree during this verification's first probe round.
See `## Measurement isolation`; carried as `IV-06`.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-06 | Process gap | ⚠️ med. | holistic | `references/review-lifecycle.md:169-175` | The probe-concurrency rule forbids *probes* running concurrently against a shared tree and then excuses the implementing agent outright: "an implementing agent specifies and never runs, so it is already outside this". Measured here, that excuse is false in the direction the rule does not consider. A verification's probes and a *separate* session's ordinary edits shared this tree: two tracked files were rewritten at 09:51:36 and 09:52:40 while probes were mutating and restoring the same directory, and the symptom surfaced only as a `payload-absent` refusal on a payload that exists at the commit under test. The hazard is symmetric and silent both ways — a probe's restore reverts whatever landed inside its mutation window, and `tools/probe_runner.py` verifies the restore against **its own snapshot**, so a destroyed concurrent write is indistinguishable from a clean restore. This is the same "the tree stayed clean and the numbers were fiction" shape the rule already names, reached from the direction it excludes. `tests/test_runtime_execution_contract.py:256` does pin the bullet, but only through three labels — "never run concurrently against a shared one", "`git clone --local`, not a worktree", "the numbers were fiction" — none of which is the scoping clause, so the excuse can be rewritten, or silently kept wrong, without reddening anything | Restate the rule as a property of the **tree**, not of the agents: while any probe runs, no other session writes to that checkout. Drop the implementing-agent excuse or narrow it to "an implementing agent that is not writing to the probed tree". Make the isolated `git clone --local` checkout the default for a verification that re-executes probes rather than the fallback, and add the corrected scoping clause to `PROBE_CONCURRENCY_LABELS` so the half that was wrong is the half a revert reddens |
| IV-07 | Weak guard | 💡 low | IMPL-6 | `design-prototype/tools/test/review-pages/template-contract.test.js` | `the shell declares every review class the pages wear` derives its **worn** side from `class="…"` attributes only. Five of the twenty-nine `rp-*` classes the templates actually apply are set from the inline scripts through `el(tag, className, …)` and are therefore outside the subject set: `rp-body` (`changelog.html`, `comments.html`), `rp-links` (all three review pages), and `rp-tag` / `rp-tag-done` / `rp-tag-open` (`comments.html`). All five are declared today, so the guard is right about the tree — but a future JS-applied class, or a rename of one of those five in the stylesheet, is invisible to it. `IV-04`'s recommendation asked for a sweep that fails "when a template uses an `.rp-*` class the shell declares no rule for"; the sweep covers 24 of the 29 such uses | Extend the worn-side derivation to quoted class strings inside the templates' own `<script>` blocks — a token matching `^rp-[a-z0-9-]+$` inside a quoted string is a class use — and raise the `worn.size` floor accordingly. Add one of the five as a deliberate subject so the widened derivation has something that could fail |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-1005.md#IV-06` | the scope `references/review-lifecycle.md`'s probe-concurrency bullet gives itself, and whether any test pins that scope | `sed -n '169,175p' references/review-lifecycle.md`, then `grep -rn "implementing agent specifies and never runs" tests/ references/` | the bullet excuses a non-probing writer by name — "An implementing agent specifies and never runs, so it is already outside this; a round whose agents re-execute probes owes the rule" — and the `grep` returns exactly one hit, `references/review-lifecycle.md:174`, with none under `tests/`: the clause is unpinned, while `tests/test_runtime_execution_contract.py:256` pins three other labels from the same bullet |
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-1005.md#IV-07` | the count of `rp-*` classes applied by `design-prototype/templates/*.html` that lie outside the subject set of `the shell declares every review class the pages wear` | strip HTML comments from each template; collect `rp-*` tokens from `class="…"` attributes (the shipped sweep's set) and separately from every quoted string whose token matches `^rp-[a-z0-9-]+$` (the wider set); subtract | **5** — `rp-body`, `rp-links`, `rp-tag`, `rp-tag-done`, `rp-tag-open`; shipped subject set 24, wider set 29 |

## Recommendation

⚠️ **Requires fixes** — but not of this guide. All nineteen cards are `verified`, all 92 DoD points
are met, and the three the repair targeted moved `partial` → `verified` on evidence measured from
the tree rather than read from the repair's own claims. `IMPL-1`'s bullet was the one that mattered
and it is the one that is now genuinely closed: the round's single critical finding, `OP-01`, can no
longer be reintroduced at any of its four call sites without reddening a named test, and each of the
four reddens separately.

What remains open is other work: `IV-02` and `IV-05` from the first verification, untouched here and
already headed for their own guide, plus the two findings this pass emits. `IV-06` is the one worth
acting on soon — it is not about this round's code at all, but about a rule in
`references/review-lifecycle.md` that reads as enforced and, in the direction measured today, is
not. Its cost is measured in other sessions' uncommitted work, silently.

Run `/impl-guide docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-1005.md`
to turn `IV-06` and `IV-07` into cards, or fold them into the guide already being written for
`IV-02` and `IV-05`.

## Suggested CLAUDE.md Updates

### Known Issues Updates

Remove nothing: none of this round's subjects is recorded there. One addition is warranted under
`## Gotchas`, and it generalises past this round:

- **A probe's isolation is a property of the checkout, not of who is running.**
  `references/review-lifecycle.md` bars concurrent *probes* and excuses the implementing agent
  because it "specifies and never runs". Measured on 2026-08-06: a verification's probes and another
  session's ordinary edits shared one tree; the tell was a `payload-absent` refusal on a payload
  that exists at the commit under test, and the silent half is that a restore verified against the
  runner's **own** snapshot cannot distinguish a clean restore from one that reverted somebody
  else's uncommitted work. Measure a round against a `git clone --local` at the commit under test
  whenever anything else might be writing.

### Pattern Clarifications

- `## Gotchas`, "derive a regression guard from the invariant": the guard added for `IV-04` derives
  its subject set from the artifact, which is the right shape, and still narrows it by *how* the
  class reaches the DOM — an attribute is swept, an `el(tag, className)` call is not. When a
  derivation has to choose a syntactic surface, say which surfaces it covers and floor the count, or
  the eighth shape of a vacuous guard is "derived, but from only one of the places the fact lives".

### New Patterns to Document

- **A `partial` closed by re-measurement carries its own upgrade language.** Three cards moved
  `partial` → `verified` here. Because closure is an optimistic union with no ordering, an upgrade
  looks structurally identical to a contradiction, and the only thing that tells a later reader it
  owes no `IV-nn` row is the report saying so. Say it in the completion-score section, not only in
  the card evidence.

## Suggested Memory Updates

None. Nothing personal or preference-shaped surfaced that is not already recorded.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-1005.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-impl-report-20260806-0910.md`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md`
- Scope: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19}`, IV-06, IV-07
- State: `verified`
- Evidence: `37b190a` — measured in an isolated `git clone --local` checkout at that commit: `cd design-prototype/tools && npm test` 161/161, `npm run lint`, `npm run format:check`, `npm run test:coverage` (`status: passed`, 161 tests) all clean; repository suite 505/505 with `finding_guard.py` at 93% and `tools/*` at 89%; `ruff format --check`, `ruff check`, `mypy`, `shellcheck --severity=error` and `tools/skill_payload_budget.py` clean; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (404 findings, 202 cards, 191 open)`; seven probes re-executed, seven match, every tree restored byte-for-byte. Re-run in the shared tree with this report staged: 505/505 and `ok (406 findings, 202 cards, 190 open); compared 371 of 371 artifacts`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-1005.md`
