# conversion-review — areas 06–09: Cluster B — Entry and discovery

Per-area checklists for `/conversion-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `conversion-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `conversion-review/SKILL.md` — moved, not rewritten.

---

### Cluster B — Entry and discovery (areas 6-9)

#### 6. Entry intent match, landing continuity and value proposition

*Does the first screen continue the promise that brought the user here, or restart the conversation?*

- For each entry type walked, open the real URL in a clean profile and verify the first screen answers that intent without forcing a new search.
- Verify the above-the-fold text states in words what is sold, for whom, and one checkable differentiator. If you cannot find such a sentence, quote what is actually there.
- Grep the landing route for the query parameters it reads (destination, dates, category, filters, promo code) and compare with what marketing sends. Follow the full redirect chain (consent, geo/locale, canonical, app-link interception) and verify `gclid`/`fbclid`/`utm` survive into the landing URL **and** into the analytics session — a stripped tracking parameter makes every paid-channel number in this report wrong. Verify the price in the live ad or feed matches the landing-page price for the same parameters, and that the structured data rendered on offer pages (price, currency, availability, aggregate rating) matches the live page — a snippet quoting a price the page does not show pays for the click and loses the session at the fold.
- List every blocker between arrival and first meaningful interaction (consent, geo/currency interstitial, app banner, newsletter modal, age gate) with its trigger and dismissal cost.
- Verify locale/currency/market derives from URL or explicit choice rather than silently from IP, is changeable, and that changing it preserves the current page and search state.
- Count competing above-the-fold CTAs per landing template; there must be one dominant next action matching that entry's intent stage.
- Test live campaigns: a landing promising a discount must show the discounted price or a working pre-filled code. An expired code on an active campaign is critical.
- Per locale, confirm the hero proposition is a real localised claim — not a source-language leak, an untranslated key, or a claim that is false in that market.

#### 7. Search, filters, sorting and result relevance

*Does a user with real intent reach a page worth opening — and can they get back to it?*

