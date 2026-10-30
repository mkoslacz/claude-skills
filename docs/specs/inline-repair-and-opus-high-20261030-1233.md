# Specification — inline trivial repairs by the orchestrator, and Opus 5.5 at `high` outside planning

**Toolkit version:** 16.9.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `dd20807c5b15d361e691dfd11f933c84ac006ba0`
**Input:** Mateusz, 2026-10-30, verbatim: "aby uniknąć nadmiernej biurokratyzacji i dla pragmatycznego usprawnienia, dodaj z odpowiednimi regułami, które zapewnią brak spadku jakości, taką możliwość, że orkiestrator, gdy z reviewsów implementacji, w sensie z weryfikacji, implementacji albo efektu dostaje jednolinijkowe fiksy, albo tylko jakiś jeden brakujący test, to niech dopisuje to sam na miejscu, a nie odpala od początku cały flow, bo to przerost formy nad treścią. [...] Do tego zróbmy jeszcze coś takiego, że poza operator guide i impl guide, czyli tym planowaniem efektów oraz implementacji, to Opus 5.5 jest na high, a nie na max. W sensie niech pozostanie max tylko dla tych dwóch przypadków. Kropka." Relayed scope: `### OP A` and `### OP B` of `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/PROMPT.md` (SHA-256 `a5275064d37ba97f5888bc6c27a8f27fe67477f54bd669d3ffb186af1c99525f`). Standing instructions: "nie pytaj tylko działaj", "Bez efektu produkcyjnego nie ma zmiany", "czysto, szybko, oszczednie i jakosciowo"; every item judged the way `/pragmatic-review` would.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

Readings: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/`, pinned in its `SHA256SUMS` (SHA-256 `f69488868073626e3cb1af9897a60b4d51542c40b8f25919228ad2d9399d95a3`).

## Asked for

1. **The orchestrator repairs a trivial finding in place (OP A).** A one-line fix or a single
   missing test that a verification (`IV-nn`), an implementation or an outcome review (`EFF-nn`)
   yields is written and committed by the orchestrator, closed by the existing `landed` row, with
   no new guide, implementation round or per-fix operator question — under rules that keep quality.
   The tightened rule:
   - *Subjects:* an open `IV-nn` or `EFF-nn` of the running cycle's chain, or a finding admitted
     into the running version under G-64. Never a finding an active card plans.
   - *Bound, checked by code:* one commit holding at most one changed file within 3 added and 3
     removed lines — a file the finding's own row or Expected-effects row names — plus at most one
     test file whose change only adds lines, and nothing else. Never a committed lifecycle artifact
     or a dependency manifest. One inline attempt per finding. The finding's published `Read how`
     is an executable command.
   - *Gates before the commit:* the dispatcher's index-commit route gets an inline form. It checks
     the bound and the named open finding, runs the targeted tests and the corpus-sweep readers of
     the touched paths, refuses on any failure, and writes the trailer
     `Inline-repair: <exact path#ID>`. The full gate still runs at the next close, verification and
     release.
   - *Closure:* an ordinary eight-cell `landed` row. `Read how` is the finding's own reading (for a
     missing test, the revert probe of the new test). `Value at decision` records the reading at
     `<commit>^` and at `<commit>`, which differ. `Confirmed by` names the operator's standing
     authorization (this OP), not a per-fix answer.
   - *Enforcement:* `references/finding_guard.py`'s `landed` reader, the one that already refuses an
     unresolvable delivery commit in `open` and `check`, refuses and strips a row whose delivery
     commit carries the trailer but exceeds the bound, names another finding, changes a file its
     finding does not name, or follows an earlier inline commit for the same finding. Every staged
     lifecycle gate runs it, so an out-of-bound closure cannot be committed. No new tool, state or
     cell; `Confirmed by` stays unread.
   - *Independence:* the orchestrator never marks a card `verified`. A card whose declared scope the
     commit touches is re-measured by a fresh independent verification before the closing outcome
     reuses its evidence (the existing rule). The closing outcome re-reads every inline `landed` row.
     An inline repair after the last closing outcome owes one closing-outcome pass over its row (Q8).
   - *Escalation:* anything outside the bound, a second attempt, a failed gate, a reading that does
     not move, or any judgment call (a DoD reading, a scope choice) takes the full route.
   - *Accepted when:* `inline_repair_landed.py references/finding_guard.py` prints
     `line-fix=closed; missing-test=closed; over-bound=refused; foreign-file=refused; second-attempt=refused; operator=closed`.
