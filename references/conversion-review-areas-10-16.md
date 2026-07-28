# conversion-review — areas 10–16: Cluster C — Decision surfaces

Per-area checklists for `/conversion-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `conversion-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `conversion-review/SKILL.md` — moved, not rewritten.

---

### Cluster C — Decision surfaces (areas 10-16)

#### 10. Viewport economics and attention hierarchy

> Cross-cutting: apply to every funnel step. Boundary with `/ux-review`: they own information density and attention hierarchy anchored to each screen's job, on every screen; this area keeps, for named funnel steps only, the measured pixel share of the first viewport, the count of offers visible above the fold, and anything whose finding carries a money mechanism. **Ceding the interpretive frame with the verdict is what breaks this area** — a pixel share with no statement of what the fold was supposed to buy is a number that will be read as a leak whatever it says, so this area derives its own narrow frame (the next micro-conversion, below) and keeps it. The only question in this area is what the pixels the user sees first buy for the next funnel step — every finding names that step. Several bullets below (sticky chrome, ballast, the attention-hierarchy ranking, one dominant next action) exist in `/ux-review` too: here they are the **measured, per-step** version and are reported only with a money mechanism. Where both skills have run, the general verdict is theirs and is not restated here.

*Does the first viewport of each step spend its space on what the user needs to take the **next funnel step** — or on chrome, ballast and undifferentiated detail?*

**Write down what each step's first viewport is for, before you measure it.** One line per funnel step: *the next step is X; the control or information that produces X is Y.* This is not `/ux-review`'s Screen Job Map and it does not replace it — theirs is about the user's job on the screen, this is strictly about the next micro-conversion. Without it, "the fold is wasted" has no referent, and the measurement will simply rank whatever the layout already emphasises. Two examples that behave completely differently and are constantly confused:

- **A results or listing step** exists to make the user open an offer. Its fold is spent well on offers and badly on anything else.
- **An entry step whose next micro-conversion is a search** exists to capture intent. Its fold is spent well on the search control and on whatever makes the user trust it enough to use it. Offers above the fold on such a step are a *bonus*, not a requirement, and their absence is not a finding on its own — it is a finding only where the design's own thesis is that this step *is* the listing, or where the search control does not dominate the viewport it was given.

- **A control that starts a micro-conversion is decisional content, not chrome.** The hero search, the date picker, the destination or category selector, the primary "start" CTA: each of them *is* the next funnel step, and counting them as chrome inverts the finding on every travel, marketplace and configurator entry page in existence. Chrome is what carries the user nowhere from here: header, nav, breadcrumbs, promo strip, app-install banner, consent bar, brand storytelling, footer intrusion. A search bar on a *results* page, where the next step is opening an offer rather than searching again, is chrome; the same component on the entry page is the CTA. Classify by the step's next micro-conversion, never by the component's name.
- **Measure the fold, do not eyeball it.** For each funnel template at 375×812, record the share of the first viewport spent on chrome, on decisional content, and on the control that produces the next step — three numbers, not two — plus **how many offers or list items are at least partly visible**. On a step whose next micro-conversion is opening an offer, one item above the fold is a P0 finding: the user cannot perceive that there is a choice at all. On a step whose next micro-conversion is something else, that count is context, and reporting it as a leak requires the mechanism first.
- **Sticky chrome is a recurring tax.** Measure the height of persistent headers/footers during scroll on results and checkout. Chrome that keeps consuming the viewport costs on every screen of every session.
- **One dominant next action per screen, visible without scrolling** — on *every* funnel step: landing, list, detail, cart, each checkout step, and the empty/error/zero-result states. Where the next step needs data the user has not given, **that input is the CTA** and the whole of this area applies to it: it is measured as decisional content, it must dominate, and a competing element that outweighs it is the finding — not the absence of something else.
- **Attention hierarchy vs real decision drivers.** Derive the category's actual decision drivers first (total price, availability, rating and review count, cancellation or return terms, delivery or check-in date, promotion) and verify the visual weight ranking matches them. Flag every surface where secondary detail — internal taxonomy, SKU or property codes, badge clutter, boilerplate — competes on equal footing with price and availability.
- **Ballast belongs out of the way.** SEO copy blocks, legal appendices, brand storytelling, long FAQ and link farms on funnel pages must be collapsed, placed below the decision area, or moved off the funnel path entirely. The exception is pre-contractual information the law requires at that step (total price, terms, obligation-to-pay wording — see areas 13, 16 and 20): that stays where the law puts it. Everything else is ballast and is measured by how far it pushes the offer down.
- **Density is measured here, not judged here.** The general verdict on dead space and undifferentiated walls is `/ux-review`'s. This area keeps the numbers per funnel step — offers or list items at least partly visible in the first viewport, the chrome share, the decisional share, and the share held by the control that produces the next step — each reported next to the step's stated next micro-conversion, never on its own.
- **Repeat at desktop 1280×800 and at 200% zoom / 320px width.** The fold budget differs per viewport and the defects cluster on the smaller ones. Record the measurement, not an impression; if the optional fold-measurement pass was not budgeted, this repeat goes to NOT CHECKED rather than being estimated.

