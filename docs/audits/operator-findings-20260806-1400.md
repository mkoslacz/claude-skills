# Operator findings — the review surface a reviewer actually meets

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 14:00
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `design-prototype/` at `254b13f`

Five findings about `design-prototype`, four of them raised by the operator from using a prototype
built with this skill and one raised by the operator as a question about how the loop closes. Every
one below was measured against the shipped templates at `254b13f` rather than taken from the report
of the problem — where the operator's description and the artifact disagree, the artifact is
recorded.

`OP-01` and `OP-05` each carry a decision the card must make and state rather than discover.
`OP-02`, `OP-03` and `OP-04` are owed work with a known shape.

Two of these land on `design-prototype/SKILL.md`, which has **24 B of headroom** (`50,976 B` against
a `51,000 B` ceiling). `docs/audits/operator-findings-20260806-1300.md#OP-01` already records that
the next addition to that file has no trim left to fund it. A round planning several of these at once
must resolve that constraint **once**, structurally, rather than letting each card negotiate it
separately.

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ⚠️ med. | `design-prototype/SKILL.md`, `references/repo-language-policy.md` | The language policy has **two** buckets and the reviewer-facing chrome falls in neither, so it drifts into the product language by default. `SKILL.md:35-37` reads: keep "prototype code, comments, documentation, reports, and handoff material in English; preserve the product language for user-visible copy and fixtures that assert it." The demo panel, the sign-in surface, the redesign landing page, and the three review pages (`comments.html`, `changelog.html`, `usecases.html`) are **user-visible but are not product copy** — they are the reviewing apparatus, read by an operator and by engineers, and the second clause pulls them the wrong way. Measured: the shipped templates carry no Polish diacritics, so this repository's own copies are English **by accident of authorship, not by rule** — nothing states it and no test asserts it. A prototype generated for a Polish, Hungarian or Romanian product therefore has no rule to stop its chrome being translated. The fix is a third category — reviewer-facing chrome is English regardless of the product's language — stated where the skill's language rule already lives, and guarded. |
| OP-02 | ⚠️ med. | `design-prototype/templates/usecases.html` | Every use case renders its capture inline at full container width, so a page of use cases is a column of full-bleed screenshots and the stories between them stop being scannable. Measured at `254b13f`: `.uc-shot { display: block; width: 100%; height: auto; }` with one `<img class="uc-shot">` per use case, and **zero** occurrences of a dialog, lightbox, thumbnail class, or any anchor wrapping the image — there is no way to see a capture at full size other than having it at full size always. The capture is already lazy-loaded, so the cost this addresses is layout, not bytes. Wanted: a clickable thumbnail that opens the full capture, keeping the existing missing-capture fallback (`.uc-shot-missing`) and the `nopanel=1` export discipline intact. |
| OP-03 | ⚠️ med. | `design-prototype/templates/comments.html` | Two of the three review pages take entry-level discussion and the third does not. Measured at `254b13f`: `changelog.html` and `usecases.html` each load `proto-discussion.js` and carry `data-c`; `comments.html` loads neither and carries **0** `data-c` attributes. So a reviewer can discuss a changelog entry and a use case, but cannot discuss a thread from the overview that exists to list threads. The mechanism already ships and is mounted the same way on both existing pages — this is the third caller, not a new capability. The card must decide what carries the entry identity on this page, since `data-c` must come from the data rather than from position, and this page's rows are regenerated like the other two. |
| OP-04 | ⚠️ med. | `design-prototype/templates/proto-tools.js` | The demo panel renders the changelog and the use cases as **inline expanding sheets** rather than sending the reviewer to the page built for them. Measured at `254b13f`: `sheetConfig` builds `pt-sheet` toggles that lazily fetch `changelog.json` and `usecases.built.json` and render them *inside the panel* (`sheet.hidden = !opening`), and the file contains **no** reference to `changelog.html`, `usecases.html` or `comments.html` — the panel cannot reach any of the three review pages. So the reviewer meets a cramped second rendering of content that has a dedicated page, and the page's own affordances — discussion under an entry (`OP-03`), captures (`OP-02`), grouping — are unreachable from the panel. Wanted: the panel entry navigates to the page. The card must decide what happens to the in-panel renderers, and must preserve the carried query string (`withCarryQS`) so the demo state survives the hop. |
| OP-05 | ⚠️ med. | `design-prototype/SKILL.md`, `review-cycle/SKILL.md` | **There is no path from prototype comments to an implementation guide, the boundary is deliberate, and an operator asking for one in plain language is routed at the wrong skill before anything stops him.** `SKILL.md:552-557` states the boundary plainly: a comment dump "is **not** a review and opens no case… a dump is not an `/impl-guide` source"; the routes that turn a published prototype into findings are `/ux-review`, `/conversion-review` and `/legal-review`. The boundary is sound — a dump is unreviewed third-party text, and letting it mint cards would put reviewer prose into the lifecycle with no finding IDs and no severity. Two things are wrong around it. **First, the procedure exists in code and nowhere as a procedure:** reconstructing "dump comments from Firebase into the agent flow" end to end requires reading `usage()`, `serviceAccountPath` (the `FIREBASE_SERVICE_ACCOUNT` path-not-inline-JSON contract), the config schema, the text the dump generates about itself, and PHASE 11 — five places, no one of which is the answer. **Second, and measured:** the repository's own deterministic routing matcher, run over the installed descriptions, ranks `impl-guide` **first** for the English brief "download the prototype comments, review them and turn it into a goal loop" (2.459 against `design-prototype` 1.688), and for the same brief typed in Polish without diacritics `design-prototype` **ties** `learn-project` at 1.000 — a coin flip against a skill from another domain. The bare ask ("ściągnij komentarze z prototypu") routes cleanly at 2.000 with no rival claimant; it is the "…and make a goal loop out of it" clause that pulls the brief toward the two skills that cannot accept a dump. Nothing stops that early: `finding_guard.py` does refuse a guide citing a dump, because the dump carries no finding IDs and is untracked in gitignored `comments/`, so the source ref dangles (measured, `tests/test_foreign_repo_gate.py:229`) — but that refusal lands at the gate, after a guide has been written. Wanted: the bridge named as a **step** where the operator meets it, as one continuous end-to-end procedure — comments → workshop round → a review skill → findings → `/impl-guide` → the loop → `verified` or a decision row — plus whatever early signal keeps the goal-loop clause from routing at a skill that must refuse it. **A card may legitimately end in a recorded rejection** if the operator judges the boundary well enough documented where it stands; the routing half is harder to reject, because it is a number. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-1400.md#OP-01` | whether a rule places reviewer-facing chrome in English independently of the product language, and whether anything asserts it | read the language rule `design-prototype/SKILL.md` cites, then look for a contract test naming the panel, the sign-in surface or the three review pages | the rule has two categories and names none of these surfaces; **0** tests assert the language of any chrome string |
| `docs/audits/operator-findings-20260806-1400.md#OP-02` | how a use-case capture is presented on `usecases.html` | `grep -c "uc-shot" design-prototype/templates/usecases.html` together with a search for a dialog, lightbox, thumbnail class or anchor wrapping the image | one full-width inline `<img class="uc-shot">` per use case; **0** thumbnail or open-at-full-size affordances |
| `docs/audits/operator-findings-20260806-1400.md#OP-03` | whether the overview page can take entry-level discussion | `grep -c "data-c" design-prototype/templates/comments.html` and `grep -c "proto-discussion.js" design-prototype/templates/comments.html` | **0** and **0**, against `1` and `1` for each of `changelog.html` and `usecases.html` |
| `docs/audits/operator-findings-20260806-1400.md#OP-04` | whether the demo panel can reach the three review pages | `grep -c "changelog.html\|usecases.html\|comments.html" design-prototype/templates/proto-tools.js` | **0** — the panel renders `pt-sheet` toggles that fetch and render the same data in-panel instead |
| `docs/audits/operator-findings-20260806-1400.md#OP-05` | whether any skill names the route from prototype comments to a lifecycle artifact as a step, **and** where the operator's plain-language ask for it actually routes | `grep -c "impl-guide" design-prototype/SKILL.md` read together with what those lines say, and `review-cycle/SKILL.md`'s pipeline definitions; then score the brief against the installed descriptions with the repository's own matcher — `from tests.test_skill_behaviour import tokens, rank_skills, skill_files, frontmatter_description, read` over `{s: tokens(frontmatter_description(read(p))) for s, p in skill_files().items()}` | `design-prototype/SKILL.md` names `/impl-guide` only to state that a prototype and a dump are **not** inputs to it; `review-cycle`'s `delivery` pipeline begins at an entry artifact that already exists. Measured routing at `254b13f`: EN "download the prototype comments, review them and turn it into a goal loop" → `impl-guide` **2.459** wins over `design-prototype` 1.688; PL without diacritics "dobra sciagnij komentarze przejrzyj i zrob z tego petle goal" → `design-prototype` **1.000 ties `learn-project` 1.000**; PL with diacritics → `design-prototype` 2.000 wins but `review-cycle` 1.333 and `learn-project` 1.000 also claim; the bare "ściągnij komentarze z prototypu" → `design-prototype` **2.000**, sole claimant |

