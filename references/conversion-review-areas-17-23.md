# conversion-review — areas 17–23: Cluster D — Momentum, checkout, payment and commit

Per-area checklists for `/conversion-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `conversion-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `conversion-review/SKILL.md` — moved, not rewritten.

---

### Cluster D — Momentum, checkout, payment and commit (areas 17-23)

#### 17. Forward momentum: preselection, smart defaults and interaction cost

> Cross-cutting from search to commit. This area owns the *positive* duty to carry the user forward; the defaults area (15) owns the *prohibition* on carrying them somewhere they did not choose.

*Does the product move the user forward with a sensible preselection — or stop them at every step to make choices it could have made for them?*

- **Count the cost to convert.** For each walked path, record taps, screens, typed characters, decisions and page loads from entry to the rendered payment form; count the remaining steps to commit from the code, an operator-driven session or supplied artifacts, and label them as such. Report the number per path; it is the metric every finding in this area moves. A step that adds cost without adding information is a finding on its own.
- **Preselect at every branch.** Variant, room type, quantity, occupancy, shipping method, payment method, suggested dates: the most likely option is preselected, stated in words ("selected: standard rate — change"), and the user continues with one action. An undifferentiated matrix of near-identical options with nothing chosen is a finding — it converts a decision the product could make into work the user must do.
- **The preselection is never the more expensive option and never a paid extra.** The rule is *most likely, and neutral or cheapest*; anything else is a dark pattern (area 15) and, for paid extras and consents, a legal side-note as well. Where the likeliest option is also the pricier one, present both side by side with the difference stated rather than defaulting. Cancellation-bearing choices — refundable vs non-refundable, prepay vs pay-later, rate plan — are never preselected: they are shown side by side with the delta (areas 13 and 24).
- **Route deeper, not sideways.** Result cards, ad and CRM landings, recommendation modules, app deep links and "back to results" all link to the deepest still-valid state (offer + dates/variant + occupancy/quantity), never to a generic page that restarts selection. Reconstruct each entry surface's URL — ad, feed and CRM links by copying their parameters, never by clicking the live ad (safety rule 7) — and record where it actually lands.
- **Ask nothing you already know.** Verify that logged-in profile data (name, email, phone, address, traveller/guest details, invoice or company data, saved payment method), the search context (dates, occupancy, quantity, market), and the previous order are prefilled — visibly labelled as prefilled and editable. Re-asking a signed-in user for data the account already holds is a P0 friction finding, and so is losing the search context between steps.
- **The known-user path must be short.** Passwordless, social or one-tap sign-in; "continue where you left off"; recognition of a returning device. A returning user should never have to re-enter their way back to a state the product already had.
- **Forward beats backward in visual weight.** At each step compare the prominence of the forward control against Back / Edit / Change / Cancel / Save-for-later. Back must exist and preserve state (see area 18), but it is a secondary control: a step whose most prominent control leads backwards, or where change/edit affordances outnumber and outweigh the next step, is a finding.
- **Justify every step, end to end.** List every screen and interstitial from entry to the rendered payment form and write what each one buys: data that fulfilment, payment or the law requires; a decision only the user can make; or a disclosure the law places there. A step that only displays, only confirms what was already chosen, or collects what an earlier step could have collected is a finding — as is a step that exists to serve tracking, upsell or a partner rather than the user. Then check the opposite failure: compressing everything onto one screen until the user cannot tell what they are committing to or what the total is. The target is the shortest flow that stays comprehensible, so state the minimum the category actually requires (accommodation: dates + occupancy + rate + guest identity + payment) and measure the real flow against it.
- **Exit inventory per step.** For every funnel step, list every control that leaves it and classify it: forward, lateral (other offers, cross-sell, "see also", category browsing, sister brand), backward (back, edit, change), external (partner or supplier site, app-store banner, social, blog, help centre, external payment domain) or terminal (cancel, abandon, delete). Record count and prominence. The rule scales with intent: browsing tolerates lateral exits; once intent is expressed — dates selected, item in cart, checkout started — lateral, external and terminal exits fall to what the task and the law require (terms, privacy, help), opened in place or in an overlay that preserves state rather than navigating away. This never asks for the removal of a cancel/abandon affordance or for trapping the user — only of lateral and external exits; entrapment (scroll lock, undismissable overlay, unreachable cancel) is a `/ux-review` finding. Where the funnel legitimately crosses to a partner or supplier domain, verify the return path rather than assuming it — from the code, the provider configuration or supplied artifacts where the crossing is the payment redirect, never by initiating it. *(a live return-path walk requires an operator-driven payment step)*
- **Defer what can be deferred.** Extras, invoice data, preferences, loyalty enrolment, notes to the seller or host belong after the commit or behind a collapsed section. Verify each deferred decision is genuinely offered later rather than silently dropped.
- **Progress must be perceptible.** Every required interaction produces visible movement toward the goal. Flag steps that only confirm what the user already chose, modals that add a click without adding information, and interstitials inserted for tracking or upsell reasons between an intent and its fulfilment.

