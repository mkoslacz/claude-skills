# ux-review — areas 05–09: Interaction and system response

Per-area checklists for `/ux-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `ux-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `ux-review/SKILL.md` — moved, not rewritten.

---

### 5. Navigation & Information Architecture

Can the user find what they need and know where they are?

- **Current location** — does the user always know where they are (active nav item, breadcrumbs, page title)?
- **Navigation discoverability** — can the user find the nav without guessing? Is it in a standard position?
- **Navigation completeness** — can the user reach every key feature from the nav? No orphan pages?
- **Navigation depth** — max 2-3 clicks to reach any feature. Deep hierarchies are confusing.
- **Back navigation** — can the user go back from every screen? Browser back button works as expected?
- **URL structure** (web) — URLs are meaningful and bookmarkable? Deep links work? Does filter, sort and pagination state live in the URL and survive refresh, sharing and back-navigation?
- **Search** (if applicable) — is search discoverable? Does it show results quickly? Handles empty results gracefully?

### 6. Forms & Input

Are forms efficient and forgiving?

- **Label clarity** — every input has a visible label (not just placeholder). Labels describe what to enter, not field name.
- **Input sizing** — input width matches expected content length. Height comfortable for touch.
- **Required vs optional** — clear which fields are required. Optional fields are labelled optional rather than marking the required majority. Any mandatory sensitive field states why it is needed.
- **Input tokens** *(verify in source or the DOM)* — dump `type`, `inputmode` and `autocomplete` for every input in every form. Missing tokens break autofill, force the wrong mobile keyboard, and add silent typing cost that no screenshot reveals.
- **Inline validation** — errors appear next to the field, not just at top of form. Validate on blur, not on every keystroke. Submit with one invalid field: the message names the fix, focus moves to the first invalid field, and no other entered value is lost.
- **Error messages** — say what's wrong AND how to fix it ("Email must include @" not just "Invalid email").
- **Field order** — logical sequence matching the user's mental model.
- **Smart defaults and prefill** — pre-filled where the product already holds the data (country from locale, date from today, profile data for a signed-in user), visibly labelled as prefilled and editable.
- **Draft safety** — long or multi-step forms autosave or warn before discarding. Losing typed input to a navigation, a timeout or a validation round-trip is a critical finding.
- **Destructive actions** — confirmation before delete/reset? Undo available? And the inverse: a confirm dialog on a **reversible** action teaches the user that everything is dangerous and suppresses the exploration that is the actual learning mechanism.

### 7. Feedback & Status Communication

Does the interface tell the user what happened?

- **Action confirmation** — after every user action, clear feedback that it worked (toast, inline message, state change).
- **Loading indicators** — spinners, skeletons, or progress bars during async operations? User knows something is happening?
- **Progress feedback** — multi-step processes show progress (step 2 of 5, progress bar)? Long operations show estimated time?
- **State transitions** — smooth transitions between states (loading → content, error → recovery)? No jarring flashes?
- **Channel discipline** — a **transient** outcome (saved, sent, copied) belongs on a toast; a **condition that is still true** does not. See area 8.
- **Notification clarity** — toasts are clear and concise, do not stack into a wall, and do not cover the primary action. A toast carrying information the user may need to act on must be dismissible by the user rather than only by timeout.
- **Disabled state communication** — disabled buttons/inputs explain WHY they're disabled (tooltip, helper text)?

### 8. Non-Ideal States & Recovery

Every state that is not the happy path — does the interface tell the user what happened, why, and what they can do now?

This area owns the state vocabulary of the whole product. It is the single largest source of confusion and frustration, and most of its states are unreachable by clicking, so **you must enumerate them from source before you go looking**.

**Enumerate the states**

- **State inventory from code as well as from the app** *(verify in source)* — not authenticated, permission denied, expired session / token / link, conflict (someone else edited this), quota or rate limit exceeded, resource unavailable, maintenance or read-only mode, client version too old, offline, 5xx, timeout, validation failure, empty. Grep for `403 / 409 / 410 / 429 / 5xx` handling, catch blocks, guard clauses and error boundaries.
- **A state that exists in code with no designed UI is a finding even if you cannot click to it.** A state you could neither reach nor find in source is **NOT CHECKED** — never assumed designed.
- **Induce what you can** — expired session by clearing the token, offline by disabling the network, conflict by opening one record in two tabs, permission denied with a restricted account. Anything requiring fault injection happens on staging or local only.

