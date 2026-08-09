# Implementation Guide — make panel comment controls cancellation-safe and reachable on short mobile

**Toolkit version:** 7.2.0
**Source:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md`
**Generated:** 2026-08-09 04:03:54 +0200
**Severity filter:** low
**Baseline commit:** `6d8c656a74f0a92a62d6687c77c7f4cae2e88d89` — docs: verify target IV origin closure

## Scope and triage

This target-IV guide plans exactly one emitted medium finding. Its direct guide root is the current
comment-controls verification report; the original source OP is retained only as the proven
direct-origin relation required for Markdown closure. It neither reopens the verified domain card
nor changes SPA CZ Admin, a consumer Firebase project, the static/portable prototype boundary, or
an immutable lifecycle artifact.

## What will be done

- Make the asynchronous screen-comment layer initialization generation-safe across destroy and a
  later initialization, so a stale instance cannot acquire subscriptions or window listeners after
  it has been cancelled.
- Make short-mobile popover placement preserve access to active panel controls even when neither
  preferred placement fits without a bounded fallback.
- Prove both paths using the real template and browser geometry rather than a source-string test.

## Decision cards

None. The original panel-only controls, link-only overview, and no-fallback toolbar boundaries stay
fixed; this guide repairs the two verified gaps inside that boundary.

## Subject-cycle accounting

| Entering ref | Subject | Prior cycles | Current cycle cost | Evidence |
|---|---|---:|---:|---|
| `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01` | comment-controls | 1 | 2 | The initial implementation → fresh verify consumed round 1/5. This guide itself costs no round; its admitted first implementation → fresh verify is round 2/5. |

### IMPL-01: Prevent stale comment layers and short-mobile control masking

**Source:** `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01`
**Source:** `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02`
**Specification refs:** None — this direct target-IV repair has no implementation package; do not invent package stable IDs.
**Severity/Priority:** medium
**Workstream:** A — comment-layer lifecycle and short-mobile geometry
**Reasoning tier:** high

#### Context

The delivered screen controls correctly live in the debug panel in ordinary use, but an instance
destroyed while awaiting the Firebase client can resume afterward and attach resources whose cleanup
has already run. At a valid 390×320 viewport, the popover has no usable fallback once both its above
and beside candidates are unavailable, leaving active panel controls obscured. Both defects violate
the panel-control DoD even though the ordinary desktop and tall-mobile paths pass.

#### What to do

1. Make layer start-up and the public initialization result generation-safe across every asynchronous
   boundary. A destroyed or superseded instance must stop before assigning a client, subscribing to
   auth/authoritative data, or adding viewport/page listeners, and the older initialization must
   resolve without exposing a live layer. Preserve idempotent cleanup and the valid latest layer.
2. Make popover placement a reachability postcondition relative to the live panel-control bounds.
   When normal above/beside placement cannot fit on a short mobile viewport, use a bounded,
   scrollable fallback that remains disjoint from controls and remeasure before accepting it. Keep
   anchor-dependent pin/tray/popover behavior and ordinary desktop/tall-mobile placement intact.
3. Extend the real-template Chrome harness with a held-first-initialization race and a 390×320
   interaction case. Assert observable listener/resource cleanup, one surviving control root, exact
   non-overlap, bounded/scrolled fallback behavior, and an operable control after placement.
4. Keep the existing closed panel capability, no-body-toolbar/no-fixed-fallback rule, quiet export
   and missing-configuration paths, and independent `comments.html` overview unchanged. Do not add
   a generic DOM host, panel data fetch, sheet, SPA layer, or extra source of lifecycle state.

#### Scope

- Files: `design-prototype/templates/proto-comments.js`, `design-prototype/tools/test/comments/panel-controls.test.js`
- New files: none
- Dependencies: direct-origin target-IV admission must be performed with this guide before agents run.

#### Definition of Done

- [ ] Releasing a delayed, already-destroyed first initialization after a second generation starts
  returns no live old layer and adds no auth, authoritative-data, resize, scroll, or pagehide
  listener; the latest layer is the only live screen-comment layer.
- [ ] At 390×320 every visible pin, tray, and popover rectangle is disjoint from the active
  panel-control rectangle; a constrained fallback is bounded and scrollable where needed, and the
  affected comment control remains actionable.
- [ ] Real-template mutation cases fail when either post-await cancellation guard or the short-mobile
  bounded-placement fallback is removed.
- [ ] Existing desktop and tall-mobile flows, destroy/re-init, export/missing/pre-panel/overview
  quiet paths, link-only `comments.html`, and the panel's closed-control capability remain intact.
- [ ] Node 22 real-browser, full Node/Python, coverage, format, lint, audit, and lifecycle gates
  pass without lowering a threshold or weakening an existing mutation.

#### Edge cases

- The old initialization may resolve after `destroy()` has completed, after a newer generation owns
  the panel, or after a later page lifecycle event; none may resurrect a listener or return a usable
  stale layer.
- A short viewport may have insufficient room above and beside the anchor simultaneously; avoiding
  overlap cannot be treated as best effort.
- The fallback must not hide, disable, or turn the panel controls into a second fixed comment
  surface, and it must not affect `overview: true`.

#### Test scenarios

- **Unit/integration:** hold the first Firebase-client seam, initialize a second layer, release the
  first, and assert the first returns `null`, all stale resources remain absent, and exactly one
  panel control root survives.
- **Browser geometry:** at 390×320 open an anchored comment interaction and assert non-intersection
  among controls, pin, tray, and popover; verify the constrained content can scroll and a control
  still receives its action.
- **Mutation:** remove the post-await start guard, remove the stale-result guard, and remove the
  bounded fallback; each change must redden the named real-template case.

#### Dependencies

- Blocked by: none
- Blocks: fresh independent verification of the original comment-controls guide and its later outcome measurement.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`. This
one high-tier workstream owns both coupled template and real-browser test paths, so it runs
sequentially in the shared working directory. The guide's first admitted implementation → fresh
verification is comment-controls delivery round 2/5; planning and guide execution waves consume no
round.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: comment-layer lifecycle and short-mobile geometry** — IMPL-01 — files: `design-prototype/templates/proto-comments.js`, `design-prototype/tools/test/comments/panel-controls.test.js` — complexity: M — reasoning: high

### Guide execution wave 2 — integration

Run the real Chrome race and 390×320 cases, the existing comment/panel/overview tests, explicit
emulator matrices, full Node 22 and Python gates, and mutation probes before writing the result.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01 | M | high | target-IV admission |
| 2 | 1 sequential | integration | M | high | wave 1 |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01`, `docs/audits/operator-findings-20260808-2137-comment-controls.md#OP-02`
- State: planned
- Evidence: exact IV reproduction and baseline `6d8c656a74f0a92a62d6687c77c7f4cae2e88d89`
- Next: `/start-impl docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239-impl-guide-20260809-0403.md`