#### 18. Checkout/booking flow structure and state persistence

*Can the user finish without being derailed — and does the flow survive back, refresh, timeout and a failed payment?*

- Count checkout steps and verify each has exactly one primary action. Flag information-only steps that could merge, and single-page checkouts rendering many inputs at once on mobile with no sectioning. State the tradeoff; do not assert a magic step count. The end-to-end step justification — including the steps before checkout — is area 17.
- Verify a persistent order summary (item, dates or variant, quantity, itemised breakdown, total) is visible or one tap away on every step at 375px.
- Verify a progress indicator names the remaining steps including payment, so the user can predict the cost of finishing.
- Catalogue navigation leaks on checkout routes by inspecting components for header/footer/banner/cross-sell imports. The per-step exit inventory lives in area 17 — here verify specifically that the checkout template imports none of the site chrome that creates them.
- On every step test back, refresh, idle timeout, login mid-checkout and a failed-payment retry: cart survives, entered fields are preserved, the user returns to the same step, and no applied discount is silently dropped.
- Verify the primary CTA is reachable without scrolling past the fold at 375×812 on cart, checkout and detail, and that a sticky CTA shows the current total, not just a verb.
- Verify T&C acceptance is a single unticked box, separate from marketing consent, and that nothing between the recap and the commit button introduces a new cost, consent or default.
- Travel: a reservation hold or price lock must map to a real backend TTL with graceful expiry (fake timers → area 15).

#### 19. Form friction, guest checkout and account walls

*How much typing and how many decisions stand between intent and completion?*

- Enumerate every input required to purchase and cross-check against the backend order DTO and validation schema. Flag every field not consumed by fulfilment, payment or a legal obligation, and every extra-data field not collapsed by default.
- Verify a **guest path exists and is at least as prominent as sign-in** at the decision point (equal or larger control, first in DOM order). A hard account wall before payment is a P0 finding.
- Verify optional account creation is offered post-purchase, or as a single pre-filled checkbox on the last step. Walk the returning-buyer collision branches too: an email that already exists from a guest purchase, an address first used with a social provider, and how long a reset, magic-link or OTP message takes to arrive inside the checkout session (deliverability → area 25).
- Where autofill fails on the purchase path, count the typed characters it adds and carry that number into the cost-to-convert count of area 17. The `type` / `inputmode` / `autocomplete` token dump for every input is `/ux-review`'s. Data the product already holds must arrive prefilled — that check lives in area 17, and a form that re-asks for it is reported there.
- Verify no entered value is lost after a session refresh, and after a declined payment *(requires an operator-driven payment step or supplied artifacts)*. Validation craft — inline/on-blur behaviour, the message naming the fix, focus moving to the first invalid field — is `/ux-review`'s.
- Verify address and phone entry match each market's conventions (field order, no mandatory US-shaped State, valid postcode masks, diacritics accepted, country prefix pre-selected) — test one real local address format per walked market.

#### 20. Commit-step clarity, microcopy and per-market copy integrity

> Boundary with `/ux-review`: they own every label and every piece of microcopy anchored to a screen's job. This area keeps the commit step only — the submit control's obligation-to-pay wording, the recap and the three sentences beside the button, the payment-provider failure strings, and the money- and law-bearing strings per market.

*At the moment of committing, does the user know exactly what the click causes — in every market's language?*

