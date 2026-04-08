---
name: ux-review
description: >
  Visual UX audit of a running application — screenshots, readability, contrast,
  sizing, layout, usability flow, responsiveness, and accessibility. Report saved
  in docs/audits/.
  Trigger when the user says: "ux review", "ui review", "ux audit", "ui audit",
  "visual review", "design review", "check the UI", "review the interface",
  "przegląd UX", "przegląd UI", "audyt UX", "sprawdź interfejs".
  Optional argument: comma-separated area numbers to review (e.g., "/ux-review 1,5,7").
  Defaults to all 17 areas.
---

# UX Review

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path -> parent dir -> `version.txt`). Include `**Toolkit version:** {version}` in the report metadata. If version.txt is missing, skip silently.

Perform a visual UX audit of a running application. This is NOT a code review — it evaluates what the user SEES and EXPERIENCES. You must take screenshots and analyze the actual rendered interface.

## PREPARATION

1. **Understand the project** — read README, CLAUDE.md, package.json / pyproject.toml or equivalent. Identify the project type (web app, desktop app, mobile app, CLI with TUI, etc.) and target user.
2. **Read memory context** — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (UX preferences, design system references) and `reference` memories (design tools, Figma links, style guides).
3. **Collect audit metadata** — run `git log -1 --format="%H %s" && git branch --show-current && date "+%Y-%m-%d %H:%M:%S"`.
4. **Determine the audit version** — check `docs/audits/ux-review-report-v*.md`. Save as `v(N+1)`. If none exist, start from `v1`.
5. **Start the application** — use `preview_start` (Claude Preview) or ask the user for the URL. The app MUST be running to review. If you cannot start it, ask the user.
6. **Identify key screens and flows** — from code and README, list the main views/pages/screens and the primary user flows (e.g., onboarding, CRUD, settings, error states).

---

## SCREENSHOT PROTOCOL

Screenshots are the primary evidence for this audit. Every finding MUST reference a screenshot.

1. **Take screenshots systematically** — capture every distinct screen/view/state before analyzing it. Use `preview_screenshot` (Claude Preview) or `computer` with `screenshot` action (Claude in Chrome).
2. **Capture states, not just pages** — for each screen, capture: default state, hover/focus states, error states, empty states, loading states, success states (as applicable).
3. **Capture at multiple viewports** — use `preview_resize` or `resize_window` to test: desktop (1280x800), tablet (768x1024), mobile (375x812). At minimum, capture desktop and mobile for each key screen.
4. **Use zoom for detail inspection** — use `computer` with `zoom` action or `preview_inspect` with specific CSS properties to verify precise values (font sizes, colors, padding, contrast ratios).
5. **Label screenshots** — in your analysis, reference screenshots by screen name and viewport (e.g., "Dashboard — desktop", "Login form — mobile, error state").

---

## REVIEW AREAS

**Area filter:** If the user provided area numbers as argument (e.g., `1,5,7`) — review ONLY those areas. The report header must note "Partial review (areas: 1, 5, 7)". If no argument — review all 17 areas.

For each area: rate **OK** | **needs improvement** | **problem**. Provide screenshot reference and concrete fix.

**Key principles:**
- Apply proportionally to project maturity — don't demand a design system from an MVP.
- Base findings on what you SEE in screenshots, not what you imagine.
- Every finding must have a screenshot reference and a specific, actionable recommendation.

---

### 1. Visual Hierarchy & Layout

Does the page guide the eye to what matters?

- **Primary action prominence** — is the main CTA the most visually prominent element? Can the user find it in <2 seconds?
- **Content grouping** — are related elements visually grouped (proximity, borders, background)? Are unrelated elements clearly separated?
- **Scan pattern** — does the layout follow natural reading patterns (F-pattern for content, Z-pattern for landing pages)?
- **Whitespace** — is there enough breathing room? Or is the page cramped / too sparse?
- **Grid consistency** — do elements align to an implicit grid? Are there visual "jags" where alignment breaks?
- **Fold content** — is the most important content visible without scrolling? Is there a clear signal that more content exists below the fold?
- **Information density** — appropriate for the user type (dense for power users / data dashboards, sparse for consumer apps)?

### 2. Typography & Readability

Can the user read and scan comfortably?

