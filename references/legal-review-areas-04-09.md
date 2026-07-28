# legal-review — areas 04–09: Cluster B — Commercial practices

Per-area checklists for `/legal-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `legal-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `legal-review/SKILL.md` — moved, not rewritten.

---

### Cluster B — Commercial practices (areas 4-9)

#### 4. Misleading actions and omissions in the offer

*Does the offer, read as a consumer reads it, say something untrue or leave out something decisive?*

- For each offer surface (tile, detail, comparison module, cart, checkout recap, confirmation), list every affirmative claim and trace it to the field or logic that produces it. Claims with no backing field are the first finding class.
- Check the decisive omissions specifically: the total price and what is not in it, the main characteristics of what is sold, the identity of the trader, the payment and performance arrangements, and the existence or absence of a withdrawal right. These are the ones whose omission is treated as material.
- Verify a badge or benefit line rendered above a mixed set of options is conditioned on the option actually selected. An unconditional "free cancellation" over a rate table containing a non-refundable rate is the canonical example, and it is `settled` as an observation even where the remedy is not.
- Check the per-market truth of each claim: a differentiator true in the home market and false in a secondary one is a finding **in that market**, and it is invisible to anyone reviewing only the primary locale.
- Verify that images, inclusions and specifications describe what is actually delivered — the room category actually booked, the variant actually shipped — and that stock or illustrative imagery is labelled where it could mislead about what is included.

#### 5. Blacklisted practices sweep

*Is the product doing any of the things that are prohibited in all circumstances, with no balancing test available?*

Walk this list explicitly and record each as present / absent / not checked. These matter disproportionately because none of them admits a "but it converts" defence:

- Bait advertising: advertising at a price without reasonable stock or availability at that price; and bait-and-switch — refusing to show or take orders for the advertised item and steering to an alternative.
- Falsely stating an offer will be available only for a very limited time, in order to force an immediate decision (area 7 measures whether the timer is real).
- Falsely claiming a code of conduct endorsement, certification, approval or authorisation.
- Falsely describing a product as "free", "gratis" or "without charge" when the consumer pays anything beyond unavoidable response and collection costs.
- Presenting rights given by law as a distinctive feature of the offer (a statutory conformity right sold as a "guarantee").
- Persistent unwanted solicitation; creating a false impression of a prize or benefit that requires a payment to claim.
- Submitting, commissioning or misrepresenting reviews or endorsements as coming from genuine consumers (area 8).
- Marketplace and ticket resale: undisclosed paid placement in search results; resale of tickets acquired by automated means.

#### 6. Dark patterns and choice architecture

*Is the user's choice free, or engineered?*

- Compare accept and reject paths anywhere a choice is offered — consent, marketing opt-in, add-ons, subscription cancellation, account deletion — on four measurable dimensions: click count, control size, contrast, and DOM/visual position. Record the numbers, not an impression. Asymmetry is the finding; the numbers are what make it undeniable.
- Inventory every pre-selection in the flow and check the default in the **submitted payload** as well as the DOM — an unticked box that still posts a truthy default is the version that survives review.
- Flag confirmshaming copy verbatim ("No thanks, I don't want to save money"), obstruction patterns (cancellation reachable only by phone or email while signup is one click), forced action (an unnecessary account as a condition of purchase), and nagging (a re-prompt after a recorded refusal).
- Check the interface's honesty about state: a disabled control with no explanation, a countdown that does not count anything, a progress indicator that hides remaining steps, a "recommended" label with no mechanism behind it.
- Verify that withdrawing a choice is as easy as making it, for every choice the product records — consent, marketing, subscription, account.

#### 7. Urgency, scarcity and claim substantiation

*Is every pressure element backed by a real, checkable value?*

- Inventory every urgency, scarcity, popularity and social-pressure element and trace each rendered value to its source in code. `Math.random`, hardcoded constants, `setInterval`, session seeding and time-of-day derivation are the signatures; each is `settled` as an observation once found.
- Reload in a fresh incognito session and observe: a countdown that resets, or expires without anything changing, is the strongest form of this finding because it is reproducible by anyone.
- Verify scarcity counters reflect the real bookable or purchasable allotment for the **current selection**, not total capacity or a global number, and that claims are scope-qualified ("on our site", "at this rate", "for these dates").
- Verify superlatives and guarantees ("best price", "lowest price guaranteed", "100% safe", "cheapest") have a stated, checkable mechanism, and that any price-match or best-price promise is honoured by a process that exists.
- Where an unbacked mechanic drives real revenue, write the finding as a **migration path to a substantiated equivalent** — a real remaining allotment, a real dated deadline — and hand the conversion trade-off to `/conversion-review` rather than arguing it here.

#### 8. Reviews, ratings and social proof authenticity

*Is the proof real, and can the product prove it is real?*

- Verify the product states how reviews are obtained and processed, and whether it takes steps to ensure they come from consumers who actually bought or used the item. The absence of that statement is itself a finding wherever reviews are displayed.
- If the UI claims "verified", "from real guests" or equivalent, find the code path linking a review to a completed, non-cancelled order or stay. Absence is `settled`.
- Inspect the review query, default sort and moderation rules for rating thresholds or flags that suppress negatives, and confirm the visible set matches the set the displayed average is computed from. Suppression is per-se prohibited.
- Check for incentivised reviews and whether the incentive is disclosed; check that the review request is not gated behind a satisfaction pre-screen that only forwards happy customers.
- Grep for fabricated proof: testimonial and avatar seed arrays, hardcoded counters, live-activity widgets with no backing data source.
- Verify aggregate scores are attributed to the right unit (item vs property vs chain) and that third-party scores name and link their source with its own methodology.

#### 9. Ranking, personalisation and paid placement

*Does the user know why they are seeing this order, and what is paid?*

- Read the ranking implementation and state what the default sort actually optimises. Where commission, bid, margin or supplier agreements weight the order, verify the main parameters are disclosed in a way the user can reach from the results.
- Verify paid placement and advertising inside results are labelled as such, distinguishably, at every viewport.
- Check for personalised pricing — a price that varies by user, device, history or segment rather than by market and time — in the pricing code and by comparing a clean profile against a seeded one. Where it exists, verify the required disclosure is rendered at the point the price is shown.
- Verify a filter or sort labelled by an objective criterion actually sorts by it, and that "recommended" and "best match" defaults are described somewhere reachable.
- Marketplace: verify the seller/offer selection logic behind a buy-box-style default is disclosed, and that supplier commercial relationships do not silently determine what appears to be a neutral recommendation.
