# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-07 16:43:17 CEST
- **Branch:** `main`
- **Commit:** `1736ec0e4459800df4e8f64080853b0a83b478c6` — `feat: add Review Cycle briefs and comment controls`
- **Impl guide:** `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-impl-report-20260807-1617.md`
- **Source reports:** `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md`; `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md`; `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md`; `docs/audits/latest-changes-review-20260807-1305.md`
- **Reviewer:** Codex (`impl-verify` skill), in a fresh independent session
- **Toolkit version:** 7.1.1
- **Reasoning tier applied:**
  - Verification: tier `high` → model `gpt-5.6-sol`; the host did not expose the active reasoning-effort value, so that coordinate is recorded as unavailable rather than inferred.
  - Implementation, read from the implementation report: every card used tier `high` → model `gpt-5.6-sol`, effort `xhigh`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 5 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 44 |
| DoD points met | 44 (100%) |
| Tests required | 15 guide scenario groups |
| Tests existing | 15 (100%) |
| Tests passing | 15 / 15 scoped groups; repository-wide Python 590 / 591 with one pre-existing out-of-scope version-copy failure |
| Branch coverage (changed files) | Node ratchet passed: `proto-comments.js` 75.14%, `proto-discussion.js` 91.78%, `comments.js` 66.42%; Python `finding_guard.py` 93%, `tools/*` 89% |
| Mutation score (changed files) | N/A — no score baseline; three independently selected invariant removals each reddened the intended exact test set |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-01` | verified | Commit `1736ec0`; the direct-entry and outcome-identity focused tests pass independently, and `review-cycle/SKILL.md` is 29,624 B. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-02` | verified | Commit `1736ec0`; the re-plan contract test passes, the emitted baseline is reachable, and the repaired capability guide contains the complete parsed iterative ledger. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | verified | Commit `1736ec0`; the complete 12-test change-brief contract module, routing tests, evidence classification, immutable-source check, and three in-memory mutations pass. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-04` | verified | Commit `1736ec0`; browser authoring tests pass 6/6, the isolated anchor emulator passes 7/7, an independent guard-removal mutation reddens exactly the public-adapter parity test, and desktop/mobile renders show selection before composition. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-05` | verified | Commit `1736ec0`; the isolated owner/deletion emulator passes 10/10, owner-to-reviewer mutation reddens exactly the authorization matrix, and an independent two-layer realtime test proves removal only after authoritative nonexistence. |

---

## Per-card verification

### IMPL-01 — Add a first-class direct-change entry ✅

**Status:** Verified at `1736ec0`; direct operator change briefs now materialize stable source findings before entering the ordinary delivery route.

**DoD checklist:**

- [x] A direct English or Polish change brief reaches the entry without a review or reference contract — focused direct-brief routing and materialisation tests pass.
- [x] Every requested outcome gets a distinct `OP-nn`, executable expected effect, and complete Handoff before planning — `test_each_requested_outcome_gets_a_source_identity` passes.
- [x] The first guide contains no unrelated legacy finding without an operator scope decision — the isolation test passes and the scope gate is present in the emitted contract.
- [x] Reference-backed changes remain the same route with extra evidence, not a second executor — the change-entry reference and contract test retain one delivery path.
- [x] `review-cycle/SKILL.md` is at or below 30,000 B and its contract tests pass — measured at 29,624 B; the 12-test module and payload gate pass.

**Tests:**

- Focused: `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleDirectChangeBriefTests.test_a_direct_change_brief_needs_no_review_or_reference` — 1/1 pass.
- Focused: `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleDirectChangeBriefTests.test_each_requested_outcome_gets_a_source_identity` — 1/1 pass.
- Module: `python3 -m unittest tests.test_review_cycle_change_brief_contract -q` — 12/12 pass.

**Edge cases:** English and Polish entry, one and multiple outcomes, optional reference evidence, and unrelated legacy findings are covered.

**Architecture:** ✅ One source-ingress layer feeds the existing lifecycle; no second executor or state store was introduced.

### IMPL-02 — Make the Review Cycle handoff fully iterative and scope-verifiable ✅

**Status:** Verified at `1736ec0`; each iteration is grounded in the newest verification report and carries exact scope-set identities and explicit terminal evidence.

**DoD checklist:**

