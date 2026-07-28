# legal-review — areas 22–24: Cluster F — Access and platform

Per-area checklists for `/legal-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `legal-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `legal-review/SKILL.md` — moved, not rewritten.

---

### Cluster F — Access and platform (areas 22-24)

#### 22. Accessibility as a legal obligation

> Craft-level accessibility across the whole interface is `/ux-review`'s. This area keeps the obligation: which services are in scope, whether the purchase path can be completed, and whether the required statement exists. Report a `/ux-review` row here only as a **re-prioritisation** with its ID, not as a new independent finding.

*Is the service in scope, and can it be used by someone who cannot use a mouse or a small font?*

- Determine scope first: the European Accessibility Act has applied to consumer e-commerce services since 28 June 2025. Record whether this product is a consumer e-commerce service in the audited markets and whether the **microenterprise exemption** applies, with the headcount and turnover assumption stated. Mark national transposition specifics `transposition-dependent`.
- Traverse the entire purchase path with the keyboard only, up to and including moving focus to the final submit control **without activating it**, and record the exact component where it breaks. A break here is a completion blocker for a protected group and is the highest-exposure row this area produces.
- Verify in the DOM what a screen reader would receive on the checkout form: programmatic labels, required state, errors associated with their field, and an accessible name on the submit control carrying the obligation-to-pay wording. (Browser automation cannot run a screen reader — check the semantics, do not claim a screen-reader test.)
- Run an automated audit on the funnel templates and report violations **per template**. *(requires axe-core injectable via the browser's JS evaluation — production CSP frequently blocks it; if blocked, say the automated pass did not run)*
- Verify the funnel stays usable at 200% zoom and 320px width, and that contrast on price, fee, total and primary controls meets the threshold.
- Verify an accessibility statement exists, is reachable, names the conformity level and the feedback mechanism, and is current — and benchmark against the harmonised standard applicable at the audit date rather than a version quoted from memory.

#### 23. Marketplace and intermediary duties

> Marketplace / platform only. N/A for single-vendor products — print the N/A with its reason.

*Does the platform meet the duties it acquires by intermediating?*

- Verify seller identification and status (trader or non-trader) is disclosed on each offer, and that the consequence for the consumer's rights is stated where the seller is not a trader.
- Verify the main ranking parameters are disclosed (area 9) and that paid placement is labelled.
- Verify the terms with business users state the grounds for restriction, suspension and termination, the notice given, and the internal complaint-handling path — and that the running product actually offers that path rather than an inbox.
- Verify the notice-and-action mechanism for illegal content or offers exists, is reachable, states what happens and by when, and produces a statement of reasons to the affected seller.
- Verify advertising on the platform is identifiable as such with the payer identifiable, and that no recommender surface presents a commercial arrangement as an organic result.
- Verify traceability duties for traders selling on the platform are met by the onboarding flow rather than asserted in the T&C.

#### 24. Platform and scheme rules

*Do the rules that are contractual rather than statutory also hold — and would breaking one take the product offline?*

- Where the product ships a mobile app: check the store rules that bite on commerce — external purchase and link-out rules for digital goods, account-deletion-in-app requirements, subscription disclosure, the privacy manifest and tracking-permission behaviour, and the age rating against what the app actually contains. A store rejection is a faster and more certain outage than any regulator.
- Check card-scheme and PSP acceptable-use terms against what is sold and how it is described: prohibited or restricted categories, the descriptor, the refund and chargeback handling, and the requirement that terms, contact details and delivery policy be reachable from the payment page.
- Check any advertising-platform policy that gates the acquisition channel this product depends on — a landing page or claim that trips an ad platform's policy stops the funnel at the top without any legal process at all.
- Verify cookie and consent behaviour against the consent-signal requirements of the ad and analytics platforms in use, where those are contractual conditions of continued use.
- Record every rule in this area whose breach has an **immediate operational consequence** (delisting, account suspension, payment-processing termination) and say so plainly — these outrank slower statutory exposure in sequencing even when they are "only" contractual.

---
