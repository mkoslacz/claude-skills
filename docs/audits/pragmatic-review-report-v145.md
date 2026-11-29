# Pragmatic Review — v145

## Review moment
- **Date:** 2026-11-29 18:29:40
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached clone)
- **Commit:** 196a924a7935395e703d1789b049f85c01c2f876 — release: 16.12.48 — findings, cards and verification carry a finding class
- **Scope:** every reader of a `discharged` decision row and its `Convergence evidence` cell: the parser and graph check in `references/finding_guard.py`, the discharged-card closure in `references/review-cycle-phase-contract.py`, its producer in `tools/round_close.py`, and the rule text in `references/review-lifecycle.md`, `references/committed-artifact-repair.md` and `CLAUDE.md`.
  - **Subject (consumer data, not read from the consumer repository).** In the consumer session `szallas-cr-v5-cycle` (toolkit 16.12.47), finding CR-06 is planned by 12 cards and 10 of them are `verified`. One operator decision (their D2-C: the 1015-line config file is not split) forecloses the other two. `IMPL-24` is `failed`: the split was its substance, and every other DoD item is met. `IMPL-29` is `partial`: only its empty-list readings are open, and D2-C forecloses those too. The cycle is at stall window 1 of 2 and has no legal closure. The operator accepted a row shape in their register (D-40): one `discharged` row on CR-06 whose Convergence evidence names `IMPL-18` (verified), `IMPL-24` (failed) and `IMPL-29` (partial).
  - **Toolkit text read:**
    - `references/finding_guard.py`: `_parse_decisions` (the count check at line 2117), `_discharge_errors` (2800), `_one_card_discharge` (2862), the `analyze` dispatch (3466) and `TERMINAL_OUTCOMES`.
    - `references/review-cycle-phase-contract.py`: `DischargedCardClosure` (1289), `_check_card_closures` (5405), `_dirty_target_cards`, `_cards_settled` and `observe_iteration`'s `card_closures`.
    - `tools/round_close.py`: `_decisions_by_identity`, `_sole_card_discharges` (4707), `_card_closures` (5054) and `resume_machine` (6720).
    - `references/review-lifecycle.md` lines 287–306, `references/committed-artifact-repair.md` §2, `CLAUDE.md` `## Lifecycle`, `references/finding-class.md` and `references/inline-repair.md`.
    - Every other `discharg` hit in `references`, `tools` and the skills (`git grep -n -i 'discharg' -- references tools '*/SKILL.md'`). The hits in `goal-loop.md`, `guardian-mode.md`, `continuous-mode.md`, `impl-verify/SKILL.md` and `review-cycle/SKILL.md` name the word only. `outcome-review` reads no discharge cell. `round_close.py terminal` reads closures only through the machine's `_cards_settled`.
  - **Predecessors read:** `9fc4a38b` (2026-08-04) introduced the two-ref row. `10c84a30` (2026-09-06, IMPL-13) added the one-ref sole-planning-card form. `ceb356f2` (2026-10-23, IMPL-1 of `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`) added the discharged-card closure. That guide's step 1 scopes it to a row naming "this card as the sole planning card", because the measured case was a sole card.
  - **Where readings ran.** A `git clone --shared` checkout under `…/c30-next-20261116/v145/clone`, detached at the reviewed commit, plus a clean worktree of it at the same commit (`…/v145/base`) for the base readings. Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` in the session scratchpad. Python 3.14.10, Git 2.54.0. Every fixture is synthetic and built in its own temporary directory. No consumer repository was read, and no `claude` or `codex` was started.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.48

## Summary

**One finding's planned work can be foreclosed on several cards by one decision, and three readers cap the residue at one card.**
- A `discharged` row asserts two things: the finding's planned work landed through a `verified` card, and the rest cannot converge. The guard re-derives both from the graph. But the parser stops a row at two card refs (`1 <= len(set(cited)) <= 2`), so the row can name only one residue card.
- The phase oracle releases only a `partial` card (`is not CardOutcome.PARTIAL`). `round_close` builds a closure only from a one-ref row (`if len(cited) == 1:`). So even an admissible two-ref row closes the finding in the guard but leaves its residue card dirty in `resume` (R1: `resume 2-card partial residue: … phase=verify dirty dirty=['IMPL-2']`). The cycle then keeps selecting a card whose own row says it cannot converge.
- The two-ref cap rested on one recorded reason: "three refs leave the two roles ambiguous". The roles are not ambiguous. The graph re-derives them: exactly one named card is `verified`, and every other named card ran and stopped short. With that re-derivation, the cap guards nothing.

**One finding, one root cause, one patch.**
- **CR-01 (⚠️ med.).** The `discharged` readers assume at most one residue card, and only a `partial` one. The sweep finds 12 sites in 6 files.
- The repair:
  - lifts the cap;
  - re-derives each residue card as `partial` or `failed`;
  - lets the phase oracle release `failed` as well as `partial`;
  - closes every residue card of an admitted row in `resume`;
  - rewrites the rule text, keeping `review-lifecycle.md` byte-neutral (45,924 B, 641 lines).
- The 3-card and 12-card shapes are refused at the reviewed commit and admitted with the patch. `resume` then releases both residue cards: `phase=verify clean dirty=[] spent_rounds=1` (R1, R2). A row with an unverified card it does not name is still refused. A sole `failed` card is still refused.

**Lens note.** The subtraction is the count cap and the two single-card narrowings. Lifting the cap without reading the roles from the graph would widen the escape hatch. So the patch also checks each named residue card's outcome. That check replaces the cap's justification; it is not new scope. One effect narrows: a two-ref row whose residue card is `blocked` or only `not checked` is admitted at the reviewed commit and refused with the patch (R3). Every committed row in this repository stays admitted (R4). The consumers' rows were not read; see `## Open operator questions`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ⚠️ med. | Three readers of one `discharged` row, each written for the single-card shape it was measured on. `references/finding_guard.py` `_parse_decisions`: `if not 1 <= len(set(cited)) <= 2:` (line 2117), with its message (2119) and docstring (2043); `_discharge_errors`'s "of the two are verified" (2846); `_one_card_discharge`'s "it wants two refs" (2877). `references/review-cycle-phase-contract.py` `_check_card_closures`: `is not CardOutcome.PARTIAL` (5422), and the `DischargedCardClosure` docstring (1291). `tools/round_close.py` `_sole_card_discharges`: `if len(cited) == 1:` (4720), and its docstring "closes no card" (4712). Rule text: `references/review-lifecycle.md:296`, `references/committed-artifact-repair.md:61`, `CLAUDE.md:43` | **A consumer cycle with no legal closure, one stall window from BLOCKED.** The measured shape: 12 cards plan one finding, 10 `verified`, and one decision forecloses one `failed` and one `partial` card. Each of the 3 admissible-looking rows is refused (R1). (18, 24, 29) gives `row needs two exact card refs … row names 3`. (18, 24) gives `IMPL-29 is neither verified nor the named card that cannot converge`. (18, 29) gives the same refusal for `IMPL-24`. `resume` refuses (18, 24, 29) with `round close blocked: observe/open: exit 1` (R1). Every route left is worse. Re-verifying `IMPL-24` as `partial` misstates its outcome. A retroactive replan card for foreclosed work can never verify. A `rejected` override is forbidden by the planned-work rule. The second instance of the class costs the same even at N=2: a two-ref row closes the finding, but `resume` keeps its residue card dirty and in `repair_selection` (R1: `resume 2-card partial residue … phase=verify dirty dirty=['IMPL-2']`, and likewise for a `failed` residue), so the cycle repairs a card its own row says cannot converge. Maintenance: three readers state the shape separately and drifted apart. Class: every reader of a `discharged` row admits one `verified` planning card beside every non-converging planning card, not at most one `partial` residue; sweep: `git grep -n -e 'len(set(cited)) <= 2' -e 'if len(cited) == 1:' -e 'is not CardOutcome.PARTIAL$' -e 'two card refs' -e 'two exact card refs' -e 'of the two are verified' -e 'as the sole planning card, in decision' -e 'and closes no card' -e 'it wants two refs' -- CLAUDE.md references tools`; instances: 12 | **Nothing a test, a committed row or a reader relies on.** With the patch: `tests.test_finding_guard_2` 193/193, `tests.test_resume_closures` 35/35 (T1, T2). `tests.test_review_cycle_phase_contract`, `tests.test_finding_guard`, `tests.test_project_context_contract`, `tests.test_version_consistency` and `ProseAssertionSubjectTests` pass 520/520 (T5); `tests.test_skill_behaviour` passes 293/293 (T6). All five committed `discharged` rows in this repository stay admitted, and the whole-repository analysis has 0 errors under both readers (R4). Two of those rows are two-ref, and both residues are `partial`. The guarantees that stay: exactly one named card is `verified` (the "0 of the 2" and "2 of the 2" refusals); every planning card the row does not name is `verified`; the sole-card form stays `partial`-only. The guarantee that changes: a two-ref residue that is `blocked` or only `not checked`, admitted today, is refused (R3) | **For the two-ref cap: one stated reason, which no longer holds.** The base docstring of `test_a_discharge_naming_three_cards_is_refused` says three refs "name neither the pair nor a sole card, so no graph reading could resolve which two of them carry the roles". The graph does resolve them: one `verified`, the rest re-derived as having stopped short (R2). **For the partial-only, one-ref closure:** IMPL-1 of the 2026-10-23 guide, step 1, scoped the closure to "the sole planning card" because the measured case (OP-17 there) was a sole card. No failure is recorded against residue beside a `verified` card. **For keeping `failed` out of a multi-card row:** the sole-card rule calls `failed` ordinary open work, because nothing else proves landed work. Beside a `verified` card, the landed work is proven, and a `failed` card whose substance a decision forecloses is the measured case. Searched: `git log -S'1 <= len(set(cited)) <= 2'`, `git log -S'is not CardOutcome.PARTIAL'`, `git log -S'_sole_card_discharges'`, and `git grep -n -i 'discharg'` over `references`, `tools` and the skills | **Subtract the single-card assumption from all three readers in one change** (`fix-CR-01.patch`, numstat +337 −91 over 8 files: +93 −66 in non-test files, +244 −25 in the two test modules). (1) The parser keeps only `if not cited:`. (2) `_discharge_errors` takes the outcome union and requires each named non-`verified` card to carry outcomes within `RESIDUE_OUTCOMES = {partial, failed}`, beside the existing one-`verified` and every-unnamed-card-`verified` rules. The one-ref call still goes to `_one_card_discharge`, unchanged. (3) `_check_card_closures` admits `DISCHARGEABLE_OUTCOMES = {FAILED, PARTIAL}`. (4) `_sole_card_discharges` becomes `_discharged_cards`: every non-`verified` card of an admitted row, still released only when every Source of the card is discharged on it and the O(n) omits them. (5) The rule text is rewritten: `review-lifecycle.md` byte-neutral at 45,924 B and 641 lines, `committed-artifact-repair.md` one line, `CLAUDE.md` two lines. Pins listed in `## Questions answered` (d). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file" (P2). Full route: `/impl-guide` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v145.md#CR-01` | sites where a `discharged` reader caps the residue at one card or admits only a `partial` one | From the repository root run `git grep -n -e 'len(set(cited)) <= 2' -e 'if len(cited) == 1:' -e 'is not CardOutcome.PARTIAL$' -e 'two card refs' -e 'two exact card refs' -e 'of the two are verified' -e 'as the sole planning card, in decision' -e 'and closes no card' -e 'it wants two refs' -- CLAUDE.md references tools` and count its lines. proxy: the literal single-card guard expressions and their rule-text phrasings, matched as substrings; negative control: the same tree with `fix-CR-01.patch` applied → 0 lines, exit 1 (R0b) | 12 instances: `CLAUDE.md:43`, `references/committed-artifact-repair.md:61`, `references/finding_guard.py:2043`, `references/finding_guard.py:2117`, `references/finding_guard.py:2119`, `references/finding_guard.py:2846`, `references/finding_guard.py:2877`, `references/review-cycle-phase-contract.py:1291`, `references/review-cycle-phase-contract.py:5422`, `references/review-lifecycle.md:296`, `tools/round_close.py:4712`, `tools/round_close.py:4720`; target: 0 |

