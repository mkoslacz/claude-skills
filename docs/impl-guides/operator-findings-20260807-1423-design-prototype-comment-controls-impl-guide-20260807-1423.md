# Implementation guide — Review Cycle direct briefs and prototype comment controls

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 14:23:02 +0200
**Source:** `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md`; `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md`; `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md`; `docs/audits/latest-changes-review-20260807-1305.md`
**Previous attempt:** `docs/impl-guides/operator-findings-20260807-1357-review-cycle-direct-change-brief-impl-guide-20260807-1357.md`; the earlier uncommitted `docs/impl-guides/review-cycle-capability-20260807-1237.md` is an implementation input that Workstream A must repair, reconcile, and commit rather than discard.
**Severity filter:** `medium` — includes all 16 exact source findings.
**Baseline:** reachable commit `adacfa115f9a449b7550ee6fb25bdd4a79f35db4`; preserve and reconcile both pre-existing uncommitted inputs: `review-cycle/SKILL.md` and `docs/impl-guides/review-cycle-capability-20260807-1237.md`. They are now explicit Workstream A scope; do not discard either one.

## Objective

Deliver one bounded implementation and independent-verification cycle that does both of the following:

1. makes an operator-authored list of changes a first-class Review Cycle entry without requiring a prior review or separate reference contract; and
2. makes prototype comment creation anchor-first and gives only the exact Firebase owner role a safe, complete delete action.

The two subjects share one delivery handoff but no code ownership. Existing lifecycle identities stay authoritative; this re-plan adds two new identities instead of rewriting any committed report or guide.

### Lifecycle convergence boundary

`LCR-02`, `LCR-03`, and `LCR-04` measure the still-uncommitted `review-cycle-capability-20260807-1237.md`; Workstream A therefore owns that draft and must correct its ledger, loop, and reachable baseline before committing it. `LCR-06` and `LCR-08` measure prose and effects inside the already committed `operator-findings-20260807-1235-review-cycle-capability-entry.md`. That report is immutable and must not be edited. Per `references/review-lifecycle.md`, expected effects add no closure: IMPL-03 must implement the substantive English-output and executable-effect contracts in current emitters and tests, and only a fresh independent `verified` row may close those refs. Neither implementation nor verification may claim that the historical report itself changed. A later outcome review that intentionally re-reads those historical observables may emit a new `EFF-nn`; that is a new identity handled by the ordinary target-scope gate, not grounds to mutate history or fabricate convergence.

## Triage and recurrence

All findings at or above the `medium` floor become cards. No rejection is proposed.

The Review Cycle direct-entry subject has consumed two prior cycles:

1. The 2026-08-07 12:35 capability-entry attempt created `OP-01`…`OP-03` but required a reference contract and emitted an incomplete handoff.
2. The 2026-08-07 13:05 independent review emitted `LCR-01`…`LCR-08` after the candidate broke template and routing contracts, exceeded its payload target, and retained a one-pass handoff.

The operator passed that recurrence gate in the previous request and explicitly passed it again by asking for the earlier Review Cycle work and the two new comment controls to ship in one cycle.

The two comment-control subjects have consumed zero prior delivery cycles. Earlier prototype work covers anchor recovery and detached rendering, not creation with a null anchor or owner-authorized deletion.

## Baseline evidence

- A direct Polish “change/add, then implement and verify with Review Cycle” forward test selects the candidate route but stops on a missing reference contract.
- Nine targeted Review Cycle contracts have four failures: two template failures and two routing failures.
- `review-cycle/SKILL.md` is 30,220 B, 220 B above its target.
- `CommentLayer.beginSelection()` opens a full composer with `anchor: null`; the submit path and both browser/Admin add adapters have no anchor guard.
- `comments.rules` validates no anchor, treats `allowed/{email}` as existence-only, keeps that document unreadable, and denies all thread and message deletes.
- The comment store exposes `list`, `subscribe`, `add`, `reply`, and `resolve`; neither its role state nor its realtime merge can represent an owner deletion. A removed snapshot is currently retained by `setThreads(..., true)`.
- `node --test --test-reporter=tap test/comments/anchor-navigation.test.js test/comments/config-contract.test.js` — 26/26 pass but do not exercise selection, anchorless writes, owner roles, or deletion.
- `python3 references/finding_guard.py open --root .` — 212 / 482 findings open before this re-plan.
- `design-prototype/SKILL.md` is 43,774 B under the repository's one reviewed target exemption and below the unwaivable 50,000 B hard cap.