- [x] The documented plan parses as one block containing its ledger and recurrence row — the contract parser reads both from the same emitted block.
- [x] The loop re-plans from the newest verification report and records that guide as current — `test_the_handoff_replans_from_the_latest_verification` passes.
- [x] Every iteration prints exact left, entered, and target refs — the skill and repaired capability guide define and emit the three sets.
- [x] Every emitted baseline commit is reachable with `git cat-file -t` — `68150b917ac0b767bd5708cc3a797f6da8996de7` resolves as a commit.
- [x] The repaired capability guide contains the parsed ledger, exact `O(n)`/`left(n)`/`entered(n)`/target identities, current-guide transition, and reachable baseline — inspected directly at commit `1736ec0`.
- [x] Success, stall, bound, and every operator gate end in an explicit report — all terminal rows name their output artifact.
- [x] Manual mode carries the same complete sequence as Goal mode — the emitted contract tests both paths against the same lifecycle sequence.

**Tests:**

- Focused: `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleDirectChangeBriefTests.test_the_handoff_replans_from_the_latest_verification` — 1/1 pass.
- Contract module: `python3 -m unittest tests.test_review_cycle_change_brief_contract -q` — 12/12 pass.
- Reachability: `git cat-file -t 68150b917ac0b767bd5708cc3a797f6da8996de7` — `commit`.

**Edge cases:** exact-zero start, a later entrant, target recurrence, stall, round bound, severity floor, and operator-gated stops are represented without silently changing scope.

**Architecture:** ✅ The ledger remains Markdown-authoritative and uses exact report/guide identities; no sidecar state was added.

### IMPL-03 — Guard Review Cycle routing, emission, and artifact quality ✅

**Status:** Verified at `1736ec0`; routing, source identity, executable effects, English emission, evidence classification, and historical immutability are executable contracts.

**DoD checklist:**

- [x] The three expected-effect commands in the direct-brief report pass — the named direct-entry, outcome-identity, and re-plan tests each pass independently.
- [x] Existing ledger, recurrence, Goal, routing, evidence, and context-cost tests remain green — focused and full repository gates retain these families.
- [x] The direct Polish brief routes to `review-cycle`; a full code-review brief does not — the two routing fixture tests pass.
- [x] The delivery-family fixture classifies `review-cycle` as an evidence emitter — `families.json` records it under `evidence_skills`, not `gap_skills`.
- [x] The historical capability-entry report is unchanged from `adacfa115f9a449b7550ee6fb25bdd4a79f35db4` — the exact `git diff --exit-code` command is clean.
- [x] A representative direct-change report is repository-English with one executable Expected-effects row per finding; reverting either rule reddens the named contracts — the new module's mutation test passes.
- [x] Mutations redden the intended direct-entry, re-plan, and isolation tests — `test_contract_mutations_redden_the_named_direct_entry_invariants` passes within the 12-test module.

**Tests:**

- `python3 -m unittest tests.test_review_cycle_change_brief_contract -q` — 12/12 pass.
- `python3 -m unittest tests.test_skill_behaviour.SkillRoutingTests.test_a_direct_polish_change_brief_routes_to_review_cycle tests.test_skill_behaviour.SkillRoutingTests.test_a_full_code_review_brief_does_not_route_to_review_cycle -q` — 2/2 pass.
- `git diff --exit-code adacfa115f9a449b7550ee6fb25bdd4a79f35db4 -- docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md` — pass.

**Edge cases:** Polish source text, an explicit full-review request, missing outcome identities, a stale current guide, and legacy-scope contamination are independently distinguished.

**Architecture:** ✅ Prospective emission contracts protect new artifacts while the committed historical report remains immutable.

### IMPL-04 — Make comment creation anchor-first and fail closed ✅

**Status:** Verified at `1736ec0`; selection precedes composition, invalid anchors fail at browser/Admin/Rules boundaries, and visual selection state remains unmistakable at desktop and mobile sizes.

**DoD checklist:**

