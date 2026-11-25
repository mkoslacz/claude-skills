# Pragmatic Review — v105

## Review moment
- **Date:** 2026-11-25 13:15:22
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 205b3b5bf80c6bc419ffa914cba5513a1fa266a5 — release: 16.12.26 — staged target-IV replan admission, delegating Codex writers, and a cheaper delegated pipeline
- **Scope:** one consumer question, taken under the standing G-162 route.
  - **The question.** The operator asked in the Flutter NOP session, verbatim: "dlaczego review nie zlapal nigdy tego ze widoki maja po kilka tysiecy linii i maja zahardcodowane fonty i paddingi itp?"
  - **Consumer repository.** The `nop-figma-parity-20261102` worktree of the szallas apps repository at `10dbb71a`. It was read only, through `git show`, `git grep`, `git log` and `git ls-tree`.
  - **Toolkit text read:**
    - `extended-code-review/SKILL.md` (PREPARATION, execution strategy, convention-fit line);
    - `references/review-areas.md` (cluster split, source routing, areas 1, 3, 9 and 16);
    - `references/convention-fit.md`;
    - `latest-changes-review/SKILL.md` (area selection table);
    - `impl-guide/SKILL.md`, `impl-verify/SKILL.md` 2f and `review-cycle/SKILL.md`, searched for size and staleness rules;
    - `references/inline-repair.md`;
    - `tools/review_evidence.py` `measure`.
  - **Consumer artifacts read:**
    - `docs/audits/code-review-report-v3.md` and its commit `0f3b7667`;
    - `docs/audits/merged-review-v2.md`;
    - `docs/audits/operator-decisions-20261122-0804-review-fixes-landed.md`;
    - `docs/conventions.md` at `e270fa67`;
    - the size caps in `docs/impl-guides/merged-review-v1-impl-guide-20261116-1030.md` and `…-nop-listing-widgets-impl-guide-20261109-2330.md`;
    - the `**Convention fit:**` lines of the 2026-11-24 navigation verification.
  - **Where readings ran:** fresh `git clone --shared` clones under `…/c30-next-20261116/v105/`.
    - `clone` holds `fix.patch`.
    - `head` is clean at the reviewed commit.
    - Per-file line counts are in `consumer-readings/loc-e270fa67.txt` and `consumer-readings/loc-10dbb71a.txt`.
  - **Earlier work searched:**
    - `CHANGELOG.md` 16.12.14 and 16.12.19;
    - `docs/audits/operator-findings-20261115-1059-convention-fit.md` and `…-20261118-1704-convention-fit-in-reviews.md`;
    - pragmatic review v93;
    - `git grep` over `docs/audits` and `docs/impl-guides` for "area 16", "1000 LOC", "magic number", "inline literal", "design token" and "hardcoded padding".
    - No earlier report treats file size as a finding or an unnamed UI literal as a convention miss.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.26

## Summary

The review did not miss the big screens because of sampling, and not because the `build()` convention overrode anything. It missed them because it did not review them. `code-review-report-v3` audited `e270fa67`, a 2026-09-03 commit on `app/mobile-production-needs-20260817`. It was then cherry-picked onto the parity line as `0f3b7667`, 1,447 commits later. Between those two commits `app/lib/screens` and `app/lib/widgets` changed by +51,527/−5,228 lines.

At `0f3b7667`, the commit that recorded the report, `home_screen.dart` already had 3,446 lines, and 29 sources were over 1,000 LOC. At the audited commit it had 1,923 lines. Since `0f3b7667`, `home_screen`, `filter_screen` and `listing_screen` have not changed at all, so the consumer's "growth since v3" is the unreviewed range itself.

Two text gaps would have hidden the same problems even on the right tree.
- **Area 16.** v3's own area-16 detail reports the exact sweep, "54 `lib` files exceed 500 LOC and 15 exceed 1 000" (reproduced here at `e270fa67`, with `home_screen.dart` first in that list). The skill text then lets that red flag stay a sentence instead of becoming a finding.
- **Convention fit.** It was in force (16.12.19, three days before v3) and it did run ("Misses: … the naming convention"). Its unit list, "every type, constant, enum case, helper, service and module", leaves out an unnamed `EdgeInsets.all(16)`. At `e270fa67`, 132 of 235 numeric `EdgeInsets` lines used only `AppSpacing` step values.