### IMPL-01: Add a first-class direct-change entry

**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-01`
**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-02`
**Source:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-01`
**Source:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-02`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-07`
**Severity/Priority:** medium
**Workstream:** A — Review Cycle entry and delivery contract
**Reasoning tier:** high

#### Context

The current candidate recognizes only reference-backed capability deltas. An explicit target plus requested, checkable changes is already complete operator intent and must enter the ordinary lifecycle without selecting a nearby backlog.

#### What to do

1. Generalize the candidate route into a direct-change entry selected when the operator supplies a target, requested changes, and a request to implement and verify them with Review Cycle.
2. Make references optional evidence. Do not ask for a prior review, pipeline name, or reference contract when target and checkable outcomes are derivable from the request.
3. Before planning, write one stable `OP-nn` per independently verifiable requested outcome in a normal operator-findings report with executable expected effects and a complete Handoff.
4. Root the first `/impl-guide` only in the new report. Keep pre-existing open refs visible as integrity evidence and outside planning scope unless the operator passes the scope gate.
5. Preserve the boundary that Review Cycle emits artifacts but invokes no other skill. IMPL-03 owns the executable-fixture reclassification to an evidence emitter.
6. Keep mandatory `review-cycle/SKILL.md` content at or below 30,000 B without a new exemption; move route detail to one conditionally loaded reference when needed.

#### Scope

- Files: `review-cycle/SKILL.md`, `docs/impl-guides/review-cycle-capability-20260807-1237.md`, optional `references/review-cycle-change-entry.md`
- New files: `references/review-cycle-change-entry.md` only if the split retains binding dispatch and safety rules in `SKILL.md`
- Dependencies: none

#### Definition of Done

- [ ] A direct English or Polish change brief reaches this entry without a review or reference contract.
- [ ] Every requested outcome gets a distinct `OP-nn`, executable expected effect, and complete Handoff before planning.
- [ ] The first guide contains no unrelated legacy finding without an operator scope decision.
- [ ] Reference-backed changes remain the same route with extra evidence, not a second executor.
- [ ] `review-cycle/SKILL.md` is at or below 30,000 B and its contract tests pass.

#### Edge cases

- A genuinely missing target or uncheckable outcome asks only the blocking question; it never substitutes the latest report.
- An explicitly named existing report remains `delivery`, not a new direct brief.

#### Test scenarios

- **Contract:** direct English and Polish briefs with no reference materialize source findings and a plan.
- **Regression:** reference-backed capability and explicit-report delivery retain their intended scopes.
- **Lifecycle:** separate outcomes remain separate identities; unrelated open refs create no cards.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

### IMPL-02: Make the Review Cycle handoff fully iterative and scope-verifiable

**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-03`
**Source:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-03`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-01`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-02`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-03`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-04`
**Severity/Priority:** critical
**Workstream:** A — Review Cycle entry and delivery contract
**Reasoning tier:** high

#### Context

The candidate handoff describes one pass, exposes counts rather than identities, loses its ledger through a nested fence, and records an unreachable baseline. It cannot prove that the next plan comes from the newest verification report.

#### What to do

1. Emit the standard `/impl-guide` → `/start-impl` → fresh `/impl-verify` → fresh `/outcome-review` chain with exact paths as they become available.
2. If target work remains, run normal `/impl-guide` on the latest verification report, replace the current guide with that output, and continue.
3. Print exact `O(n)`, `left(n)`, `entered(n)`, and target-subset identities in every iteration; stop on the scope gate before an unrelated entered ref becomes a card.
4. Resolve and print the source report, current guide, reachable commit, and cost at explicit checkpoints. Defer only values that cannot exist yet.
5. Repair the nested Markdown fence while retaining the existing template extractor and keep success, stall, bound, recurrence, and operator gates unchanged.

#### Scope

- Files: `review-cycle/SKILL.md`, `docs/impl-guides/review-cycle-capability-20260807-1237.md`, optional `references/review-cycle-change-entry.md`
- New files: none beyond IMPL-01's optional reference
- Dependencies: IMPL-01

#### Definition of Done

- [ ] The documented plan parses as one block containing its ledger and recurrence row.
- [ ] The loop re-plans from the newest verification report and records that guide as current.
- [ ] Every iteration prints exact left, entered, and target refs.
- [ ] Every emitted baseline commit is reachable with `git cat-file -t`.
- [ ] `docs/impl-guides/review-cycle-capability-20260807-1237.md` contains the repaired parsed ledger, exact `O(n)`/`left(n)`/`entered(n)`/target identities, the iterative current-guide transition, and a reachable baseline, and is committed with the implementation.
- [ ] Success, stall, bound, and every operator gate end in an explicit report.
- [ ] Manual mode carries the same complete sequence as Goal mode.

#### Edge cases

- Convergent partial cards use the existing re-measurement branch rather than creating a needless guide.
- A non-target `IV-nn` stays visible and pauses on the scope gate.

#### Test scenarios

- **Template:** the ledger survives Markdown extraction.
- **Loop:** an open target after verification selects the newest verify report.
- **Scope:** equal counts with different entered refs still trigger the correct gate.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

### IMPL-03: Guard Review Cycle routing, emission, and artifact quality

**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-05`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-06`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-08`
**Severity/Priority:** medium
**Workstream:** B — Review Cycle executable contracts
**Reasoning tier:** high