- [x] Before selection, the large instruction and cancel action are visible and no composer or Post action exists — authoring tests pass and independent desktop/mobile renders show only the persistent high-contrast selection prompt.
- [x] Selecting a valid point closes selection and opens exactly one composer carrying that anchor — the browser authoring state-machine test passes.
- [x] Cancel, close, `Escape`, sign-out, error, and repeated entry leave no crosshair, prompt, or duplicate listener — cleanup cases pass in `comment-authoring.test.js`.
- [x] Null, partial, wrong-typed, non-finite, and out-of-range anchors reach no browser, Admin, or Firestore write — the shared fixture matrix and emulator rules pass 7/7.
- [x] One named fixture matrix proves server-core parity and documented stricter browser/Admin outcomes for dynamic-state rows without claiming an impossible Rules guarantee — `comment-anchor-cases.json` drives both validators and Rules cases.
- [x] `npm run test:comments-anchor` owns an isolated emulator lifecycle and is green from a fresh checkout — 7/7 under Node 22 and Java 21.
- [x] A valid screen click and valid inline-document comment still write successfully — both successful paths are covered.
- [x] Coordinates equal to `0` remain at the selected edge — zero-coordinate regression coverage passes.
- [x] Detached and page-less legacy records remain readable and are not silently rewritten — legacy-read cases pass.
- [x] Desktop and mobile evidence shows an unmistakable selection instruction — actual committed JS/CSS was rendered independently at both view classes and inspected.

**Tests:**

- `node --test --test-reporter=tap test/comments/comment-authoring.test.js` — 6/6 pass.
- `npm run test:comments-anchor` under Node 22 and Java 21 — 7/7 pass.
- Independent mutation in an isolated clone: replacing `validateCommentAnchor(...)` in the public browser `commentsStore.add` adapter with the raw thread anchor changes the exact authoring command from 6/6 to 5/6; only `both public add adapters reject invalid anchors before writes and accept the shared valid row` enters the red set.

**Edge cases:** null, partial, wrong-type, `NaN`/infinite, out-of-range, dynamic-map values, zero coordinates, legacy detached records, cancellation, error, sign-out, and repeated entry are covered.

**Architecture:** ✅ One canonical core fixture is enforced at all feasible trust boundaries, with the stricter trusted-layer cases stated explicitly.

### IMPL-05 — Add owner-only complete comment deletion ✅

**Status:** Verified at `1736ec0`; exact owner authorization, durable retryable deletion, race closure, listener cleanup, and authoritative cross-client removal are covered independently.

**DoD checklist:**

- [x] Only `allowed/{verified-email}.user` exactly equal to string `owner` grants deletion; all alternatives are denied server-side — the emulator authorization matrix passes.
- [x] A user can read only their own role record and cannot list or mutate the allowlist — Rules cases pass.
- [x] Owner controls appear on the pin, overview, and inline-discussion surfaces only after role resolution and never for a non-owner — UI/store tests pass.
- [x] Confirmation precedes the irreversible operation and concurrent clicks produce one operation — deletion-controller tests pass.
- [x] Successful deletion removes the thread and all `messages/*`, including more than one batch — multi-batch deletion tests pass.
- [x] New browser/Admin replies cannot enter after deletion starts and interrupted deletion retries safely — state and Rules race tests pass.
- [x] Persisted `deleting` threads are non-interactive and expose only an owner retry; no transition restores open/resolved — deletion-state tests pass.
- [x] Only authoritative document nonexistence removes a live thread, including a second emulator client beyond page 1; limited-query changes do not masquerade as deletion — emulator test 10 and an independent two-layer test pass.
- [x] Per-thread authoritative listeners are released on eviction, unmount, sign-out, and account switch — lifecycle tests pass.
- [x] Deferred role reads remain fail closed after sign-out and account switching — stale-role tests pass.
- [x] `test:comments-owner` owns the emulator lifecycle and runs from a fresh checkout — 10/10 under Node 22 and Java 21.
- [x] Existing creation, reply, resolve, pagination, overview, inline discussion, and export behaviour remains green — the full Node suite passes 220 tests with only 3 intentionally emulator-only skips.
- [x] The executable-quality baseline is remeasured and ratcheted without lowering a floor — Node coverage passes 223 tests and the changed-file branch floors.
- [x] Existing deployed prototypes have an exact rollout order — owner record, tested Rules, templates/assets, owner and non-owner smoke tests are documented.
- [x] `design-prototype/SKILL.md` remains below 50,000 B and the single reviewed exemption is updated — measured at 43,714 B; payload gate passes.

**Tests:**

