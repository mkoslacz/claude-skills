# ux-review — areas 10–13: Adaptation, consistency and access

Per-area checklists for `/ux-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `ux-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `ux-review/SKILL.md` — moved, not rewritten.

---

### 10. Responsive Design & Breakpoints

Does the interface adapt gracefully across viewports?

- **Breakpoint transitions** — smooth between desktop/tablet/mobile? No "broken" range between breakpoints?
- **Content reflow** — multi-column to single-column works? Tables become cards or scrollable?
- **Touch adaptation** — targets grow on mobile (44px min), hover interactions have touch alternatives?
- **Navigation adaptation** — desktop nav collapses to hamburger/bottom bar on mobile? Mobile nav is usable?
- **Image scaling** — images resize without distortion? Responsive images for different screen densities?
- **Horizontal scroll** — no unexpected horizontal scroll on any viewport? All content fits within viewport width?
- **Viewport-specific content** — critical content not hidden on mobile? No "view on desktop for full experience" cop-outs?
- **Zoom** — usable at 200% zoom and 320px width without losing function.

### 11. Interactive Elements & Affordances

Can the user tell what's clickable and what will happen?

- **Button hierarchy** — primary (filled), secondary (outlined), tertiary (text) clearly distinguished?
- **Link styling** — links look different from regular text? Visited vs unvisited?
- **Hover/focus states** — every interactive element has visible hover and focus states? Keyboard focus ring visible?
- **Cursor changes** — pointer cursor on clickable elements? Not-allowed cursor on disabled elements?
- **Clickable area** — hit targets are generous (padding around text, not just the text itself)?
- **State indication** — toggles, checkboxes, tabs clearly show their state?
- **Overlay operability** — every modal, sheet, drawer and popover has a thumb-reachable close control, dismisses on Escape, and returns focus to the control that opened it. A **modal** dialog must contain focus while open (`aria-modal="true"` plus a Tab loop) and must stop the background scrolling behind it — that is the ARIA authoring-practices dialog pattern, not a defect. The finding is a trap with no exit (Escape dead, no close control, focus never restored) or a scroll lock that survives dismissal. A **non-modal** popover or drawer must not contain focus and must not lock scroll. Backdrop-click dismissal is expected for lightweight overlays and deliberately omitted for dialogs holding unsaved input — flag its absence only where no other exit exists. No full-screen overlay on mobile entry. An overlay the user cannot leave is a critical finding. *(Where an overlay fires and how often it repeats on a commercial funnel is `/conversion-review`'s.)*
- **Drag affordances** — draggable elements have grab handles or visual cues?

### 12. Consistency & Design System

Does the interface feel like one product?

- **Component reuse** — same type of content uses same component everywhere?
- **Component state completeness** *(verify in source)* — does each shared component actually implement its loading, empty, error and disabled states, or only its happy path? A component missing a state guarantees that every screen using it is missing it too — report it once, against the component.
- **Interaction patterns** — same action = same behavior across the app?
- **Terminology** — same concept = same word everywhere?
- **Icon usage** — icons consistent in style? Same icon = same meaning?
- **Animation style** — consistent timing, easing, direction?
- **Platform conventions** — follows OS/platform expectations (scroll behavior, keyboard shortcuts, gestures)?

### 13. Accessibility (a11y)

Can users with disabilities use the interface?

- **Keyboard navigation** — every feature reachable via keyboard only? Tab order logical? Focus trap in modals released correctly?
- **Screen reader semantics** — heading hierarchy, alt text, ARIA labels on icon controls, errors associated with their field, required state exposed. **Browser automation cannot run a screen reader** — verify the DOM semantics and say that is what you verified.
- **Focus visibility** — focus ring visible against all backgrounds? Not removed by a CSS reset?
- **Motion sensitivity** — respects `prefers-reduced-motion`? No auto-playing animation that cannot be stopped?
- **Text resizing** — works at 200% zoom? Text doesn't overflow or get clipped?
- **Touch target size** — minimum 44x44px on mobile, 24x24px on desktop?
- **Alternative text** — informative images have alt text, decorative images have `alt=""`?