## Notes for whoever plans this

- **The byte constraint is shared, not per-card.** `OP-01` and `OP-05` both want text on
  `design-prototype/SKILL.md`, and `docs/audits/operator-findings-20260806-1300.md#OP-01` wants the
  inline-discussion module documented there too. Three cards negotiating 24 B separately will produce
  three trims or three ceiling arguments. Resolve it once — the budget fixture's own `on_failure`
  ranks "move detail off the mandatory path" above "record a new ceiling", and an on-demand
  `references/design-prototype-*.md` file the phase cites is the move that serves all three.
- **`OP-03` and `OP-04` touch the same reviewer journey** — the panel should reach a page, and that
  page should take comments. Planning them together avoids shipping a link to a page that still
  cannot be discussed.
- **`OP-02` and `OP-04` both interact with export mode.** `?nopanel=1` must keep working: a capture
  opened in a dialog must not appear in an exported frame, and a panel entry that navigates must not
  break the early export-mode return.
- **`OP-05`'s routing numbers are synthetic, and that limit is part of the finding.** They come from
  the repository's own deterministic IDF matcher over skill descriptions, which
  `tests/fixtures/skill-behaviour/families.json`'s `routing_escalation_trigger` explicitly calls
  evidence of *description separability*, not of routing robustness under real phrasing. A live
  runtime reads the whole sentence with a model and may route better. **This measurement is therefore
  not condition (2) of that trigger** — no misroute has been observed in actual use, only predicted —
  and a card must not cite it as if the golden-set investment were already justified. If the operator
  runs this ask live and the session invokes `impl-guide`, that single incident *is* condition (2),
  and it should be recorded as such rather than folded into this row.
- A card answering `OP-05` should prefer a fix that does not depend on winning a ranking: naming the
  route as a step is robust, rewording a description to beat `impl-guide` on one brief is not, and
  `CLAUDE.md` records that description edits move unrelated skills' ratios through document-frequency
  compression alone. A named `allowances` entry, never a threshold change, is the sanctioned lever.
- These findings were measured at `254b13f`. Re-measure before planning: another session writes to
  this working tree, and this repository has a recorded hazard of a payload moving under a round.

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02, OP-03, OP-04, OP-05`
- State: `reviewed`
- Evidence: `254b13f` — measured against the shipped templates at that commit; `cd design-prototype/tools && npm test` 176/176, repository suite 506/506, `python3 references/finding_guard.py check --root . --base HEAD` ok
- Next: `/impl-guide docs/audits/operator-findings-20260806-1400.md`
