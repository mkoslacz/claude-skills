# legal-review — areas 10–13: Cluster C — Price and money

Per-area checklists for `/legal-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `legal-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `legal-review/SKILL.md` — moved, not rewritten.

---

### Cluster C — Price and money (areas 10-13)

#### 10. Total price, unavoidable charges and drip pricing

*Does the consumer see the amount they will actually pay, before they invest effort?*

- Build a price-tracking table for at least 3 complete paths: displayed total at result tile → detail → selection → cart → personal-data step → payment. Any increase after the first impression is the finding, named with its step and delta. *(If `/conversion-review` has run, reuse its table rather than rebuilding it — and say so.)*
- For each added component, determine from the pricing module whether it was **mandatory and unavoidable**. Unavoidable charges belong in the headline price; optional ones must be genuinely optional and unticked.
- Verify taxes and charges genuinely payable on site are a labelled line with a concrete amount and the market's correct wording, and distinguish consumer-payable local taxes from provider-side levies embedded in the rate — the second must never be rendered as a payable line.
- Verify per-person versus per-stay and per-night versus total are unambiguous on every surface, in every market's language.
- Verify the price shown to the consumer is the price charged, in the currency charged, and that any FX or dynamic-currency-conversion markup is disclosed before authorisation.

#### 11. Reference prices and discount announcements

*Is every crossed-out price backed by real history, on every surface?*

- Enumerate **every** surface rendering a reference price, a strikethrough or a percentage badge: tiles, filters, detail, rate tables, cart, transactional email, ads and shopping feeds. Compliance is per surface, and the feed is the surface everyone forgets.
- Trace the reference in code (`oldPrice`, `compareAtPrice`, `listPrice`, `msrp`, `wasPrice`) to a price-history store. Where the reference is computed **from** the discount (`total / (1 − discount)`), there is no history at all and the badge is unbacked by construction — this is the single most common finding in this area and it is `settled` once the expression is found.
- Inspect the price-history writer for per-unit-per-market-per-currency rows and ≥30-day retention, and check its behaviour when the item was discounted for the whole window or is newly listed.
- Recompute the advertised percentage against the lowest price in the preceding 30 days and record the divergence per market.
- **State per market whether the price-indication obligation covers services as well as goods** — this decides whether a strikethrough on a booking, a ticket or a subscription is in scope at all, and it turns on national transposition. Write the observation and mark `transposition-dependent`; do not assert either way.
- Verify eligibility conditions are stated at the point of the offer, that expired campaigns stop rendering everywhere including feeds and email, and flag permanent "sale" states.

#### 12. Payment: surcharges, currency, authorisation and refunds

*Does the money mechanic match what was disclosed and what is permitted?*

- Verify no surcharge is applied to consumer cards or SEPA instruments where that is prohibited, and that any remaining surcharge for a permitted instrument does not exceed the trader's actual cost.
- Verify the payment timing model (full prepay / deposit / pay-at-property / pay-later / instalments) is stated before the consumer commits and matches what the payment code does — authorisation versus capture, deposit split amounts, second-charge date — and name the merchant of record.
- Verify additional payments beyond the main obligation require express consent and are never obtained by a pre-ticked default or an inferred agreement.
- Verify refund timing and method: refunds to the original method within the stated period, no store-credit substitution without agreement, and the refund clock starting where the law puts it rather than where operations prefers.
- Check strong-customer-authentication handling and exemption use against what the flow tells the user, and verify a failed authentication is not presented as the consumer's fault.

#### 13. Subscriptions, auto-renewal and recurring charges

> N/A where nothing recurs — print the N/A with its reason.

*Can a consumer see, predict and stop a recurring charge as easily as they started it?*

- Verify the recurring nature, the amount, the period and the first and subsequent charge dates are stated **before** commitment, adjacent to the control that creates the obligation — not only in the T&C.
- Verify a trial that converts to a paid subscription discloses the conversion date and price at signup, and sends a reminder before it converts where required.
- Verify cancellation is available through the same channel and with comparable effort as signup, is reachable while logged in without contacting anyone, and takes effect as described.
- Verify price changes on an existing subscription are notified with a real exit opportunity before they take effect.
- Verify the payment mandate matches the disclosure — the stored mandate's amount, frequency and end date against what the user was told — and that a failed renewal does not silently degrade or delete data the user still owns.