## Questions answered

1. **(a) The class, not N=2.**
   - **Invariant.** A finding whose planned work landed through at least one `verified` card, while at least one other planning card cannot converge, has one legal closure. It is a `discharged` row naming exactly one `verified` planning card plus every non-converging planning card, each re-derived as `partial` or `failed`. Every other planning card must be `verified`. The sole-planning-card one-ref case stays `partial`-only, because no other card proves the work landed.
   - **Every reader** (`git grep -n -i 'discharg' -- references tools tests`):

     | Reader | At `196a924a` | With the patch |
     |---|---|---|
     | `_parse_decisions`, six-cell table contract | sixth cell required; 1–2 card refs | sixth cell required; ≥1 card ref. The roles are decided in `analyze` |
     | `_discharge_errors` (≥2 refs) | one `verified`, every unnamed card `verified`; the residue outcome is not read | the same, plus each named non-`verified` card carries outcomes within {`partial`, `failed`} |
     | `_one_card_discharge` (1 ref) | sole planning card, `partial` only | unchanged (docstring only) |
     | `_check_card_closures` (phase oracle) | releases a `partial` card | releases a `partial` or `failed` card, once; keeps its outcome; refunds no round |
     | `round_close._card_closures` producer | one-ref rows only | every non-`verified` card of an admitted row |
     | `_decisions_by_identity`, `outcome-review`, `terminal` | read the word or the machine, not the cell | unchanged |
     | `review-lifecycle.md`, `committed-artifact-repair.md`, `CLAUDE.md` | "two exact card refs" / "exactly two card refs" | "every planning card that cannot converge" / "card refs" |

   - **Options priced:**

     | Option | Price | Keeps / breaks | Verdict |
     |---|---|---|---|
     | D0: do nothing | 0 lines. The measured cycle reaches stall window 2 and BLOCKED, and CR-06 stays open in every later cycle. Each cycle replans foreclosed work or needs an operator triage. Every two-ref row strands its residue card dirty in `resume` | keeps everything; leaves no legal closure | refused |
     | D1: "keep failed excluded" (lift the cap, release `partial` only) | about −30 lines against the patch | `IMPL-24` cannot be named. The only way through is a re-verification that records the foreclosed card as `partial`, which misstates its outcome, or a replan card that can never verify. The measured shape stays closed off | rejected |
     | D2: one row per residue card | 0 code lines | each row is checked alone, and each leaves the other card unverified and unnamed, so both are refused (R1: (18, 24) and (18, 29)) | rejected |
     | D3: let `rejected` override planned work | small | it breaks the no-override rule that `discharged` exists to except narrowly | rejected |
     | **D4 (CR-01): roles from the graph, every residue card named, `partial` or `failed`** | +93 −66 non-test lines, +244 −25 test lines | admits the measured shape and the N=2 sibling; keeps one-`verified`, every-unnamed-card-`verified` and the sole-card `partial` rule; refuses a `blocked` or `not checked` residue | proposed |