#### Context

No executable contract protects direct briefs, routing measurements regress, and the delivery-family fixture still claims Review Cycle emits no finding identity. `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md` is committed and immutable. It remains the historical baseline for LCR-06 and LCR-08; this card corrects the emitting contract prospectively and uses the linked English direct-change report as correction evidence. Expected effects measure later outcome and do not control closure: an independent `verified` outcome on this satisfiable card closes both findings without `discharged`.

#### What to do

1. Add `tests/test_review_cycle_change_brief_contract.py` for direct entry, one-row-per-outcome materialization, optional references, legacy isolation, set deltas, re-planning, valid commit capture, and the no-auto-invoke boundary.
2. Add realistic English and Polish routing briefs. Re-measure every known-limit ratio and competitor claim; add a named allowance only for real overlap and do not lower the global threshold.
3. Move `review-cycle` from the delivery-family gap into `evidence_skills`, so existing evidence tests require stable IDs, expected effects, and Handoff.
4. Do not edit the committed 12:35 report. Require every newly emitted repository-facing source report and plan to be English and every emitted finding to carry an executable Expected-effects reading. Keep Polish only in the documented operator-facing Goal condition. Treat the linked 13:57 report as correction evidence and guard the rule on a fresh representative direct-change report fixture.
5. Prove the new positive contracts with focused revert or mutation probes and record the exact reddened set.

#### Scope

- Files: `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/families.json`
- New files: `tests/test_review_cycle_change_brief_contract.py`
- Dependencies: none; implement from this guide's contract in parallel with Workstream A

#### Definition of Done

- [ ] The three expected-effect commands in the direct-brief report pass.
- [ ] Existing ledger, recurrence, Goal, routing, evidence, and context-cost tests remain green.
- [ ] The direct Polish brief routes to `review-cycle`; a full code-review brief does not.
- [ ] The delivery-family fixture classifies `review-cycle` as an evidence emitter.
- [ ] `git diff --exit-code adacfa115f9a449b7550ee6fb25bdd4a79f35db4 -- docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md` is clean.
- [ ] A representative newly emitted direct-change report is repository-English and has one executable Expected-effects row per finding; reverting either rule reddens the named contract tests.
- [ ] Mutations redden the intended direct-entry, re-plan, and isolation tests.