#### 11. Detail page as a decision-support surface

*Can the user answer every question that blocks the decision without leaving this page?*

- List the category's blocking questions (price for the actual selection, availability, what is included/excluded, cancellation or return terms, delivery date or check-in times, location, key specs) and verify each is answerable without a page load or a tab the user must know to open.
- Verify the buy/booking widget is above the fold at 375×812, becomes sticky on scroll, and shows the price for the user's actual selection — not a "from" price.
- Audit decisive media: count, category-critical shots present, gallery usable on mobile, above-fold LCP image not lazy-loaded.
- Verify cross-sell/upsell never pushes the primary CTA below the fold and is never injected between price and CTA.
- Verify the top category-specific abandonment facts sit *before* the CTA: shipping cost and delivery date (retail); total incl. taxes and fees plus the free-cancellation deadline (travel).
- Unavailable states offer a concrete next action rather than a disabled greyed button (hand to area 8).
- Retail: size/fit guidance in the local sizing convention, per-product measurements, stock state matching the inventory source of truth including reserved-in-cart. Marketplace: if booking is not instant, this is stated **before** the CTA with expected response time and what happens to the user's money while pending.

#### 12. Offer integrity: availability and price accuracy from search to payment

> Applies wherever inventory or price is dynamic or supplier-fed. N/A for a fixed static catalogue.

*Does the offer the user selected still exist, at the same price, at the moment they pay — and if not, what happens?*

- Read the price-tracking table from the Walkthrough Protocol. For every step where the amount changed or the offer disappeared, identify the cause in code: which cache served the stale value, or which revalidation is missing.
- Grep every caching layer on price and availability (CDN, search index, Redis, client store) and list TTLs. Flag any TTL longer than the supplier push interval and any layer not invalidated by a supplier webhook.
- **Verify what the cache is keyed on, not only how long it lives.** For every cached funnel response record the cache key and the `Vary` / `Cache-Control` headers, and confirm that market, locale, currency, consent state, authentication and any member or personalised price are either part of the key or excluded from the cache entirely. Compare `age` / `x-cache` / CDN debug headers on the same URL from a fresh profile in each walked market and diff the rendered price and currency against an uncached request — on staging/local where available, since these probes fall outside the production request budget. *(the authenticated and member-price keying requires a handed-over session or the CDN/cache configuration)* Check too that geo or locale routing cannot pin a user to a market they did not choose, and that an error, empty result set or sold-out response cannot be stored and served after the underlying state recovers — a cached zero-result page for a high-demand query is invisible to every walkthrough that does not hit that edge node.
- Verify an explicit revalidation against the source of truth on entering checkout and again before payment authorisation, with the result **diffed against what the user was shown** rather than silently overwritten.
- Force the failure (mock the availability API or change a test calendar, staging only) and observe the user-facing result: dead end, or context-preserving recovery.
- Check price-delta handling: a lower price applies automatically; a higher price shows old total, new total and delta and requires explicit user action. Silent upward re-pricing is the most expensive event in the funnel — it is discovered at the moment of commitment, when the user's only alternatives are leaving or paying more than they agreed to, and the abandonment it causes is indistinguishable in analytics from ordinary payment-step drop-off. Legal side-note as well.
- Confirm results and the detail-page calendar read the same source at the same freshness; hunt the mismatch by diffing both API responses.
- Check per-supplier last-successful-sync monitoring, and whether stale or failed-sync inventory is still ranked and served as bookable.
- **Time is an operational input, not a display detail.** For every date-driven value establish the timezone it is *computed* in and compare it with the one it is *shown* in: availability and same-day cutoffs, check-in/check-out and delivery cutoffs, hold and reservation TTLs, cancellation deadlines (wording → area 13) and campaign start/end (→ area 22). Probe the boundaries rather than the middle: today's and tomorrow's availability late in the local evening, a stay or delivery window crossing a DST change (the night count and the total must not move by one), month-end and 29 February ranges. *(boundary probes require staging/local or a time-shiftable environment — they are outside the production request budget; on production settle the computation from the API payload timestamps and mark the rest INVESTIGATE)* Settle the computation in the code or in the API payload's timestamps, never from the rendered string — a cutoff evaluated in UTC or in the supplier's timezone makes a market unbookable for hours of every day, throws nothing, and shows up only as revenue that was never there.