2. **(b) Synthetic reproduction** (`test.log` R1 at the base, R2 patched; script `scripts/repro.py`). Guard half: one review, one guide whose N cards each cite CR-06, one verification and one decision report, in a temporary directory. Resume half: the same shape as a committed Goal-package history (`tests.test_resume_closures.Cycle`), with O(1) listing the finding, then the decision commit, then O(2) omitting it, driven through `round_close.py resume`. Literal lines, with the guide prefix trimmed by the script:

   | Case | At `196a924a` (R1) | With the patch (R2) |
   |---|---|---|
   | guard, 3-card (1 v, 2 f, 3 p), cites 1,2,3 | `open=True errors=2` … `row needs two exact card refs in convergence evidence — the verified card and the card that cannot converge — or one, for a finding a single card plans; row names 3` | `open=False errors=0` |
   | guard, 12-card, cites 18,24,29 | `open=True errors=2` … `row names 3` | `open=False errors=0` |
   | guard, 12-card, cites 18,24 | "IMPL-29 is neither verified nor the named card that cannot converge" | the same refusal |
   | guard, 12-card with 29 `blocked`, cites 18,24,29 | `row names 3` | "IMPL-29 is blocked, not partial or failed, so it is not a card that ran and stopped short" |
   | guard, sole card `failed` | "the sole planning card IMPL-1 is failed, not partial" | the same refusal |
   | resume, 3-card | `REFUSED round close blocked: observe/open: exit 1: ERROR: … row names 3` | `phase=verify clean dirty=[] spent_rounds=1` |
   | resume, 12-card | `REFUSED round close blocked: observe/open: exit 1` | `phase=verify clean dirty=[] spent_rounds=1` |
   | resume, 2-card `partial` residue | `phase=verify dirty dirty=['IMPL-2'] spent_rounds=1` | `phase=verify clean dirty=[] spent_rounds=1` |
   | resume, 2-card `failed` residue | `phase=verify dirty dirty=['IMPL-2'] spent_rounds=1` | `phase=verify clean dirty=[] spent_rounds=1` |
   | guard, 2-card `blocked` / `not checked` residue (R3) | `open=False errors=0` (admitted) | `IMPL-2 is blocked, not …` / `IMPL-2 is not checked, not …` (refused) |

