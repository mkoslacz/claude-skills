# conversion-review — areas 24–28: Cluster E — Secondary KPIs, lifecycle and supply

Per-area checklists for `/conversion-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `conversion-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `conversion-review/SKILL.md` — moved, not rewritten.

---

### Cluster E — Secondary KPIs, lifecycle and supply (areas 24-28)

> Every finding in this cluster names its P0 risk and is measured on **completion rate**, never on attach or opt-in rate alone.

#### 24. Add-ons, upsell, cross-sell and threshold mechanics

> Applies where add-ons, upsells, bundles or threshold benefits exist.

*Do the AOV mechanics add value without inserting steps between intent and payment — and is every paid extra opt-in?*

- Map every upsell/cross-sell/add-on surface and its funnel position. Flag any interstitial between add-to-cart and payment, and any modal that must be dismissed to continue.
- Verify no paid extra is pre-selected in code, config, DOM or the submitted payload, on every walked market and viewport, and that the decline path is neutral and equally prominent. The attach revenue a pre-tick produces is not free AOV: it is paid for at the commit step, where a total the user did not assemble is the most common reason to re-open the summary and leave, and again after purchase in refunds and contacts. State both sides with the exchange rate. Legal side-note as well.
- Verify each extra is removable in one action without resetting the step or losing data, and that the recomputed total with per-extra lines appears before payment.
- Verify add-on relevance is rule-driven and filtered by product, date, market and eligibility rather than a static list shown to everyone.
- Identify extras that need not be decided before payment, and check whether they are offered post-purchase and in transactional email instead.
- Verify bundles state component prices and the saving, computed against current rather than inflated components.
- Thresholds: the benefit is communicated before the cart, the progress indicator states the exact remaining amount, the evaluation basis in code (pre/post discount, incl./excl. tax) matches the message, the user is warned when an edit drops them below it, gap-closing suggestions are eligible, available and priced near the gap, and the benefit holds through payment into the confirmation.
- Travel: free cancellation behaves as a P0 purchase condition, not an AOV lever — flexible vs non-refundable must be comparable on one screen with a concrete deadline. Insurance: pre-contractual information before purchase, and the main purchase is never gated on the insurance decision.

#### 25. Pre-conversion path, abandonment recovery and interruptive lead capture

*Does the product give the not-ready-now user something proportionate to commit to, can a user who left resume in one click — and does list-building cost purchases?*

- **The pre-conversion ladder.** Most sessions will not buy today. Enumerate what the product offers a user who is interested but not ready — save/wishlist, saved search, price or availability alert, share or send-to-email, account, newsletter — and verify each rung is offered *where the intent actually dies* (dead end, price too high, dates unavailable, comparison stage, leaving the detail page — offered in place, never as an exit-intent overlay, and subject to the interruption rules below), costs one field or one tap, and asks for no more than that intent justifies. A product whose only two states are "buy now" or "leave with nothing" discards the majority of its traffic: each rung is `P1:retention`, but the absence of the whole ladder is a `P0` finding of Class `Leak` in its own right.
- **Every rung is a measured micro-conversion.** Each needs its own event (area 1), its own downstream conversion rate to P0, and a stated value — otherwise no one can prioritise between rungs and every recommendation here is unfalsifiable. Report the ladder as rates: anonymous → identified → consented → returning → buyer. *(the rates require analytics; the event and value definitions are auditable from code)*
- **The login value proposition.** Scope: login on the purchase path — any step from cart to payment — is this skill's, because it is a funnel leak sized against P0; login everywhere else, and login in products with no purchase funnel, is `/ux-review`'s. Verify the product says what logging in buys (saved data, member price, faster checkout, order/trip management) at the moment it asks, never blocks the purchase path with it, preserves the full context through the login round-trip, and reuses an identity the user already has (wallet, social, magic link) instead of demanding a new one.
- **Nurture eligibility.** For each rung, verify the captured identifier lawfully enters a nurture or remarketing flow with a defined next message and suppression on purchase (mechanics in area 3, lawfulness in area 4). An alert nobody ever sends is worse than not capturing it — it spends consent and returns nothing. *(requires marketing-automation/CDP access — area 3 carries the tracing rules, including never firing to a real recipient)*

