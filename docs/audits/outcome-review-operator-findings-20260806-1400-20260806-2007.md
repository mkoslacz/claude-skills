# Outcome Review — operator-findings-20260806-1400

## Review moment
- **Date:** 2026-08-06 20:07:00
- **Branch:** main
- **Commit:** `d73d5b600df93ba91a78921fe5c4f77e178bfc67` — docs: independent verification of the Scope B guide — 9 verified, 4 partial, 85% [IV-01..IV-07]
- **Source report:** `docs/audits/operator-findings-20260806-1400.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`
- **Guide:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
- **Findings:** 5 in source — 3 measured, 2 excluded (still open: 2)
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 6.1.0

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260806-1400.md#OP-01` | achieved | whether a rule places reviewer-facing chrome in English independently of the product language, and whether anything asserts it | rule has two categories, names none of the reviewer surfaces; **0** tests assert the language of any chrome string | rule now states a third bucket at `design-prototype/SKILL.md:38-42`, naming the settings panel, the sign-in surface, the review hub, and the three review pages; **2** tests pass in `template-contract.test.js`: `reviewer-facing chrome carries no Polish, Hungarian or Romanian diacritic` and its non-vacuity sibling | read `design-prototype/SKILL.md`'s language rule; `node --test --test-reporter=tap test/review-pages/template-contract.test.js` (run: 11 pass, 0 fail) |
| `docs/audits/operator-findings-20260806-1400.md#OP-02` | achieved | how a use-case capture is presented on `usecases.html` | one full-width inline `<img class="uc-shot">` per use case (`width: 100%; height: auto`); **0** thumbnail or open-at-full-size affordances | `.uc-shot` is now `max-width: 320px; max-height: 220px` — a bounded thumbnail — wrapped in an `rp-shot-trigger` button that opens one shared `role="dialog" aria-modal="true"` overlay, dismissible by Escape, close button, or backdrop click, with focus returned to the trigger; **9/9** tests pass in `usecase-capture.test.js` | `grep -n "uc-shot\|rp-shot-trigger\|role=.dialog" design-prototype/templates/usecases.html`; `node --test --test-reporter=tap test/review-pages/usecase-capture.test.js` (run: 9 pass, 0 fail) |
| `docs/audits/operator-findings-20260806-1400.md#OP-05` | A | whether any skill names the route from prototype comments to a lifecycle artifact as a step, **and** where the operator's plain-language ask for it actually routes | route absent — `design-prototype/SKILL.md` names `/impl-guide` only to exclude a dump as its input. Routing: EN "download the prototype comments, review them and turn it into a goal loop" → `impl-guide` 2.4588 beats `design-prototype` 1.6880; PL no diacritics → `design-prototype` 1.000 ties `learn-project` 1.000; PL diacritics → `design-prototype` 2.000 wins, `review-cycle` 1.333 and `learn-project` 1.000 also claim; bare PL "ściągnij komentarze z prototypu" → `design-prototype` 2.000 sole claimant | route is now named as a continuous 7-step passage in `references/design-prototype-review-pages.md:162-195` (steps 6–7 name the bridge through a review skill and `/impl-guide`) — **that half moved**. The routing-score half did not: re-run now, the numbers are unchanged to four decimals — EN → `impl-guide` 2.4588235294117646 vs `design-prototype` 1.6879901960784314; PL no diacritics → tie at 1.0/1.0 unchanged; PL diacritics → `design-prototype` 2.0, `review-cycle` 1.3333333333333333, `learn-project` 1.0, unchanged; bare PL → `design-prototype` 2.0 sole, unchanged. The coin-flip against `learn-project` that OP-05 opened with is exactly as fragile today | read `references/design-prototype-review-pages.md:155-203`; re-run the source finding's own matcher: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import tokens,rank_skills,skill_files,frontmatter_description,read;docs={s:tokens(frontmatter_description(read(p))) for s,p in skill_files().items()};briefs={'EN':'download the prototype comments, review them and turn it into a goal loop','PL_no_diac':'dobra sciagnij komentarze przejrzyj i zrob z tego petle goal','PL_diac':'dobra ściągnij komentarze przejrzyj i zrób z tego pętlę goal','bare_PL':'ściągnij komentarze z prototypu'};[print(k,rank_skills(v,docs)[:4]) for k,v in briefs.items()]"` |

