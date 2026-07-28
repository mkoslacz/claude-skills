# conversion-review — areas 01–05: Cluster A — Measurement and activation enablers

Per-area checklists for `/conversion-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `conversion-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `conversion-review/SKILL.md` — moved, not rewritten.

---

### Cluster A — Measurement and activation enablers (areas 1-5)

> These do not move conversion by themselves. They decide whether anything else in this report can be sized, sequenced or verified. Instrumentation gaps are P0 findings in their own right, and findings that depend on them carry `blocked-by`. **Complete this cluster before assigning reach to anything else** — if instrumentation is missing, every other reach figure becomes an assumption.
>
> **PROTOTYPE mode overrides this cluster entirely** — see PROTOTYPE MODE rule 4. There is nothing to instrument yet, so the cluster produces one handoff paragraph and no findings. Running it as written on a prototype fills the top of the report with five guaranteed absences and frames the whole audit as a maturity complaint.

#### 1. Funnel map and event instrumentation completeness

*Is every funnel step defined, reachable and measurable with exactly one correctly-firing progression event?*

- Build the explicit step list (entry → list → detail → cart/date-select → checkout → payment → confirmation), naming the route/component for each; verify against the routing config that no step is missing.
- For each step, name its single progression event and grep the tracking wrapper for where it fires. A step with no event is a P0 measurement blocker.
- Drive the flow with network logging: each event fires exactly once, carries an `item_id` matching catalogue IDs, price and currency; no re-fire on SPA re-render, back-navigation or confirmation refresh.
- Check bypass paths: express wallets (Apple/Google Pay, PayPal), ad and email deep links, app webviews, guest vs logged-in, back-to-edit loops.
- Verify failure events exist (payment declined, validation error, availability lost, session timeout) — a funnel with no error events cannot explain its own drop-off.
- Count call sites per event name: events fired from several places with divergent payloads, and events in code that never fire, are both findings.
- Inventory the declared micro-conversions (alert, saved search, wishlist, account, consent) and confirm each has both a UI entry point and an event.

#### 2. Conversion truth: server-side confirmation, reconciliation and segmentation

*Do the numbers the business optimises against match the orders that actually happened and stayed?*

- Reconcile analytics purchase count and revenue against the order/booking table for one window. An unexplained gap beyond the consent + adblock floor invalidates every percentage in this report — say so in the header. *(requires order-table access)*
- Verify the conversion event is emitted server-side or from a payment webhook, not only on confirmation-page render. Bank-redirect methods (BLIK, Przelewy24, bank transfer) routinely lose client-only tracking.
- Check async payments: `pending → paid` transitions tracked, and the same `transaction_id` on webhook and browser return so they deduplicate.
- Verify refunds and cancellations flow back with the original `transaction_id`, and state the free-cancellation lag so a fresh window is never compared with a matured one.
- Check currency and value semantics per market: consistent, non-defaulted currency, stated gross/net convention.
- Name **one** canonical source of truth for the conversion number and express every finding against it.
- State the segmentation dimensions every number in this report is broken by — channel/source, new vs returning, market, device, and (travel) lead time, length of stay, season. A blended funnel number is not usable evidence; if analytics cannot produce these splits, that is a P0 measurement finding.
- **Audit the denominator, not only the numerator.** Confirm what is filtered out of sessions before the rate is computed — known bots and spiders, internal and office IPs, monitoring and uptime pingers, prerender and preview traffic, load tests, and this audit's own walkthroughs — then look for the signature of unfiltered invalid traffic: a channel or campaign with near-zero engaged sessions, or one-pageview sessions at a share far above the rest of the mix. Decompose any conversion trend the business reports by channel and campaign over the same window before accepting it as a brief: a rate that fell because the traffic mix moved is a mix shift, not a product defect, and saying so before the report proposes anything is itself a finding. It is also the guardrail on every `SHIP+MEASURE` row — a before/after read across a period when the channel mix moved measures the media plan, not the fix. *(requires analytics)*
- **Name the counting window and check it against the decision cycle.** State whether P0 is counted per session, per user or per decision cycle, and compare that with how long this category's purchase actually takes (sessions and days to purchase, devices per purchase). A session-scoped rate in a category researched over days undercounts every returning-user mechanic, makes the pre-conversion ladder in area 25 unmeasurable and systematically flatters the pressure tactics area 15 forbids. If only a session rate exists, record the bias in the header and mark ladder findings `INVESTIGATE` rather than dropping them. *(the window definition is answerable from the tracking config alone; the days-to-purchase and devices-per-purchase comparison requires analytics)*
- Verify the item-level payload is rich enough for P1 work (category, supplier, discount, quantity; travel: lead time, length of stay, occupancy). Marketplace: state whether P0 is the request or the confirmed booking, and confirm a `request_id → confirmation` join exists.