- Verify cart/booking/search state survives reload, browser restart and (for logged-in users) a device switch; inspect the storage mechanism in code rather than assuming.
- Verify a returning visitor is offered their last search, cart or viewed items rather than a generic homepage, and that recovery links from email restore the exact state (dates, occupancy, rate, extras, variant, quantity, applied code).
- Inspect network traffic on checkout and lead forms for field-level capture before submit. Mailing an identifier the user typed but never submitted is the fastest way to generate spam complaints, and complaints are scored against the **sending domain** — so this practice degrades the deliverability of the transactional route that carries the resume-payment links and order-state messages this report depends on elsewhere. It trades a recoverable abandonment for an unrecoverable one. Legal side-note as well.
- Verify abandonment messaging has an identifiable lawful basis, honours suppression lists and unsubscribes, is cancelled by a completed purchase or an emptied cart, and has bounded, readable delay and frequency caps.
- Inventory every popup, overlay, sticky bar and push prompt with its trigger read from code or the tag manager. **None may fire on cart, checkout, payment or an active booking flow.**
- Verify frequency capping persists across pageviews and sessions. Overlay operability — close affordance, scroll lock, Escape and backdrop dismissal, full-screen entry overlays on mobile — is `/ux-review`'s.
- Before recommending anything that depends on a message arriving, verify the channel delivers: SPF, DKIM and DMARC aligned for every sending domain (transactional and ESP-hosted alike), the domain absent from the main blocklists, and a test send landing in the inbox rather than spam or Promotions on each walked market's dominant mailbox provider; where SMS carries the confirmation, its sender-ID registration. An undeliverable confirmation or recovery link is a Blocker, and it silently zeroes every alert, abandonment and double-opt-in mechanic proposed elsewhere in this report. *(the inbox-placement test requires a test mailbox; the DNS and blocklist checks do not)*
- **Separate funnel-carrying messages from marketing before judging either.** Resume-payment links, request acceptances and declines, alerts the user explicitly asked for and order-state changes are the funnel, not campaigns: verify they are sent on a transactional route and are **not** suppressed by a marketing unsubscribe, a consent flag, a frequency cap or a global suppression list, and that each names a channel fallback (a push-only reminder reaches nobody who denied the permission, an email-only one nobody whose address has bounced). A resume-payment link dropped by the marketing platform's suppression rules is an invisible P0 leak — the order is already won and the message that turns it into money never arrives, so it looks like ordinary abandonment. Then check the opposite failure: a campaign dressed as transactional spends the transactional route's reputation on marketing volume, and when that route's inbox placement drops, the first messages to disappear are the ones carrying money — the resume-payment link and the confirmation. Legal side-note as well. *(requires marketing-automation/ESP configuration; never fire a message to a real recipient)*
- Verify the stated signup incentive is honoured end to end (code arrives, is valid, conditions were stated before signup) and that double opt-in works with unconfirmed addresses excluded. *(requires a test mailbox; subscribing at all requires it to be on the allowed interaction list)*
- Verify declining marketing never blocks, degrades or re-prompts inside the purchase path. Judge every capture surface on the completion rate of exposed vs unexposed sessions, not on opt-in volume.

#### 26. Post-purchase surface, repeat purchase and member pricing

> Requires a completed test order or user-supplied post-purchase artifacts (confirmation page, transactional emails). Without them this area is N/A — print the reason rather than inferring it.

*Is the highest-trust moment used for the next conversion without polluting the receipt — and does membership help or gate?*

- Verify the confirmation page reinforces the decision: what was bought, when it starts or arrives, what is cancellable and until when, where to find it again, and the next action. "Thank you" alone is a finding.
- Verify a guest can create an account from the confirmation in one action with data pre-filled and the order attached (order lookup and self-service → area 27).
- Verify transactional messages lead with receipt content and keep marketing visually and structurally separate; confirmation cross-sell must not reopen doubt about whether the order completed.
- Verify review solicitation is triggered by fulfilment, suppressed for cancelled or refunded orders, and that referral rewards, share links and attribution work end to end.
- Verify repeat-purchase mechanics reuse stored data (reorder/rebook with prior options, saved addresses, travellers, payment) where the product cycle justifies them, and that post-purchase marketing respects the consent actually captured, per channel, with an opt-out in every message.
- Loyalty: anonymous users see that a member price exists with the saving quantified and a one-step path to unlock; unlocking never forces account creation inside the payment path; the member price applies on login without losing the cart.
- Verify pricing precedence between member price, campaign price and promo code is explained in the UI — an unexplained precedence sends the user to search for the better combination instead of paying. Check how "personalised" codes are actually issued: a code given to every visitor is not personalisation, it is a permanent price cut being paid for twice — once in margin, and once in training every returning user to wait for the code before buying. Legal side-note on the reference-price consequence.
- Marketplace: a pending supplier confirmation must be unmistakably distinct from a completed purchase, time-bounded, and clear about what happened to the money.

#### 27. Post-conversion lifecycle: payment completion, order state and the gap to fulfilment

> Boundary with area 26: that area owns the confirmation moment and the relationship (account, reviews, loyalty, repeat purchase). This area owns the state machine from "order placed" to "fulfilled" and the messages that carry it. Its first bullet is **P0, not P1** — an order that never gets paid is a lost conversion the analytics purchase event has usually already counted.
>
> The message and self-service side requires a completed test order or user-supplied artifacts; the state machine, expiry jobs and reminder mechanics are auditable from the code without them. **Never modify, reschedule or cancel a live order** — audit the self-service path from the rendered controls and the code, or from an operator-driven session on a test order.

*Once the user has committed, does the product carry the order to money and to fulfilment — or go quiet and let the conversion die?*