- **Font size hierarchy** — clear distinction between headings (h1 > h2 > h3), body text, and captions? Minimum body text size 16px on web, 14px on mobile.
- **Line length** — 45-75 characters per line for body text (measure on screenshots). Too wide = hard to track. Too narrow = choppy.
- **Line height** — 1.4-1.6x for body text. Too tight = claustrophobic. Too loose = disconnected.
- **Font weight contrast** — enough weight difference between headings and body? Are bold elements actually drawing attention?
- **Text truncation** — is long text handled gracefully (ellipsis, expand, wrap)? No overflow or hidden content?
- **Paragraph length** — are text blocks broken into scannable chunks? No walls of text?
- **Font pairing** — if multiple fonts, do they complement each other? Max 2-3 font families.

### 3. Color & Contrast

Are colors functional, accessible, and consistent?

- **Text contrast ratio** — WCAG AA minimum: 4.5:1 for normal text, 3:1 for large text (18px+ or 14px+ bold). Use `preview_inspect` to check computed colors and verify ratios.
- **Interactive element contrast** — buttons, links, inputs clearly distinguishable from surrounding content?
- **Color as sole indicator** — is color the ONLY way to convey information (errors, status, categories)? Must have a secondary indicator (icon, text, pattern).
- **Background vs foreground** — do overlapping elements (modals, tooltips, dropdowns) have enough contrast against their background?
- **Color consistency** — same semantic meaning = same color (all errors red, all success green, all primary actions same blue)?
- **Dark mode** (if applicable) — proper inversion? Not just swapped backgrounds but adjusted contrast, shadows, and image handling?
- **Palette coherence** — colors feel intentional and harmonious, not random?

### 4. Spacing & Alignment

Is the spacing system consistent and intentional?

- **Spacing scale** — does spacing follow a consistent scale (4px, 8px, 16px, 24px, 32px)? Or are values random?
- **Internal padding** — cards, buttons, inputs have consistent internal padding? Touch targets are at least 44x44px on mobile?
- **External margins** — consistent gap between sections, between cards, between form fields?
- **Vertical rhythm** — elements "feel" evenly distributed? No random large/small gaps?
- **Alignment** — left edges of related elements align. Labels align with their inputs. Icons align with text baseline.
- **Centering** — centered elements are actually centered (optical center, not mathematical center for text)?
- **Nesting depth** — deeply nested containers don't create padding pyramids (too much indentation)?

### 5. Navigation & Information Architecture

Can the user find what they need and know where they are?

- **Current location** — does the user always know where they are (active nav item, breadcrumbs, page title)?
- **Navigation discoverability** — can the user find the nav without guessing? Is it in a standard position?
- **Navigation completeness** — can the user reach every key feature from the nav? No orphan pages?
- **Navigation depth** — max 2-3 clicks to reach any feature. Deep hierarchies are confusing.
- **Back navigation** — can the user go back from every screen? Browser back button works as expected?
- **URL structure** (web) — URLs are meaningful and bookmarkable? Deep links work?
- **Search** (if applicable) — is search discoverable? Does it show results quickly? Handles empty results gracefully?

### 6. Forms & Input

Are forms efficient and forgiving?

- **Label clarity** — every input has a visible label (not just placeholder). Labels describe what to enter, not field name.
- **Input sizing** — input width matches expected content length (email = wide, zip code = narrow). Height comfortable for touch.
- **Required vs optional** — clear which fields are required. Don't mark all fields as required if some are optional.
- **Inline validation** — errors appear next to the field, not just at top of form. Validate on blur, not on every keystroke.
- **Error messages** — say what's wrong AND how to fix it ("Email must include @" not just "Invalid email").
- **Field order** — logical sequence matching user's mental model (name before email before password)?
- **Smart defaults** — pre-filled where possible (country from locale, date from today)?
- **Destructive actions** — confirmation before delete/reset? Undo available?

### 7. Feedback & Status Communication

Does the interface tell the user what happened?

- **Action confirmation** — after every user action, clear feedback that it worked (toast, inline message, state change).
- **Loading indicators** — spinners, skeletons, or progress bars during async operations? User knows something is happening?
- **Progress feedback** — multi-step processes show progress (step 2 of 5, progress bar)? Long operations show estimated time?
- **State transitions** — smooth transitions between states (loading -> content, error -> recovery)? No jarring flashes?
- **Notification clarity** — toasts/alerts are clear, concise, and disappear appropriately? Not stacking or blocking content?
- **Disabled state communication** — disabled buttons/inputs explain WHY they're disabled (tooltip, helper text)?

