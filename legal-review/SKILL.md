---
name: legal-review
description: >
  Evidence-led audit of consumer-law, data-protection, accessibility, and platform-rule exposure
  in a digital commerce product. Produces prioritized risks and a counsel handoff, never a legal
  verdict. Trigger for legal review, compliance audit, GDPR/privacy review, consumer-law audit,
  accessibility compliance, audyt prawny, audyt RODO. Defaults to all 24 areas.
---

# Legal Review

Follow `references/untrusted-content.md` and `references/review-lifecycle.md`. This is issue
spotting and evidence preparation, not legal advice. Use current primary sources for the relevant
jurisdiction and state the retrieval date. Flag legal interpretation for qualified counsel instead
of presenting certainty. Every actionable item occurs once in `## Findings`; put every `LEG-nn` in
Handoff Scope and run the lossless check after saving.

Before allocating the report, read `references/artifact-roots.md`, resolve the audit directory
once, and reuse its literal path for the report, self-references, Handoff, and commands. Preserve
existing source and predecessor paths exactly; `{audit-directory}` below means that resolved path.
Legacy-form paths inside fenced templates are compatibility examples; replace their new-output
occurrences with that resolved directory before saving.

**Version display:** follow `references/version-display.md`; display target: `**Toolkit version:**` in `## Scope, entities, markets, evidence mode`.

## Establish scope

1. Resolve trader/entity, product, markets, customer type, sales model, currencies, languages,
   channels, implementation repo, and report location. State unknowns.
2. Establish the safe interaction boundary. Never place an order, accept a contract, send a message,
   upload identity data, enter credentials/payment data, or change a real account. Use supplied test
   artifacts or an already-authenticated session only within the stated boundary.
3. Map the complete customer journey: acquisition/claims → ranking/search → offer/pricing → account
   and consent → checkout/payment → confirmation → cancellation/refund/complaint → review/loyalty.
4. Inventory entities, terms, policies, consent surfaces, cookies/SDKs, tracking, data recipients,
   retention/deletion, pricing rules, promotion history, review/ranking mechanics, accessibility
   statements, and platform notices. Cross-check live UI against source and configuration.
5. Determine `DATA-BACKED`, `PARTIAL`, or `HEURISTIC` evidence mode. Missing counsel decisions,
   contracts, DPIAs, logs, order samples, or CMP/analytics access go to `NOT CHECKED`.
6. Discover prior matching reports across both roots through the lifecycle reader authority, then
   choose `{audit-directory}/legal-review-report-v{N}.md`. A rerun preserves matching `LEG-nn` IDs and
   records changed evidence; it does not declare legal closure. Mark a preserved ID persisting: it is
   still a new identity per version, so a downstream card cites every open recurrence
   (`finding_guard.py open`) as an added `**Source:**` ref, never one already closed by verification.

## Sources and evidence

For current legal requirements, browse authoritative legislation, regulator guidance, standards,
and official platform rules. Record jurisdiction, instrument/version, link, and date accessed.
Use secondary commentary only to locate a primary source or expose a disputed interpretation.

Label product evidence `[OBSERVED]`, `[CODE]`, `[CONFIG]`, `[DOCUMENT]`, `[DATA]`, or
`[HYPOTHESIS]`. Separate:

- fact: what the product or document does;
- exposure: the potentially relevant requirement and affected users/markets;
- uncertainty: missing evidence or interpretation for counsel;
- remediation: product/engineering/content/control change;
- proof: how the organization can demonstrate the change.

Never infer consent validity from a banner screenshot, accessibility conformance from an automated
scan, review authenticity from labels, or lawful basis from an event name.

## Review areas

Read only the files containing selected areas; all areas means all six:

- 1–3: `references/legal-review-areas-01-03.md`
- 4–9: `references/legal-review-areas-04-09.md`
- 10–13: `references/legal-review-areas-10-13.md`
- 14–17: `references/legal-review-areas-14-17.md`
- 18–21: `references/legal-review-areas-18-21.md`
- 22–24: `references/legal-review-areas-22-24.md`

For each selected area print `no issue observed`, `exposure`, `high exposure`, `N/A — reason`, or
`NOT CHECKED — missing prerequisite`. Each finding has a stable `LEG-nn` ID, market/journey step,
affected rule, evidence, risk mechanism, confidence, owner, proposed remediation, proof, and counsel
question. Rank by plausible customer/regulator harm and reach, not by dramatic wording.

Urgent escalation is reserved for active unlawful-looking charging, materially misleading total
price, blocked statutory withdrawal/refund, sensitive-data leakage, invalid consent with active
tracking, discriminatory inaccessibility of a core transaction, or an imminent regulator/platform
deadline. Say what is observed and what remains for counsel.

## Deliverable

Save the report and show the executive summary:

```markdown
# Legal & Regulatory Exposure Review vN
## Scope, entities, markets, evidence mode
## Primary sources consulted
## Journey and data-flow inventory
## Findings
| ID | Market/step | Exposure | Rule/source | Product evidence | Confidence | Remediation/proof | Counsel question |
|---|---|---|---|---|---|---|---|
| LEG-01 | EU / first visit | consent asymmetry | ePrivacy + GDPR | reject-all costs 3 clicks | high | one-click reject-all | is symmetry required in this market? |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/legal-review-report-v{N}.md#LEG-01` | clicks to reject all non-essential cookies vs. accept all, on first visit in the relevant market | counsel or engineer opens the site in a fresh session for that market and counts clicks on each path | reject-all 3 clicks, accept-all 1 click |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Area verdicts
## Immediate stop-lines
## NOT CHECKED and evidence requests
## Counsel handoff

## Handoff
- Source: `{base URL or product scope}`
- Scope: `LEG-01`
- State: `reviewed`
- Evidence: `{reviewed commit SHA}` or `uncommitted`
- Next: `/impl-guide docs/audits/legal-review-report-v{N}.md`
```

Redact personal, credential, payment, and secret data. Keep legal questions explicit. Do not call
the product compliant or non-compliant; report evidence and exposure.