#### Edge cases

- Re-measure document-frequency effects rather than editing unrelated routing explanations blindly.
- Derive one source row per outcome; never pin a literal number of outcomes.

#### Test scenarios

- **Unit:** direct-entry assertions for English and Polish requests.
- **Integration:** targeted contracts plus finding guard, payload, routing, and context-cost gates.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-04: Make comment creation anchor-first and fail closed

**Source:** `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-01`
**Severity/Priority:** medium
**Workstream:** C — design-prototype stakeholder comments
**Reasoning tier:** high
**Requires:** Node.js 22 and a Java-capable local runtime for the self-contained Firebase Rules emulator gate

#### Context

`beginSelection()` currently turns on the crosshair and immediately opens the real composer with no anchor. Posting from that state creates a page-less thread. Closing it leaves the selection listener active, and re-entering can stack listeners. The browser adapter, the Admin adapter, and Firestore all accept the malformed write.

#### What to do

1. Model selection and composition as distinct states. **Add comment** enters selection mode with a dominant, high-contrast, persistent reviewer message reading “Click the place on the page where you want to add the comment” and a clear cancel action. It exposes no textarea or Post action.
2. A valid page click creates and validates the anchor, removes the selection message/listener/crosshair, and only then opens the composer. Cancel, close, `Escape`, sign-out, repeated entry, and any error must converge through one cleanup path.
3. Define one canonical anchor schema with an explicitly named server-enforceable core. The exact top-level fields are `page`, `viewport`, `lang`, `state`, `selector`, `selectorKind`, `rx`, `ry`, `label`, and `text`, with no unknown top-level key: `page`, `selector`, `lang`, and `label` are non-empty bounded strings; `text` is a bounded string; `viewport` is `desktop|mobile`; `selectorKind` is `data|id|path`; `state` is a bounded map; and `rx`/`ry` are numbers in `0..1`. Firestore Rules enforce every expressible top-level, type, enum, size, and numeric constraint. Because Rules cannot universally type-check values under arbitrary dynamic map keys, browser and Admin validators additionally require every `state` key and value to be a bounded string, and read consumers ignore non-string legacy/untrusted state entries. Preserve numeric zero when positioning pins.
4. Enforce the schema at every creation boundary: selection/composer, `CommentLayer.startThread()`, browser `commentsStore.add()`, the Admin adapter's public add path, and Firestore thread creation. Reject before any write. Put the shared rows in `design-prototype/tools/test/fixtures/comment-anchor-cases.json`, label each row `common` or `trusted-boundary-only`, prove identical browser/Admin/Rules outcomes for every `common` row, and prove the documented stricter browser/Admin outcome for dynamic-state rows that Rules cannot express. No test may describe uncheckable Rules parity as achieved.
5. Preserve existing historical malformed threads in the overview without inventing an anchor or deleting them. Reserve detached status for a previously valid anchor that later no longer resolves.
6. Update PHASE 11 and its tests so the shipped skill instructs every generated prototype to use the anchor-first state and fail-closed rule.
7. Add a real interaction test plus desktop and mobile visual evidence showing the selection message as the dominant temporary chrome without hiding the page targets.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-comments.css`, `design-prototype/templates/comments.rules`, `design-prototype/tools/comments.js`, `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `.github/workflows/tests.yml`, `design-prototype/SKILL.md`, `tests/test_design_prototype_stakeholder_loop.py`
- New files: `design-prototype/tools/test/comments/comment-authoring.test.js`, `design-prototype/tools/test/comments/anchor-rules.emulator.js`, `design-prototype/tools/test/fixtures/comment-anchor-cases.json`, `design-prototype/tools/quality/run-comments-emulator-tests.js`, `design-prototype/tools/firebase.json`
- Dependencies: none

#### Definition of Done