3. **(c) The smallest repair, and the mandatory-path bytes.**
   - All three code halves are needed. With only the guard patched, the resume pin fails `'phase': 'verify dirty'` (T4a). With guard and producer patched but the phase oracle at the base, it fails `a discharged-card closure closes a card recorded partial, once; got …IMPL-2` (T4b). With all three it passes (T4c).
   - `references/review-lifecycle.md` is on the mandatory paths of the `delivery`, `experience`, `memory` and `review` families. Its rewritten paragraph keeps the file at **45,924 B and 641 lines, byte-neutral** (R5). So no context figure moves, and the commit needs **no two-pass re-record**. `tests.test_skill_behaviour` passes 293/293 on the patched tree (T6).
   - `committed-artifact-repair.md` (5,362 → 5,357 B) and `CLAUDE.md` (73,920 → 73,908 B) are on no family's mandatory path (R5).
   - `CLAUDE.md`'s sentence "`discharged` needs exactly two card refs a cardless repair has none of" becomes "`discharged` needs card refs a cardless repair has none of". The point of that sentence (why `landed` exists) is unchanged.
4. **(d) Pins** (synthetic only; added or changed by `fix-CR-01.patch`):
   - Added: `tests.test_finding_guard_2.FindingGuardTestsShard2.test_a_discharge_names_every_card_one_decision_forecloses` (3-card and 12-card subtests, 0 errors, finding closed).
   - Added: `…FindingGuardTestsShard2.test_a_discharge_omitting_a_foreclosed_card_or_naming_live_work_is_refused` (an unnamed `partial` card, a named `blocked` card and a named `not checked` card are each refused, and the finding stays open).
   - Added: `tests.test_resume_closures.DischargedCardClosureContractTests.test_a_failed_and_a_partial_card_close_together_and_blocked_is_refused` (the phase oracle reaches `VERIFY_CLEAN` with the outcomes kept and spent round 1, then `OUTCOME`; a `blocked` card is refused).
   - Added: `tests.test_resume_closures.DischargedCardResumeTests.test_a_discharge_naming_every_foreclosed_card_closes_each_of_them`. End to end: the guard has 0 errors and CR-06 leaves `open`; `resume` gives `verify clean`, `dirty=[]`, `spent_rounds=1`, the outcomes stay `FAILED`/`PARTIAL`, and the pre-decision commit stays `verify dirty` on both cards. It also carries the two-card tail moved out of `test_a_discharge_naming_another_card_leaves_this_card_dirty`, whose expected value flips to `verify clean`.
   - Rewritten: `…test_a_discharge_naming_three_cards_is_refused` → `…test_a_discharge_naming_no_card_ref_is_refused`.
   - Message text only: `…test_a_discharge_without_the_cited_verified_outcome_is_refused`, `…test_a_discharge_naming_no_card_that_could_still_converge_is_refused`, `…test_a_discharged_row_without_its_sixth_cell_is_refused` and `DischargedCardClosureContractTests.test_a_closure_the_observation_or_the_card_does_not_bear_out_is_refused`.
   - Unchanged and still green: `…test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial` (a sole card that is `failed`, `blocked` or `not checked` is refused) and `…test_a_discharge_leaving_a_convergent_card_unresolved_is_refused`.
   - Control: the patch's tests against the base code give `FAILED (failures=6, errors=1)` (T3).

