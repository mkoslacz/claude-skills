# Implementation Guide — deployable reviewer-domain admission and panel-owned comment controls

**Toolkit version:** 7.2.0
**Source:** `docs/audits/operator-findings-20260808-2137-comment-controls.md`
**Generated:** 2026-08-08 21:37:11 +0200
**Severity filter:** low
**Baseline commit:** `cd7bd50ae4dd65ed064cef47eb64f36216d90995` — fix: require intake before conversational operator findings [IMPL-05]

## Scope and triage

This guide plans exactly the two reviewed findings in its source report. Both clear the `low`
threshold. No finding is proposed for rejection and no legacy backlog is imported.

The target is only `design-prototype/`. Do not change SPA CZ Admin, a consumer Firebase project,
or any immutable lifecycle artifact. Preserve the static, file-openable prototype format and the
existing explicit reviewer/owner lifecycle.

## What will be done

- Make `allowedEmailDomains` a validated input to a generated, deployable Firestore rules artifact,
  then prove real server-side admission and exact-owner-only deletion in the emulator.
- Put interactive screen-comment controls into the existing prototype/debug panel, removing the
  competing fixed mobile toolbar while retaining anchor-bound overlays.
- Keep `comments.html` as the ordinary, carried-state overview link; it must never become an
  in-panel review sheet or fetch/rendered panel payload.

## Decision cards

None. The operator already selected the material product/security boundaries: exact configured
domains, exact-email owner authority, one panel-owned screen-control surface, and a separate
overview page.

### IMPL-01: Render configured reviewer domains into deployable server rules

**Source:** `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01`
**Specification refs:** None — this direct-change source has no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** A — comment authorization and deploy evidence
**Reasoning tier:** high

#### Context

The browser and CLI validate `comments.config.json`, but Firestore evaluates the separately
hand-authored `comments.rules` file. That split means a configuration declaring a reviewer domain
does not change server authorization. The fix must compile only validated literal domains into the
artifact the Firebase CLI/emulator actually loads; a client-side check cannot establish access.

#### What to do

1. Define a strict `allowedEmailDomains` contract shared by the existing browser/CLI validator and
   an offline rules renderer: accept canonical literal DNS domains only, reject empty labels,
   leading/trailing whitespace, addresses, wildcard forms, regex syntax, and duplicate canonical
   values. Treat a missing optional domain list as no domain grant; keep the exact per-email
   reviewer allowlist functional.
2. Split the current static rules into a non-deployable template plus one deterministic renderer
   under `design-prototype/tools/`. Render a fully anchored, safely escaped exact-domain predicate
   from the validated configuration into the rules file used by both `firebase deploy` and the
   emulator harness. Compare reviewer domains case-insensitively through the Rules string API;
   do not normalize or broaden the exact owner record lookup.
3. Keep the current `signedInWithEmail`, thread/message validation, one-way deletion lifecycle,
   and `allowed/{verified-email}.user == 'owner'` authorization intact. Domain membership grants
   reviewer actions only; it never grants delete or permission to change `allowed/` records.
4. Make the deploy instructions fail closed: identify template, rendered output, config path, and
   Firebase CLI configuration explicitly. A raw template or stale output must not be the deploy
   input. Update the example/schema and Phase 11/review-page documentation without adding a
   secret, credential path, or executable configuration field.
5. Extend the emulator runner so a fixture configuration produces the exact rule artifact under
   test. Add a dedicated domain-admission matrix and retain the owner-deletion matrix against the
   generated artifact.

#### Scope

- Files: `design-prototype/templates/comments.config.schema.json`, `design-prototype/templates/comments.config.example.json`, `design-prototype/templates/comments.rules` (replace with an explicitly non-deployable template or equivalent), `design-prototype/tools/render-comments-rules.js` (new), `design-prototype/tools/firebase.json`, `design-prototype/tools/quality/run-comments-emulator-tests.js`, `design-prototype/tools/test/comments/config-contract.test.js`, `design-prototype/tools/test/comments/domain-admission.test.js` (new), `design-prototype/tools/test/comments/domain-rules.emulator.js` (new), `design-prototype/tools/test/comments/owner-rules.emulator.js`, `design-prototype/SKILL.md`, `references/design-prototype-review-pages.md`, `tests/test_design_prototype_stakeholder_loop.py`
- New lifecycle artifacts: this source report, this guide, and their later implementation, independent-verification, and outcome reports
- Dependencies: none