- Verify the primary search captures the minimum intent in one interaction (travel: destination + dates + occupancy incl. child ages) and that missing parameters do not block searching. Then express the demand shapes this market really sends — more than one unit or room, group sizes above the form's maximum, pets, long or flexible dates, invoice/company bookings — and carry each through to a detail page and a price. A shape the funnel cannot express, or silently narrows (three rooms served and priced as one), never shows up as drop-off, only as absent revenue, so it loses every prioritisation contest against visible checkout friction unless it is stated here.
- **Mine the query log before you invent queries.** Your own queries test the engine you imagined; the log names the demand that actually arrives. Request the top queries by volume for one window plus three cuts — **zero-result**, **refined** (a second query in the same session, so the first failed even though it returned rows) and **followed by exit** — and state the zero-result rate per market. Then classify each high-volume cluster into exactly one of three causes, because the fixes are unrelated: an **engine defect** (the inventory exists and was not found — synonym, diacritic, misspelling, local-language or landmark name, brand), a **demand shape the form cannot express** (bullet above), or a **genuine supply absence** (hand to area 28's liquidity check). Carry the top 3 clusters through to a detail page and a price yourself so the finding is reproduced rather than merely reported, and use the cluster volume as its Reach. *(requires site-search analytics or a query-log export; without it, the queries below test coverage you chose, not demand you receive)*
- Run 5 realistic queries per walked market on production (10-15 on staging/local), covering exact match, misspelling, diacritic-free form, local-language variant and one long-tail. Record every plausible query returning zero results, with the query as evidence.
- Verify filter, sort and pagination state lives in the URL and survives refresh, sharing and back-navigation from a detail page.
- Verify applied filters render as removable chips with a clear-all, the result count updates visibly, and zero-yield options are disabled or count-annotated.
- Determine whether filters run against **live availability** or static attributes — attribute-only filtering produces results that die on the detail page. Verify with an availability-dependent filter.
- Read the ranking implementation and state what the default sort optimises. Where it weights commission, bid or margin rather than fit, size the cost: the top positions carry most of the opens, so a sort optimised against the user's stated intent spends the site's best inventory of attention on offers that convert worse — measure open rate and open-to-booking rate by position before accepting the current sort as neutral. Disclosure of the ranking parameters is a legal side-note.
- Verify result cards carry what is needed to shortlist without opening: price for the searched dates/quantity with an explicit total-vs-per-unit label, rating with count, cancellation/return signal, filter-matching attributes.
- Time the availability/pricing call itself — usually the slowest and most abandoned step. The browser tools give you one unthrottled sample from `read_network_requests`: report it as such, and check whether the site's own RUM measures this call at all. Test the date picker at 375px: range selection in one flow, visible check-in/out labels, confirm control not covered by the keyboard or a sticky footer.

#### 8. Dead ends and recovery paths

*When the exact thing asked for is unavailable, does the product offer a real bookable next-best option or a dead end?*

- Reach each dead-end state deliberately: zero results, over-filtered, out of stock, no availability for these dates, offer invalidated at checkout, request rejected or expired, payment declined, session/hold expired. **Fault injection and any state requiring a submitted request: staging/local only. States requiring a submitted payment: operator-driven or from supplied artifacts — never driven by you.** On production, audit only the states reachable without crossing the stop-line.
- For each, verify the user's context (dates, occupancy, filters, entered data) survives and a concrete next action is offered — not a generic error or a redirect home.
- Verify within-item alternatives are exhausted first (other variants, room types, rate plans, nearby dates, relaxed length of stay) and that the blocking rule is named. On an over-filtered result set, the UI must name **which** filter is blocking, offer one-tap removal of exactly that filter, and surface the nearest-fit alternatives (adjacent dates, wider radius, relaxed occupancy) with their result counts — a bare "no results, change your filters" is a finding.
- Verify alternative modules query **live** availability for the user's parameters and carry the full search context in their links. Click through the suggestions and count how many reach a working purchase flow.
- Verify all dead-end surfaces share one alternative-generation mechanism rather than three inconsistent ones.
- Verify a non-manipulative capture fallback exists (back-in-stock, availability or price alert, saved search) as a single field — and that the backend trigger actually fires.
- Confirm dead-end states are instrumented as events. If not, the missing instrumentation is the finding.

#### 9. Speed, stability and silent drop-off

> Boundary with `/ux-review`: they own perceived speed, the skeleton-versus-spinner choice and layout shift as experience, on every screen. This area keeps measured field data at p75 per funnel template and the shift on the commit control, plus INP on the interactions that gate progression, the funnel-endpoint error and detection path, and third-party dependencies that can stop a funnel step converting.

*Where does the funnel leak without anyone clicking?*

- Report Core Web Vitals as **field data at p75 per funnel template** (landing, results, detail, cart, checkout). *(requires RUM, CrUX, or a PageSpeed Insights run supplied by the user)* The absence of RUM/web-vitals collection is itself the finding.
- The browser tools provide no CPU/network throttling and no lab runner. Derive only what `read_network_requests` timings and a single unthrottled load actually show, label it "single unthrottled sample, diagnostic only", and never present it as p50/p75/p95 or as the conversion metric.
- Identify the LCP element on results and detail pages; verify it is not lazy-loaded, not injected after hydration, and is priority-hinted where it is a hero image.
- Measure INP on the interactions that gate progression: apply filter, open date picker, change quantity/occupancy, add to cart, each checkout Continue.
- Read the browser console and the network log on every funnel template for uncaught exceptions and failed (4xx/5xx/timeout) calls, and name the component where the funnel throws — a step that breaks on one browser engine loses that segment entirely and produces no drop-off signal distinguishable from ordinary abandonment. Then state the detection path: whether client errors and funnel-endpoint error rates are collected per template, alerted on, and owned. If the answer is "a customer writes to support", that is a P0 measurement finding — it sets the expected duration of every outage, including ones this report's own fixes may cause. *(engine-specific repro is a sampling axis: spend an optional walkthrough on one social in-app browser or the oldest supported WebView, and name why that one)*
- Check layout shift from late-arriving price, availability, consent or banner content — a CTA that moves under the thumb at the moment of commitment.
- Verify long operations show immediate feedback and disable their CTA on submit. Double-submit protection on the pay button is verified from the code or the disabled-state attributes — never by submitting a payment. *(a live double-click test requires an operator-driven payment step)*
- List every third-party request on checkout routes (tag managers, chat, A/B, review and payment widgets); none may block render or delay CTA interactivity.
- **Then take each of them away.** For every third party on a funnel route (tag manager, CMP, chat, reviews, map, address autocomplete, wallet or payment SDK, fraud script), determine what happens when it is slow, blocked or unreachable: is there a timeout and a fallback, or does the CTA never enable, the total never render, the consent overlay never lift? Check the loading pattern (async/defer, no synchronous document.write, no awaited third-party promise gating a purchase action) and whether a domain blocked by an ad blocker or a corporate proxy breaks a funnel step rather than degrading it. Confirm by removing the vendor — a local hosts entry or a build without it — on staging or local *(requires staging/local control of the host or the build)*; on production settle it from the code and the loading attributes. A promise that never resolves throws no exception, so this class of outage never reaches the error rate the bullet above asks about — the funnel simply stops converting for everyone who cannot reach that vendor.