**The core test**

- **The three questions** — every non-ideal state answers *what happened*, *why*, and *what the user can do now*. A state missing any one of them is a finding.
- **Context survives recovery** — query, filters, selection, wizard step and typed input survive the error and the recovery. A silent redirect to login that discards a filled form is critical.
- **Concrete next action** — a real control, not a sentence describing one. "No results — try changing your filters" without a filter control in reach is a finding; naming **which** filter is blocking and offering one-tap removal is the fix.

**Persistent conditions**

- **A persistent condition is not a toast.** A condition that is still true (offline, backend unreachable, degraded mode, maintenance, client too old, unsaved changes pending) goes on a **durable surface** — an inline bar or banner — with an explicit action: retry, cancel, or how to resolve it. A toast that vanishes leaves the user in a broken state with no explanation of why.
- **The surface must clear itself.** Restore the condition and verify the bar disappears **and the content refreshes without a manual reload**. A stuck error bar after recovery is as bad as no bar.
- **Stale data is labelled** with the time of the last successful fetch. Cached data presented as live is critical.
- **Degraded mode is comprehensible** — when one dependency is down, the failure is scoped to the widget that needs it, names what is unavailable, and leaves the rest of the screen working. A whole-page error for one failed panel is a finding, and so is a panel that silently renders empty.

**Writes and concurrency**

- **Queued and optimistic writes** — force the server to reject an optimistic update and verify the rollback is **visible**, not silent. A write attempted while offline is either refused with the input preserved, or queued with a visible pending state and a reported reconciliation outcome.
- **Concurrent edit** — open one record twice and save both. If the write path is last-write-wins, the UI must say so **before** the overwrite, not after.

**Failures nobody sees**

- **Silent-failure sweep** — with the console and network log open, exercise every key action on every screen. Every 4xx/5xx response and every uncaught exception with **no user-visible surface** is a finding — critical on any action that writes data. This is the one check that finds failures the user cannot report because they never knew.
- **A reportable failure carries something the user can quote** — for uploads, payments, background jobs and anything the user may contact support about, the message includes a reference (error code, correlation id, timestamp). "Something went wrong" with no next action and nothing quotable is medium at minimum. *(Whether that reference actually reaches a bug-reporting tool is `/extended-code-review`'s — a failure that reaches no one has no user-visible symptom.)*

**The classics**

- **Error page design** — 404, 500 and timeout pages are designed, not browser defaults, and include next steps.
- **Form error recovery** — on error, the form preserves entered data.
- **Error frequency** — are errors rare events, or does the normal flow routinely pass through them?
- **Undo / redo** — can the user reverse actions, especially destructive ones?

### 9. Loading, Data Freshness & Performance Perception

Does the interface feel fast, and does it tell the truth about what it is showing?

- **Loading state coverage** *(verify in source)* — every asynchronous surface has a designed loading state. Enumerate the data-fetching call sites and match each against a placeholder in the component tree; a surface that renders nothing, or jumps straight from blank to content, is a finding **even if you did not happen to catch it loading**. "I saw a skeleton somewhere" is not coverage.
- **Skeleton versus spinner** — content-shaped placeholders where the layout is predictable, spinners only where it is not, and a determinate progress indicator wherever the duration is knowable.
- **Placeholder geometry** — placeholders occupy the final dimensions. A skeleton of the wrong size is a layout shift with extra steps.
- **Layout shift** — does content jump as it loads (images without dimensions, late-arriving banners, fonts)? Measure it on the screens where a control moves under the pointer or thumb.
- **Initial load** — time to first meaningful content. Is there a placeholder or a blank screen? *(single unthrottled sample, diagnostic only)*
- **Lazy loading** — below-fold content and heavy widgets load as needed; long lists paginate, virtualise or load more rather than rendering thousands of rows.
- **Optimistic UI** — do local, reversible actions feel instant (toggles, reordering, favouriting)? Or does the user wait on a round trip for something that cannot fail?
- **Refresh without destruction** — a background refresh does not clear the screen, reset scroll position, or discard the user's selection. Pull-to-refresh and auto-refresh state which data was updated.
- **Perceived speed** — even when technically slow, does it feel responsive (progressive rendering, immediate acknowledgement of input)?