This table is **not** parsed by the lossless checker and mints no identity: a row here with no
matching `EFF-nn` row below is lost work. `OP-01` and `OP-02` classify `achieved` and carry no row
below by design — only `OP-05` (class A) does.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260806-1400.md#OP-03` | still open — its card `IMPL-3` verified `partial` | `python3 references/finding_guard.py open --root .` → `verification open \| docs/audits/operator-findings-20260806-1400.md#OP-03 \| …verify-report-20260806-1948.md:partial` |
| `docs/audits/operator-findings-20260806-1400.md#OP-04` | still open — its card `IMPL-6` verified `partial` | `python3 references/finding_guard.py open --root .` → `verification open \| docs/audits/operator-findings-20260806-1400.md#OP-04 \| …verify-report-20260806-1948.md:partial` |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | A | ⚠️ med. | `docs/audits/operator-findings-20260806-1400.md#OP-05` | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-7` | `IMPL-7` met every DoD bullet and is `verified`: the comment-to-release route is now named as one continuous 7-step passage, and the boundary travels with it. But OP-05's expected effect was a compound observable, and its second half — "where the operator's plain-language ask for it actually routes" — is the half that named the operator's actual exposure ("routed at the wrong skill before anything stops him"). Re-measured now with the source finding's own matcher, the routing numbers are identical to emission to four decimal places: the EN goal-loop brief still routes to `impl-guide` (2.4588 vs `design-prototype` 1.6880), and the Polish-no-diacritics brief still ties `design-prototype` against `learn-project` at exactly 1.000/1.000 — the coin-flip against a skill from another domain that OP-05 opened with is untouched. `IMPL-7`'s own edge cases explicitly excluded this half ("Do not reword `design-prototype`'s description… This card must not cite [the routing weakness] as justification for building a model-in-the-loop golden set"), and no `## Finding decisions` row records an operator rejection of it — the half is simply unaddressed, not closed by decision | Either add an operator-confirmed `## Finding decisions` row naming why the coin-flip is tolerable as it stands, or add the early signal OP-05 asked for — a named `allowances` entry (per `CLAUDE.md`'s own guidance: "a named `allowances` entry, never a threshold change") that keeps the goal-loop clause from beating `design-prototype` or tying `learn-project` — then re-run this same matcher to confirm the numbers actually moved |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01` | the routing matcher's scores for the four OP-05 briefs against the installed skill descriptions | `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import tokens,rank_skills,skill_files,frontmatter_description,read;docs={s:tokens(frontmatter_description(read(p))) for s,p in skill_files().items()};briefs={'EN':'download the prototype comments, review them and turn it into a goal loop','PL_no_diac':'dobra sciagnij komentarze przejrzyj i zrob z tego petle goal','PL_diac':'dobra ściągnij komentarze przejrzyj i zrób z tego pętlę goal','bare_PL':'ściągnij komentarze z prototypu'};[print(k,rank_skills(v,docs)[:4]) for k,v in briefs.items()]"` | EN → `impl-guide` 2.4588235294117646, `design-prototype` 1.6879901960784314; PL no diacritics → `design-prototype` 1.0 ties `learn-project` 1.0; PL diacritics → `design-prototype` 2.0, `review-cycle` 1.3333333333333333, `learn-project` 1.0; bare PL → `design-prototype` 2.0 sole claimant |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`. (Not applicable here — `OP-05`'s expected effect was admissible;
this row records what re-reading it now produced.)

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md`

## Handoff
- Source: `docs/audits/operator-findings-20260806-1400.md`, `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `d73d5b6` — measured against the tree at that commit: `node --test --test-reporter=tap test/review-pages/template-contract.test.js` 11/11 pass; `node --test --test-reporter=tap test/review-pages/usecase-capture.test.js` 9/9 pass; routing matcher re-run via the `python3 -c "…"` one-liner above, output recorded verbatim in `## Measurements`
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md`