- Verify the final submit control carries unambiguous **obligation-to-pay** wording resolved from the localised catalogue per market, with no hardcoded default. "Continue", "Confirm" and "Finish" fail the only test that matters at this step — the user cannot tell whether the click charges them — and the hesitation that produces is the last and most expensive one in the funnel. The wording as a legal obligation is `/legal-review`'s; the clarity is this skill's. Check running A/B tests and flags touching that control.
- Verify the recap immediately above the button states the main characteristics, the full total incl. all charges, the term, and (travel) property, unit, rate plan, dates, occupancy and cancellation terms.
- Verify three sentences sit adjacent to the commit button — what is charged now, whether and until when it is refundable, what happens next — derived from actual order data, not boilerplate.
- Verify request-to-book, pending-acceptance or non-instant states are disclosed **before** payment details are entered, with expected response time and decline handling.
- Capture the literal string of every checkout failure state — invalid card, declined, expired session, sold out at payment, 3DS abandonment, address validation. Validation and session states you can trigger yourself; the card/3DS states need an operator-driven payment step or supplied screenshots. *(requires operator-driven payment step for the payment-provider states)* Each string names the problem, the fix and the next action, distinguish a bank decline from a system failure, and never surface raw provider codes.
- Verify security reassurance sits adjacent to the payment fields; audit trust marks for market recognition and live-resolving certificate links. Badge density above a handful reads as compensation.
- Check the legally-loaded and money-bearing strings per market — the total, the cancellation deadline, the fulfilment date and the obligation-to-pay label: no missing key, no value identical to the source language (silent fallback), no raw key leaking, and output from a locale-aware currency/date formatter. General i18n catalogue integrity across the site is `/ux-review`'s.
- Produce a copy-source map (i18n catalogue / CMS / flag payload / hardcoded) per funnel step, and flag hardcoded persuasion copy: it cannot be localised, corrected or tested.

#### 21. Payment methods, authorization and the money model

*Can the user pay the way this market pays — and does the charge actually succeed?*

- Compare the offered method mix per market against how that market actually pays: PL (BLIK, Przelewy24/PayU, cards, Apple/Google Pay), HU (Barion, OTP SimplePay, cards), RO (Netopia, PayU, cards, cash on delivery in retail), CZ (GoPay, ComGate, cards). A cards-only checkout in a bank-transfer market is a P0 finding.
- Check whether method availability is silently gated by currency, locale or cart contents (BLIK is PLN-only; wallets need the right domain verification) — a method that disappears without explanation reads as a broken checkout.
- Pull authorization attempt → success rate per method and market from the PSP. The absence of that reporting is itself the finding: an authorization leak is invisible in web analytics. *(requires PSP reporting)*
- Everything below that needs a submitted payment is audited from the rendered form, the payment provider's configuration, the code, or user-supplied artifacts — never by paying. *(requires operator-driven payment step or supplied artifacts)*
- Read the merchant's own risk configuration — fraud rules, velocity and geo blocks, AVS/postcode strictness, 3DS exemption strategy, manual-review queue — and pull the volume it refuses or holds, split by market and card origin. Orders the business itself rejects appear neither in web analytics nor in the PSP's issuer-decline numbers, so state this rejection rate as its own funnel step: a rule blocking a whole market's card BINs, or a review queue slower than the reservation hold or the free-cancellation deadline, is a P0 leak on the merchant's side. *(requires risk-tool, PSP or order-table reporting; otherwise list the rules found in config and mark the volume INVESTIGATE)*
- Check the 3DS/SCA path: challenge rate, abandonment at the challenge, and the return from the bank app or redirect (BLIK code TTL, a redirect landing on a dead session, a webview that cannot return). Verify soft declines are retried per scheme rules rather than shown as a hard failure.
- Verify the payment timing model per rate plan (full prepay / deposit / pay-at-property / pay-later) is stated before the user commits, matches what the payment code does (authorisation vs capture, second-charge date), and name the merchant of record. Any change here carries a cancellation-rate guardrail — pay-later converts better and cancels more.
- Verify a failed or abandoned payment never destroys the cart, the reservation hold or the applied discount, and that retry lands on the payment step with the order intact.

#### 22. Promo codes, discounts and reference-price integrity

> Applies wherever any discount, voucher, coupon or reference price is displayed.