### 8. Error States & Recovery

Can the user recover from mistakes?

- **Error page design** — 404, 500, timeout pages are designed (not browser defaults)? Include next steps (back, home, retry).
- **Form error recovery** — on error, form preserves entered data? User doesn't have to re-type everything?
- **Network error handling** — offline/timeout states shown gracefully? Retry mechanism available?
- **Partial failure** — if a list load fails, does it show error for the whole page or just the failed section?
- **Error frequency** — are errors rare events or does the normal flow frequently hit error states?
- **Undo/redo** — can the user reverse actions? Especially destructive ones (delete, overwrite, send)?

### 9. Loading & Performance Perception

Does the interface feel fast?

- **Initial load** — time to first meaningful content. Is there a skeleton/placeholder or blank screen?
- **Skeleton screens** — content-shaped placeholders during load? Better than spinners for predictable layouts.
- **Lazy loading** — below-fold content loads as needed? Images load progressively?
- **Optimistic UI** — do actions feel instant (toggle switches, like buttons)? Or does the user wait for server response?
- **Layout shift** — does content jump around as it loads (images without dimensions, late-loading elements)?
- **Perceived speed** — even if technically slow, does it FEEL fast (progressive loading, instant feedback, animations)?

### 10. Responsive Design & Breakpoints

Does the interface adapt gracefully across viewports?

- **Breakpoint transitions** — smooth between desktop/tablet/mobile? No "broken" range between breakpoints?
- **Content reflow** — multi-column to single-column works? Tables become cards or scrollable?
- **Touch adaptation** — targets grow on mobile (44px min), hover interactions have touch alternatives?
- **Navigation adaptation** — desktop nav collapses to hamburger/bottom bar on mobile? Mobile nav is usable?
- **Image scaling** — images resize without distortion? Responsive images for different screen densities?
- **Horizontal scroll** — no unexpected horizontal scroll on any viewport? All content fits within viewport width?
- **Viewport-specific content** — critical content not hidden on mobile? No "view on desktop for full experience" cop-outs?

### 11. Interactive Elements & Affordances

Can the user tell what's clickable and what will happen?

- **Button hierarchy** — primary (filled), secondary (outlined), tertiary (text) clearly distinguished?
- **Link styling** — links look different from regular text (underline, color, or both)? Visited vs unvisited?
- **Hover/focus states** — every interactive element has visible hover and focus states? Keyboard focus ring visible?
- **Cursor changes** — pointer cursor on clickable elements? Not-allowed cursor on disabled elements?
- **Clickable area** — hit targets are generous (padding around text, not just the text itself)? No "I can't click this tiny thing" moments?
- **State indication** — toggles, checkboxes, tabs clearly show their state (on/off, selected/unselected)?
- **Drag affordances** — draggable elements have grab handles or visual cues?

### 12. Consistency & Design System

Does the interface feel like one product?

- **Component reuse** — same type of content uses same component everywhere (all cards look alike, all modals behave the same)?
- **Interaction patterns** — same action = same behavior (all delete buttons ask for confirmation, all saves show toast)?
- **Terminology** — same concept = same word everywhere ("project" not sometimes "workspace")?
- **Icon usage** — icons are consistent in style (all outline or all filled, same stroke width)? Same icon = same meaning?
- **Animation style** — consistent timing, easing, direction across the app?
- **Platform conventions** — follows OS/platform expectations (scroll behavior, keyboard shortcuts, gestures)?

### 13. Accessibility (a11y)

Can users with disabilities use the interface?

- **Keyboard navigation** — every feature reachable via keyboard only? Tab order is logical? Focus trap in modals?
- **Screen reader compatibility** — page has heading hierarchy (h1 > h2 > h3)? Images have alt text? ARIA labels on icons?
- **Focus visibility** — focus ring is visible against all backgrounds? Not removed by CSS reset?
- **Motion sensitivity** — respect `prefers-reduced-motion`? No auto-playing animations that can't be stopped?
- **Text resizing** — interface works at 200% zoom? Text doesn't overflow or get clipped?
- **Touch target size** — minimum 44x44px on mobile, 24x24px on desktop?
- **Alternative text** — informative images have alt text, decorative images have `alt=""`?