#### 3. Behavioural data granularity and activation capability

*Can we judge the performance of every screen and every action from data — and can the marketing stack act on what users do?*

- **Screen and action inventory:** every screen has a view event and every meaningful action an event, with stable naming and enough dimensions (screen, list, position, variant, market, device, auth state, channel) to rank screens against each other. If the worst-performing screen cannot be named from data, that is a P0 measurement finding — every prioritisation in this report degrades to assumption.
- **Beyond clicks:** verify impressions/visibility of the primary CTA and of offer lists, scroll depth on decision surfaces, filter and sort usage, search terms including zero-result ones, and error occurrences. Without impressions you cannot compute per-position click-through, and you cannot detect that users only ever see one offer.
- **Behavioural tooling:** session replay or heatmaps present and privacy-safe (PII and payment fields masked), or a documented reason they are absent. *(requires access to the tool or its config)*
- **Identity:** a stable pseudonymous id survives across sessions and devices, joins to the CRM contact on login or purchase, reaches the purchase event, and is gated correctly by consent state. Without it, behaviour cannot be attributed to a person and no profile is possible.
- **Event → profile:** verify the marketing-automation platform or CDP actually receives behavioural events (item viewed, search performed, cart or booking abandoned, price/availability alert set, payment failed) and stores them on a profile — not just email opens and clicks. Read the tag manager and any server-side SDK for what is really forwarded, and compare with what the platform's schema expects.
- **Segmentation and triggers:** can the stack build a segment from behaviour (viewed the same offer twice, abandoned at payment, high intent without purchase, lapsed buyer) and fire a timely on-site or outbound treatment? Trace at least one trigger end to end, including its suppression rules (purchase completed, unsubscribe, frequency cap) — see the abandonment area for the lawfulness of the message itself. *(requires marketing-automation/CDP access; outbound triggers are traced in configuration and logs, or fired to a test profile on staging — never to a real recipient)*
- **Campaign velocity without a release:** can marketing launch a genuinely time-boxed offer or an informational banner to a behavioural segment without a developer, and does the promised deadline and price hold through checkout? If every campaign needs a deploy, that is a conversion-velocity finding.
- **Recommendation capability:** recently viewed, "continue where you left off", recommended offers — is there a real data-driven mechanism, or a static list dressed as personalisation? Verify each recommendation surface emits its own impression and click events so its contribution is measurable rather than assumed. Where a behavioural profile is stored but nothing consumes it — no ranking, default sort or recommendation surface reads it — record the absence as a capability gap and name the signals already collected: a profile nobody reads is a paid-for asset earning nothing.
- **Outbound feed hygiene:** the product/offer feed used by ads, remarketing and comparison channels carries current price, availability and a deep link to the exact state. A stale feed spends money sending users into a dead end (hand the dead end to area 8).

#### 4. Consent architecture, consent-click budget and measurement loss

*How much of the funnel is missing or modelled — and how many interactions does the consent layer cost before anyone can buy?*

> The lawfulness of this layer is `/legal-review`'s and is not scored here. What is scored here is what the layer costs: sessions lost at the banner, clicks spent before the first funnel action, and the share of the funnel that becomes modelled rather than observed — which is the number that decides whether any other finding in this report can be sized at all.

