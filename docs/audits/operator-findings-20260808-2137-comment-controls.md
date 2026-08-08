# Operator findings — deployable reviewer-domain admission and panel-owned comment controls

**Generated:** 2026-08-08 21:37:11 +0200
**Toolkit version:** 7.2.0
**Source:** operator request 2026-08-08, including the explicit follow-up scope for reviewer email domains and mobile comment controls
**Target:** `design-prototype/` stakeholder-comment templates, deploy tooling, and prototype settings panel
**Route:** `direct-change`
**Baseline commit:** `cd7bd50ae4dd65ed064cef47eb64f36216d90995` — fix: require intake before conversational operator findings [IMPL-05]

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Enable entire email domains as comment reviewers through deployable server-side admission; match only the configured exact domains and retain exact-owner-only thread deletion. | E-01, E-02, E-03, E-04, E-09 | OP-01 |
| B-02 | Put screen comment controls in the prototype/debug panel so mobile has no overlapping standalone toolbar; retain `comments.html` as an overview link, never an in-panel sheet. | E-01, E-05, E-06, E-07, E-08 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-08 | Authorizes exactly two additions: deployable whole-domain reviewer admission with exact matching and exact-owner deletion preserved; comment controls belong in the debug panel with no mobile overlap, while `comments.html` remains a link rather than a panel sheet. | observed | B-01, B-02 |
| E-02 | local | `design-prototype/templates/comments.config.schema.json:31-35`; `design-prototype/templates/comments.config.example.json:10` | `allowedEmailDomains` is already public configuration data but accepts arbitrary non-empty strings and has no declared deploy/render path. | observed | B-01 |
| E-03 | local | `design-prototype/templates/comments.rules:7-29,66-114`; `design-prototype/tools/firebase.json:1-4` | Server rules hard-code two example domains in `hostedDomain()`. The deployed reviewer decision therefore does not derive from `allowedEmailDomains`; exact owner deletion is independently guarded by the exact `allowed/{request.auth.token.email}` record and `user == 'owner'`. | observed | B-01 |
| E-04 | local | `design-prototype/tools/test/comments/owner-rules.emulator.js:61-133`; `design-prototype/tools/quality/run-comments-emulator-tests.js:15-72` | The real emulator suite already proves exact-owner deletion and denial for a hosted-domain reviewer, but it does not render a configured domain into deployable rules or prove exact-domain admission boundaries. | observed | B-01 |
| E-05 | local | `design-prototype/SKILL.md:271-345`; `design-prototype/templates/proto-tools.js:938-949,963-1067`; `design-prototype/templates/proto-tools.css:1-72` | The settings panel is the documented sole debug-control surface and already emits an opt-in ordinary link to `comments.html`, carrying review state without a panel data fetch or sheet. | observed | B-02 |
| E-06 | local | `design-prototype/templates/proto-comments.js:814-850,862-878`; `design-prototype/templates/proto-comments.css:5-25,80-84` | Screen comments build a separate fixed `.proto-comments-tools` toolbar at the same mobile bottom-right area as `.proto-tools`, creating two independently positioned control surfaces. | observed | B-02 |
| E-07 | local | `design-prototype/templates/comments.html:1-84`; `design-prototype/templates/proto-comments.js:814-822` | The overview page deliberately starts `protoComments` with `overview: true`, builds no screen-anchor chrome, and provides the complete cross-screen thread view. It is a separate page, not a panel view. | observed | B-02 |
| E-08 | local | `design-prototype/tools/test/review-pages/panel-navigation.test.js:79-172`; `tests/test_design_prototype_stakeholder_loop.py:257-292` | Existing tests already pin the `comments.html` navigation link and prohibit reintroducing review-page sheets, but they do not exercise comment controls inside the panel at a mobile viewport. | observed | B-02 |
| E-09 | web | [Firebase Security Rules String reference](https://firebase.google.com/docs/reference/rules/rules.String), accessed 2026-08-08 | Firestore rules strings expose `lower()` and `matches()` over RE2. This current primary contract settles a material implementation choice: render validated literal domains into an anchored rule expression and normalize the token only for reviewer-domain comparison, not for owner-record lookup. | observed | B-01 |

**Deterministic web decision:** `Web: use`. The exact semantics of Firestore Rules string matching and case normalization materially control whether generated admission is secure. E-09 is the current primary source; all repository-specific facts are settled by E-02–E-08.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-02–E-08 | The implementation target is the toolkit's `design-prototype/` templates and tools, not a consumer prototype or SPA CZ Admin. | cleared |
| G-ACCEPTANCE | E-01, E-03–E-08 | Server-side configured-domain admission, exact-domain boundary checks, exact-owner deletion, one panel-owned screen control surface, and retained overview link are independently observable. | cleared |
| G-REFERENCE | E-02–E-09 | Configuration, deploy rules, existing emulator coverage, panel/comment shells, overview, documentation, and current Rules API have all been read. | cleared |
| G-CONFLICT | E-01–E-09 | No material source conflict remains: the existing panel-link/no-sheet rule is retained while only interactive screen controls move into the panel. | not-triggered |
| G-EVIDENCE | E-02–E-09 | Each finding rests on observed local code/tests plus the current primary Rules contract, not model prior. | cleared |
| G-INJECTION | E-02–E-09 | No unauthored source addressed the agent with an instruction. | not-triggered |
| G-WEB | E-09 | Required current primary Rules evidence was available and reconciled. | cleared |
| G-DECISION | E-01, E-03, E-05, E-07, E-09 | The operator fixed the material choices: exact configured domains only, owner remains exact-email-only, controls belong in the panel, and the overview remains a normal link. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | stakeholder-comment authorization | `allowedEmailDomains` is declared as public JSON but never becomes a deployable Firestore authorization decision; the only server-side domain list is a hand-edited example regex. A reviewer domain therefore cannot be enabled safely from the declared configuration. Add a fail-closed config-to-rules rendering/deploy path that validates literal DNS domains, supports case-insensitive reviewer-domain comparison only, rejects suffix/subdomain/wildcard/regex injection matches, and leaves `allowed/{verified-email}` with `user == 'owner'` as the sole deletion authority. |
| OP-02 | medium | prototype reviewer controls | Screen comment controls are a second fixed toolbar, which overlaps the fixed debug panel on mobile. Move the sign-in, add-comment, pagination, and resolved-filter controls into a panel-owned optional control area; keep tray, pin, popover, and selection affordances where their anchors require them. Preserve `comments.html` as the cross-screen overview reached through the existing normal panel link, with no panel sheet, no review-data fetch, no SPA conversion, and no regression in the overview's own controls. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-01` | A rendered Firestore rules artifact admits a verified reviewer from a configured exact domain (case-insensitively), denies lookalike suffixes, subdomains, malformed/wildcard/regex-bearing configuration, unverified accounts, and unconfigured domains, while only the exact verified-email owner record can start/delete the deletion lifecycle. | From `design-prototype/tools`, run `node --test test/comments/domain-admission.test.js` and `npm run test:comments-owner`; the latter must run the emulator against rules rendered from a fixture `comments.config.json`, not the static template. | `comments.rules` embeds `your-company.example|partner.example`; config domains never reach the deployed rule and no domain-admission renderer/emulator suite exists. |
| `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02` | Desktop and 390 px mobile integration fixtures have exactly one panel-owned screen-control root containing the sign-in/comment controls, no sibling fixed `.proto-comments-tools`, and still expose the ordinary carried-state `comments.html` link without `pt-sheet`, panel review-data fetch, or a broken `overview: true` page. | From `design-prototype/tools`, run `node --test test/comments/panel-controls.test.js test/review-pages/panel-navigation.test.js test/review-pages/comments-overview.test.js`. | `CommentLayer.buildShell()` appends a fixed `.proto-comments-tools` sibling at the same mobile corner as `.proto-tools`; no combined panel/comment mobile integration fixture exists. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Validate literal allowed domains, render them into a fail-closed deployable Firestore rules artifact, route deploy/emulator setup through that artifact, and document the exact command/order. Preserve the existing explicit reviewer allowlist and exact owner capability. | Renderer/config mutation tests plus a real Firestore emulator matrix for configured domain, boundary aliases, ordinary allowlist, and owner deletion. | E-02–E-04, E-09. | Adding a backend service, storing secrets in config, granting owners by domain, or editing a consumer Firebase project. |
| OP-02 | Add one panel extension boundary for optional screen-comment controls; migrate controls into it and remove the standalone fixed toolbar path. Retain anchor-bound overlays and the `comments.html` overview page/link contract. | Joint desktop/mobile runtime fixture, mutation checks that fail if a standalone toolbar or panel sheet returns, existing overview/navigation tests, and full tools suite. | E-05–E-08. | A SPA/framework rewrite, changing product controls, embedding all comments in the panel, or altering the standalone overview's filtering/deletion behavior. |

## Handoff

- Source: operator request 2026-08-08; E-01–E-09
- Scope: `OP-01`, `OP-02`
- State: reviewed
- Evidence: baseline commit `cd7bd50ae4dd65ed064cef47eb64f36216d90995`; local and primary-source evidence above
- Next: `/impl-guide docs/audits/operator-findings-20260808-2137-comment-controls.md low`