#### Definition of Done

- [ ] The Firebase deploy/emulator path consumes a renderer output derived from the same schema-validated `allowedEmailDomains` config; no client-only gate or hand-edited example regex is an authorization source.
- [ ] A configured `acme.example` admits verified `person@acme.example` and its case variant as a reviewer, but denies `person@sub.acme.example`, `person@acme.example.evil`, `person@notacme.example`, unauthenticated/unverified users, and every malformed/injected domain value before rules are rendered.
- [ ] Domain matching is fully anchored and safely escaped; mutation cases that drop an anchor, permit a wildcard/regex payload, or replace generated rules with the template fail red.
- [ ] Ordinary per-email reviewer records still work, but a domain reviewer, malformed owner record, wrong-case owner email, and forged client field cannot begin or finish deletion; only the exact verified-email owner record can do so.
- [ ] Documentation gives one reproducible render → deploy → owner-record → reviewer/owner smoke-test order and says that an empty/missing domain list grants no domain access.
- [ ] Existing anchor, pagination, authoring, owner-deletion, config, lint, format, coverage, and full Node tests remain green.

#### Edge cases

- A domain is not a suffix permission: a configured parent does not imply a subdomain and a lookalike suffix never matches.
- Reviewer comparison may normalize email case only for the domain predicate; the owner document path remains exact and case-sensitive.
- `allowedEmailDomains` is public configuration, never a substitute for Firebase Authentication, Firestore Rules, or owner records.
- An interrupted deploy/test run must not silently fall back to the old hard-coded rule file.

#### Test scenarios

- **Unit:** config/schema/renderer cases cover canonical values, malformed labels, wildcard/regex/address inputs, duplicate canonical domains, a missing list, deterministic output, and anchor/escape mutations.
- **Integration:** the Firebase emulator loads rules rendered from fixture config and proves reviewer read/create/reply/resolve admission at one exact domain plus all boundary denials; the owner suite retains its exact-record deletion matrix.
- **Mutation:** intentionally unanchor the generated predicate, substitute a wildcard-bearing domain, or bypass renderer output in the Firebase configuration; each mutation must make the named test set fail.

#### Dependencies

- Blocked by: none
- Blocks: independent verification and outcome measurement of `OP-01`

### IMPL-02: Host screen-comment controls inside the debug panel

**Source:** `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02`
**Specification refs:** None — this direct-change source has no validated implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** A — comment authorization and deploy evidence
**Reasoning tier:** high

#### Context

`protoTools` already owns the one debug panel and its review-page link, but `CommentLayer` appends
a competing fixed toolbar. On small viewports both use the bottom-right corner. The overview is
deliberately a separate page with no pin chrome, so moving screen controls must not turn it into a
panel sheet or regress its page-specific filter/sign-in/deletion presentation.

#### What to do

1. Add one narrow, lifecycle-safe extension boundary in `proto-tools.js` for optional reviewer
   controls after `protoTools.init()` creates the panel. It must be unavailable in `?nopanel=1`
   export mode and must not allow arbitrary product UI injection.
2. Migrate `CommentLayer` screen controls — sign-in, add-comment, load-older, and show-resolved —
   into that panel-owned area. Preserve their existing auth transitions, disabled/hidden states,
   pagination, selection cleanup, accessibility labels, and teardown behavior. Remove the
   standalone `.proto-comments-tools` build/CSS path rather than hiding it at a breakpoint.
3. Leave the anchor-dependent pin, detached tray, selection instruction, and thread popover as
   their own bounded overlays. They must not overlap the panel controls in the mobile interaction
   flow, and export mode must still build none of them.
4. Keep `cfg.comments` as the normal carried-state link to `comments.html`. Do not add a comments
   sheet, panel data fetch, second comment client, or in-panel rendering of the overview. Keep
   `comments.html` on `overview: true` and preserve its own page controls.
5. Update Phase 6/11 and the review-page reference so the documented single control location,
   link-only overview, mobile behavior, and no-SPA/static boundary match the runtime behavior.