## Readings

- **Sweep:** R0a (12 lines at the base) and R0b (0 lines, exit 1, patched). **Reproduction:** R1 (base), R2 (patched), R3 (`blocked`/`not checked` residue). **Corpus:** R4a/R4b, five committed rows, all admitted, 0 errors under both readers. **Bytes:** R5.
- **Targeted tests** on the patched clone, each run in one process with a fresh `TMPDIR`:
  - `tests.test_finding_guard_2`: 193, `OK` (T1);
  - `tests.test_resume_closures`: 35, `OK` (T2);
  - the phase contract, guard module 1, project context, version consistency and prose-subject readers: 520, `OK` (T5);
  - `tests.test_skill_behaviour`: 293, `OK` (T6).
- **Controls:** T3 (new pins red at the base) and T4a–T4c (each code half needed).
- **Lint** on the patched clone: `ruff format --check .` ("333 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0 (L1–L3).
- **Patch application:** `git apply --check -v fix-CR-01.patch` exits 0 at `196a924a` (P1). **Inline bound:** P2.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The touched modules and their nearest readers were run.
- **The consumer repository was not read.** The subject's shape (12 cards, which cards are `failed` and `partial`, D2-C) is taken from the brief as data and rebuilt synthetically. The card numbers 13–22 for the ten `verified` cards are invented.
- **No consumer's committed `discharged` rows were checked against the narrowing.** In this repository, all five rows stay admitted (R4).
- **No version bump or CHANGELOG entry** is in the patch. Release is delivery work.

## Open operator questions

1. **A two-ref row whose residue card is `blocked` or only `not checked` is admitted today and refused with the patch** (R3). Should the narrowing apply to committed rows in consumer repositories, or only to rows naming two or more residue cards? Applying it everywhere matches the design in the brief, and every row in this repository passes. Keeping the old behaviour for two-ref rows avoids a guard error on any consumer row already committed in that shape. Nobody has measured whether such a row exists.
2. **CR-01 needs the full route** (`/impl-guide`), since the inline bound refuses it. Should it enter 16.12.49 under a G-64 admission, so the consumer cycle can close CR-06 before its second stall window?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The sole-planning-card one-ref form staying `partial`-only | one branch in `_one_card_discharge` | no `verified` card proves the work landed, so a sole `failed` card is open work | `test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial`; R1/R2 `sole card failed` |
| The rule that every unnamed planning card is `verified` | one comprehension in `_discharge_errors` | it keeps the row from becoming a general escape hatch for cards that could still converge | R2 (18, 24) and (18, 29) still refused |
| The closure binding each card to every one of its Sources and to the first O(n) that omits them | `_card_closures` filters and the first-write anchor | a card with an open second Source stays dirty (`test_a_partial_card_with_an_open_source_stays_dirty`) | T2 |

## Additive recommendations found and dropped

- **A new decision word for a foreclosed card** (for example `foreclosed`). The vocabulary clause requires a measured failure the existing word cannot express, and `discharged` expresses this once the cap is lifted.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `196a924a7935395e703d1789b049f85c01c2f876`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v145.md`