- [ ] Before a point is selected, the large instruction and cancel action are visible and no composer or Post action exists.
- [ ] Selecting a valid point closes selection and opens exactly one composer carrying that anchor.
- [ ] Cancel, close, `Escape`, sign-out, error, and repeated entry leave no crosshair, prompt, or duplicate listener.
- [ ] Null, partial, wrong-typed, non-finite, or out-of-range anchors reach no browser, Admin, or Firestore write.
- [ ] One named fixture matrix proves three-way parity for the server-enforceable core and the documented stricter browser/Admin outcomes for dynamic-state rows; no impossible Rules guarantee is claimed.
- [ ] `npm run test:comments-anchor` owns an isolated emulator lifecycle, runs both anchor validators and Rules cases, and is green from a fresh checkout.
- [ ] A valid screen click and a valid inline-document comment still write successfully.
- [ ] Coordinates equal to `0` remain at the chosen edge instead of falling back to `0.5`.
- [ ] Existing detached and page-less legacy records remain readable; no migration silently rewrites them.
- [ ] Desktop and mobile evidence shows an unmistakable selection instruction.

#### Edge cases

- Clicking comment chrome, an existing pin, or the instruction itself must not choose a page point.
- A stable `data-c` or id selector remains preferred over a positional path.
- Reviewer-facing chrome remains English regardless of product language.

#### Test scenarios

- **Interaction:** drive the real `beginSelection()` through select, cancel, Escape, repeated entry, and submit.
- **Boundary:** direct invalid calls to both add adapters and Firestore creates from `common` fixture rows are denied before data changes; dynamic-state fixture rows prove the documented stricter trusted-boundary behavior.
- **Regression:** inline discussions, valid detached recovery, and exact edge pin placement remain green.
- **Visual:** inspect selection mode at desktop and mobile viewports.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-05

### IMPL-05: Add owner-only complete comment deletion

**Source:** `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-02`
**Severity/Priority:** medium
**Workstream:** C — design-prototype stakeholder comments
**Reasoning tier:** high
**Requires:** Node.js 22 and a Java-capable local runtime for the self-contained Firebase Rules emulator gate

#### Context

The current allowlist checks only document existence, the client knows only signed-in/out, every delete is denied, and removing a parent thread alone would leave its `messages` subcollection behind. The current realtime merge also retains documents removed from a snapshot.

#### What to do