#### Scope

- Files: `design-prototype/templates/proto-tools.js`, `design-prototype/templates/proto-tools.css`, `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-comments.css`, `design-prototype/tools/test/comments/comment-authoring.test.js`, `design-prototype/tools/test/comments/panel-controls.test.js` (new), `design-prototype/tools/test/review-pages/panel-navigation.test.js`, `design-prototype/tools/test/review-pages/comments-overview.test.js`, `design-prototype/SKILL.md`, `references/design-prototype-review-pages.md`, `tests/test_design_prototype_stakeholder_loop.py`
- Dependencies: none; share Workstream A because both cards update the same phase/reference contract and cross-cutting Node test boundary

#### Definition of Done

- [ ] After ordinary `protoTools.init()` followed by `protoComments.init()`, screen comment controls are descendants of exactly one panel root; no `.proto-comments-tools` sibling or second fixed toolbar is created on desktop or at 390 px mobile width.
- [ ] Sign-in, signed-in add-comment, load-older, resolved filtering, error recovery, selection cancellation, sign-out, and layer destroy keep their current observable behavior through the panel-owned controls.
- [ ] At mobile width the panel and comment controls occupy one coherent, operable surface; the anchor tray/pin/popover remain separately positioned only when their thread/selection state requires them and never mask the active panel control.
- [ ] `?nopanel=1`, missing configuration, and `file://` remain quiet/no-chrome paths. No panel control, standalone toolbar, pin, tray, selection instruction, or popover appears in export mode.
- [ ] `comments.html` stays a normal link generated by `pageLinkConfig`, carries configured demo state, contains no in-panel sheet/fetch path, keeps `overview: true`, and continues to render/filter its cross-screen overview independently.
- [ ] No SPA/framework, product control, or review-page behavior changes; full Node/Python quality gates remain green.

#### Edge cases

- A review-page overview has no debug panel and must continue to omit screen-anchor controls rather than creating a fallback toolbar.
- A legacy screen that initializes comments before the panel must fail visibly and safely according to the documented ordering; it must never recreate a fixed fallback surface.
- A second `init()`/destroy cycle cannot duplicate panel controls or retain listeners from the prior layer.
- The panel link and its carried query string must survive even when comments configuration is absent.

#### Test scenarios

- **Unit:** a combined real-template DOM harness verifies panel extension registration, state transitions, cleanup, duplicate-init prevention, export behavior, and the retained link-only page configuration.
- **Integration:** run the actual `proto-tools.js` then `proto-comments.js` at desktop and 390 px mobile fixtures; assert one control root, usable sign-in/add/filter/pagination actions, no bounding-box overlap, and preserved `comments.html` overview behavior.
- **Mutation:** reintroduce a body-appended `.proto-comments-tools`, a fixed mobile toolbar rule, a panel `fetch`, or `pt-sheet` markup; the combined/runtime or navigation test must fail.

#### Dependencies

- Blocked by: none
- Blocks: independent verification and outcome measurement of `OP-02`

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Validated config-to-rules deployment artifact | IMPL-01 | `design-prototype/tools/render-comments-rules.js` and Firestore rule template/config | Firebase deploy, emulator tests, Phase 11 setup |
| Panel-owned optional reviewer-control extension | IMPL-02 | `design-prototype/templates/proto-tools.js` | `proto-comments.js` screen controls only |

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`.
Both cards share documentation and test-contract files, so they are one high-tier workstream and
must not be split across a shared working directory. This initial `/start-impl` attempt plus its
fresh independent verification consumes one delivery round; any later dirty exact repair plus
fresh verification consumes the next round. Internal guide execution waves and a clean outcome do
not consume additional rounds.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: comment authorization and deploy evidence** — IMPL-01, IMPL-02 — files: all card scopes above — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01, IMPL-02 | L | high | none |

## Handoff

- Source: `docs/audits/operator-findings-20260808-2137-comment-controls.md`
- Scope: `docs/audits/operator-findings-20260808-2137-comment-controls.md#{OP-01,OP-02}`
- State: planned
- Evidence: uncommitted source report and guide; baseline `cd7bd50ae4dd65ed064cef47eb64f36216d90995`
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137.md`
