# legal-review — areas 18–21: Cluster E — Data, consent and messaging

Per-area checklists for `/legal-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `legal-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `legal-review/SKILL.md` — moved, not rewritten.

---

### Cluster E — Data, consent and messaging (areas 18-21)

#### 18. Consent layer and ePrivacy

*Is consent freely given, specific, informed and as easy to withdraw as to give — and does the product honour it?*

- Load in a clean profile per market and record **every** tag, pixel, cookie and local-storage write occurring **before** any consent interaction, with its purpose. Non-essential storage before consent is `settled` and is the most reproducible finding in this report.
- Measure both banner controls in the DOM: reject must take the same click count and comparable size, contrast and position as accept. Record the four numbers per market.
- Verify there is no cookie wall on ordinary access, no pre-ticked non-essential toggles, no legitimate-interest tab used as a substitute for refused advertising consent, and no "continue browsing means consent".
- **Verify a reject genuinely degrades the outgoing payloads** — identifiers dropped, no server-side forwarding of the same data through a first-party CNAME or a server container. A banner that records a refusal the backend ignores is worse than no banner, and it is settled from the network log.
- Verify withdrawal is reachable in one action from the footer and from every marketing message, and that the withdrawn state persists across sessions and devices where the product identifies the user.
- Verify the consent record stores purpose, timestamp, text version and source, and can be reproduced for one user — an unreproducible consent is, evidentially, no consent.

#### 19. Lawful basis, purpose limitation and what is actually collected

*Does what the system collects match what the notices say, and does anything justify it?*

- Inventory what the product actually collects and transmits on the funnel path — form fields, analytics payloads, session replay, device and identity signals, third-party SDK transmissions — from the network log and the tag configuration, then diff that inventory against the privacy policy's stated purposes and recipients. The diff is the finding, in both directions.
- Verify session replay and heatmap tooling masks payment fields and personal data, and check the actual masking in a recording configuration rather than in the vendor's marketing.
- Check field-level capture before submit on checkout and lead forms — transmitting an identifier the user typed but never submitted is `settled` once observed in the network log.
- Verify special-category and children's data are not collected incidentally (health or dietary notes in a free-text field, ages that identify a minor) without a basis and a handling rule, and check any age gate against what the product then does with the answer.
- Verify international transfers and processors named in the policy match the ones the traffic actually reaches, and record every third-party recipient found in the network log that the policy does not name.
- Verify retention is implemented rather than described: find the job or policy that deletes, and check it runs. A retention period stated in the policy with no deleting code is `settled`.

#### 20. Data-subject rights as product surfaces

*Can a user exercise their rights inside the product, or only by writing to an address?*

- Verify the paths for access, export, rectification, deletion, objection and restriction exist and are reachable from the account, with the timescale stated. Where the only path is an email address, verify that address works and lands somewhere owned.
- Verify a deletion request's actual scope in code: which stores, which backups, which downstream processors and marketing platforms, and what is retained under a legal obligation with that obligation named. A deletion that clears the primary database and leaves the CRM and the ESP is the standard failure.
- Verify the export is machine-readable and contains what the account holds, not only the profile form.
- Verify identity verification for these requests is proportionate — demanding an ID scan for a request answerable from a logged-in session is its own finding.
- Verify guest orders are addressable: a consumer who never created an account still has rights, and a product that can only serve account holders cannot meet them.
- Check the breach-detection and notification path exists with an owner and a clock, and note where a security defect found by `/extended-code-review` would trigger it.

#### 21. Direct marketing and the transactional boundary

*Is every message either consented, lawfully soft-opted-in, or genuinely transactional?*

- Verify marketing consent is unbundled per channel and purpose, unticked, not a precondition of purchase, and stored with timestamp, source and text version.
- Verify the soft opt-in path, where relied on, matches its conditions in the audited market: an existing customer relationship, similar products, the refusal opportunity offered at collection and in every message. Record which markets it is being relied on in — this is a per-market answer and is routinely copied across borders where it does not apply.
- Verify every marketing message carries a working one-click unsubscribe that takes effect across all channels the user refused, and that suppression is honoured by every sending system rather than by one of three.
- **Check the boundary in both directions.** A campaign dressed as transactional to escape consent is a finding. So is the opposite failure, which costs the business money rather than exposure: a resume-payment link, an order-state change or an alert the user explicitly asked for suppressed by a marketing unsubscribe or a frequency cap. Route the second to `/conversion-review` with the mechanism named.
- Verify double opt-in behaviour where relied on, that unconfirmed addresses are excluded from sending, and that a stated signup incentive is honoured end to end.
- Verify profiling used for marketing is disclosed, and that any automated decision with a legal or similarly significant effect on the user is identified and routed to counsel with its logic described.
