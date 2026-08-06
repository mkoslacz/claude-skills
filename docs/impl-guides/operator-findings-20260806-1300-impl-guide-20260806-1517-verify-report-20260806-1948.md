# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-06 19:48:52
- **Branch:** main
- **Commit:** `b9fbbf0b74f97b9d1c5128e71636b2718ac41f78` — chore: bump version to 6.1.0 [post-impl]
- **Impl guide:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-impl-report-20260806-1857.md`
- **Source reports:** `docs/audits/operator-findings-20260806-1300.md`, `docs/audits/operator-findings-20260806-1400.md`, `docs/audits/operator-findings-20260806-1433.md`, `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 6.1.0
- **Reasoning tier applied:** this verification ran at **Opus 5**, session effort **`xhigh`** (the orchestrator's own live value, stated in the launch brief, not read from a settings file). The implementation report records the implementing tiers: `economy` → Haiku 4.5 with no `effort` parameter for IMPL-11 and IMPL-13; `high` → Opus 5 at `xhigh` for IMPL-1; `standard` → Sonnet 5 at `xhigh` for the other ten. Verification is at or above every one of those, and never `economy`, per `references/runtime-execution.md`.

This is **not** a re-measurement pass: no earlier verification report exists for this guide, so Step 2's
per-card walk ran for all thirteen cards and nothing abstained.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 13 |
| ✅ Implemented | 9 (69%) |
| ⚠️ Partial | 4 (31%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 61 |
| DoD points met | 56 (92%) |
| Tests required | 13 |
| Tests existing | 13 (100%) |
| Tests passing | 519 / 519 repository, 199 / 199 Node |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 91); `tools/*` 89% (floor 83); Node coverage receipt `passed` at 199 tests |
| Mutation score (changed files) | N/A — no mutation tooling configured; revert probes are this repository's substitute, and 21 of them were re-executed independently here |
| New findings (holistic audit) | 7 |

## Completion score: 85%

(9 × 1.0 + 4 × 0.5) / 13 × 100 = 84.6%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-1` | verified | 6/6 DoD at `b9fbbf0`. Live `invocation_bytes('design-prototype')` = **49,881 B** against an unchanged **51,000 B** ceiling — headroom 1,119 B, and the fixture records 49,881 byte-exactly. `VP-P1` and `VP-P2` both redden the new contract assertions independently |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-2` | partial | 3/4 DoD. Nine specs exist and all nine mechanisms are independently confirmed to redden (`VP-05b`, `VP-06`, `VP-09`, `VP-15`, `VP-16`, `VP-17` here). The DoD bullet demanding **9 rows, 9 `match`** is met at 9 rows, **8 match, 1 mismatch** — re-measured and reproduced by this verification. See `IV-01`, `IV-02` |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-3` | partial | 4/5 DoD. Every grep target met (`history.replaceState = ` → 0, `loadDetail` → 4, `data-c` → 2, `proto-discussion.js` → 1); the re-ordered-fixture test is real and `VP-08` reddens it. Half A's spec `PROBE-A3` was refused `payload-ambiguous`, so "revert probes specified for both halves" is unmet. The mechanism is nonetheless guarded — `VP-01` `match` here. See `IV-03` |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-4` | verified | 5/5 DoD. The rule names the four surfaces in `design-prototype/SKILL.md:38-42` and `references/design-prototype-review-pages.md`; the guard derives its subject set from `readdirSync(TEMPLATES)`; `VP-14` reddens it on a Polish translation |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-5` | verified | 5/5 DoD. `VP-07` (thumbnail/overlay) reddens 6, `VP-10` (export branch) 1, `VP-11` (missing-capture fallback) 1. Focus return and Escape/close dismissal each carry their own test |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-6` | partial | 4/5 DoD. Review-page references 0 → 3, `global.fetch(` 0, `?nopanel=1` still returns first. `PROBE-A6` was refused `payload-ambiguous`, so "a revert probe specified" is unmet; the navigation is nonetheless guarded — `VP-02` `match` here. See `IV-03`, and `IV-05` for the documentation this removal left false |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-7` | verified | 5/5 DoD. `VP-P7` and `VP-P8` redden the route and the boundary separately; the `description:` frontmatter is byte-identical to `c69be5a` |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-8` | verified | 6/6 DoD. Step 2 now carries the exemption clause, both files state the selection rule, the `not checked` abstention and the regression exemption; `VP-P3` and `VP-P4` redden one subTest each, per file, per half |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-9` | partial | 2/4 DoD. The substance holds and **this verification measured it**: both statements are present in `…-impl-report-20260806-1452.md:53` and `:60`, and `git log c731e3f..HEAD` and `git log 254b13f..HEAD` over the two named reports are both empty. Neither the quoted sentences nor the git check appears in any artifact the round produced. See `IV-04` |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-10` | verified | 4/4 DoD. `VP-P5` and `VP-P6` redden the new membership assertions; the additive direction is closed by `len(...) == 4` plus the paragraph-scoped occurrence check, and by the derived equality for `SKILLS`. The edge case's "say why the derived form was rejected" is answered in the test docstring |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-11` | verified | 5/5 DoD. `git show a2ccb04` over that file is comment-only — no assertion, no fixture, no behaviour changed; both overclaims are narrowed |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-12` | verified | 3/3 DoD. `VP-13` reddens **exactly one** test, so the new assertion neither absorbs nor is absorbed by the three existing consumer assertions; the test's own comment names the orphan-write half it covers |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-13` | verified | 4/4 DoD. The extraction is byte-identical to `c69be5a`; re-derived independently here the worn set is **34** and `undeclared` is **∅**. The count moved from 29 only because sibling card IMPL-5 legitimately added five `rp-shot-*` classes, and the integrator updated the recorded figure with it |

---

## Probe results

Every row below was re-executed by this verification, independently of the implementation round, in
an isolated `git clone --local` at `b9fbbf0`. The clone's baselines were 519/519 repository and
199/199 Node before the first mutation, and every target was restored and compared byte-for-byte
after each run. `Reddened` is the **set difference** against that same command's own baseline.
Python probes ran through `python3 tools/probe_runner.py --spec {file}.json`; Node probes cannot be
validated by that runner (predicted names must resolve under `tests/`) and were measured by hand
through a snapshot/mutate/run/restore/`cmp` driver whose baseline collection is proven before the
difference is taken.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VP-01` | `…#IMPL-3` | `design-prototype/templates/comments.html` | `Promise.resolve(layer.loadDetail(thread))` → `Promise.resolve(layer.openThread(thread))` | `node --test --test-reporter=tap test/review-pages/comments-overview.test.js` | match | `a delivered thread has its detail fetched through loadDetail, and history.replaceState is never touched`; `a thread whose detail fetch fails is fetched again on the next delivery` |
| `VP-02` | `…#IMPL-6` | `design-prototype/templates/proto-tools.js` | `const reviewPages = [changelog, usecases, comments].filter(Boolean);` → `const reviewPages = [];` | `node --test --test-reporter=tap test/review-pages/panel-navigation.test.js` | match | `the panel links to the three review pages, carrying a non-default demo state`; `a string config overrides the href, an object config overrides the label`; `a caller-supplied href already carrying nopanel=1 does not carry it across the hop`; `a page opened from file:// still builds the review-page links, and nothing fetches` |
| `VP-03` | `…#IMPL-3` | `design-prototype/templates/proto-discussion.js` | `global.protoDiscussion = { mount: mount };` → prefixed with `var db = getFirestore(global.firebaseApp);` | `node --test --test-reporter=tap test/review-pages/template-contract.test.js` | match | `the overview reads one store through one layer, and starts no client of its own` |
| `VP-04` | `…#IMPL-1` | `references/design-prototype-review-pages.md` | `## The comment overview page` → `## The comment page` | `node --test --test-reporter=tap test/review-pages/template-contract.test.js` | match | `the overview links its rows with the in-page base, and the skill says so` |
| `VP-05` | `…#IMPL-2` | `design-prototype/templates/proto-comments.js` | `loadDetail`'s four-line body → `return thread;` | `node --test --test-reporter=tap test/review-pages/inline-discussion.test.js` | mismatch | ∅ — the assertion pins the return-value contract only; see `IV-02` |
| `VP-05b` | `…#IMPL-2` | `design-prototype/templates/proto-comments.js` | `loadDetail`'s four-line body → *(deleted)* | same command | match | `the real loadDetail answers a summary the store cannot detail, and short-circuits one it already has` |
| `VP-06` | `…#IMPL-2` | `design-prototype/templates/proto-comments.js` | `resolveThread`'s `return this.store.resolve(…)` → `return null;` | same command | match | `resolving an open thread reaches the store through the layer` |
| `VP-07` | `…#IMPL-5` | `design-prototype/templates/usecases.html` | `shotWrap.appendChild(trigger);` → `shotWrap.appendChild(img);` | `node --test --test-reporter=tap test/review-pages/usecase-capture.test.js` | match | `a use case renders its capture behind a clickable trigger, not a bare <img>`; `clicking the trigger opens one overlay showing the same capture`; `two use cases share one overlay, each opening its own capture`; `Escape dismisses the overlay and returns focus to the trigger`; `the close button dismisses the overlay and returns focus to the trigger`; `a click on the backdrop closes the overlay; a click on the capture itself does not` |
| `VP-08` | `…#IMPL-3` | `design-prototype/templates/comments.html` | `card.setAttribute('data-c', 'th-' + thread.id);` → `card.setAttribute('data-c', 'th-' + (order.length + 1));` | `node --test --test-reporter=tap test/review-pages/comments-overview.test.js` | match | 9 tests, including `data-c on a row comes from the thread's own id, not from where it lands in a delivery` and `a row carries its own thread id as data-c, and a remark anchored to it renders in its discussion section`. Reddens too widely — `order` is out of scope at that point, which is the same defect the round recorded for `PROBE-11`'s first spelling |
| `VP-09` | `…#IMPL-2` | `design-prototype/templates/proto-comments.js` | `startThread`'s `this.store.add(…)` body → `return null;` | `node --test --test-reporter=tap test/review-pages/inline-discussion.test.js` | match | `a new comment reaches the store anchored to its entry, and is not shown before it does` |
| `VP-10` | `…#IMPL-5` | `design-prototype/templates/usecases.html` | `if (EXPORT) {` → `if (false) {` | `node --test --test-reporter=tap test/review-pages/usecase-capture.test.js` | match | `under ?nopanel=1 the capture renders plainly and no overlay is built at all` |
| `VP-11` | `…#IMPL-5` | `design-prototype/templates/usecases.html` | `img.onerror = tryNext;` → `img.onerror = null;` | same command | match | `the missing-capture fallback renders once every candidate has 404d, and the trigger is gone with it` |
| `VP-12` | `…#IMPL-6` | `design-prototype/templates/proto-tools.js` | `withCarryQS(withoutQueryParam(p.href, 'nopanel'), qs)` → `withoutQueryParam(p.href, 'nopanel')` | `node --test --test-reporter=tap test/review-pages/panel-navigation.test.js` | match | `the panel links to the three review pages, carrying a non-default demo state`; `a caller-supplied href already carrying nopanel=1 does not carry it across the hop` |
| `VP-13` | `…#IMPL-12` | `design-prototype/templates/proto-comments.js` | inside `belongsToThisPage` only: `const base = this.pageBase();` → `const base = this.shareBase();` | `node --test --test-reporter=tap test/comments/anchor-navigation.test.js` | match | `belongsToThisPage judges the page being viewed against pageBase(), not shareBase()` |
| `VP-14` | `…#IMPL-4` | `design-prototype/templates/proto-discussion.js` | `Sign in to comment.` → `Zaloguj się, aby skomentować.` | `node --test --test-reporter=tap test/review-pages/template-contract.test.js` | match | `reviewer-facing chrome carries no Polish, Hungarian or Romanian diacritic` |
| `VP-15` | `…#IMPL-2` | `design-prototype/templates/proto-comments.js` | `threadsAt`'s `thread.anchor.selector === selector &&` clause → *(removed)* | `node --test --test-reporter=tap test/review-pages/inline-discussion.test.js` | match | `a thread is listed under its own entry and under no other` |
| `VP-16` | `…#IMPL-2` | `design-prototype/templates/proto-discussion.js` | `if (layer.user) foot.appendChild(composer(null));` → `foot.appendChild(composer(null));` | same command | match | 9 tests, including `a signed-out reader is told to sign in rather than given a box that cannot post` |
| `VP-17` | `…#IMPL-2` | `design-prototype/templates/proto-discussion.js` | the `hydrating` once-per-thread guard → *(removed)* | same command | match | `a thread whose bodies have not arrived asks for them once and says it is waiting` |
| `VP-18` | `…#IMPL-2` | `design-prototype/tools/test/review-pages/inline-discussion.test.js` | `{ filename: modulePath }` → `{ filename: 'proto-discussion.js' }` | `node quality/run-node-coverage.js` (hand-measured) | mismatch | `COVERAGE_REGRESSION: proto-discussion.js lines 78.34% < 90.78%`, exit 0 → 1; `COVERAGE_SCOPE_MISSING` never printed. Reproduces the round's `PROBE-09` exactly |
| `VP-P1` | `…#IMPL-1` | `references/design-prototype-review-pages.md` | the `Never derive it from the entry's position…` sentence → *(deleted)* | `python3 tools/probe_runner.py --spec vp-py.json` (`python3 -m unittest tests.test_skill_behaviour`, ran=101) | match | `test_the_reference_says_where_each_page_takes_its_anchor_from` |
| `VP-P2` | `…#IMPL-1` | `design-prototype/SKILL.md` | `Only when the prototype builds one of them, …` → `You must read …` | same runner and command, ran=101 | mismatch | `test_the_reference_is_cited_and_stays_off_the_mandatory_path`, `test_no_invocation_exceeds_its_family_ceiling`, `test_the_recorded_family_maximum_matches_a_live_remeasure`. The prediction named only the first; the other two are the documented mandatory-path blast radius. The guard under test is proven |
| `VP-P3` | `…#IMPL-8` | `impl-verify/SKILL.md` | the regression-exemption sentence → *(deleted)* | same runner and command, ran=101 | match | `test_each_file_states_the_regression_exemption_half` |
| `VP-P4` | `…#IMPL-8` | `review-cycle/SKILL.md` | the scope/selection sentence → *(deleted)* | same runner and command, ran=101 | match | `test_each_file_states_the_scope_half` |
| `VP-P5` | `…#IMPL-10` | `tests/test_runtime_execution_contract.py` | `    "binds the checkout, not the role",` → *(deleted)* | `python3 tools/probe_runner.py --spec vp-py.json` (`python3 -m unittest tests.test_runtime_execution_contract`, ran=41) | match | `test_probe_concurrency_labels_membership_both_directions` |
| `VP-P6` | `…#IMPL-10` | `tests/test_skill_behaviour.py` | `SKILLS = ("impl-verify", "review-cycle")` → `SKILLS = ()` | same runner (`python3 -m unittest tests.test_skill_behaviour`, ran=101) | match | `test_skills_membership_is_derived_both_directions` |
| `VP-P7` | `…#IMPL-7` | `references/design-prototype-review-pages.md` | `6. **The bridge.**` → `6. **A step.**` | same runner (`python3 -m unittest tests.test_design_prototype_scaffold_contract`, ran=5) | match | `test_comment_to_release_route_is_named_end_to_end` |
| `VP-P8` | `…#IMPL-7` | `references/design-prototype-review-pages.md` | the boundary clause `a comment dump is not a review and opens no case;` → *(deleted)* | same runner and command, ran=5 | match | `test_comment_to_release_boundary_travels_with_the_route` |

**26 probes: 26 measured, 23 `match`, 3 `mismatch`, 0 `refused`, 0 `restore-failed`.** Every target
was restored and `cmp`-verified byte-for-byte. Two of the three mismatches are informative rather
than adverse: `VP-P2`'s prediction was incomplete in exactly the way `CLAUDE.md` records for a
mandatory-path target, and `VP-18` reproduces the round's own honestly-recorded `PROBE-09`. The
third, `VP-05`, is a real coverage gap and is `IV-02`.

---

## Per-card verification

### IMPL-1 — Documentation capacity for `design-prototype`, and the inline-discussion module it must carry ✅

**Status:** The structural move landed as the card demanded: the review-page contract lives in a new
`references/design-prototype-review-pages.md` (10,922 B), cited from five places in `SKILL.md`, none
of which enters the mandatory path.

**DoD checklist:**
- [x] `grep -c "proto-discussion" design-prototype/SKILL.md` → **1**; the reference adds **2** more. All four facts are stated: the module exists (`references/design-prototype-review-pages.md:42`), `mount(layer)` takes the elements carrying `data-c` (`:65`), `data-c` comes from the data because the pages are regenerated (`:80-88`), and the layer is started `overview: true` beside it (`:69`).
- [x] `invocation_bytes('design-prototype')` = **49,881 B** ≤ 51,000 B, headroom **1,119 B**. The card called 24 B "the problem, not the target"; this is a 46× improvement on it.
- [x] Cited conditionally, verified by re-measuring rather than by reading the sentence — `mandatory_references()` and `invocation_files()` both exclude it, and `VP-P2` proves the assertion fires when the citation is made unconditional.
- [x] `DesignPrototypeReviewPagesTests` in `tests/test_skill_behaviour.py` fails when the documentation goes (`VP-P1`) or the citation is unconditioned (`VP-P2`). The revert probe was specified and is executable.
- [x] `tests/fixtures/skill-behaviour/context-budget.json` records `design` at 49,881 B, equal to the live measure. The ceiling did **not** move, so no rationale was owed.
- [x] `python3 tools/skill_payload_budget.py` exits 0; repository suite **519** with 0 failures; `ruff format --check` (106 files), `ruff check`, `mypy` all clean; `finding_guard.py check` ok.

**Tests:** Unit ✅ 6/6 new assertions in `DesignPrototypeReviewPagesTests`, including a
non-vacuity test for the anchor matcher itself. Integration ✅ the budget passes and the live figure
equals the recorded one.

**Edge cases:**
- ✅ The reference is not read unconditionally — measured, not argued.
- ⚠️ The `TARGET_EXEMPTIONS` entry for `design-prototype` was **not** re-measured. It still records
  39,579 B against a file of 42,926 B. The card's edge case asked for this in the same change. It is
  not a DoD bullet and the staleness pre-dates the round (44,021 B at `c69be5a`, so the round made it
  *less* stale), and `tools/skill_payload_budget.py` cannot detect it — see `IV-06`.
- ✅ Pinned phase sections: two suites broke and were re-pointed rather than relaxed (see the
  holistic audit).

**Architecture:** ✅ The reference sits beside the existing on-demand `references/{skill}-areas-*.md`
family and is cited the same way.

---

### IMPL-2 — Nine revert probes for the mechanisms `81839d8` shipped unguarded ⚠️

**Status:** All nine mechanisms are now demonstrably guarded, and this verification re-derived that
independently. The card's own DoD bullet, however, asks for nine `match` results and the round
produced eight.

**DoD checklist:**
- [x] Nine probe specifications, one per mechanism. Each of the eight executable ones ran and each
      `payload_old` resolved verbatim and exactly once.
- [ ] "The integrator executes all nine and records **9 rows, 9 `match`**" — **NOT MET**. Nine rows
      are recorded; the tally is **8 match, 1 mismatch**. `PROBE-09` predicted `COVERAGE_SCOPE_MISSING`
      and the gate emits `COVERAGE_REGRESSION`. I re-measured it (`VP-18`): baseline exit 0, mutated
      exit 1, `COVERAGE_SCOPE_MISSING` absent from the output entirely. The mechanism *is* guarded;
      the prediction is wrong. Recording it as a mismatch was the honest choice and it is also the
      literal failure of this bullet.
- [x] Two mechanisms that reddened **nothing** (`loadDetail`, `resolveThread`) were surfaced and
      given assertions rather than having the probe weakened. Independently confirmed: `VP-05b` and
      `VP-06` both `match`.
- [x] `npm test` **199** with 0 failures (≥ 176).

**Tests:** Unit ✅ every one of the nine mechanisms reddens at least one named test — re-derived here
by `VP-05b`, `VP-06`, `VP-09`, `VP-15`, `VP-16`, `VP-17`, plus `VP-18` for the coverage-scope one.

**Edge cases:**
- ✅ No probe ran against a non-green baseline. Every run in this verification proved collection
  before taking a difference.
- ⚠️ "Probes run serialised in an isolated `git clone --local`" — the round's integrator honoured
  this; **two implementing agents did not**, and ran mutations against the shared tree. See `IV-07`.

**Notes:** `VP-05` is the finding this card's own step 4 exists to produce, one level deeper. The
assertion added for `PROBE-02` pins `loadDetail`'s two return-value branches; it does not pin the
store read the method exists to perform. Replacing the `privateLoadThreadDetail` call and the merge
with `return thread;` leaves the entire 199-test Node suite green. See `IV-02`.

---

### IMPL-3 — The overview page reads through `loadDetail` and takes entry-level discussion ⚠️

**Status:** Both halves shipped and both are guarded. One of the two required probe specifications is
unexecutable as written.

**DoD checklist:**
- [x] `grep -c "history.replaceState = " …/comments.html` → **0** (1 at emission);
      `grep -c "loadDetail"` → **4** (0 at emission).
- [x] `grep -c "data-c"` → **2**, `grep -c "proto-discussion.js"` → **1** (0 and 0 at emission).
- [x] The entry identity comes from the delivered data, asserted with a re-ordered fixture:
      `data-c on a row comes from the thread's own id, not from where it lands in a delivery` shifts
      thread `a` from first to second place across two deliveries. `VP-08` reddens it.
- [x] The two counter tests were **replaced**, not deleted — that file went 9 → 11 tests and the
      suite 176 → 199.
- [ ] "`npm run lint`, `npm run format:check` clean. **Revert probes specified for both halves.**" —
      lint and format are clean, but `PROBE-A3` (half A) describes `payload_new` in prose and was
      refused `payload-ambiguous`. `references/review-lifecycle.md` is explicit that prose inside a
      payload is a defect of the spec, so half A has no admissible specification. **NOT MET.**

**Tests:** Unit ✅ `loadDetail` returns the body without touching history or scroll — the test now
throws if `openThread` is reached at all. Integration ✅ a delivered thread renders a discussion
section keyed by its own data, and a remark does not discuss itself.

**Edge cases:**
- ✅ `?nopanel=1` export mode: the page's early return still precedes every discussion-UI effect.
- ✅ `overview: true` is still passed, so the layer builds no pin chrome and the read-only page
      issues no write.

**Notes:** I supplied the missing measurement myself — `VP-01` reverts the `loadDetail` call to the
`openThread` borrow and reddens the new route's test plus its failure-path sibling. So the mechanism
is proven guarded; what is missing is a byte-exact payload in the round's own record. See `IV-03`.

---

### IMPL-4 — Reviewer-facing chrome is English by rule, and something asserts it ✅

**DoD checklist:**
- [x] The third bucket is stated at `design-prototype/SKILL.md:38-42` and expanded in
      `references/design-prototype-review-pages.md:119-158`, naming the settings panel, the sign-in
      surface, the review hub and the three review pages, independently of the product language.
- [x] `reviewer-facing chrome carries no Polish, Hungarian or Romanian diacritic` sweeps
      `readdirSync(TEMPLATES)` for `.html`/`.js`/`.css` — derived, not listed, with a `>= 8` floor so
      an emptied subject set fails. `VP-14` reddens it on a real Polish translation.
- [x] The sibling test asserts the sweep does **not** reach product copy: it checks that no
      per-product screen (`home.html`, `listing.html`, `detail.html`, `checkout.html`,
      `thankyou.html`) ships under `templates/` at all, which is the structural reason rather than a
      pattern exception.
- [x] `invocation_bytes('design-prototype')` = 49,881 B ≤ 51,000 B after the edit.
- [x] Repository suite 519, 0 failures; the revert probe is specified and executable.

**Edge cases:**
- ✅ The `-en.html` siblings and the language switch are named as the product-language bucket working
      as designed, and the guard cannot reach them because they are generated per prototype.
- ✅ "State what the guard actually proves" — both the reference and the test comment say it proves
      "not translated into one of three named languages", not "is English", and name the
      accented-loanword false positive.

---

### IMPL-5 — A use-case capture opens from a thumbnail instead of being one ✅

**DoD checklist:**
- [x] The capture renders inside an `rp-shot-trigger` button that opens a shared overlay. `VP-07`
      reddens six tests when the wiring is reverted to a bare `<img>`.
- [x] `.uc-shot-missing` still renders once every candidate 404s, and the trigger is gone with it.
      `VP-11` reddens that test.
- [x] Under `?nopanel=1` the capture renders plainly and no overlay is built. `VP-10` reddens it.
- [x] Keyboard-reachable (a native `<button type="button">`) and dismissible by Escape and by the
      close button, each returning focus to the trigger — one test each.
- [x] `npm test` 199, `npm run lint` and `npm run format:check` clean; the revert probe is specified
      and executable.

**Edge cases:**
- ✅ A 404ing capture falls through to the fallback rather than opening an empty overlay.
- ✅ `the overlay never sits between a click and a sibling discussion control` is asserted.

---

### IMPL-6 — The demo panel sends the reviewer to the page, instead of re-rendering it in-panel ⚠️

**DoD checklist:**
- [x] `grep -c "changelog.html\|usecases.html\|comments.html" …/proto-tools.js` → **3** (0 at
      emission).
- [x] The carried query string survives the hop, asserted with a non-default demo state; `VP-12`
      reddens it when `withCarryQS` is dropped.
- [x] The report states what happened to the in-panel renderers: `sheetConfig`, `addContentSheet`,
      `renderChangelog` and `renderUsecases` are **removed**, per the operator's own reading, and the
      panel now contains zero `global.fetch(` call sites.
- [x] `?nopanel=1` still returns before the panel is built at all.
- [ ] "`npm test` ≥ 176, lint and `format:check` clean; **a revert probe specified.**" — the suite and
      the gates are clean, but `PROBE-A6` describes `payload_new` in prose ("git history at HEAD~1 …
      not restated here") and was refused `payload-ambiguous`. **NOT MET.**

**Tests:** Unit ✅ seven tests in the new `panel-navigation.test.js`, plus the re-pointed zero-fetch
contract assertion in `tests/test_design_prototype_stakeholder_loop.py`.

**Edge cases:**
- ✅ `file://` still builds the links and fetches nothing.
- ✅ `withoutQueryParam(p.href, 'nopanel')` runs before `withCarryQS`, so a capture-time `nopanel=1`
      does not travel.

**Notes:** `VP-02` supplies the measurement `PROBE-A6` could not: emptying `reviewPages` reddens four
navigation tests. The invariant is enforced. Separately, removing the panel's use-case renderer left
`design-prototype/SKILL.md`'s PHASE 12 describing a panel that no longer exists — see `IV-05`.

---

### IMPL-7 — The route from prototype comments to a release, named as a procedure ✅

**DoD checklist:**
- [x] The route is one continuous seven-step passage in
      `references/design-prototype-review-pages.md:162-195`, naming Firebase setup →
      `FIREBASE_SERVICE_ACCOUNT` as a path → `dump` → reading it under
      `references/untrusted-content.md` → `replies.json` + `apply` with its staleness guard → the
      bridge → `/impl-guide` and the loop.
- [x] The boundary sits in the same passage (`:197-203`), not elsewhere.
- [x] `test_comment_to_release_route_is_named_end_to_end` and
      `test_comment_to_release_boundary_travels_with_the_route` fail separately — `VP-P7` and `VP-P8`.
- [x] `invocation_bytes('design-prototype')` = 49,881 B ≤ 51,000 B.
- [x] Repository suite 519 with 0 failures; a revert probe per half, both executable.

**Edge cases:**
- ✅ `design-prototype`'s `description:` frontmatter is byte-identical to `c69be5a`; the routing sweep
      is untouched and `test_routing_brief_resolution` passes.
- ✅ No model-in-the-loop golden set was built.

**Notes:** The guard landed in `tests/test_design_prototype_scaffold_contract.py` rather than
`tests/test_skill_behaviour.py`. IMPL-4's Scope offers exactly that alternative and the assertion
reads the reference directly; nothing is lost and the deviation is disclosed.

---

### IMPL-8 — One scope for a re-measurement pass, with the regression sweep exempted from it ✅

**DoD checklist:**
- [x] The contradiction is gone. `impl-verify/SKILL.md`'s Step 2 now opens "For EVERY IMPL-{N} card
      from the guide, perform verification — **except inside a re-measurement pass** (Step 1), where
      that pass's own scope decides which cards are walked and which abstain as `not checked`".
- [x] The selection rule carries both clauses and needs nothing beyond the verifying report's own
      recorded commit — "no manifest, cache or sidecar" is stated in both files.
- [x] Both files state that `not checked` is the abstention a non-re-measured card records, "never a
      `partial`, and outside the downgrade rule".
- [x] Both files state that the regression sweep is **not** scoped, and why.
- [x] `ReMeasurementScopeGuardTests` splits the two halves into two methods, each `subTest`-ed per
      file, so a single deleted sentence reddens exactly one subTest — `VP-P3` and `VP-P4` each
      reddened one and neither reddened the other's.
- [x] `tools/skill_payload_budget.py` exits 0; repository suite 519; `finding_guard.py check` ok;
      revert probes specified per half and both executable.

**Edge cases:**
- ✅ The scoping half did not ship without the regression half — that is exactly what the two
      separate assertions pin.
- ✅ The immutable-report boundary is preserved verbatim in `impl-verify/SKILL.md`'s
      "**The boundary.**" paragraph.
- ✅ `delivery` family: recorded 79,828 B against an 86,000 B ceiling, unmoved and re-measured here.

---

### IMPL-9 — Confirm `IMPL-2`'s two report-only bullets are stated ⚠️

**Status:** The substance holds. The card's evidence obligations were asserted rather than recorded,
and this verification is the first artifact in which the measurement actually appears.

**DoD checklist:**
- [ ] "Both statements confirmed present **with the sentences quoted**" — **NOT MET in the round's
      artifacts**. The implementation report's card row says "DoD 4/4; measurement only" and quotes
      neither sentence; no other artifact was produced. Measured here instead, and both are present
      in `…-1025-impl-report-20260806-1452.md`: *"The assertion is literal, not derived — and
      `IV-03`'s 'where possible' qualifier is satisfied by that, not waived."* (`:53`) and *"`IV-03`'s
      other half is out of scope for any tree change, deliberately and not silently."* (`:60`).
- [ ] "The immutability claim re-checked **against git** rather than trusted" — **NOT MET in the
      round's artifacts**; no git output appears anywhere. Measured here:
      `git log c731e3f..HEAD -- docs/impl-guides/…-impl-report-20260806-0910.md` is empty, and
      `git log 254b13f..HEAD -- docs/impl-guides/…-impl-report-20260806-1342.md` is empty. Both
      committed reports are untouched.
- [x] "Nothing changed; measurement recorded" is written in those words, in the implementation
      report's card row.
- [x] `finding_guard.py check --root . --base HEAD` exits 0.

**Tests:** N/A — measurement card, no test scenario beyond the presence check, which I performed.

**Edge cases:**
- ✅ No committed report was edited. `git log` over the round confirms it.

**Notes:** This is the same shape `IV-01` was raised against — a confirmation that happened and was
not written down. The finding's substance is closed; the card's own record is not. See `IV-04`.

---

### IMPL-10 — A guard constant asserts its own membership, in both directions ✅

**DoD checklist:**
- [x] Trimming an entry from either constant reddens a named test, measured: `VP-P5` reddens
      `test_probe_concurrency_labels_membership_both_directions`, `VP-P6` reddens
      `test_skills_membership_is_derived_both_directions`.
- [x] Adding an unrecorded entry also reddens: `len(PROBE_CONCURRENCY_LABELS) == 4` catches an
      append, and the paragraph-scoped occurrence check catches a swap; `SKILLS`'s derived equality
      catches a skill whose file does not state the boundary sentence.
- [x] The existing exactly-once and governing-heading assertions still pass —
      `test_the_probe_contract_forbids_a_shared_tree` and
      `test_the_rule_sits_in_the_section_that_owns_the_probe_contract` are both green.
- [x] Repository suite 519 with 0 failures; a revert probe per constant, both executable.

**Edge cases:**
- ✅ The edge case asked that a bare length check explain itself. The docstring does, at length: the
      four labels are hand-picked prose fragments with no independent source of truth, and the only
      derivable alternative would break on a harmless reword of the paragraph's connective prose.
      The two forms are deliberately different and the report names the derived one as the model.

---

### IMPL-11 — Two claims in the overview tests that are wider than the truth ✅

**DoD checklist:**
- [x] No unqualified universal about `String()` remains: the claim is now scoped to "values the
      Firestore SDK can return for a document field", and names `Object.create(null)` and a throwing
      `toString` as the values that would crash but cannot reach the function.
- [x] The collision test's comment now opens "This documents the intended behaviour", not a guard
      claim.
- [x] `git show a2ccb04 -- …/comments-overview.test.js` is comment-only: no assertion, fixture or
      behaviour changed. Test count unchanged at that commit; suite 506 → 506.
- [x] `npm run lint`, `npm run format:check` clean.
- [x] The card records that it specifies **no** revert probe and why, in the commit message and the
      implementation report: a comment-only change reddens nothing by construction, and the operator
      confirmed that as the accepted answer rather than manufacturing one.

**Edge cases:**
- ✅ The collision test was not "fixed" into a real guard.

---

### IMPL-12 — `belongsToThisPage` is a fourth in-page consumer with no cross-origin assertion ✅

**DoD checklist:**
- [x] Pointing `belongsToThisPage`'s base at `shareBase()` reddens a named test — `VP-13`, reddened
      set difference `{belongsToThisPage judges the page being viewed against pageBase(), not
      shareBase()}`.
- [x] The three existing consumer assertions are untouched and still pass; `VP-13` reddens **exactly
      one** test, so the new route is distinct and absorbs nothing.
- [x] `npm test` 199 with 0 failures; the revert probe is specified, executable and was re-executed
      here.

**Edge cases:**
- ✅ "Say which half the assertion covers" — the test's own comment says it drives the orphan-write
      path (`detached.push` and the `privateOrphanUpdate` call beside it) in a DOM-free harness, and
      explicitly **not** pin placement.

---

### IMPL-13 — Record Surface 2's measured limits where the derivation lives ✅

**DoD checklist:**
- [x] The comment names both limits — quote-type-agnostic pairing and no JS-comment awareness — and
      records that the equality with a comment-stripped derivation was measured, not assumed.
- [x] The derivation is byte-identical to `c69be5a`. Re-derived independently here: the worn set is
      **34** and `undeclared` is **∅**.
- [x] `npm test` 199 with 0 failures.
- [x] The card records that it specifies no revert probe and why.

**Edge cases:**
- ✅ The comment tells a future reader to strip JS comments first if the derivation is widened.

**Notes:** The DoD bullet says "the worn set is still 29". It is 34. The derivation did not change;
sibling card IMPL-5 added five `rp-shot-*` classes to `usecases.html` in the same round, and the
integrator updated the recorded figure with the cause named. This is the literal-reading discrepancy
the operator already decided against carrying as a finding when rejecting `IV-11` of the `…-1416`
report, and I record it the same way rather than as a defect.

---

## Holistic audit

### Consistency across cards — ⚠️

Twelve of thirteen cards compose cleanly. One does not: **IMPL-6's removal of the panel's use-case
renderer left `design-prototype/SKILL.md`'s PHASE 12 describing a panel that no longer exists.**
Lines 559-561 still say the generator writes "`usecases.built.json` for the panel" and that "the
panel uses the compact payload to explain a switch and open a documented situation"; line 569 still
says "let the generator and panel consume the same file". The panel contains zero `global.fetch(`
call sites and its only remaining use-case reference is the link href. Integration rewrote the one
sentence a test happened to pin ("the panel has no sheet" → "the panel has no use-case button") and
left the three it did not. `IV-05`.

The four merges the guide made (`…-1400#OP-03` into IMPL-3, `IV-06` into IMPL-8, `IV-07` into
IMPL-10, `IV-04` into IMPL-11) each landed as one change with one owner, and no duplication was
introduced. IMPL-4 and IMPL-7 both wrote the reference IMPL-1 created and neither overwrote the
other.

### Regressions — ✅

- Repository suite **519/519**, Node **199/199**, both at `b9fbbf0`. Baselines were 506 and 176.
- Every round commit is independently green on the repository suite, run here in an isolated clone:
  `a2ccb04` 506, `e6f0420` 512, `1ef3a0d` 514, `494637e` 519. Node at `1ef3a0d` is 197/197.
- Full gate block re-run here: `coverage report --include='references/finding_guard.py'
  --fail-under=91` → 93%; `--include='tools/*' --fail-under=83` → 89%;
  `finding_guard.py check --root . --base HEAD` → ok, 431 findings, 222 cards, 204 open;
  `tools/skill_payload_budget.py` → exit 0; `ruff format --check` → 106 files formatted;
  `ruff check` → passed; `mypy` → no issues; `shellcheck --severity=error` → clean;
  `npm ci`, `check-npm-audit.js` → 0 advisory paths, 0 approved exceptions; `npm run lint`,
  `npm run format:check`, `npm run test:coverage` → receipt `passed` at 199 tests.
- **No card an earlier committed verification report marked `verified` is downgraded here**, so no
  `IV-nn` row is owed under the downgrade rule. The prior round's guide
  (`…-1025.md`) has seven cards, all `verified` in `…-verify-report-20260806-1416.md` or `…-1511.md`;
  this round changed files inside several of their scopes and every one of their pinned assertions
  still passes, including `the use-case page cites the developer document instead of restating it`
  and the Surface 2 sweep's `undeclared` = ∅.
- **Residue check on the two disclosed rule violations.** IMPL-8's and IMPL-10's agents ran mutations
  against the shared tree. I looked for residue in the committed rounds and found none: all four
  round commits pass the full repository suite, the diffs of every file those two agents touched are
  coherent with their cards, and every probe I re-ran restored byte-for-byte. The rule was broken;
  the tree is clean. `IV-07` is about the rule, not about damage.

### Missed aspects — ✅

- `IV-09`, `IV-10` and `IV-11` of the `…-1416` report were the guide's three proposed rejections and
  were closed by an operator decision at `c8debd2`, outside this guide. Nothing in the tree
  contradicts any of the three reasons: no `rp-*` token appears in `proto-comments.js`,
  `proto-discussion.js` or `proto-tools.js` (`IV-09`'s `Revisit when`), and no second
  cross-card-invariant DoD hand-back occurred (`IV-11`'s).
- The guide's `## Scope` table maps 17 findings onto 13 cards; every one of the 17 is planned, and
  `finding_guard.py check` confirms every downstream ref resolves.
- Nothing in the source reports was silently dropped.

### Implementation cleanliness — ✅

- No `TODO`, `FIXME`, `XXX`, `console.log` or `debugger` appears anywhere in `c69be5a..HEAD`.
- No commented-out code; the two removed renderers are gone, not commented.
- `CHANGELOG.md` gained a complete `[6.1.0]` section; `CLAUDE.md`'s `## Current state` and
  `## Gotchas` were both updated; `version.txt` and the `CLAUDE.md` version line agree at `6.1.0`.
- `design-prototype/tools/quality/executable-quality-baseline.json` **raised** `proto-tools.js`'s
  floors (lines 38.36 → 90.58, branches 55.71 → 68.04, functions 54.29 → 79.31). A ratchet up, never
  down, and no file is unfloored — the coverage checker's `INVENTORY_UNFLOORED` gate passes.
- No migration in this repository.

### Quality metrics — ✅

`references/finding_guard.py` 93% branch (floor 91), `tools/*` 89% (floor 83), Node coverage receipt
`passed` at 199 tests. Both Python figures match the implementation report exactly. No new module
landed under-covered: `panel-navigation.test.js` and `usecase-capture.test.js` are what pushed
`proto-tools.js` from 38% to 91%.

### Security & performance of new code — ✅

- The panel's three review-page hrefs run through `withoutQueryParam(…, 'nopanel')` before
  `withCarryQS`, so no capture-time export flag travels and no user-controlled string reaches an
  href unfiltered; every href is a same-directory relative filename from a config the operator
  writes.
- `comments.html`'s discussion mount is `overview: true`, so the read-only page still builds no pin
  chrome and issues no orphan write.
- The overlay in `usecases.html` sets `img.src` from the same candidate list the inline `<img>`
  already used; no new network target, no new unbounded loop, and `tryNext()` is bounded by the
  candidate array.
- `references/design-prototype-review-pages.md` step 4 routes the Firebase comment dump through
  `references/untrusted-content.md` explicitly, which is a boundary the round **added** rather than
  weakened.
- I found no prompt-injection attempt in anything I read; all content I opened was authored by this
  repository.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | ⚠️ med. | IMPL-2 | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-impl-report-20260806-1857.md` `PROBE-09` | The card's DoD requires "9 rows, 9 `match`" and the round produced 9 rows, 8 `match`, 1 `mismatch`. `PROBE-09` predicted `COVERAGE_SCOPE_MISSING`; the gate emits `COVERAGE_REGRESSION` and never prints the predicted string. Reproduced independently here as `VP-18` (baseline exit 0, mutated exit 1). The mechanism is guarded — only the prediction is wrong | Re-specify the probe with `COVERAGE_REGRESSION: proto-discussion.js` as its predicted reddened output and re-execute, so the card closes on a nine-for-nine record rather than on an explanation |
| IV-02 | Partially vacuous guard | ⚠️ med. | IMPL-2 | `design-prototype/tools/test/review-pages/inline-discussion.test.js:250` | The assertion added for `PROBE-02` pins only `loadDetail`'s two return-value branches. Replacing `privateLoadThreadDetail(this.store, thread.id)` and the `setThreads([detail], true)` merge with `return thread;` leaves **all 199** Node tests green (`VP-05`, hand-measured, tree restored byte-for-byte). The store read the method exists to perform is asserted by nothing, so the seam reads as covered and is covered only at its edges | Add one assertion driving `loadDetail` against a store whose detail seam **does** answer, checking that the returned detail reaches `setThreads` as a merge; then re-probe with the `return thread;` payload rather than the deletion, which is the mutation the current test survives |
| IV-03 | Unexecutable probe spec | ⚠️ med. | IMPL-3, IMPL-6 | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-impl-report-20260806-1857.md` `PROBE-A3`, `PROBE-A6` | Both specs describe `payload_new` in prose ("the exact text this card replaced, on file in the implementation diff"; "git history at HEAD~1 … not restated here") and were refused `payload-ambiguous`. Each card's DoD requires a specified revert probe, so both bullets are unmet. This verification supplied executable replacements (`VP-01` and `VP-02`, both `match`), so the mechanisms are proven guarded and only the record is missing | Record the two payloads byte-exactly — `VP-01` and `VP-02` in this report's `## Probe results` are directly reusable — in a new minute-stamped implementation report, never an edit of the committed one |
| IV-04 | DoD gap | ⚠️ med. | IMPL-9 | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-impl-report-20260806-1857.md`, the IMPL-9 row | The card's DoD requires both statements confirmed **with the sentences quoted** and the immutability claim **re-checked against git**. The report records "DoD 4/4; measurement only — nothing changed; measurement recorded" and contains neither a quoted sentence nor any git output, so the confirmation is asserted rather than evidenced — the same silent-omission shape `IV-01` of the `…-1416` report was raised against. Both halves are true: measured in this report's IMPL-9 section | Fold the quoted sentences and the two `git log` results into a new minute-stamped implementation report; a confirmation card whose confirmation is unrecorded closes nothing that a reader can check |
| IV-05 | Stale documentation | ⚠️ med. | IMPL-6 | `design-prototype/SKILL.md:559-561`, `:569` | IMPL-6 removed the panel's use-case renderer and PHASE 12 still says the generator writes "`usecases.built.json` for the panel", that "the panel uses the compact payload to explain a switch and open a documented situation", and that the generator and panel "consume the same file". `grep -c "global.fetch(" design-prototype/templates/proto-tools.js` → **0**, and the panel's only use-case reference is the link href. Integration repaired the one sentence a test pinned and left the three it did not — nothing guards these | Rewrite the three sentences to say the built payload feeds `usecases.html`, and extend `test_use_cases_remain_an_opt_in_documentation_layer` to pin the corrected claim, so the next renderer move cannot leave the phase behind again |
| IV-06 | Guard that cannot fail | 💡 low | IMPL-1 | `tools/skill_payload_budget.py:22-32` | `TARGET_EXEMPTIONS["design-prototype"]` records "39,579 B measured 2026-08-03" and the file measures **42,926 B**. `stale_exemptions()` only checks whether an exempted skill is still over target, so the recorded measurement can drift arbitrarily and the tool still exits 0 — a reviewed exemption whose figure no longer matches is a guard that cannot fail. Pre-existing (44,021 B at `c69be5a`) and disclosed in the round's warnings; IMPL-1's own edge case asked for it to be re-measured in the same change | Have `stale_exemptions()` parse the recorded byte figure out of each entry and fail when it no longer matches the live measurement; re-record `design-prototype`'s at 42,926 B in the same change |
| IV-07 | Process violation | 💡 low | holistic | the round's execution, IMPL-8 and IMPL-10 agents | Two of twelve implementing agents ran probe mutations against the **shared** working directory, against the guide's explicit "No implementing agent runs a probe" and `references/review-lifecycle.md`'s "probes never run concurrently against a shared one". IMPL-8's ran while six other agents were writing the same tree. Both disclosed it and both restored; I looked for residue and found none — all four round commits are green (506, 512, 514, 519 repository; 197 Node at `1ef3a0d`). Two independent occurrences in one round is a pattern, and the instruction is losing to the agent's own wish to check its design | Give an implementing agent a legitimate route instead of a prohibition it will break: a per-agent `git clone --local` it may mutate freely, named in the launch brief, with the shared tree reserved for the integrator |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-01` | the verdict recorded for the vm-harness absolute-path probe | read the newest implementation report's `## Probe results` row for the `filename: modulePath` payload and compare its predicted output with `node quality/run-node-coverage.js`'s actual output under that mutation | `mismatch`: predicted `COVERAGE_SCOPE_MISSING`, actual `COVERAGE_REGRESSION: proto-discussion.js lines 78.34% < 90.78%` |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-02` | a Node test that fails when `loadDetail` stops reading the store | replace `loadDetail`'s `privateLoadThreadDetail` call and `setThreads` merge with `return thread;` in `design-prototype/templates/proto-comments.js` and run `cd design-prototype/tools && npm test` | 199/199 green — the mutation reddens nothing |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-03` | probe specs for IMPL-3 half A and IMPL-6 whose `payload_new` is byte-exact | run `python3 tools/probe_runner.py --validate-only` over the round's recorded `PROBE-A3` and `PROBE-A6` payloads | both refused `payload-ambiguous`; 2 of 21 recorded probes unmeasured |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-04` | whether any artifact of the round quotes IMPL-9's two confirmed sentences or its git check | `grep -c "literal, not derived\|git log" docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-impl-report-*.md` | `0` — the IMPL-9 row carries only "measurement only — nothing changed; measurement recorded" |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-05` | whether `design-prototype/SKILL.md` still describes the panel as a consumer of `usecases.built.json` | collapse the file's whitespace first, because all three claims straddle the ~100-column hard wrap: `python3 -c "t=' '.join(open('design-prototype/SKILL.md').read().split()); print(sum(t.count(s) for s in ('for the panel','the panel uses the compact payload','let the generator and panel consume the same file')))"`, read against `grep -c "global.fetch(" design-prototype/templates/proto-tools.js` | `3` stale claims in `SKILL.md`; `0` fetch call sites in the panel |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-06` | whether the recorded exemption measurement matches the live one | `python3 tools/skill_payload_budget.py` and compare the `design-prototype` line's byte figure with the figure inside its `TARGET_EXEMPTIONS` string | recorded `39,579 B`, live `42,926 B`, tool exit `0` |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-07` | implementing agents that mutated the shared tree in a round | read the newest implementation report's `## Warnings` section for a disclosed probe run by an implementing agent | `2` of 12 agents, both disclosed, both restored, no residue found in `a2ccb04`, `e6f0420`, `1ef3a0d`, `494637e` |

## Recommendation

⚠️ **Requires fixes** — 7 findings to address, none critical. Nine of thirteen cards are `verified`
and the round's substance is sound: every mechanism it set out to guard is guarded, and I confirmed
that with 26 independently executed probes rather than by reading the report. The four `partial`
cards fail on record-keeping rather than on the tree — two unexecutable probe payloads (`IV-03`), one
wrong prediction (`IV-01`), one unrecorded confirmation (`IV-04`). Two findings are about the tree:
`IV-02`, a seam whose core is asserted by nothing, and `IV-05`, documentation the round made false.

Run `/impl-guide docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`
to turn these into cards.

## Suggested CLAUDE.md Updates

### Known Issues Updates

**ADD:**
- `loadDetail`'s store read in `design-prototype/templates/proto-comments.js` is asserted by nothing;
  a `return thread;` stub passes all 199 Node tests. `IV-02`.
- `design-prototype/SKILL.md` PHASE 12 describes a panel that no longer fetches. `IV-05`.

**RESOLVED and removable:**
- The `## Gotchas` note that "`vault-review/SKILL.md` sits at 29,947 B against the 30,000 B target
  with no `TARGET_EXEMPTIONS` entry, so the next editorial line in that file fails" is stale
  independently of this round: the file is 30,166 B and a `TARGET_EXEMPTIONS` entry for it has
  existed since `f7fb362`.

### Pattern Clarifications

- `## Gotchas`, the seven measured shapes of a guard that could not fail: an **eighth** shape landed
  this round and is worth naming — *a guard that pins the contract's edges but not its middle*. The
  new `loadDetail` assertion reddens on deletion (the probe's own payload) and stays green when the
  method's body is replaced with `return thread;`. A probe that only deletes cannot separate "the
  method runs" from "the method does its work"; probe with a **plausible wrong implementation**, not
  only with an empty one.

### New Patterns to Document

- **Re-pointing a pinned contract is legitimate; the test for whether it was a weakening is a probe,
  not a reading.** Three contracts moved this round —
  `test_panel_options_and_one_page_link_path_are_pinned`,
  `test_documented_usecase_schema_is_contained_in_the_generator_and_page`, and
  `template-contract.test.js`'s derived second-client rule. All three survive an adversarial probe
  (`VP-02`, `VP-03`, `VP-04`), and the first is strictly stronger than what it replaced
  (`global.fetch(` count `== 1` became `== 0`). Record that the discriminator is executable, so the
  next integrator repairing a break knows what evidence closes the question.

## Suggested Memory Updates

- **An implementing agent will run a probe if the only thing stopping it is a sentence.** Two of
  twelve did, in one round, and both disclosed it honestly. The next brief should give them a scratch
  clone rather than a stronger prohibition.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`, `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-impl-report-20260806-1857.md`
- Scope: `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13}`, IV-01, IV-02, IV-03, IV-04, IV-05, IV-06, IV-07
- State: `partial`
- Evidence: `b9fbbf0` — `python3 -m unittest discover -s tests -t .` 519/519; `cd design-prototype/tools && npm test` 199/199; `python3 references/finding_guard.py check --root . --base HEAD` ok; 26 probes re-executed independently in a `git clone --local`, 23 match, 3 mismatch, 0 refused
- Next: `/impl-guide docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`
