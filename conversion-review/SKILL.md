---
name: conversion-review
description: >
  Conversion audit of a live e-commerce funnel or design prototype. Finds where completed
  purchases/bookings and adjacent revenue KPIs leak, separates evidence from hypotheses, and
  saves a prioritized report in the resolved audit directory. Trigger for conversion review, CRO audit, funnel
  review, checkout audit, increase conversion, audyt konwersji, audyt lejka, dlaczego nie kupują.
  Optional arguments: base URL, area numbers, and a scope brief. Defaults to all 28 areas.
---

# Conversion Review

Follow `references/untrusted-content.md` and `references/review-lifecycle.md`. Audit money
mechanics, not visual taste. `/ux-review` owns general usability; `/legal-review` owns legal
exposure; `/product-review` owns missing product capabilities. Include an overlapping issue only
when its conversion mechanism is named. Every actionable item occurs once in `## Findings`; put
every `CONV-nn` in Handoff Scope and run the lossless check after saving.

Before allocating the report, read `references/artifact-roots.md`, resolve the audit directory
once, and reuse its literal path for the report, self-references, Handoff, and commands. Preserve
existing source and predecessor paths exactly; `{audit-directory}` below means that resolved path.
Legacy-form paths inside fenced templates are compatibility examples; replace their new-output
occurrences with that resolved directory before saving.

**Version display:** follow `references/version-display.md`; display target: `**Toolkit version:**` in `## Metadata and scope`.

## Establish the audit

1. Resolve the audited artifact, environment, surface, implementation repository, markets, and
   report directory. Classify it as **LIVE** or **PROTOTYPE**. For PROTOTYPE, read only that section
   of `references/conversion-review-modes.md`.
2. Derive one P0 conversion event, its micro-conversions, and ranked P1 KPIs from the product and
   code. Mark inference explicitly. Every P1 recommendation names its possible downside to P0.
3. Set evidence mode: **DATA-BACKED** (funnel and order data), **PARTIAL**, or **HEURISTIC**. Missing
   access becomes `NOT CHECKED`, never invented reach.
4. For a live system, establish the safe interaction boundary before driving it: environment,
   allowed non-committing actions, test-traffic treatment, authenticated session already handed
   over, and available analytics/order/PSP/CRM evidence. Never request or enter credentials,
   payment details, send messages, submit an order, or trigger anything another person/system sees.
5. Read project instructions and locate routes, pricing, availability, checkout, payments,
   tracking, consent, i18n, CRM, and order-state code. If source is unavailable, label deployed
   evidence `[CLIENT-CODE]` and unproved claims `[HYPOTHESIS]`.
6. Set the report version from matching reports discovered across both roots through the lifecycle
   reader authority, then allocate it in `{audit-directory}`. If a prior report for the same artifact
   exists, read only DELTA MODE in `references/conversion-review-modes.md`.

## Evidence pass

For LIVE web products, perform three bounded walkthroughs unless scope forbids one:

- primary market, mobile, guest, reject-all consent, stop at rendered payment;
- one secondary market, mobile, same path;
- desktop campaign entry, using an already-authenticated session only if one was handed over.

Record exact URL, viewport, locale, auth/consent state, observed events, and stop point. Walk one
zero-result or lost-availability path when safely reachable. Build a single price table across at
least three complete paths: result → detail → selection/cart → personal data → payment. Screenshot
only decision points that support a finding.

For PROTOTYPE, use the walkthrough set defined in the mode reference. Do not penalize scaffolding or
missing backends as if they were product defects.

## Review areas

Read only the files containing selected areas; all areas means all five:

- 1–5: `references/conversion-review-areas-01-05.md`
- 6–9: `references/conversion-review-areas-06-09.md`
- 10–16: `references/conversion-review-areas-10-16.md`
- 17–23: `references/conversion-review-areas-17-23.md`
- 24–28: `references/conversion-review-areas-24-28.md`

Print every selected area as `OK`, `needs improvement`, `problem`, `N/A — reason`, or
`NOT CHECKED — missing prerequisite`. Each finding needs a stable `CONV-nn` ID, funnel step, KPI
mechanism, evidence label, reach/confidence, recommendation, and validation method. A finding
without observed/code/data evidence is capped at medium and framed as a test or investigation.

Conversion prioritization is **expected value**, not generic severity:

- Reach: measured population or explicit assumption.
- Impact: direction and KPI mechanism, including P0 risk.
- Confidence: strength of `[DATA]`, `[OBSERVED]`, `[CODE]`, `[RESEARCH]`, `[HYPOTHESIS]`.
- Effort: XS/S/M/L/XL with affected surfaces.

Legal concerns are a short non-blocking side-note with `legal-review` handoff; do not issue a legal
verdict here.

## Deliverable

Save `{audit-directory}/conversion-review-report-v{N}.md` and show the decision-useful summary. Include:

```markdown
# Conversion Review vN
## Metadata and scope
## KPI tree and evidence mode
## Funnel walkthrough evidence
## Funnel invariants to protect
## Findings
| ID | Step | KPI mechanism | Evidence | Reach/confidence | Effort | Recommendation | Validation |
|---|---|---|---|---|---|---|---|
| CONV-01 | shipping → payment | step completion rate | analytics funnel | high / high | M | pre-fill the saved address | A/B test on that step |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/conversion-review-report-v{N}.md#CONV-01` | shipping-info → payment step completion rate | analytics funnel exploration, Shipping → Payment step | 38% |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Area verdicts
## Price-tracking table
## Measurement-readiness gaps and NOT CHECKED
## Prioritized test backlog
## Legal side-notes

## Handoff
- Source: `{base URL or prototype path}`
- Scope: `CONV-01`
- State: `reviewed`
- Evidence: `{reviewed commit SHA}` or `uncommitted`
- Next: `/impl-guide docs/audits/conversion-review-report-v{N}.md`
```

Use exact paths/URLs and redact personal or payment data. Apply project-context updates only through
`references/post-report-apply.md`. Never overwrite a prior report or claim a metric moved without
comparable data.