### 14. Content Quality & Microcopy

Is the text helpful, clear, and human?

- **Heading clarity** — headings describe the content, not generic ("Your Projects" not "Section 2")?
- **Button labels** — action verbs describing what happens ("Save changes" not "OK", "Delete project" not "Remove")?
- **Empty states** — helpful text when there's no content ("No projects yet. Create your first one." not just blank)?
- **Tooltip quality** — tooltips add information, not just repeat the label?
- **Error message tone** — helpful and blame-free ("We couldn't save your changes" not "Error: invalid input")?
- **Placeholder text** — shows format example, not just field name ("jane@example.com" not "Email")?
- **Jargon** — no technical jargon visible to non-technical users? Appropriate jargon for technical users?

### 15. User Flow & Task Completion

Can the user complete their goal efficiently?

- **Happy path length** — minimum clicks/steps to complete the primary task? No unnecessary intermediate screens?
- **Flow continuity** — does the user stay in context during a task? No unexpected redirects or page reloads?
- **Interruption recovery** — if the user leaves mid-flow, can they resume? Is form data persisted?
- **Success state** — clear "done" moment with next step suggestion ("Project created! Add your first task.")?
- **Exit points** — can the user abandon a flow at any point? No "trapped in a modal" situations?
- **Multi-step clarity** — long flows show progress and allow going back to previous steps?
- **Cognitive load** — each step asks for one decision, not ten? Complex forms broken into logical sections?

### 16. Empty States & Edge Cases

Does the interface handle non-ideal scenarios?

- **First use (zero data)** — new user sees helpful onboarding, not a blank page? Call to action for first item?
- **No results** — search/filter with no matches shows helpful message and suggestions?
- **Single item** — works correctly with just one item (no weird list behavior)?
- **Many items** — handles 100+ items (pagination, virtual scroll, load more)? Performance doesn't degrade?
- **Long content** — handles very long names, descriptions, URLs (truncation, wrapping)?
- **Special characters** — handles Unicode, emoji, RTL text without breaking layout?
- **Boundary values** — extreme numbers, dates at edges, very old/new data?

### 17. Mobile & Touch Interactions

Is the mobile experience a first-class citizen?

- **Touch targets** — all interactive elements at least 44x44px? Adequate spacing between targets?
- **Gestures** — swipe, pinch, long-press used where natural? Not overloaded?
- **Thumb zone** — primary actions reachable in the "easy reach" zone (bottom half of screen)?
- **Input handling** — correct keyboard type for inputs (email, number, phone)? Auto-capitalization appropriate?
- **Orientation** — works in both portrait and landscape? Critical content visible in both?
- **Bottom sheet / modals** — modal positioning works on mobile (not hidden behind keyboard)? Bottom sheets dismissible with swipe?
- **Performance on mobile** — animations are smooth? No jank on scroll? Images optimized?

---

## EXECUTION STRATEGY

- **Take screenshots FIRST, analyze SECOND.** For each key screen, take desktop + mobile screenshots before writing any findings.
- **Work screen by screen:** Identify all screens/views -> for each screen: screenshot all viewports and states -> analyze against all applicable areas.
- **Aggregate findings:** After analyzing all screens, collect findings into the report format below.
- **Inspect precise values:** For any finding about color, font size, or spacing, use `preview_inspect` with CSS properties or `computer` with `zoom` action to verify exact values. Don't guess from screenshots.

---

## RESULTS OUTPUT PROCEDURE

1. Create `docs/audits/` if it does not exist.
2. Save the full report to `docs/audits/ux-review-report-v{N}.md`.
3. Display the full report to the user in chat.
4. Provide the path to the saved file.

---

## RESPONSE FORMAT

