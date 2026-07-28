# ux-review — areas 14–18: Content, flow and first run

Per-area checklists for `/ux-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `ux-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `ux-review/SKILL.md` — moved, not rewritten.

---

### 14. Content Quality, Microcopy & Localisation

Is the text helpful, clear, human — and correct in every language the product ships?

- **Heading clarity** — headings describe the content, not generic labels.
- **Button labels** — action verbs describing what happens ("Save changes", not "OK").
- **Empty states carry the action** — helpful text **with a working control attached**. "No projects yet." plus a Create project button. A sentence instructing the user to go and find the action elsewhere is the failure mode, not the fix.
- **Tooltip quality** — tooltips add information, not just repeat the label.
- **Error message tone** — helpful and blame-free. **A log-shaped string leaking into the UI is a finding here** — stack traces, exception class names, raw provider codes and "operation X failed on entity Y with state Z" are for the log, not the user. *(The log message itself is `/extended-code-review`'s.)*
- **Placeholder text** — shows a format example, not the field name.
- **Jargon** — no technical jargon visible to non-technical users. Appropriate jargon for technical users.
- **Localisation integrity** *(verify in source)* — compute the key-set diff across shipped locales: missing keys, values identical to the source language (a silent fallback the UI cannot distinguish from a translation), raw keys leaking to the screen, and plural forms tested with 1 / 2 / 5 / 22 on count-bearing strings for languages with complex plural rules. Verify dates, numbers, currency and rendered addresses come from locale-aware formatters rather than string concatenation.
- **Layout under the longest locale** — render the densest screens in the locale with the longest strings. German and Polish routinely break buttons and tabs sized for English. *(On a commercial funnel, the total, cancellation deadline, fulfilment date and obligation-to-pay label are `/conversion-review`'s.)*

### 15. User Flow & Task Completion

Can the user complete their goal efficiently?

- **Happy path length** — minimum steps to complete the primary task from the Screen Job Map. No unnecessary intermediate screens.
- **Repeated-task cost** — for any task the user performs many times a day, count the interactions **per repetition** and check for the accelerators that job needs: bulk selection, batch actions, keyboard shortcuts, defaults carried from the last run, "save and add another". A flow that is acceptable once can be intolerable forty times, and measuring it once hides that entirely.
- **Flow continuity** — does the user stay in context during a task? No unexpected redirects or reloads.
- **Interruption recovery** — if the user leaves mid-flow, can they resume? Is state persisted across reload, back-navigation, deep link and a second tab?
- **Success state** — clear "done" moment with a next step suggested.
- **No entrapment** — the user is never stuck: cancel and close are always reachable, Escape works, no scroll lock persisting after the overlay closes, no undismissable overlay, no modal without an exit. *(This is about escapability, not about link placement — a commercial funnel deliberately removing lateral and external exits after intent is expressed is `/conversion-review`'s call and is not a finding here.)*
- **Multi-step clarity** — long flows show progress and allow going back without losing entered data.
- **Cognitive load** — each step asks for one decision, not ten. Complex forms are broken into logical sections.

### 16. Empty States & Edge Cases

Does the interface handle non-ideal content?

- **First use (zero data)** — does the empty first screen itself **carry the first action** (a working control that creates the first item), or only a sentence telling the user to go and find it? A tour or coach-mark covering a blank screen is not a pass — first-run flows are judged in area 18.
- **No results** — search or filter with no matches names which criterion is blocking and offers one-tap relaxation, not a bare "nothing found".
- **Single item** — works correctly with just one item; no weird list or pagination behaviour.
- **Many items** — handles 100+ items (pagination, virtual scroll, load more)? Performance doesn't degrade?
- **Long content** — handles very long names, descriptions and URLs (truncation, wrapping) without breaking layout.
- **Special characters** — handles Unicode, emoji and RTL text without breaking layout.
- **Boundary values** — extreme numbers, dates at the edges, very old or very new data, zero, negative, null.

### 17. Mobile & Touch Interactions

Is the mobile experience a first-class citizen?

- **Touch targets** — all interactive elements at least 44x44px? Adequate spacing between targets?
- **Gestures** — swipe, pinch and long-press used where natural, not overloaded — and never as the only path to a function (see area 18).
- **Thumb zone** — primary actions reachable in the bottom half of the screen?
- **Input handling** — correct keyboard type for inputs? Auto-capitalisation appropriate?
- **Orientation** — works in both portrait and landscape? *(requires a real device or a user-supplied recording)*
- **Bottom sheet / modals** — modal positioning works on mobile (not hidden behind the keyboard)? Bottom sheets dismissible with a swipe?
- **Image rendering** — do images render sharp at this device pixel ratio, and without reflow? *(Byte weight and format are `/extended-code-review`'s.)*

### 18. Self-Explanation & First-Run Budget

Does the product teach itself — or does it outsource teaching to a tour, a tooltip and a manual?

**The rule this area enforces:** an onboarding flow may exist, but its only legitimate jobs are **consent, permissions, authentication and configuration the app cannot run without**. Every screen that exists to *teach a feature* is a finding against the place in the UI that failed to explain itself, and the fix goes to that place, not into the tour.

**Onboarding budget**

- **Step census** — enumerate and capture every screen of the first run and classify each as **(a) necessary** — consent, OS permission, authentication, account setup, mandatory configuration without which the app cannot function — or **(b) teaching** — product tour, coach mark, feature carousel, tips slideshow, "what's new". Report the count as `necessary N / teaching M`. Every (b) screen is a separate finding naming the UI location it compensates for.
- **Inverse failure** — necessary steps missing or fired at the wrong moment: an OS permission requested before the user has seen the feature that needs it, consent collected after the data is already used, account creation demanded before any value is shown, mandatory configuration deferred until the first failure. Name the step and the moment it should fire instead.
- **Skip cost** — is the whole flow skippable in one action, and is the skip control as visible as the continue control? Using the skipped walkthrough from the FIRST-RUN PASS: every capability that becomes harder to reach is a finding against the screen that hosts it, not against the skip.
- **Amnesia test** — for every fact the onboarding taught, locate the same fact in the running UI, reachable by a user who skipped, dismissed, or is returning after six months. A capability reachable ONLY through the tour, a tooltip that fires once, help documentation, or knowing to try it, is a **critical** finding. A "replay the tour" menu item does not close it — it is evidence the UI never absorbed the knowledge.
- **What the product itself believes needs explaining** *(verify in source)* — grep for first-run flags and tour libraries: `hasSeenOnboarding`, `firstLaunch`, `firstRun`, `isNewUser`, `hasSeenTip`, `tour`, `walkthrough`, `coachmark`, `showcase`, `intro`, and the packages (intro.js, shepherd, react-joyride, driver.js, TipKit, or the platform equivalent). Every guarded step and every anchored target is the product's own admission that a control is not self-evident. List them and run each anchor through the amnesia test.

**Interface self-explanation**

- **The consult log is the primary evidence.** Every row from the FIRST-RUN PASS is a finding, reported with the screen and the UI location where the answer belongs. Reproduce the table in this area's detail block.
- **Primary capability discoverability** — from the first real screen after onboarding, name the product's top 3 capabilities and record how each is reached. Any one that is neither visible nor named there — reachable only via a menu the user must guess at, a URL, or an unadvertised click target — is a finding.
- **Terminology without a glossary** — every label, menu item, tab and empty-state noun is comprehensible to someone using this product for the first time. Flag invented product nouns, internal domain jargon and abbreviations used before they are defined, and quote the exact string. This extends area 14's jargon check from *audience fit* to *first-encounter comprehension*.
- **Labels state the outcome** — this extends area 11 from "is it clickable" to "does its label and position say what happens before the click". Count icon-only controls with no text label, no tooltip and no long-press name, per screen.
- **Just-in-time over up-front** — help appears at the point of use (an inline hint under the field, a first-use annotation on the screen that owns the feature) rather than in an up-front tour or a help centre. Flag every explanation reachable only from a Help menu, and every explanation that fires before the user has any context for it.
- **No hidden-only path** *(verify in source)* — every gesture, keyboard shortcut, long-press and drag interaction has a visible equivalent control. Grep the key and gesture handlers and match each against a control on screen. A shortcut is an accelerator, never the only door.
- **Safe exploration** — can a first-time user try the primary actions without fear? Expensive or destructive actions are undoable, confirmed or previewed. Reversible actions are **not** confirmed (area 6) — exploration is the actual teaching mechanism, and a wall of confirm dialogs stops it.

**Consent, permission and login as experience**

- **Entry blockers** — inventory everything standing between arrival and the first meaningful interaction: consent banner, geo or currency interstitial, app-install banner, newsletter modal, age gate, notification-permission prompt. For each, record its trigger and its dismissal cost. This is the most common first-impression defect there is. *(The consent-click budget on a commercial product is `/conversion-review`'s — never report a consent-click count here. Consent lawfulness and reject/accept symmetry as a validity question are `/legal-review`'s; the clarity of the choice is yours.)*
- **Each ask is explained where it is asked** — every consent and OS permission prompt states, in the surface that triggers it, what it is for and what the user loses by declining. A prompt fired on launch with no preceding context is a finding regardless of how well the prompt itself is worded.
- **Login is justified and non-destructive** — the sign-in step states what logging in buys at the moment it asks; a guest or deferred path exists wherever the product can function without an account; and the round-trip returns the user to the exact screen and state they left *(where the return is a redirect, verify in source that the return-URL or state parameter is preserved rather than defaulting to home)*. **On a commercial purchase path, login is `/conversion-review`'s** — it is a funnel leak sized against the primary conversion. Login everywhere else, and login in products with no purchase funnel at all, is this skill's.
- **Declining leaves a working app** — using the decline-everything walkthrough from the FIRST-RUN PASS: every screen that becomes a dead end, a permanent spinner, an unexplained empty view or a re-prompt loop is a finding. The correct state is a comprehensible degraded mode that names what is unavailable and how to enable it.

**Boundary:** `/product-review` area 9 asks whether the documentation is good enough for a new user to start. This area asks whether the running interface makes that documentation unnecessary. A missing quickstart is theirs; a screen that only makes sense *after* reading the quickstart is ours — and a finding here always names the UI fix, never "document it".

---
