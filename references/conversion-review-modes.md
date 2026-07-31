# conversion-review — the two conditional modes

On-demand companion to `conversion-review/SKILL.md`. Read a section only when
its condition holds: PROTOTYPE MODE when Step 0 classified the artifact as a
design prototype, DELTA MODE when a previous conversion-review report exists for
the same product. A first run against a live product needs neither.

## PROTOTYPE MODE

Read this only when step 0 resolved to PROTOTYPE. It overrides the rules it names and leaves the rest of the skill intact.

**1. The question changes.** In LIVE mode: *where does money leak out of this funnel*. Here: **of the decisions this design has already made, which ones will cost money once they are built — and which correct ones would a later cleanup destroy?** It is *not* "what is missing from the prototype". A prototype is missing everything by construction; a report that lists absences has reviewed the artifact's maturity instead of its design, and it is worthless to the only reader it has — the person deciding what to change before implementation starts.

**2. The absence rule.** An absence is a **finding** only where the design's own thesis requires it: a homepage whose stated thesis is "the homepage is the listing" and which shows no listing has contradicted itself, and that is a finding. The same homepage having no live pricing has not. Everything else is a **handoff gap** — something the prototype does not resolve, which the implementing team will therefore resolve by default, usually badly and invisibly. Handoff gaps are real output, but they are recorded in their own table with their own `HAND-nn` IDs and they never enter the Findings table.

**3. Scaffolding is out of scope and the header says so.** Static form fields, seeded data, placeholder counters, half-wired filters, absent analytics, no payment integration, no transactional email, no backend: this is the medium, not the design. One exception, and it is important — **scaffolding that hides a design decision from review is itself a handoff gap.** A checkout mocked up with the fields already filled means nobody has yet reviewed the empty state, which is the state every real user starts in; that gap is worth more than most findings.

**4. Cluster A is not audited as findings.** There is no instrumentation to audit, so auditing it produces five guaranteed absences that will sit at the top of the report and set its frame. Replace the whole cluster with one paragraph naming the events the *designed* flow will need and the dimensions they must carry, and file it as a handoff gap — an event contract is a genuine design deliverable and is an order of magnitude cheaper to specify now than to retrofit. Reach becomes `not applicable — no traffic exists`, and the ordering rule falls through to funnel position.

**5. The mandatory walkthrough set is replaced.** Markets, consent states, authenticated sessions and payment steps usually do not exist. Walk instead: **(a)** the primary designed path end to end at the prototype's own viewport; **(b)** the same path with a demand shape this market really sends — a family, a group, more than one unit or room, a long stay, a company booking — because that is where a design's data model shows whether it has one; **(c)** every designed non-ideal state that is actually built (empty result, unavailable, error, dead end); **(d)** the price-tracking table across at least 3 complete paths, which works perfectly on a prototype and finds more than any other single artefact. Anything the prototype does not implement goes to NOT CHECKED — never to findings.

**6. Say what the design gets right, and say it first.** In LIVE mode this is politeness. Here it is load-bearing: the artifact exists to be implemented, and the most expensive failure mode of a design review is a deliberate, correct decision being quietly removed during the build because nobody recorded that it was deliberate. Every item lands verbatim in **Funnel Invariants to Protect**.

**7. Evidence, and the ceiling it imposes.** `[OBSERVED]` still means reproduced in the running artifact and `[CODE]` still means read in the prototype's own source — both are fully available here. The **mechanism** half, though, is almost always `[HYPOTHESIS]` or `[RESEARCH]`, because no traffic exists to settle it. By the demotion rule that caps nearly every row at `medium` and `TEST`/`INVESTIGATE`. **This is the correct shape of a pre-launch report and must not be inflated back up.** What a design review buys is *what to change while changing it is cheap*, not a severity ladder — and the first `critical` in a prototype report is the moment the reader stops believing the other four rows.