All three fixes are text and need no new machinery. They add 393 B in total, with 0 B on `review-areas.md`. Each fits `references/inline-repair.md`'s bound.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 7 | ⚠️ med. | `extended-code-review/SKILL.md` `## PREPARATION` item 3 ("Collect audit metadata"); `tools/review_evidence.py` `measure`, which accepts any `--head` | **A code review that audited another tree reads as the current review.** v3's Audit Metadata says `e270fa676c4f…` on `app/mobile-production-needs-20260817`. Its commit `0f3b7667` sits on `claude/nop-figma-parity-20261102`, and `git rev-list --count e270fa67..0f3b7667` reads `1447`. Over that range `git diff --shortstat e270fa67 0f3b7667 -- app/lib/screens app/lib/widgets` reads +51,527/−5,228 across 175 files. `home_screen.dart`, `filter_screen.dart` and `listing_screen.dart` went from 1,923/1,430/922 lines to 3,446/2,580/2,256. Neither `app/lib/theme/ds/ds_tokens.g.dart` (added `b4592949`, 2026-11-02) nor any of that UI code was read. `merged-review-v2.md` wrote "Drift: every reading was taken at `e270fa67`" and deferred it as "a planning question". The guide then re-ran only the selected rows' readings (`operator-decisions-20261122-0804-review-fixes-landed.md`). No artifact says the range is unreviewed. The last code review whose audited commit is on this line's own history is v2, at `1d27a182` (2026-07-28). | Nothing. No reader binds a code review's audited commit to the head that receives it: `grep -c -E` over `tools/review_evidence.py` for `HEAD`, `is-ancestor`, `merge-base` and `rev-list` reads `0`, and the staged gate validates the `review-evidence-v1` record only against its own `--head`. | None found. `git log -S"Unreviewed range"` returns 0 commits; also searched `CLAUDE.md`, and `references/review-lifecycle.md` and `references/report-draft-preflight.md` for "audited commit", "stale checkout" and "behind HEAD". | **An addition, priced:** +184 B on `extended-code-review/SKILL.md` (14,107 → 14,291 B). That skill is not the `review` family maximum (115,670 B against `redo-code-review`'s 193,298 B), so no context figure moves. The fix is one sentence under item 3: "Audit the head of the branch that receives this report; committed onto another head, the report records `git diff --shortstat <audited commit> <that head>` as **Unreviewed range**." `redo-code-review` is the family maximum and is left byte-neutral (open question 1). |
| CR-02 | 7 | ⚠️ med. | `references/review-areas.md` `### 16. File Size & Bloat`, first three bullets | **A measured size red flag stays prose.** The bullet "Files >500 LOC (excl. tests): assess split. >1000 LOC: red flag" names a flag but never says it becomes a finding. v3's area-16 detail measured it exactly: "54 `lib` files exceed 500 LOC and 15 exceed 1 000 (generated l10n excluded)". It then rated the area ⚠️, named one of the 15 (`app_state.dart`, "known and tracked"), and raised a size row only where duplication carried it (CR-10, the 1,031-line SPA adapter). The same sweep at `e270fa67` (`consumer-readings/loc-e270fa67.txt`) reads 54 and 15, with `home_screen.dart` (1,923) first. No `CR-nn` row means no expected effect and no card, so nothing downstream ever saw the list. Area 9's "`build()` length is probe-enforced" shows the convention bounding functions, not files. No sentence of v3 cites it as an exemption, so the consumer's convention-override hypothesis is not what this text shows. | Nothing. The pinned literals of `AREA_16_ABSOLUTE_LITERALS` (`>500 LOC`, `>1000 LOC`, `>50 lines`, `20+ exports`) stay. `tests.test_tests_review_contract` passes with the fix (`test.log` Run 3). | None found for the "red flag" wording. `git log -S"red flag" -- references/review-areas.md` returns only `b15a78ea` (2026-03-30), the shared-checklist extraction. | **Tightening, byte-neutral:** 154 B for 154 B over three lines, so `review-areas.md` stays at 17,894 B and the `review` family maximum does not move (`ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` passes, Run 3). The new first bullet is "`wc -l` each source (no tests/generated): >500 LOC assess split; put all >1000 LOC in one finding". The two bullets after it lose only their filler words: "God classes (20+ exports)" and "Functions >50 lines: split". |
| CR-03 | 6 | ⚠️ med. | `references/convention-fit.md` `## Checks`, the unit sentence; `## Measured cases` | **Convention fit cannot see an unnamed UI literal.** Its unit is "every type, constant, enum case, helper, service and module in the subject". An inline `EdgeInsets.all(16)` or `fontSize: 14` is none of those, so check 2 ("No existing enum, constant, helper or service already holds the value") never runs on it. Values at `e270fa67`: `lib/theme/app_spacing.dart` held the steps 2/4/8/12/16/24, and 132 of 235 numeric `EdgeInsets` lines in `lib/screens` and `lib/widgets` used only those steps. There were also 13 `fontSize: <number>` and 11 `TextStyle(` lines, against `docs/conventions.md`'s "`AppColors`/`AppText` instead of inline colors/styles" and "an inline pixel gap on a screen being reworked → an `AppSpacing` step". At `10dbb71a`, where `AppSpacing` maps to `DsSpacing`, the same readings are 239 of 459 lines, 27 and 23. The same unit governs `impl-verify` 2f: the 2026-11-24 navigation verification's cards read `**Convention fit:** ✅` and judged named idioms only. | Nothing. No test reads `convention-fit.md` (`grep -rln convention-fit tests/*.py` lists only `test_lifecycle_gate_dispatch.py`, `test_goal_loop_contract.py`, `test_skill_behaviour.py` and `test_tests_review_contract.py`, none reading its Checks). The file is cited conditionally, so it sits on no mandatory path. | 16.12.19 (`operator-findings-20261118-1704-convention-fit-in-reviews.md`) and 16.12.14 (`…-20261115-1059-convention-fit.md`) measured restated enum values, rebuilt framework components and role suffixes. None measured an unnamed literal. | **Tightening, +209 B** on a conditional reference (3,682 → 3,891 B). The unit sentence gains "and every inline literal (a spacing, size, font size or colour) whose value a token or constant holds". `## Measured cases` gains the row "Inline UI literal: `EdgeInsets.all(16)` on a Flutter screen; the `AppSpacing.lg` step, `16`; IV-nn". |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v105.md#CR-01` | whether `extended-code-review/SKILL.md` names the **Unreviewed range** metadata | From the repository root run `python3 -c "t=open('extended-code-review/SKILL.md').read();print('**Unreviewed range**' in t)"` — proxy: substring presence of the bold label; negative control: the same reading over `redo-code-review/SKILL.md` → `False` | `False` at `205b3b5b` (`test.log` Run 4, clean clone); `True` with `fix.patch` |
| `docs/audits/pragmatic-review-report-v105.md#CR-02` | whether area 16 asks for a `wc -l` sweep with every source over 1,000 LOC in one finding | From the repository root run `python3 -c "t=open('references/review-areas.md').read();s=t[t.index('### 16. '):t.index('### 17. ')];print('wc -l' in s and 'in one finding' in s)"` — proxy: two substrings inside the area-16 section; negative control: the same reading over the area-15 section (`### 15. ` to `### 16. `) → `False` | `False` at `205b3b5b` (Run 4); `True` with `fix.patch` |
| `docs/audits/pragmatic-review-report-v105.md#CR-03` | whether convention fit's `## Checks` unit covers inline literals | From the repository root run `python3 -c "t=open('references/convention-fit.md').read();s=t[t.index('## Checks'):t.index('## Recording')];print('inline literal' in s)"` — proxy: substring inside the Checks section; negative control: the same reading over the `## Recording` section → `False` | `False` at `205b3b5b` (Run 4); `True` with `fix.patch` |