1. Define one authority: an owner is the current signed-in user with a verified email whose own `allowed/{exact-email}` document contains the exact string `user: "owner"`. Missing documents, read failures, other types/case/whitespace, hosted-domain access, authorship, and client payloads all resolve to non-owner.
2. Let a user `get` only the allowlist document matching their own verified email. Continue to deny list, create, update, and delete on the allowlist and deny reads of every other record. Keep roles out of `comments.config.json`, URL state, local storage, DOM, and comment documents.
3. Resolve owner state asynchronously with an auth-generation guard so a sign-out or account switch cannot restore stale owner UI. Expose one central `canDelete`/`deleteThread` capability from the comment layer; every presentation consumes it rather than reimplementing auth. Test the race deterministically with deferred role reads: owner A starts a lookup, the session signs out or switches to B, then A's promise resolves or rejects; controls and direct deletion must stay denied for the current session.
4. Add an owner-only destructive action with explicit irreversible confirmation to the pin popover, original-thread cards on `comments.html`, and inline discussions. Non-owners see no action, direct API calls still refuse, double-submit is blocked, and failures leave the thread visible with an actionable error.
5. Delete the complete thread, not only its parent, with `status: "deleting"` as the one persisted state. Only an owner may transition `open|resolved → deleting`; nobody may transition back. While deleting, every message create/update and thread reply/resolve update checks the current parent and is denied. Remove message documents in bounded batches, then delete the parent last. A partial failure stays retryable and idempotent; every surface renders the thread as non-interactive and gives the owner an explicit **Retry deletion** action after reload. The Admin `comments.js apply` path refuses a deleting thread.
6. Handle realtime deletion and local completion so pins, detached trays, inline discussions, and the overview lose the thread for the deleting owner and other reviewers without a reload. A `removed` change from a limited query is not authoritative because the document may only have left that query window. Use a per-loaded-thread document listener or an equivalent authoritative unbounded channel; remove a thread only after that channel reports nonexistence, and tear listeners down on page eviction, unmount, sign-out, or account switch. On the real emulator, test two authenticated clients where the second loaded a thread beyond page 1 before the owner deletes it.
7. Add browser/store tests and a Firestore Rules emulator matrix. Prove denial for unauthenticated, unverified, domain-only, ordinary allowlisted, malformed-role, forged-payload, non-owner `deleting`, revert-from-`deleting`, and reply/resolve-race cases; prove exact owner deletion of threads and messages and continued denial of allowlist mutation. Pin any new test dependencies and make `test:comments-owner` start and stop an isolated emulator itself, provision its runtime in CI (including Java when the chosen Firebase CLI needs it), use an isolated project/data directory, and fail on startup or teardown errors.
8. Update PHASE 11 and the review-page reference with the exact owner record, its Firebase-project-wide scope, deletion semantics, template-copy requirement, and a safe rollout: provision and verify `allowed/{exact verified email}` with `user: "owner"` in the correct Firebase project; deploy the tested Rules first; copy all changed templates/assets second; then smoke-test both an owner and a non-owner.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-comments.css`, `design-prototype/templates/comments.rules`, `design-prototype/templates/comments.html`, `design-prototype/templates/proto-review.css`, `design-prototype/templates/proto-discussion.js`, `design-prototype/templates/proto-discussion.css`, `design-prototype/tools/comments.js`, `design-prototype/tools/test/comments/pagination.test.js`, `design-prototype/tools/test/review-pages/comments-overview.test.js`, `design-prototype/tools/test/review-pages/inline-discussion.test.js`, `design-prototype/tools/quality/executable-quality-baseline.json`, `design-prototype/tools/quality/run-comments-emulator-tests.js`, `design-prototype/tools/firebase.json`, `design-prototype/SKILL.md`, `references/design-prototype-review-pages.md`, `tests/test_design_prototype_stakeholder_loop.py`, `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `.github/workflows/tests.yml`, `tools/skill_payload_budget.py`
- New files: `design-prototype/tools/test/comments/owner-deletion.test.js`, `design-prototype/tools/test/comments/owner-rules.emulator.js`
- Dependencies: IMPL-04 is executed first inside this workstream because both cards own the same templates; there is no cross-workstream dependency

#### Definition of Done

- [ ] Only `allowed/{verified-email}.user` exactly equal to string `owner` grants deletion; every alternative is denied server-side.
- [ ] A user can read only their own role record and cannot list or mutate the allowlist.
- [ ] Owner controls appear on all three named thread-management surfaces after role resolution and nowhere for a non-owner.
- [ ] Confirmation precedes the irreversible operation; concurrent clicks produce one operation.
- [ ] Successful deletion leaves no thread document and no `messages/*` documents, including threads larger than one Firestore batch.
- [ ] New browser and Admin replies cannot enter after deletion starts; interrupted deletion can be retried safely.
- [ ] Persisted `deleting` threads are non-interactive for everyone and expose an owner-only retry action; no transition can restore them to open or resolved.
- [ ] An authoritative document-nonexistence event removes the thread from every live presentation without reload, including a real-emulator second client that loaded it beyond page 1; limited-query window changes alone never masquerade as deletion.
- [ ] Per-thread authoritative listeners are released on page eviction, unmount, sign-out, and account switch.
- [ ] Deferred role-read tests prove that sign-out and account switching stay fail closed after the stale request settles.
- [ ] `test:comments-owner` owns its emulator lifecycle and runs cleanly from a fresh CI checkout with no manually running service.
- [ ] Existing create, reply, resolve, pagination, overview, inline-discussion, and export behavior remains green.
- [ ] The executable-quality baseline is remeasured and ratcheted for the increased test count and every changed covered file; no floor is lowered to hide missing coverage.
- [ ] Existing deployed prototypes receive the exact safe rollout order: owner record, tested Rules, templates/assets, then owner/non-owner smoke tests.
- [ ] `design-prototype/SKILL.md` stays below 50,000 B; its reviewed exemption records the exact new byte count and updated evidence without creating a second waiver.

