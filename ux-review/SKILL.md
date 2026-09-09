---
name: ux-review
description: >
  UI, UX, accessibility, responsiveness, and data-behaviour audit of a running application,
  grounded in both observed screens and source code. Saves a prioritized report in the resolved
  audit directory.
  Trigger for UX review, UI review, usability audit, accessibility review, audyt UX, przegląd UI.
  Optional arguments: URL and comma-separated area numbers. Defaults to all 18 areas.
---

# UX Review

Follow `references/untrusted-content.md` and `references/review-lifecycle.md`. Review whether people
can understand, operate, recover, and trust the interface. `/conversion-review` owns money impact;
`/product-review` owns missing capabilities; `/extended-code-review` owns code quality. Source code
is evidence here, not the object of style review. Every actionable item occurs once in
`## Findings`; put every `UX-nn` in Handoff Scope and run the lossless check after saving.

Before allocating the report, read `references/artifact-roots.md`, resolve the audit directory
once, and reuse its literal path for the report, self-references, Handoff, and commands. Preserve
existing source and predecessor paths exactly; `{audit-directory}` below means that resolved path.
Legacy-form paths inside fenced templates are compatibility examples; replace their new-output
occurrences with that resolved directory before saving.

**Version display:** follow `references/version-display.md`; display target: `**Toolkit version:**` in `## Metadata, scope, and evidence limits`.

## Preparation

1. Resolve the running artifact/URL, target surfaces, source repository, locales, auth states, and
   safe interaction boundary. Never type credentials, submit payments/orders, send messages, or
   trigger externally visible state. Use an authenticated session only when already handed over.
2. Read project instructions, routes, design tokens, components, data-fetch layer, forms, i18n,
   and accessibility setup. Map each important screen to its source before judging it.
3. Inventory primary jobs and screens, then select representative happy, empty, loading, error,
   validation, permission, offline/stale-data, and destructive-action states.
4. Collect metadata, discover prior matching reports across both roots through the lifecycle reader
   authority, and choose `{audit-directory}/ux-review-report-v{N}.md`. When a prior report exists,
   re-audit from scratch, keep matching `UX-nn` IDs, and call absence only `not observed at this ref`.
   Mark a preserved ID persisting: it is still a new identity per version, so a downstream card cites
   every open recurrence (`finding_guard.py open`) as an added `**Source:**` ref, never one already
   closed by verification.
5. State evidence limits. A static screenshot cannot prove focus order, loading behavior, recovery,
   responsiveness, or screen-reader semantics. Put unexercised checks in `NOT CHECKED`.

## Observation pass

Drive the product at its real viewport first, then at mobile and desktop widths appropriate to the
product. Include keyboard-only navigation and 200% zoom on key flows. For each primary job observe:

- first-use comprehension and what receives attention;
- navigation, terminology, information density, hierarchy, and readability;
- loading, empty, stale, error, validation, retry, cancellation, and success feedback;
- form completion, focus management, overlay behavior, keyboard order, labels, names, roles, states;
- narrow/wide layouts, long text, localization expansion, and non-ideal data.

Use screenshots only where visual evidence materially supports a finding. Cross-check observed
behavior in source and distinguish `[OBSERVED]`, `[CODE]`, and `[HYPOTHESIS]`.

## Review areas

Read only the files containing selected areas; all areas means all four:

- 1–4: `references/ux-review-areas-01-04.md`
- 5–9: `references/ux-review-areas-05-09.md`
- 10–13: `references/ux-review-areas-10-13.md`
- 14–18: `references/ux-review-areas-14-18.md`

For every selected area print `OK`, `needs improvement`, `problem`, `N/A — reason`, or
`NOT CHECKED — missing prerequisite`. Each actionable finding has a stable `UX-nn` ID and:

- affected job/screen/state and exact evidence;
- user consequence, affected users, frequency, and severity;
- source anchor where available;
- concrete target behavior, not merely a visual preference;
- acceptance checks for ideal and non-ideal states.

Prioritize blocked completion, loss of work, inaccessible operation, misleading state, and repeated
friction above cosmetic inconsistency. Group systemic root causes; do not bill the same defect once
per screen. Preserve deliberate design decisions that work well as invariants.

## Deliverable

Save the full report and show the decision-useful summary:

```markdown
# UX Review vN
## Metadata, scope, and evidence limits
## Product jobs and screen inventory
## UX invariants to protect
## Findings
| ID | Job/screen/state | Severity | Evidence | User consequence | Target behavior | Acceptance checks |
|---|---|---|---|---|---|---|
| UX-01 | checkout / place order / submitting | ❌ crit. | network log | double charge | disable the button while the request is in flight | click twice, expect one POST |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/ux-review-report-v{N}.md#UX-01` | double-submit guard on the checkout "Place order" button | click "Place order" twice quickly and count `POST /orders` calls in the network tab | 2 calls fire, no guard |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Area verdicts
## Non-ideal-state matrix
## Accessibility and responsive checks
## NOT CHECKED
## Quick wins
## Strategic recommendations

## Handoff
- Source: `{base URL or screen set}`
- Scope: `UX-01`
- State: `reviewed`
- Evidence: `{reviewed commit SHA}` or `uncommitted`
- Next: `/impl-guide docs/audits/ux-review-report-v{N}.md`
```

Apply relevant project-context updates only through `references/post-report-apply.md`. Do not
overwrite prior reports and do not call an issue resolved without independent verification.