## Questions answered

1. **Mechanism of miss 1, measured.** It is a stale audited tree first, then two text gaps.
   - **Not sampling.** v3 routed all 727 tracked sources (C1 672, C2 359, C3 325, C4 570) and ran the size sweep over every `lib` file. Its "54 / 15" reproduces exactly at `e270fa67` with `git ls-tree -r --name-only e270fa67 -- app/lib` minus `.g.dart` and `l10n/`.
   - **Not a whole-tree sweep missing.** The sweep ran. The skill only fails to say what a red flag becomes (CR-02).
   - **Not the convention override, as recorded.** v3 never cites `build() ≤ 80` as a reason to keep a file. The probe bounds functions, which leaves file size as the only size signal, and area 16 let that signal stay prose.
   - **The tree.** v3 reviewed a commit 1,447 commits behind the line it landed on (CR-01). Almost all of the screen growth the operator sees was outside the audited tree.
   - **UI literals.** Area 1 has "magic numbers extracted to constants", and convention fit was in force: 16.12.19, 2026-11-19; v3 ran 2026-11-21 on 16.12.25 and lists "the naming convention" among its convention misses. Its unit excludes unnamed literals (CR-03), and C1's area-1 detail names no literal at all.
2. **Miss 2: the relative caps came from the planner, and they stopped the growth.**
   - **Who prescribes them.** `impl-guide/SKILL.md` has no size rule (`grep -c -E '\bLOC\b|line cap|>1000|file size' impl-guide/SKILL.md` reads `0`). The "No-growth caps" were the consumer planner's own, first in `…-nop-listing-widgets-impl-guide-20261109-2330.md` ("`filter_screen.dart` stays at or under 2591 lines") and then in `merged-review-v1-impl-guide-20261116-1030.md`.
   - **When the growth happened.** The three screens gained +590/−56 lines up to 2026-10-28 and +4,278/−806 up to 2026-11-16. After that they gained +1/−1 up to `0f3b7667`, and nothing since.
   - **What the caps did.** They froze growth but accept the baseline as it is. The baseline debt is a review's job, and CR-01 plus CR-02 put it there.
   - **Staleness.** No skill text surfaces review staleness: `review-cycle`'s only re-review is `full`'s closing `/redo-code-review`. The consumer's two suggestions are priced under "Additive recommendations".