- **Unpaid and pending orders are unfinished conversions.** For every asynchronous or deferred payment path (bank transfer, an abandoned PSP or BLIK redirect, pay-later, deposit, invoice), verify there is a defined expiry, at least one reminder before it carrying a **one-tap resume-payment link that restores the exact order**, an alternative method offered after a failure, and a measured recovery rate. Then size the pool sitting in unpaid states — it is usually the largest volume of already-won demand a business loses in silence. *(requires order-table or PSP reporting to size it; the mechanics are auditable from the code without it)*
- **State communication.** Map the order/booking state machine in the code (placed → paid → supplier-confirmed → modified → ready/shipped/checked-in → completed → cancelled/refunded) and verify every transition the user cares about produces both a message and a visible status in the account and in the guest lookup. Silent transitions convert into support contacts and cancellations.
- **Waiting is a designed state, not a gap.** Where the wait is long — supplier confirmation, delivery, or the weeks between booking and stay — verify deliberate contact (confirmation, pre-arrival or pre-delivery information, what to prepare, how to change) instead of silence, and that the cancellation deadline and any upcoming charge are announced *before* they happen.
- **Second charges and balance payments** (deposit models, pay-at-property, renewals): the amount, date and method are stated at purchase, reminded before charging, retried on failure with a self-service fix path, and a failed balance payment never silently cancels the order.
- **Supplier- or stock-initiated changes** (cancellation, downgrade, substitution, delay): the user learns from the product before they learn from the supplier, is offered a concrete alternative or a refund with a stated timeline, and the path is instrumented — this is a retention and P1 return/cancellation-rate driver.
- **Reversal reason codes are the cheapest map of what the decision screen promised wrongly.** Pull cancellation and refund reasons, the PSP's chargeback reason codes and the merchant's own rejection reasons (area 21) as counts and as a share of orders for one window, then route them backwards into the funnel instead of treating them as an ops problem: *not as described* and *wrong dates, variant or occupancy* → areas 11 and 13; *unrecognised charge* or *charged twice* → areas 16 and 21; *never confirmed* → this area's state machine; *found it cheaper* → area 16 and the reference-price work in 22; *changed my mind within hours* → the commit-step recap in area 20. A reversal is revenue the purchase event already booked, so these findings compete on **net** revenue and routinely outrank a same-reach checkout friction. Where free cancellation makes the gross rate meaningless, read the reason **mix** rather than the rate and hold lead time constant (area 2). *(requires order-table, refund or PSP chargeback reporting; where only free-text reasons exist, cluster them and report counts per cluster)*
- **Post-conversion upsell has its own window.** Extras, upgrades and cross-sell offered after the commitment must not reopen doubt about whether the order completed (area 26), must be timed to the journey (right after confirmation, before arrival or delivery, at a reminder), and are measured on incremental revenue net of cancellations — never on click-through alone.
- **Self-service before support.** The order can be viewed, modified, rescheduled or cancelled without contacting anyone, guests included, with the refund consequence shown before confirming (terms in area 13). Support contacts per 100 orders, split by reason, is the cheapest available measure of how well this whole area works. *(requires support-ticket categories)*

#### 28. Marketplace supply: booking model, acceptance rate and catalogue liquidity

> Travel/marketplace only. N/A for single-vendor shops — print the N/A with its reason.

*How much demand leaks between "user pressed book" and "confirmed and paid" — and is there enough well-presented supply for the demand received?*

- Determine from code which booking modes exist (instant, request-to-book, hybrid) and what share of served inventory sits in each. The mode must be disclosed on the result card and detail page, not revealed at the last step.
- Verify the request flow states a concrete deadline enforced by a real expiry job, states whether money was taken, held or untouched, sends an out-of-channel confirmation, and lets the user withdraw. **Submitting a request is staging-only** — on production, read the rendered copy up to the submit control and settle the rest in the code.
- Force a decline and an expiry in staging: the user must receive ranked live alternatives, not a dead-end apology (mechanism → area 8).
- Check auto-accept rules and their scope, and whether suppliers with poor response history are still served request-only without demotion or forced instant mode.
- Verify acceptance rate and time-to-response are defined and monitored as **their own funnel step**, segmented by supplier, market and lead time — not folded into one conversion number. *(requires analytics or the booking database)*
- Read the supplier-side path: push on new request, escalation reminders keyed to expiry, one-tap accept/decline, SLA fed back to the supplier. Check whether ranking consumes response rate, acceptance rate or instant-bookability; without it, unreliable supply competes on equal terms.
- Run a catalogue-wide query for per-item content completeness (photos, description length per market language, amenities, geocoordinates, review count, forward calendar coverage) and check whether ranking demotes incomplete or stale-calendar inventory. *(requires catalogue query access)*
- Measure liquidity: for a fixed basket of representative queries per market, list the destination/date/occupancy cells returning zero or very few results, and quantify untranslated or machine-translated listings per market. *(staging/local, or requires catalogue query access — the query volume exceeds the production pacing cap)*

---