- `npm run test:comments-owner` under Node 22 and Java 21 — 10/10 pass, including the real-emulator second client beyond page 1.
- Independent authorization mutation in an isolated clone: changing the Rules helper `owner()` from `reviewer()`-independent exact-owner logic to `return reviewer();` changes the same command from 10/10 to 9/10; only `owner authorization and deletion matrix is enforced server-side` enters the red set.
- Independent realtime mutation in an isolated clone: a verifier-only two-live-`CommentLayer` test first proves that a failed deletion leaves the second presentation present while the document exists and that retry removes both presentations without reload. Inverting the authoritative watcher guard from `if (current.exists()) return;` to `if (!current.exists()) return;` reddens exactly that test at its assertion that an existing `deleting` document must not count as removal. Restoring the byte returns it to 1/1 pass.

**Edge cases:** unauthenticated, unverified, domain-only, ordinary allowlisted, malformed-role, forged payload, non-owner deleting, reverting deleting, reply/resolve races, interrupted deletion, multi-batch content, stale role promises, query-window movement, second-client pagination, and listener teardown are covered.

**Architecture:** ✅ Authorization is enforced by Rules, durable deletion by the store/Admin layer, and UI visibility by fail-closed role state; document nonexistence is the sole removal authority.

---

## Holistic audit

### Consistency across cards — ✅

The direct-change entry, lifecycle re-plan, routing evidence, anchor contract, and deletion capability converge on one Markdown-authoritative review lifecycle and one canonical comment-store contract. No card creates a competing executor, graph, role model, or deletion path.

### Regressions — ✅

All scoped focused tests, the full Node suite, both isolated Firestore emulator suites, coverage ratchets, format, lint, typing, shell, payload, audit, and lossless lifecycle checks pass on the required runtime. The repository-wide Python suite runs 591 tests and has one failure that predates this implementation: `CLAUDE.md` says 7.1.0 while `version.txt` and `CHANGELOG.md` say 7.1.1. The implementation did not touch that version line, so it is an out-of-scope tree inconsistency rather than a regression from these five cards.

The first restricted/default environment attempts were separated from product results: Firestore emulator startup was denied by sandbox port permissions, npm audit could not reach the registry, and the default Node 26 runtime missed the Node 22 coverage branch floor by 0.28 points. Re-running outside the restricted sandbox with installed Node 22 and Java 21 makes the emulator, audit, test, and coverage gates pass. These were environment mismatches, not product failures.

### Missed aspects — ✅

All 16 source finding references are represented by exactly one of the five cards, every card has one verification row, and all 44 DoD points were independently checked. No source outcome was silently discharged or omitted.

### Implementation cleanliness — ✅

The implementation commit is a single-parent commit over the reported base, historical lifecycle reports remain unchanged, the repaired draft guide is committed, byte budgets pass, and all isolated mutations were restored. The verification adds only this new report and does not alter implementation or historical artifacts.

### Quality metrics — ✅

Python branch coverage is 93% for `references/finding_guard.py` and 89% for `tools/*`, over floors of 91% and 83%. The Node receipt passes 223 tests and reports changed-file branch coverage of 75.14% for `proto-comments.js`, 91.78% for `proto-discussion.js`, and 66.42% for `comments.js`, with an all-files branch value of 80.79%. No mutation score framework is configured; three deliberately selected invariant removals each produced the intended exact red set and restored green byte-for-byte.

### Security & performance of new code — ✅

The exact owner role is server-enforced, allowlist access is least-privilege, deleting threads cannot accept new replies or state reversions, message deletion is batched and retryable, and authoritative listeners are bounded by lifecycle cleanup. `npm audit` and the repository advisory policy pass with zero advisory paths and zero exceptions.

---

## Findings (sorted by severity)

No new findings.

## Recommendation

✅ **Implementation complete** — all five cards and all 44 DoD points are verified with no new findings. This implementation iteration can be closed.

## Next step

Measure the effects in a separate fresh session, once per immutable source report, using this verification report as the closing artifact:

1. `/outcome-review docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`
2. `/outcome-review docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`
3. `/outcome-review docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`
4. `/outcome-review docs/audits/latest-changes-review-20260807-1305.md docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`; `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-impl-report-20260807-1617.md`
- Scope: `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-01`; `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-02`; `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03`; `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-04`; `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-05`
- State: `verified`
- Evidence: commit `1736ec0e4459800df4e8f64080853b0a83b478c6`; `python3 -m unittest tests.test_review_cycle_change_brief_contract -q`; Node 22 / Java 21 `npm run test:comments-anchor`; Node 22 / Java 21 `npm run test:comments-owner`; Node 22 `npm run test:coverage`; three isolated invariant-removal checks with exact red-set differences
- Next: fresh `/outcome-review docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md`