*Does the discount mechanic cost more purchases than it wins — and is every crossed-out price backed by real history?*

- Record whether the promo field is expanded by default and where it sits relative to the pay CTA. An always-visible empty field next to the total is the highest-risk placement — it sends users off-site to hunt for codes. Flag any link out to a coupon or deals page from checkout.
- Test the failure matrix (invalid, expired, ineligible, below minimum, already used, wrong market) and capture each literal error: it must say why it failed and what would make it valid. *(requires test codes from the client)*
- Verify a code in a marketing URL auto-applies and persists, that entry is trimmed, case-insensitive and paste-friendly, and that stacking rules are stated before the second attempt.
- Verify an applied discount survives login, cart edits, back-navigation and session timeout, that recalculation does not wipe entered form data, and that it appears as an explicit line in the summary — and in the confirmation page and email *(requires a completed test order or supplied artifacts)*.
- Enumerate every surface rendering a reference price or discount badge (tiles, filters, detail, rate table, cart, email, ads and shopping feeds) — the check is **per surface**, and the feed is the one that keeps rendering an expired discount into paid channels long after the site stopped.
- Verify the reference price is the trader's own lowest price in the preceding 30 days and recompute the advertised percentage against it. Where it is not — most often because the "was" price is derived from the discount rather than from history — the badge is not persuading anyone twice: a permanent strikethrough is read as the real price by returning users, so the mechanic costs margin on every order while moving nothing. The regulatory consequence, including whether the obligation covers services in each market, is a legal side-note.
- Trace the reference in code (`oldPrice`, `compareAtPrice`, `listPrice`, `msrp`, `wasPrice`) to a price-history store, and inspect the writer job for per-unit-per-market-per-currency rows, ≥30-day retention, and correct behaviour when the item was discounted for the whole window.
- Verify short-history items either omit the reference or state the actual shorter period; flag permanent "sale" states. Verify eligibility conditions are stated at the point of the offer, expired campaigns stop rendering everywhere, and site prices match shopping-feed prices.

#### 23. Purchase-path accessibility as a conversion blocker

> Scope: **only** the purchase path, and only as a completion blocker. General contrast, typography and semantics belong to `/ux-review`; accessibility as a legal obligation — scope, exemptions, the statement, the standard — belongs to `/legal-review`. Report an item here only when it stops or degrades a specific funnel step, and name the step. The money argument stands on its own and does not need the statute: a user who cannot complete the path does not convert, ever, at any traffic cost, and the segment is invisible in the drop-off data because it never produces a distinguishable signal. A purchase-path contrast, zoom or keyboard row is reported as a **conversion re-prioritisation of a `/ux-review` finding**, not as an independent finding — say so in the row's detail block so `/merge-reviews` has something to key on, and add a legal side-note pointing at `/legal-review`.

*Can the full purchase path be completed without a mouse?*

- Traverse the entire purchase path with the keyboard only — filters, date picker, occupancy, rate selection, add-ons, address form — up to and including moving focus to the final submit control **without activating it**, and record the exact component where it breaks. Payment-iframe traversal only where the payment step is operator-driven.
- Verify in the DOM what a screen reader would get on the checkout form: programmatic labels on every input, required state exposed, errors associated with their field, and a submit control whose accessible name carries the obligation-to-pay wording. (Browser automation cannot run a screen reader — check the semantics, don't claim a screen-reader test.)
- Run an automated audit on the funnel templates and report violations **per template**, not as a site-wide score. *(requires axe-core injectable via the browser's JS evaluation — production CSP frequently blocks it; if blocked, check the DOM semantics manually and state that the automated pass did not run)*
- Verify errors are not colour-only, error text names the fix, and focus moves to the first invalid field — reported here as an EAA re-prioritisation of a `/ux-review` finding, not as an independent one.
- Verify contrast ≥4.5:1 specifically on price, fee, total and primary CTAs, and that the funnel stays usable at 200% zoom and 320px width without losing function.
- Audit third-party embeds in the funnel (payment widget, CMP, chat, reviews, map) — a consent overlay trapping focus blocks 100% of keyboard users at entry.
- Verify an accessibility statement exists and is reachable; benchmark against the current EN 301 549 and the WCAG level it maps to (2.1 AA at the time of writing — verify the current harmonised version).