**8. What a PROTOTYPE report must not do.** Do not audit the demo data's arithmetic; do not report the absence of a market, a locale or a viewport the prototype never claimed; do not count the same missing backend once per area; do not raise a finding whose fix is "build the product". If removing the row would not change a single decision the design team makes this week, it is not a row.

---

## DELTA MODE

When a previous report `{save-dir}/conversion-review-report-v{N-1}.md` exists, this run is a delta run.

1. **Run in a fresh session.** Re-auditing in the session that implemented the fixes produces biased results. Warn the user if that is the case.
2. Read the previous report in full: IDs, tiers, classes, reach, statuses, its evidence mode and its audited commit/build.
3. **Re-audit from scratch** — re-run the walkthroughs and the areas. Do not diff reports. Findings match the previous version by **ID + (Step, URL)** — with the implementation anchor only as a tiebreaker, because a fix moves file paths — never by row number. A persisting finding keeps its `CONV-nn`.
4. For every prior `CONV-nn`, record a **case-scoped observation**, never a closure: `observed` (qualify as persists / improved / worsened / new), `not_observed_at_ref`, `regression`, or `unresolved`. `not_observed_at_ref` means only that this re-audit did not reproduce the symptom at the exact stated ref/build; it does not mean fixed, resolved, removed, deployed, or live-verified. `regression` is used only when the common matcher relates a repeated finding to a previously `verified_resolved` case; otherwise record `observed` and state the uncertainty. A surface that no longer exists is `not_observed_at_ref` with the reason, not a case deletion. A finding that cannot be revisited is `unresolved` and names the missing evidence.
5. **The Findings table contains active `observed`/`regression` work only.** Put `not_observed_at_ref` and `unresolved` in the Status flow so `/impl-guide` does not create a card from an absence claim. Keep every earlier report and graph observation immutable. Do not remove the underlying case, and do not mark it `verified_resolved`, `accepted-risk`, or `RESOLVED`; only a valid `/impl-verify` flow can close a case on the graph.
6. **Account for the last round before adding a new one.** Before writing any new finding, build a ledger of the v{N-1} IDs — shipped or not, and if shipped whether the declared metric moved. Deployment facts require exact evidence beyond implementation-repo history or release notes; where that evidence is absent, record `deployment unverified` and rest the verdict on the re-audit observation.
   - **Shipped, metric did not move** — pick one in writing: the fix did not address the mechanism · the exposed population was smaller than the Reach claimed · the window was confounded · the defect was real but was not the binding constraint at that step. The last two are the usual answers and both change what this report recommends next; re-proposing the same fix is not one of the options.
   - **Never shipped twice** — re-argue a finding with new evidence (typically a reach that was assumed in v{N-1} and is measured now), or record the decision context as `unresolved / deprioritized` in the Status flow. Do not close, remove, or convert it to accepted risk in a review; a table can avoid re-billing the reader without rewriting case history.
   - **Audit accuracy** — count v{N-1} findings that proved wrong or unreproducible on re-audit, and those whose Effort was off by more than one grade. An audit that never records its own misses cannot calibrate the reach figures it ranks on.

   *(the "did the metric move" column requires analytics over both windows; without it write `not measurable` and rest the verdict on the re-audit observation)*
7. **Check whether the artifact grew up.** A `v{N-1}` written in PROTOTYPE mode against a `v{N}` on a live product is not a delta, it is a first audit of a different thing: the previous handoff gaps become auditable areas, the previous statuses mostly do not survive, and Cluster A is now real. Say this in one line at the top rather than producing a change dashboard that compares two different questions. Handoff gaps carry forward by `HAND-nn` with their own statuses — **resolved in design / resolved in implementation / decided by default / still open** — and "decided by default" is the interesting one: it means the team shipped an answer nobody chose, and it is usually now a finding.
8. **Compare KPIs honestly.** If the evidence mode changed between versions, finding counts are not comparable — say so. Where real data exists for both windows, show the step-level delta with matched lead time and season, and state the confounders (seasonality, campaign mix, price changes, market mix) before attributing anything to the fixes.

---