- Load in a clean EEA-locale profile and record every tag, pixel and cookie firing **before** any consent interaction. Pre-consent non-essential tags are a data-quality finding here (they make the consent state unusable as an analysis dimension) and a legal side-note.
- Measure both banner controls in the DOM: reject must take the same click count and comparable size, contrast and position as accept. Record the four numbers — asymmetry is what makes the acceptance rate, and therefore the size of the modelled blind spot, an artefact of the banner design rather than of user preference. A cookie wall, pre-ticked non-essential toggles or a legitimate-interest tab standing in for refused advertising consent are recorded and handed to `/legal-review`.
- Verify a reject genuinely degrades outgoing payloads (identifiers dropped), and record whether consent mode is Basic or Advanced — this determines how much of the reported funnel is modelled rather than observed.
- Obtain the consent acceptance rate per market and device; state the resulting blind spot in the header. *(requires analytics or CMP reporting)*
- Verify server-side tagging (server container, first-party CNAME) still honours the consent choice.
- Verify marketing consent is unbundled per channel and purpose, unticked, not a purchase precondition, and stored with timestamp, source and consent-text version.
- **Consent-click budget.** Count every separate consent or acceptance interaction required to buy, per market and for a guest. Each one must be either legally necessary at that step (T&C acceptance where the law requires it) or a genuinely optional, unticked, non-blocking marketing consent; everything else is ballast. Flag consents asked but never used, duplicated acceptances across steps, re-asking a user whose choice is already stored, and optional consents styled as required. Per-purpose granular controls stay the primary mechanism; a "select all optional consents" shortcut is acceptable only when every purpose remains listed and unticked by default and an equally prominent one-click "reject all optional" sits beside it. This budget grows silently: legal ballast is copy-pasted per locale, so count it per market.
- At 375px verify the banner does not cover the primary CTA, does not trap keyboard focus, and that rejecting breaks no checkout functionality; verify withdrawal is one click from the footer and from every marketing message.

#### 5. Experimentation capability and the ship-vs-test decision

*Can this team learn from changes — and for each finding, is testing worth it or is shipping the right call?*

- Detect experiment/flag infrastructure in code and network traffic; record whether it is client-side, server-side or edge. For client-side tools, check flicker, layout shift and render-blocking — a testing tool taxes 100% of visitors to learn about a fraction.
- Verify a variant/experiment dimension reaches analytics and the purchase event; otherwise results cannot be audited.
- Compute the traffic reality: from this site's own weekly conversions at the relevant step, state the minimum detectable effect reachable in ~4 weeks. Where a step yields dozens of conversions per variant per week, say plainly that testing is unavailable and the decision is SHIP. *(requires analytics)*
- **Read the archive before you propose anything.** Ask for every experiment run in the last 12-24 months with its variant, primary metric, outcome and sample — explicitly including the abandoned and inconclusive ones, which are the most informative and the least written up. It is one of the two permitted sources of an uplift number in this report — the other is this product's own analytics — cited with its window and sample. It stops you recommending a variant the team already shipped and rolled back, and the pattern of what they choose to test says what they believe about their users — check that belief against Cluster A. Any finding whose fix contradicts a past result says so in its detail block and states what is different now (traffic, market, surface, a defect fixed since). Where no archive exists, that absence is the finding: a team that cannot answer "what have we already tried" will re-run its own losses. *(requires the experiment platform or the team's own log — a spreadsheet counts)*
- Apply the ship-vs-test rule to every finding (see the Decision column): defects and unpowerable traffic → SHIP; genuine trade-offs or expensive-to-reverse changes → TEST.
- Check process hazards: sample-ratio mismatch check, pre-declared primary metric, duration covering whole weeks, no stopping at first significance.
- Require guardrails on every proposed test — at minimum P0 conversion, plus AOV, refund/cancellation rate, acceptance rate, authorization rate, INP, support contacts, unsubscribes.
- Anything touching checkout or payment needs a flagged rollout with a verified kill switch. If the team has never shipped an experiment, the output is a first-experiment plan, not a testing roadmap.