#### Edge cases

- The owner role is global to all `prototypeId` values sharing this Firebase project; documentation must say so.
- Exact email keys retain current case semantics; do not silently introduce a second normalized role path.
- Firestore does not cascade subcollections. Parent-only deletion is a failed implementation.
- A security-rule text assertion is supporting evidence, not a substitute for the emulator denial matrix.

#### Test scenarios

- **Authorization:** full negative role matrix plus exact owner in the Rules emulator and browser fake.
- **Storage:** empty, ordinary, multi-batch, interrupted, and retried deletion; parent is last.
- **Realtime:** on the actual emulator, a second client beyond page 1 receives authoritative document nonexistence and drops every presentation; a document that merely leaves a limited query remains present, and all listeners are cleaned up.
- **Interface:** pin, overview, and inline surfaces share one capability and confirmation contract.

#### Dependencies

- Blocked by: IMPL-04; serialized inside Workstream C because it extends the shared emulator harness and comment templates
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Direct-change source ingress | IMPL-01 | `review-cycle/SKILL.md` and optional conditional reference | IMPL-01, IMPL-02, IMPL-03 |
| Anchor-first comment state | IMPL-04 | comment layer and Firestore creation boundary | screen pins and inline discussions |
| Server-authoritative owner capability | IMPL-05 | exact-email allowlist record, comment layer, and Firestore rules | pin popover, overview, inline discussion |

These reuse the existing operator-findings lifecycle and comment backend. They add no second executor, role source, comment store, or lifecycle state.

## Execution plan

Runtime and workspace mode are resolved at execution time per `references/runtime-execution.md`. All cards require `high` reasoning. The three Round 1 workstreams own disjoint files and run in parallel; IMPL-04 then IMPL-05 are sequential inside Workstream C because they share the comment templates.

### Round 1 — `high` (three agents in parallel)