3. **What the consumer should do now.**
   - **What to run.** Run a fresh `/extended-code-review` in the `nop-figma-parity-20261102` worktree at its head, not in `szallasappsource`, after CR-01..CR-03 land (each is an inline repair). Confirm that its Audit Metadata `Commit` equals that worktree's `git rev-parse HEAD`.
   - **Why a full review.** All 24 areas are warranted: the line has 1,560 commits since its audited commit (`git rev-list --count e270fa67..10dbb71a`) and no code review of its own since v2.
   - **The cheaper alternative.** If cost rules the full review out, run `/extended-code-review 1,3,9,16`. That is four areas, so it runs sequentially. Ask that the run apply `references/convention-fit.md` to the whole tree, because that line is attached to C1's parallel brief.
   - **What not to run.** `/latest-changes-review` over the growth range is the wrong tool. Its table selects area 16 only for "Any new file", and `home_screen`, `filter_screen` and `listing_screen` are not new.
   - **Expected size.** At `10dbb71a`, 28 sources are over 1,000 LOC under this exclusion (`consumer-readings/loc-10dbb71a.txt`). The consumer counted 29, and 29 is the reading at `0f3b7667`. There are also 459 numeric `EdgeInsets` lines, 239 of them on an `AppSpacing`/`DsSpacing` step.

## Open operator questions

1. **Should `redo-code-review` carry CR-01's sentence too?** It is the `review` family maximum (193,298 B), so +184 B there moves the recorded maximum and owes one two-pass context re-record commit. `redo-code-review` audits the current tree against a previous report, so the stale-tree case is rarer there. Recommendation: not now.
2. **Should `review-cycle`'s terminator print the last code review's audited commit and the source shortstat since then (about +150 B)?**
   - **Room.** `review-cycle/SKILL.md` is 47,724 B against the 48,000 B target, so it fits with 126 B to spare.
   - **For.** It is the one place every delivery and direct-change cycle passes.
   - **Against.** With CR-01, a review committed onto the line already states its unreviewed range. The quantity that went stale here was a review that never covered the line, not elapsed cycles.
   - **Route.** This review cannot propose it. An `operator-brief` could.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| the consumer's relative "no-growth caps" | one DoD line per card | they held `home_screen.dart` at 3,433 → 3,446 lines from 2026-11-16 on, and the three screens are unchanged since `0f3b7667` | `git diff --shortstat 0f3b7667 10dbb71a -- app/lib/screens/{home,filter,listing}_screen.dart` is empty; `merged-review-v1-impl-guide-20261116-1030.md` "No-growth caps" |
| area 16's four absolute thresholds | 4 literals | pinned by `AREA_16_ABSOLUTE_LITERALS` so that the comment-density lens never borrows them, and CR-02 keeps each one | `tests/test_tests_review_contract.py` `test_area_16s_own_literals_are_untouched`; `test.log` Run 2b reddened on a first draft that dropped `>1000 LOC` |
| the consumer convention "an inline pixel gap on a screen being reworked → an `AppSpacing` step" | scopes migration to reworked screens | CR-03 makes a literal a miss only where a token holds its value; the repository's own scoping still decides mass migration, which area 1's repository-language rule already refuses as a backlog | `docs/conventions.md` § Shared building blocks at `e270fa67` |

## Additive recommendations found and dropped

- **An `impl-guide` card rule refusing a relative cap on a file over 1,000 LOC without an operator gate.** Dropped. `impl-guide/SKILL.md` is 47,889 B, which leaves 111 B under the 48,000 B target. The measured caps froze growth rather than causing it, and with CR-02 the baseline becomes an ordinary review finding that plans its own split.
- **`review-cycle` suggesting a scoped re-review after N UI cycles.** This is an addition. It is open question 2, in the narrower form that reports the stale range rather than counting cycles.
- **`latest-changes-review` selecting area 16 for a file the diff grows past 500 LOC.** Dropped as unmeasured: no `/latest-changes-review` run missed a file here. It is named in the consumer answer as the reason that tool is the wrong one now.
- **A gate that refuses a code review whose audited commit is not the receiving head.** Dropped. It would refuse deliberate reviews of another branch, and CR-01's metadata line states the range without refusing it.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `205b3b5bf80c6bc419ffa914cba5513a1fa266a5`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v105.md`
