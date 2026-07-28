# legal-review — areas 14–17: Cluster D — The contract

Per-area checklists for `/legal-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `legal-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `legal-review/SKILL.md` — moved, not rewritten.

---

### Cluster D — The contract (areas 14-17)

#### 14. Pre-contractual information and the order button

*At the moment of commitment, does the consumer have everything the law puts there — and does the button say what it does?*

- Verify the final submit control carries unambiguous **obligation-to-pay** wording, resolved from the localised catalogue per market, with no hardcoded default and no source-language fallback. "Continue", "Confirm", "Finish" and their local equivalents are non-compliant; record the verbatim string per market from the string ledger.
- Verify the recap immediately above that control states the main characteristics, the full total including all charges, the duration and, where applicable, the minimum term.
- Verify the pre-contractual information set required in the audited markets is present *before* commitment and confirmed afterwards **on a durable medium** — and check what "durable medium" means in this product: a confirmation page the user cannot retrieve later is not one. *(the confirmation artifact requires a completed test order or supplied artifacts)*
- Verify delivery restrictions and accepted payment means are disclosed at the latest at the start of the ordering process.
- Verify nothing between the recap and the commit control introduces a new cost, consent or default, and that any A/B test or flag touching that control cannot serve a non-compliant variant. A running experiment on the order button is a finding until its variants are enumerated.

#### 15. Withdrawal right, its exemptions and the model form

*Is the right correctly described — neither denied where it exists nor promised where it does not?*

- Determine per product class whether a withdrawal right exists at all, and record the reasoning. The exemptions are where products get this wrong in both directions.
- **Accommodation, transport, car rental, catering and leisure services provided on a specific date or period are exempt** — verify the product neither promises a statutory 14-day withdrawal it does not owe (which creates an obligation it did not intend) nor presents its commercial cancellation policy as a statutory right, nor denies a right it does owe on a non-exempt line of business.
- Where the right exists: verify the information about it, the model withdrawal form, the deadline calculation, who bears return costs, and the refund timing are all present and mutually consistent between the T&C, the pre-contract disclosure and the confirmation.
- For digital content and services: verify the express consent to begin performance before the deadline, and the acknowledgement of losing the right, are collected as a distinct act rather than bundled into the T&C tick.
- Verify the withdrawal path in the product actually works: the form is reachable, the address is valid, and a submitted request lands somewhere with an owner. *(never submit one on production — read the rendered path and settle the handling in code or from an operator-driven session)*

#### 16. Cancellation, refund and liability terms versus what the backend enforces

*Do the promises on the screen match the rules the system runs?*

- For every terms string that carries a deadline — free cancellation, modification cut-off, balance due, refund window — find the computation that produces it and verify the rendered value is derived from it rather than written by hand. Multiple hardcoded copies of the same deadline across screens is a `settled` finding: it guarantees divergence, and one of the copies is already wrong.
- Diff the terms text at selection, at the recap, on the confirmation page and in the confirmation email. Divergence between them is both an evidential problem and a disclosure one. *(confirmation surfaces require a completed test order or supplied artifacts)*
- Verify the deadline is expressed as an absolute local date **and time** with its timezone unambiguous, and check the computation's timezone against the display's — a cutoff computed in UTC and shown as local silently moves the consumer's right by hours.
- Check the liability and non-conformity terms against the mandatory minimum: no exclusion of statutory conformity rights, no shifting of the burden of proof inside the statutory period, no fee for exercising a statutory right.
- Verify supplier- or stock-initiated changes (cancellation, downgrade, substitution, delay) trigger the disclosure and the remedy the terms promise, and that the refund path for them exists rather than being a support workflow.

#### 17. Package travel and linked arrangements

> Travel only. N/A elsewhere — print the N/A with its reason.

*Does combining services create a package the product has not noticed it is selling?*

- Determine from the booking flow and the code what combinations are possible in one transaction or through a click-through with data transfer — accommodation plus transport, plus car rental, plus a significant tourist service — and where each lands: package, linked travel arrangement, or single service.
- Where a package is created: verify the standard information form is presented before commitment, the organiser is identified, insolvency protection is disclosed with the protecting body named, and the price-revision, transfer and termination rules are stated.
- Where a linked travel arrangement is created: verify the specific information about the weaker protection is given, and that the flow does not present it as a package.
- Verify the boundary logic against what marketing actually sells — a bundle promoted as one holiday and contracted as three separate services is the shape that fails here, and it is answerable only by reading both the campaign and the order model.
- Mark this area `transposition-dependent` by default and route the boundary question to counsel with the exact combinations enumerated; the classification turns on facts this skill can gather but not on a judgement it should make.