```
# UX Review — v{N}

## Audit Metadata
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch name}
- **Commit:** {SHA} — {message}
- **Reviewer:** Claude (ux-review skill)
- **Toolkit version:** {version from version.txt}
- **Application URL:** {URL reviewed}
- **Viewports tested:** desktop (1280x800), tablet (768x1024), mobile (375x812)

## Summary

3-5 sentences: overall visual quality, biggest UX wins, most critical issues, maturity of the interface.

## Screens Reviewed

| # | Screen | URL / Route | States captured | Viewports |
|---|--------|-------------|-----------------|-----------|
| 1 | Dashboard | /dashboard | default, empty, loading | desktop, mobile |
| 2 | ...      | ...         | ...                     | ...              |

## Findings (sorted by severity)

| # | Area | Severity | Screen | Problem | Recommendation |
|---|------|----------|--------|---------|----------------|
| 1 | ...  | critical | Dashboard — mobile | ... | ... |
| 2 | ...  | medium   | Login — desktop    | ... | ... |
| 3 | ...  | low      | Settings — desktop | ... | ... |

Severity levels:
- **critical** — blocks usability, accessibility violation, broken layout
- **medium** — hurts experience, inconsistency, poor readability
- **low** — polish, minor inconsistency, improvement opportunity

## Details per Area

### 1. Visual Hierarchy & Layout — OK / needs improvement / problem
[details with screenshot references...]

### 2. Typography & Readability — OK / needs improvement / problem
[details...]

[...etc. for every area that has findings...]

## UX Quick Wins
3-5 visual/interaction improvements to implement immediately with high impact:
1. ...
2. ...

## Strategic UX Recommendations
Larger design changes requiring planning (design system, responsive overhaul, accessibility audit).

## Flow Analysis
For each primary user flow reviewed:

### Flow: {name} (e.g., "User Registration")
- **Steps:** {N} screens/interactions
- **Friction points:** [list]
- **Drop-off risk:** [where users might abandon]
- **Recommendation:** [how to improve]

## Accessibility Summary
- WCAG AA compliance: {pass / partial / fail}
- Keyboard navigability: {yes / partial / no}
- Screen reader compatibility: {tested / not tested}
- Contrast issues: {count}
- Missing alt text: {count}

## Responsive Summary

| Viewport | Status | Key Issues |
|----------|--------|------------|
| Desktop (1280x800) | OK / issues | ... |
| Tablet (768x1024) | OK / issues | ... |
| Mobile (375x812)  | OK / issues | ... |

## Audit Statistics
- Screens reviewed: N
- States captured: N
- Findings: X critical, Y medium, Z low
- Areas OK: [list]
- Areas needs improvement: [list]
- Areas problem: [list]

## Suggested CLAUDE.md Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for shared sub-sections (Known Issues Updates, PI Additions, Tool & Workflow References). Add these UX-specific sub-sections:]

### UX Baseline
- Visual maturity: {prototype / functional / polished / production}
- Design system: {none / partial / complete}
- Responsive: {none / basic / full}
- Accessibility: {untested / partial-AA / full-AA / AAA}

### Design Patterns to Document
[If audit found UI patterns that should be documented as conventions in CLAUDE.md.]

[Omit this section entirely if no updates are needed.]

## Suggested Memory Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for format and scope. Only user/feedback observations from this audit.]

[Omit this section entirely if nothing personal/feedback-worthy was discovered.]
```

---

## POST-REPORT: APPLY CLAUDE.md UPDATES

**Follow the procedure in `references/post-report-apply.md` (relative to this skill).** For this skill, Known Issues rules: UX issues at severity critical or medium -> ADD. Also apply UX Baseline and Design Patterns from the report.

---

## TIPS FOR THE REVIEWER

- **Screenshot everything.** No finding without visual evidence. If you can't screenshot it, use `preview_inspect` for computed values.
- **Be specific.** "Button text is 11px, increase to 14px minimum" — not "text is too small".
- **Include CSS values.** When reporting spacing/color/size issues, include actual computed values and recommended values.
- **Test real content.** Don't just test with dummy data. Consider long names, empty fields, edge cases.
- **Think in flows, not pages.** A single page might be fine, but the flow across pages might be broken.
- **Acknowledge good design.** Note what works well — a review is not just a complaint list.
- **Match expectations to project type.** An internal admin tool has different UX standards than a consumer SaaS app.
- **Prioritize impact over perfection.** A 2px misalignment matters less than an unreadable error message.

## NEXT STEP

Suggest to the user: `/impl-guide docs/audits/ux-review-report-v{N}.md` in a **new session** to turn findings into actionable implementation cards. The user should review the report first and decide which findings to act on.
