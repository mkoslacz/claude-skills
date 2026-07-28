# legal-review — areas 01–03: Cluster A — Who you are and where you trade

Per-area checklists for `/legal-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `legal-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `legal-review/SKILL.md` — moved, not rewritten.

---

### Cluster A — Who you are and where you trade (areas 1-3)

#### 1. Trader identification and mandatory disclosures

*Can a consumer find out who they are contracting with, and reach them, from any page?*

- Verify the trader's legal name, registered address, registration number, VAT identifier and (where applicable) authority registration are present and reachable from every page including checkout, per market. A footer link that 404s in one locale is a per-market finding.
- Verify at least one electronic contact channel that permits **rapid, direct and efficient** communication is offered, and test that it works: send-address validity, a form that returns a confirmation, a stated response time. A contact form with no acknowledgement and no address is a finding.
- Verify the identity shown to the consumer is the same entity across the footer, the T&C, the order confirmation, the invoice and the payment descriptor on the card statement. A descriptor naming a different entity is a chargeback driver as well as a disclosure defect (hand the money side to `/conversion-review`).
- Verify the complaint procedure is described with its steps and its deadlines, and that the out-of-court dispute-resolution information required in the audited markets is present and current.
- Marketplace: verify each seller's identity is disclosed on the offer page, and that the platform states plainly whether it or the seller is the consumer's counterparty — including what changes about the consumer's rights when it is the seller (area 23).

#### 2. Jurisdiction, counterparty class and applicability

*Which obligations actually bite here, and does the product know which kind of customer it is talking to?*

- Confirm the jurisdiction matrix from PREPARATION against what the product does rather than what it says: which markets can complete a purchase, which currencies are chargeable, where inventory can be delivered or consumed, and what the geo/locale routing does to a user from an unlisted country.
- Verify the choice-of-law and jurisdiction clauses in the T&C do not purport to deprive a consumer of the protection of their own country's mandatory rules, and check for the classic unfair-term shapes: exclusive foreign forum, unilateral amendment without notice or exit, blanket liability exclusion, automatic renewal without a stated exit.
- Where the product serves both consumers and businesses, verify the two are distinguishable at the point of contracting and that B2B-only terms are not applied to consumer orders. An invoice-data field that silently converts a consumer into a trader is a finding.
- Record the size- and role-based thresholds that switch obligations on or off for this product, with the assumption stated and marked for confirmation.

#### 3. The document set, its versions and its acceptance record

*Do the published documents match the product, each other, and what was accepted?*

- Inventory every published document per market (T&C, privacy policy, cookie policy, withdrawal instructions and model form, complaint procedure, accessibility statement, cancellation and refund policy, loyalty and promotion rules) and record for each: URL, last-updated date, language, and whether a version identifier exists at all.
- Verify each document is available in the market's language — not a source-language fallback and not machine translation of a legal text presented as authoritative.
- Verify the acceptance record: what exactly the user accepted, which version, when, and whether the system can reproduce it for a specific order. A T&C acceptance that stores a boolean and no version cannot be evidenced later, and that is the finding.
- Verify the change process: how users are notified of material changes, what notice period is given, and whether continued use is treated as acceptance of terms that materially change the bargain.
- Diff the documents against the product on the three points that diverge most often: the cancellation and refund rules, the delivery or performance commitments, and who the counterparty is. Where the document and the running product disagree, record both verbatim — that pair is the finding, and it is usually the strongest evidence in the whole report.