#### 13. Terms as decision inputs and objection handling

*Are cancellation, return, delivery and payment terms answered on the same screen as the button — and do they match what the backend enforces?*

- Enumerate the category's top objections (total cost, cancellation/return, delivery or arrival certainty, payment safety, is it as pictured, who do I contact) and locate the exact on-screen element answering each **on the decision screen**. Missing answers are findings. For objections this screen genuinely cannot answer, name the channel that can (host/seller Q&A, chat, phone, callback), its real median response time against the free-cancellation deadline and the typical booking window, and whether the answer is written back onto the offer. A channel proposed without a named unanswered objection is the banned generic trust fix.
- Verify the cancellation deadline is an absolute local date and time, and return terms (window, who pays, method, refund timing) are text on the offer page and in the checkout summary — not only behind a modal, accordion or linked T&C.
- Verify delivery/arrival is a concrete date derived from real cutoff and fulfilment data, shown on detail, cart and checkout, with per-line dates for mixed or backordered carts.
- Trace every "free cancellation", "free returns", "price match" or guarantee badge to the underlying policy field. An unconditional badge over a mixed set of options wins the purchase and pays for it afterwards, in refund disputes, cancellations and support contacts — costs that land **after** the purchase event has been counted, so they never appear as a funnel loss and instead show up as an unexplained reversal rate (area 27). Legal side-note as well.
- Verify payment-terms copy matches the payment code exactly (authorisation vs capture, deposit split amounts, second-charge date).
- Diff the terms text shown at selection, at the recap, on the confirmation page and in the confirmation email — divergence between them is a common, high-cost trust defect. *(the confirmation page and email require a completed test order or user-supplied artifacts)*
- Verify comparable options (refundable vs non-refundable, prepay vs pay-later) are shown side by side with the price difference stated, not defaulted silently.
- Travel: what the user is actually asking at this screen is "can I get my money back, and until when". Verify that question is answered once, in one place, with one date — and that the answer the screen gives is the answer the backend enforces. Whether the policy is commercial or statutory, and how it must be described, is `/legal-review`'s; a mismatch between the two answers is a conversion finding here, because it is discovered at cancellation time and returns as a dispute rather than as a drop-off.

#### 14. Social proof and review authenticity

> Applies wherever reviews, ratings, testimonials or counters are displayed.

*Is the proof real, recent, specific to this item and visible at the decision point — and can the code prove it?*

- Verify reviews show count, distribution, dates and reviewer identity level; an average with no count or dates is weak proof. Record the newest review date on a sample of active items.
- Inspect the reviews query and default sort for rating thresholds or moderation flags that suppress negatives, and confirm the visible set matches the set the average is computed from. Suppression does not remove the disappointment, it relocates it: the user decides against a signal the stay or the product will not match, and the cost returns as cancellations, returns and reversal reason codes (area 27) rather than as a lower conversion rate. Legal side-note as well.
- If the UI claims "verified" or "from real guests", find the code path linking a review to a completed, non-cancelled order or stay. An unbacked claim is buying conversions the product cannot keep — it has to come off the page the first time anyone challenges it, taking its conversion with it — so treat it as borrowed rather than earned. Legal side-note as well.
- Grep for fabricated proof: hardcoded counters, testimonial/seed arrays, stock avatars, live-activity widgets driven by `Math.random`, `setInterval` or static lists. These are findings AGAINST — recommend removal.
- Verify the site publishes how reviews are obtained and processed, including whether incentivised reviews are included.
- Verify proof is attributed to the right unit (item/room-type vs property vs chain) and that third-party scores name and link their source.
- At mobile width, rating and count must sit in the same viewport as the primary CTA. Check the zero-review empty state uses a substitute rather than advertising the absence, and that the post-purchase review request is triggered by fulfilment and is **not** gated behind a satisfaction pre-screen.