- **Agent 1 — Workstream A: Review Cycle entry and delivery contract** — IMPL-01, IMPL-02 — files: `review-cycle/SKILL.md`, `docs/impl-guides/review-cycle-capability-20260807-1237.md`, optional `references/review-cycle-change-entry.md` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: Review Cycle executable contracts** — IMPL-03 — files: `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/families.json` — complexity: M — reasoning: high
- **Agent 3 — Workstream C: prototype comment creation and deletion** — IMPL-04, then IMPL-05 — files: `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-comments.css`, `design-prototype/templates/comments.rules`, `design-prototype/templates/comments.html`, `design-prototype/templates/proto-review.css`, `design-prototype/templates/proto-discussion.js`, `design-prototype/templates/proto-discussion.css`, `design-prototype/tools/comments.js`, `design-prototype/tools/test/comments/comment-authoring.test.js`, `design-prototype/tools/test/comments/anchor-rules.emulator.js`, `design-prototype/tools/test/comments/owner-deletion.test.js`, `design-prototype/tools/test/comments/owner-rules.emulator.js`, `design-prototype/tools/test/comments/pagination.test.js`, `design-prototype/tools/test/fixtures/comment-anchor-cases.json`, `design-prototype/tools/test/review-pages/comments-overview.test.js`, `design-prototype/tools/test/review-pages/inline-discussion.test.js`, `design-prototype/tools/quality/executable-quality-baseline.json`, `design-prototype/tools/quality/run-comments-emulator-tests.js`, `design-prototype/tools/firebase.json`, `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `design-prototype/SKILL.md`, `references/design-prototype-review-pages.md`, `tests/test_design_prototype_stakeholder_loop.py`, `.github/workflows/tests.yml`, `tools/skill_payload_budget.py` — complexity: XL — reasoning: high

### Round 2 — Integration and artifact evidence (sequential)

Reconcile the three workstreams, run focused tests first, then every repository quality gate. Run mutation probes only in an isolated clone or otherwise exclusive checkout and restore it byte-for-byte. Exercise the Firestore Rules emulator and collect desktop/mobile comment-selection evidence. Stage the implementation report before content-level guards, commit only after all gates see their own artifacts, run `./install.sh` after skill changes, and state that existing prototype deployments still require template copy plus Firestore-rule deployment.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 3 parallel | IMPL-01…IMPL-05 | XL | high | IMPL-02 follows IMPL-01; IMPL-05 follows IMPL-04 inside their workstreams |
| 2 | 1 sequential | integration | L | high | Round 1 |

## Verification gates

Run the focused commands named by every expected effect, the full Python gates from `AGENTS.md`, and this complete Node block:

```bash
cd design-prototype/tools
npm ci
npm audit --json > /tmp/npm-audit.json || true
node quality/check-npm-audit.js /tmp/npm-audit.json
npm run test
npm run test:comments-anchor
npm run test:comments-owner
npm run test:coverage
npm run format:check
npm run lint
```

The independent verifier must additionally mutate owner authorization from `owner()` to the broader reviewer predicate and confirm the exact security test reddens, remove the anchor guard and confirm the creation test reddens, and replay a realtime removal against a second layer. It must verify all five cards from this guide, not the three cards in the previous attempt.

For LCR-06 and LCR-08, verify the prospective emitter contract and the immutable-baseline check. Do not require the historical report's literal effect counts to change, and do not use `discharged`.

## Implementation-session handoff

Open a fresh implementation session in this repository and execute **all five cards in this guide as one scope**. Do not select the older guide or modify committed reports. Preserve, repair, and commit both uncommitted Workstream A inputs; do not drop the comment cards while reconciling them. After the implementation report and commits exist, launch a fresh independent `/impl-verify` against this exact guide. If verification emits in-scope `IV-nn` findings or partial cards, re-plan from that newest verification report and continue the same bounded cycle; unrelated findings stop at the scope gate.

Paste this into the fresh implementation session:

```text
Work in /Users/mkoslacz/Workspaces/claude/claude-skills. Run /start-impl docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md and implement all five cards as one scope. Preserve and reconcile the existing uncommitted review-cycle/SKILL.md and docs/impl-guides/review-cycle-capability-20260807-1237.md inputs; do not edit committed lifecycle artifacts. Run every focused and repository-wide gate in the guide, commit only in-scope changes and the implementation report, and do not self-verify. Then hand off this exact guide to a fresh independent session running /impl-verify docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md. Any in-scope IV-nn or partial card must be re-planned from the newest verification report and completed in the same bounded cycle; unrelated findings stop at the scope gate.
```

## Handoff

- Source: `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md; docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md; docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md; docs/audits/latest-changes-review-20260807-1305.md; previous attempts docs/impl-guides/operator-findings-20260807-1357-review-cycle-direct-change-brief-impl-guide-20260807-1357.md and docs/impl-guides/review-cycle-capability-20260807-1237.md`
- Scope: `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#{OP-01,OP-02}`, `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#{OP-01,OP-02,OP-03}`, `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#{OP-01,OP-02,OP-03}`, `docs/audits/latest-changes-review-20260807-1305.md#{LCR-01,LCR-02,LCR-03,LCR-04,LCR-05,LCR-06,LCR-07,LCR-08}`
- State: `planned`
- Evidence: `uncommitted on adacfa115f9a449b7550ee6fb25bdd4a79f35db4; finding_guard after re-plan 484 findings / 252 cards / 214 open; 211 lifecycle tests and 26 targeted comment tests green, but none covers the new comment paths; Review Cycle forward test and 9 targeted contracts retain the prior 4 failures`
- Next: `/start-impl docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