2. **Opus 5.5 at `high` outside planning (OP B, first half).** Every Opus 5.5 route except the
   planning owners resolves or admits only `high`: the protected verifier and outcome owner, the
   report signer's floor, the `high`-tier writer, the `standard`/`promoted` rung, semantic review,
   synthesis, the gate owner and the terminal owner. Retained owners launched before the change stay
   readable; historical evidence is never rewritten.
   - *Accepted when:* `opus_effort_routes.py references/runtime-execution.md --part roles` prints
     every Opus field at `high`, with retained `xhigh`/`max` owners still `allowed` (exact value in
     the report).
3. **Opus 5.5 at `max` for the two planning owners (OP B, second half).** The `planning` task class,
   declared only by `/operator-brief` and `/impl-guide`, resolves Opus 5.5 at `max`.
   - *Accepted when:* `opus_effort_routes.py references/runtime-execution.md --part planning` prints
     `planning: default=opus:max high=opus:max`.

## Placement, answered by measurement

**(a) Before or after the G-64 cut-off?** Both sides, outside three no-commit windows. After the
cut-off it takes only what G-64 already admits — the cycle's own IV/EFF (blocking by construction)
and a defect that blocks verification, outcome or release. A non-blocking defect found after the
cut-off still opens the next version's batch: the inline route is a route, not an admission.
- Of the 7 in-bound fixes measured, 3 came after the cut-off (`15c144dc`, `336f876f`, `dce77556`).
  These are the only ones whose route cost a whole round or a failed release gate.
- 1 came before the cut-off, between waves (`78ae034d`). It cost a routing row and an operator
  `landed` row.
- 2 sat inside a wave's prepare→close window (`6ff4d435`, `74050a90`); 1 was outside any cycle
  (`924edeb9`).
- Commits inside the windows are where measured close failures came from: `b019e392`, committed
  mid-close, cost two refused closes (04:37 → 05:20, 43 min); `6ff4d435` made the next close refuse
  at collect until its path was declared. The windows keep their existing integration-owner route.
- The windows are: a protected verifier's or outcome owner's run (a foreign commit kills its
  admission), a wave's prepare→close, and close-round.

**(b) Is a `critical` finding excluded?** No.
- Severity did not separate the failures; size and a missing gate did. 0 of the 7 in-bound fixes
  later broke a gate, among them one critical: `924edeb9`, v20 `CR-01`, released in 16.8.2 with
  gate 5764/0 and never changed since. The 4 fixes that did break a later gate were all out of bound,
  with severities low (`da5c1cc7`, 16.9.0 part-3 `IV-01`), medium (`006ecb19`, v15), critical
  (`b019e392`, v29 `CR-01`) and none (`60cc4913`).
- Of the 497 IV/EFF findings ever emitted, 40 are critical. Most are "the published gate is red"
  regressions, whose own reading — the gate — is the exact reading the rule needs.