#### 15. Claim substantiation, defaults and dark patterns

*Is every urgency, scarcity, "recommended" and default claim backed by real data — and would it survive the same user coming back tomorrow and looking at it twice?*

- Inventory every urgency/scarcity/social-pressure element and trace each rendered value to its source in code. `Math.random`, hardcoded constants, session seeding or time-of-day derivation are findings AGAINST, and the money argument is not squeamishness: a fake signal is spent once and teaches every returning and repeat user to discount **every** scarcity message the product shows, including the true ones. It borrows conversion from the cohort that already knows the site — the cheapest and highest-converting traffic there is. Legal side-note as well.
- Reload in a fresh incognito session and observe countdowns: a timer that resets, or expires without the price changing, is a banned practice. Any hold timer must map to a real backend TTL that reserves something.
- Verify scarcity counters reflect the real bookable allotment for the current selection — not total capacity or a global counter — and that claims are scope-qualified ("on our site", "at this rate", "for these dates").
- List every pre-selected default (shipping, insurance, flexible rate, add-on, donation, marketing checkbox); each must be the neutral or cheapest option. A pre-ticked paid extra is a finding AGAINST whatever it does to AOV (area 24) — check the DOM default **and** the submitted payload, since an unticked box can still send a truthy default.
- Verify opt-out is symmetric with opt-in (same click count, comparable size and contrast); flag confirmshaming copy and greyed or hidden decline controls.
- Verify "recommended", "most popular", "best value" labels and unfalsifiable superlatives ("best prices", "100% safe") derive from real data or a stated mechanism. An unbacked price guarantee is an invitation to leave and check: it sends the comparison shopper — who was about to buy — to a competitor's tab to test the claim, which is the most expensive lateral exit on the decision screen. Check for personalised or dynamic pricing in code; its disclosure is a legal side-note, but its effect on a returning user who sees a different price than last week is a conversion finding here.
- Where an existing manipulative mechanic drives real revenue, write the finding as a **migration path to an honest equivalent** (real remaining allotment, a real dated deadline), not as bare removal.

#### 16. Total price transparency and drip pricing

*Does the user see the full amount they will actually pay before investing effort — and does it stay stable to the payment step?*

- Read the price-tracking table and flag every increase after the first impression, naming the step and the delta. For each, determine from the pricing module whether the added component was mandatory and unavoidable — an unavoidable charge withheld from the headline price does not win the click, it defers the refusal to the step where the user has already spent the most effort, which is where abandonment is most expensive and least recoverable. Legal side-note as well.
- Grep the pricing module for fee components (service, cleaning, booking, resort, handling, surcharge) and check which are excluded from the value rendered on listing tiles.
- Verify taxes genuinely payable on site are a labelled line with a concrete amount and "payable at the property" wording, per market (PL opłata miejscowa/uzdrowiskowa, HU IFA, RO local tourist tax where levied, CZ poplatek z pobytu). Distinguish guest-payable-on-site taxes from provider-side levies embedded in the rate (e.g. HU turizmusfejlesztési hozzájárulás) — the second must never be rendered as a payable line.
- Verify per-person vs per-stay and per-night vs total are unambiguous, and the total for the actual selection is visible on the same screen as the CTA **before any personal data is entered**.
- Verify shipping cost, or the exact remaining amount to a free-shipping threshold, is shown before the payment step.
- Verify no consumer card/SEPA surcharge is applied, and that any remaining surcharge does not exceed cost.
- Change dates/occupancy/quantity mid-funnel and verify every surface (mini-cart, sticky CTA, summary) recomputes rather than showing a stale total. Verify the charged currency matches the displayed currency per market and that any FX/DCC markup is disclosed before authorisation.
