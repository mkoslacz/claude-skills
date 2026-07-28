# ux-review — areas 01–04: Visual presentation — hierarchy, type, colour, spacing

Per-area checklists for `/ux-review`. The procedure, the area index, the prioritization rules, the protocols and the report format stay in `ux-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `ux-review/SKILL.md` — moved, not rewritten.

---

### 1. Visual Hierarchy, Attention & Space Economy

Does the page guide the eye to what the user came for — and does the pixel budget match it?

**Anchored to the Screen Job Map.** Every finding in this area names the screen's job and the rank it violates.

- **Ranking comparison** — write down what the first viewport actually emphasises, in order, and put it beside the ranked information needs from the Screen Job Map. Every mismatch is a finding naming **both** orders. This is the check the whole area rests on.
- **Primary action prominence** — is the main CTA the most visually prominent element? Can the user find it in <2 seconds on a cold open?
- **Count the competing primaries** — count filled buttons, accent-coloured controls and equally weighted hero cards per screen, and count the uses of each emphasis token. Two primaries is a decision the user did not ask for; five is noise.
- **Chrome versus content** — measure the share of the first viewport consumed by header, navigation, search bar, promo strip, breadcrumbs and banners versus content that serves the screen's job, at mobile and at desktop. Measure persistent chrome height during scroll: sticky chrome is a tax paid on every screen of every session.
- **Ballast** — SEO copy blocks, legal boilerplate, brand storytelling, decorative hero imagery and link farms are measured by **how far they push rank-1 content down**. Collapse them, move them below the decision area, or move them off the screen.
- **Shared-layout root cause** — when the same spatial defect repeats, trace it to the shared layout component and report the affected route list as **one** finding with that component as its `Location`. Filing it per-route inflates the report and produces N cards for one fix.
- **Content grouping** — are related elements visually grouped (proximity, borders, background)? Are unrelated elements clearly separated?
- **Whitespace and density** — **both failures are findings**: dead space that pushes rank-1 content below the fold, and undifferentiated walls where nothing is prominent. Judge against what the user must decide, not against a style preference. Density is appropriate for the user type — dense for power users and data dashboards, sparse for consumer apps.
- **Progressive disclosure** — advanced settings, metadata, internal IDs and timestamps are collapsed or placed below the decision area. And the inverse failure: content the job requires hidden behind an expander the user has no reason to open.
- **Badge and notification inflation** — inventory every persistent unread count, red dot, "New" badge and standing banner. For each, state **what sets it and what clears it** *(verify in source)*. A badge with no clear path trains the user to ignore all of them.
- **Grid consistency** — do elements align to an implicit grid? Are there visual "jags" where alignment breaks?
- **Fold content** — is the rank-1 information visible without scrolling? Is there a clear signal that more content exists below the fold?

### 2. Typography & Readability

Can the user read and scan comfortably? *(measure computed values — do not eyeball)*

- **Font size hierarchy** — clear distinction between headings (h1 > h2 > h3), body text, and captions? Minimum body text size 16px on web, 14px on mobile.
- **Line length** — 45-75 characters per line for body text. Too wide = hard to track. Too narrow = choppy.
- **Line height** — 1.4-1.6x for body text. Too tight = claustrophobic. Too loose = disconnected.
- **Font weight contrast** — enough weight difference between headings and body? Are bold elements actually drawing attention?
- **Text truncation** — is long text handled gracefully (ellipsis, expand, wrap)? No overflow or hidden content?
- **Paragraph length** — are text blocks broken into scannable chunks? No walls of text?
- **Font pairing** — if multiple fonts, do they complement each other? Max 2-3 font families.

### 3. Color & Contrast

Are colors functional, accessible, and consistent? *(measure computed values)*

- **Text contrast ratio** — WCAG 2.x SC 1.4.3 (AA): 4.5:1 for normal text, 3:1 for large text, where large means ≥18pt / **24px**, or ≥14pt bold / **18.66px** bold. Computed styles report px, so converting the threshold is the whole point — measuring 18px text against 3:1 passes text the standard requires to hit 4.5:1.
- **Interactive element contrast** — buttons, links, inputs clearly distinguishable from surrounding content?
- **Color as sole indicator** — is color the ONLY way to convey information (errors, status, categories)? Must have a secondary indicator (icon, text, pattern).
- **Background vs foreground** — do overlapping elements (modals, tooltips, dropdowns) have enough contrast against their background?
- **Color consistency** — same semantic meaning = same color (all errors red, all success green, all primary actions same blue)?
- **Emphasis as signal, not decoration** — is the loudest element on the screen the most important one? Saturation, motion and accent colour spent on decoration devalue the same tokens where they carry meaning.
- **Dark mode** (if applicable) — proper inversion? Not just swapped backgrounds but adjusted contrast, shadows, and image handling?
- **Palette coherence** — colors feel intentional and harmonious, not random?

### 4. Spacing & Alignment

Is the spacing system consistent and intentional? *(measure computed values)*

- **Spacing scale** — does spacing follow a consistent scale (4px, 8px, 16px, 24px, 32px)? Or are values random?
- **Internal padding** — cards, buttons, inputs have consistent internal padding? Touch targets are at least 44x44px on mobile?
- **External margins** — consistent gap between sections, between cards, between form fields?
- **Vertical rhythm** — elements "feel" evenly distributed? No random large/small gaps?
- **Alignment** — left edges of related elements align. Labels align with their inputs. Icons align with text baseline.
- **Centering** — centered elements are actually centered (optical center, not mathematical center for text)?
- **Nesting depth** — deeply nested containers don't create padding pyramids?