- The lifecycle adds a condition only after a measured failure, and no severity-tied failure is
  measured. Independence (re-measurement and the closing outcome's re-read) covers every severity
  alike.

## Measured cost (16.7.0–16.9.0)

Each fix is sized with `controls/bound_census.py`. Times are committer times, from
`controls/round_times.sh`.

| Case | Fix and size | Route taken: measured cost | Under the rule |
|---|---|---|---|
| 16.9.0 attempt 3, after the cut-off. `…-0245#IV-01`, `#IV-02` (low, missing test) | `15c144dc` +59/−0, `336f876f` +71/−0: one added test each | A full replan round for 4 cards: `30619f69` 03:29 → `57392487` 07:14 = **3 h 45 min** | Both in bound: two gated commits and two `landed` rows. The round still runs for `IMPL-1` (record-only) and `IMPL-2` (doc drift over 3 files, out of bound): **4 → 2 cards** |
| 16.9.0 part 2, after the cut-off. `IMPL-16` partial and `…-1951#IV-01` (low) | `8b79dc21` +146/−4 (3 files), `d0695b19` +6/−4 (2 files) | The operator closed them by hand ("z palca … landed", G-121..G-123): `ad0d97a5` 20:03 → `88a9d4a2` 20:37 = 34 min | Both out of bound, so unchanged: the operator's own decision stays the route |
| 16.9.0 part 3 and release, after the cut-off. `…-0256#IV-01` (low) | `da5c1cc7` +46/−4 (2 files), committed with no gate, G-127 | It broke `tests.test_integrator_brief_rows`, and the release gate at `40f5d898` failed. `dce77556` (+2/−1) and a rerun followed: **45 min** lost | `da5c1cc7` out of bound (unchanged); `dce77556` in bound. Only P1 gates `da5c1cc7` itself |
| 16.7.0 round 1. A hand fix before the cut-off (v15 `CR-01`/`CR-02`, medium) | `006ecb19` +111/−11 (2 files), committed with no gate, G-89/G-90 | Its `assertIn` at `tests/test_launch_outcome_routes.py:565` failed the prose-assertion sweep. The verifier (2 h 21 min) left 12 of 13 cards `partial` on it alone. RESUME-01 and attempt 2 for 13 cards took 3 h 54 min to the second verifier. The round was owed anyway for `IMPL-7`'s real-collect gap (`c5353eec` +279/−57) | Out of bound: refused as an inline repair, and the `IMPL-7` gap goes to its card. With P1's gate on the hand fix, round 1 verifies 12 cards and attempt 2 carries 1 |
| 16.9.0 attempt-3 close, inside the window. v29 `CR-01` (critical) | `b019e392` +72/−0 (3 files), committed mid-close, G-119 | The next close refused at collect, and the one after failed the e2e fixture (`6d48a012`): two refused closes, 04:37 → 05:20 = **43 min** | Out of bound and inside the window: refused as inline. Integration-owner route unchanged |
| 16.9.0 part-2 close, inside the window. Integration readers | `60cc4913` +24/−17 → `74050a90` +3/−3; then mypy → `def45a36` | One extra close run on its prose assertion: 14:14 → 15:04 = **50 min**. The run after it failed mypy (`def45a36`), which was not this commit's doing | `74050a90` in bound but inside the window, so unchanged |
| 16.8.0 final close, inside the window. v18 `CR-01` (medium) | `6ff4d435` +5/−0 (test additions) | G-103, the patch and G-104 `landed`. The next close refused at collect at once (00:18); the one after passed with `--integration-path` (00:59) | In bound but inside the window, so unchanged |
| 16.7.0, between waves, before the cut-off. v13 `CR-02` (low) | `78ae034d` +2/−1 | Routing row G-84, an integration-owner patch, and a `landed` row in G-85, confirmed by the operator | In bound: one gated commit and one `landed` row under the standing authorization. **No routing row and no per-fix operator answer** |
| 16.8.2 patch, outside a cycle. v20 `CR-01` (critical) | `924edeb9`: one regex line (+3/−2) and one test case (+7/−0) | Review, fix, G-109/G-110 and a patch release; no later change | In bound |

**Totals.**
- **34** direct fixes were measured. **7** are in bound. **27** are out: 15 change more than one
  non-test file, 12 exceed three lines.
- Later gate failures: **0 of 7** in-bound fixes, **4 of 27** out-of-bound ones. None of the four had
  a gate on its route (`--commit-index` runs none).
- What those four cost: one verifier's verdicts on 12 cards (2 h 21 min), plus 43 min, 50 min and
  45 min of refused or failed runs.
- Since 2026-10-09 there were 5 IV-replan rounds with 16 cards. Only 2 cards were in bound, and
  **0 rounds** consisted only of in-bound work.
- A post-verification round measured 3 h 45 min to 4 h 22 min. A verification pass measured 50 min to
  2 h 21 min (median 1 h 25 min over 7), and a closing-outcome pass 21 and 65 min.

So in this window the rule's measured value is mainly protective. It would have absorbed 2 of 16
replan cards and two findings' per-fix operator rows. It would also have refused, as inline repairs,
all four direct fixes that later broke a gate.

A round disappears only when all of a verification's open work is in bound. When that happens,
3 h 45 min – 4 h 22 min becomes gated commits, plus one verification pass if a card's declared scope
was touched.

## Where it lives

- **OP A:** the rule lives in one owner, a new on-demand `references/inline-repair.md`. It is cited
  conditionally from `review-cycle/SKILL.md`, which has about 51 KB of room, and by one clause of the
  `landed` bullet in `references/review-lifecycle.md`.
  - That file sits on every family's largest invocation. Its real room under the 1.10 floor is
    1,015 B (delivery), 1,523 B (experience) and 1,686 B (review).
  - The whole rule there would need a ceiling re-floor first.
  - The guard's `landed` reader enforces the bound, and the dispatcher's index-commit route runs the
    gates.
- **OP B:** the values live in `references/runtime-execution.md` `## Advisory calibration`.
  - Two cells change: the `high` row's Opus arm and the `standard` row's promoted arm. The ladder
    bullet and the row-alternative sentence follow.
  - A table-only stand-in of those two cells (`controls/standin-table-only.diff`) moves every
    non-planning field to `high`. It also drops planning to `high` and makes retained `xhigh`/`max`
    owners `refused`. So OP-02's history half and OP-03 each need their own change.
  - The judgment-floor table stays `standard`/`promoted`. Admission compares effort by equality
    against the pairs the advisory table lists, so the floor follows the cell change.

## Proposed (not asked for)

1. **P1 — the same gate on every direct commit** · *recommended: accept*
   - *What:* integration-owner patches and operator-confirmed `landed` fixes take the inline form's
     targeted gate too (without its size bound).
   - *Why:* all four measured regressions were direct commits on a route that runs no gate. Each was
     caught one stage later, by a verifier, a close or the release gate.
   - *The selection must reach two readers:*
     - the prose-assertion sweep in `tests.test_lightweight_contract`, from any touched test file
       (`006ecb19`, `60cc4913`);
     - `tests.test_integrator_brief_rows`, from `tools/workflow_codex.py`, through its import of
       `tests.test_workflow_codex` (`da5c1cc7`).
   - *Cost:* one targeted run per direct commit (minutes), and one sentence in
     `references/inline-repair.md`.

## Open questions

The coordinator takes the recommended option under "nie pytaj tylko działaj" and records each as a
decision row. Q1 and Q2 are the measured answers above.

- **Q3 — Where does OP A's rule live?**
  - *Taken:* `references/inline-repair.md`, as above.
  - *Alternative:* the whole rule in `references/review-lifecycle.md`, which needs a ceiling re-floor
    first.
- **Q4 — Which reader enforces the bound?**
  - *Taken:* the guard's existing `landed` reader, triggered by the delivery commit's
    `Inline-repair:` trailer.
  - *Alternative:* a new tool. Refused: a second reader of one closure.
- **Q5 — What does a `standard`/`promoted` failure retry onto, now that it would land on the same
  Opus 5.5 `high` pair?**
  - *Taken:* the next rung's within-row alternative (Fable 5.1 `xhigh`/`high`). A retry never
    relaunches the pair that failed.
  - *Alternative:* allow a same-pair retry, which is no escalation.
- **Q6 — Does an Opus `max` verifier stay admissible?**
  - *Taken:* no. `launch-verify` and `launch-outcome` take `--effort` as a required argument, and no
    generated command names it. So "emits `high`" holds only if admission admits nothing else.
- **Q7 — Do both planning variants resolve `max`?**
  - *Taken:* yes. The `high` variant already does.
- **Q8 — What follows an inline repair made after the last closing outcome?**
  - *Taken:* one closing-outcome pass over its `landed` row before the cycle completes, so an
    independent owner reads every inline closure.

## Out of scope

- Litoralul's two reports (L1, L2). They go through the separate pragmatic review v33.
- Every Codex rung, the Fable 5.1 arm, the main session's own pair, the report drafter's Sonnet 5.5
  `medium`, and report-kit's single-author signer (Sonnet 5.5 `high`).
- Changing G-64's admission rule, adding a decision word, or widening the bound to multi-file doc
  drift (`f37d0288`, `d0695b19` stay out).
- Editing any committed artifact or retained evidence, including the historical fixtures under
  `tests/fixtures/asystent-round14/`.
- The full-tree gate at close, verification and release. It is unchanged.
