# Pragmatic Review — v106

## Review moment
- **Date:** 2026-11-25 15:37:51
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** b49ce15190c39f608beec6b7d1e292fd73932151 — docs: reserve planned dispatch c30-rs-w1 for wave 1 of docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444.md
- **Scope:** one self-found toolkit defect, taken under the standing G-162 route.
  - **The report.** While planning 16.12.27, the planning owner reported that the guide scope-floor reader `card_source_finding_path_defects` in `tests/test_runtime_execution_contract.py` never reads a backticked `**Source:**` ref, "483 of the 540 Source lines in guides added after its boundary commit".
  - **Subject.** `SOURCE_REF_LINE`, `card_source_finding_paths`, `card_source_finding_path_defects`, `GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT`, `SourceFindingScopeFloorTests` and `BoundarySkippedGuideTests` in that module.
  - **Toolkit text read:** `impl-guide/SKILL.md` (the Scope-floor paragraph), `references/review-lifecycle.md` (the re-record ownership paragraph), `references/inline-repair.md`.
  - **History read:** the introducing commit `03724931` (round 18 wave 1, 2026-09-08) and its boundary `27d44960`; `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02`; the round-18 verification and outcome reports; card outcomes from `finding_guard.py cards`; the verification reports of the guides the repaired reader flags.
  - **Where readings ran:** fresh `git clone --shared` clones under `…/c30-next-20261116/v106/`. `toolkit` is clean at the reviewed commit. `probe` holds `fix.patch`. Every reading is in `test.log` beside this report.
  - **Earlier work searched:** `git log -S` on `def card_source_finding_path_defects`, `SOURCE_REF_LINE = re.compile` and the message `source finding names`; `git log --grep` for the same; `git grep` of `docs/`, `CLAUDE.md`, `references/` and `tools/` for the reader and its test class. No pragmatic review from v49 to v105 names this reader.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.26

## Summary

The report is true, and the gap is wider than reported. The reader's `SOURCE_REF_LINE` keeps the backticks in its capture, so a backticked ref resolves to a path beginning with `` ` ``, which is never a file. It also cannot match a line holding two or more refs. Of the 463 cards in the 72 guides of its composed scope, it judges 57 (12%). No guide added since `merged-review-v8-impl-guide-20261005-1045.md` has a single judged card, so its prospective sweep has passed vacuously for seven weeks.

A repair is not small. With the backticks stripped, the sweep refuses 46 defects in 5 committed, immutable guides, the running 16.12.27 guide among them. That turns the whole-tree gate red and needs a moved boundary or a baseline ceiling. None of the 18 flagged cards ended `partial` or `failed` because of an omitted path: all 18 are cumulatively `verified`. The 6 defects on the 16.12.27 guide refuse an omission the rule permits ("one left out named with its reason"), because the reader has no reason exemption. The largest honest subtraction is to delete the dead prospective sweep and its companion test. The reader and its two pinned records of the round-17 incident stay.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ⚠️ med. | `tests/test_runtime_execution_contract.py` `SourceFindingScopeFloorTests.test_every_guide_after_the_rule_satisfies_the_source_finding_reader`, its companion `test_the_boundary_guide_is_outside_the_prospective_sweep`, the class attribute `BOUNDARY_GUIDE` that only the companion reads, and the comment on `GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT` that promises the sweep | **A corpus sweep that checks 12% of what it names and reports green.** `SOURCE_REF_LINE` is `^\*\*Source:\*\*\s*(\S+)\s*$`. A backticked ref captures `` `docs/…md#OP-01` ``; `rsplit('#')` leaves a report path starting with `` ` ``; `ROOT / report` is not a file; the reader returns `[]`. Synthetic guide (`test.log` 1a): the same omitted `Area` paths give 4 defects with a plain ref and 0 with a backticked ref. Over the composed scope (72 guides after `27d44960`, 1b): 543 `**Source:**` lines, 57 plain single refs, 399 backticked single refs and 87 multi-ref lines the pattern cannot match. These cover 463 cards: 57 judged, 342 backticked and 64 unmatched. The planning owner's 483/540 is the same reading one guide earlier: the 16.12.27 guide adds 3 lines, all backticked. The only judged cards are in rounds 19–28 (2026-09-08/09) and `merged-review-v8` (2026-10-05). Cost: 39 lines (1,612 B); in the whole-tree gate, a corpus sweep that reads 72 guides plus the guide-addition history. The class runs in 2.550 s with the two tests and 0.239 s without them (1d, 2b). The larger cost is false assurance: a test that names every guide and checks 57 of 463 cards. | Nothing that fires today. With the fix, `SourceFindingScopeFloorTests` (6) and `BoundarySkippedGuideTests` (4) pass, and ruff is clean (2b–2d). `grep -rn` over `tests`, `tools`, `references` and `.plumbrule` finds both deleted names only in this module. No census pins them. The reader keeps its two live callers: the round-17 measured record and the round-18 boundary record (`BoundarySkippedGuideTests` still pins 6 defects there). Dangling refs stay refused by `references/finding_guard.py check` (1f: `missing source finding …#OP-99` and `…no-such-report…#OP-01`, both exit 1, unchanged control exit 0). The reader never judged those by design: its own `test_a_source_ref_naming_no_report_on_disk_is_not_judged`. One count moves: the whole-tree test total falls by 2. | The *rule* has a measured failure: round 17's `IMPL-8` granted two of `OP-06`'s five `Area` paths and verified `partial` (`docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02`). The *prospective sweep* has none. `git log -S "source finding names"` returns only the introducing commit `03724931`, its report `cfca5ab5`, its outcome `c5f9c5cc` and an unrelated 2026-08-03 plan. No commit, report or verification records the sweep refusing a guide. | **Delete, outside the inline bound:** `fix.patch`, one file, +2/−39 lines. Delete the two test methods and the class attribute `BOUNDARY_GUIDE`, which only the companion reads. Rewrite the constant's last two comment lines to say no prospective sweep reads after it, naming this finding. The constant itself stays, because `boundary_skipped_guide_defects` reads it for the round-18 record. It does not fit `references/inline-repair.md`: it removes 39 lines against a bound of 3, and its test-file change is not adds-only. Land it after 16.12.27 closes, because it moves that round's whole-tree test count. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v106.md#CR-01` | how many of the two vacuous sweep tests `SourceFindingScopeFloorTests` still defines | From the repository root run `python3 -c "import ast;m=ast.parse(open('tests/test_runtime_execution_contract.py').read());print(sum(1 for c in m.body if isinstance(c,ast.ClassDef) and c.name=='SourceFindingScopeFloorTests' for f in c.body if isinstance(f,ast.FunctionDef) and f.name in {'test_every_guide_after_the_rule_satisfies_the_source_finding_reader','test_the_boundary_guide_is_outside_the_prospective_sweep'}))"` — exact structural reading of the module AST, no substring proxy | `2` at `b49ce151` (`test.log` 2e, clone `toolkit`); `0` with `fix.patch` (clone `probe`) |

## Questions answered

1. **Is it true? Yes, and wider.**
   - **Synthetic guide (1a).** `SOURCE_FINDING_GUIDE_TEMPLATE`, citing round-18 `OP-01`, with a Scope that grants only `impl-guide/SKILL.md`. A plain ref gives 4 defects; the same ref in backticks gives 0.
   - **A dangling ref.** A backticked dangling report and a backticked absent finding (`#OP-99`) each give 0. So does a plain dangling report. The brief expected the reader to refuse a dangling ref, but it does not judge one by design: `test_a_source_ref_naming_no_report_on_disk_is_not_judged` pins that. `finding_guard.py check` refuses both (1f).
   - **Corpus (1b).** 543 Source lines in the 72 composed-scope guides; the reader can read 57 of them. Per card it judges 57 of 463.
   - **A second blind spot.** 64 cards carry a multi-ref line, such as `` `…#OP-01`, `#OP-02` ``. `(\S+)\s*$` fails on that line whether or not it is backticked.
2. **What it protects, and has it fired?**
   - **What it protects.** The Scope floor of round-18 `OP-02`: a card's `#### Scope` and its agent line must cover every tracked path its source finding's `Area` cell names.
   - **Where it has fired.** Only in its two retrospective pins. The round-17 guide gives 6 defects (`test_the_round_17_guide_carries_the_measured_scope_floor_defects`). The round-18 boundary record is in `BoundarySkippedGuideTests`.
   - **The prospective sweep never refused in history.** `git log -S` finds the message only where it was introduced, and no artifact records a refusal. Its readable cards all sit in eight guides from 2026-09-08 to 2026-10-05, and all eight are clean.
   - **Overlap.** For dangling refs, `finding_guard.py` is strictly stronger, measured with a negative control (1f). For the Scope floor itself, nothing overlaps. `grep -rn '"Area"'` over `references`, `tools` and `tests` finds this reader plus one unrelated handoff-contract header list. Deleting the whole reader is therefore not justified by redundancy, and its recorded failure keeps it (see Priced and kept).
3. **The smallest change: delete the sweep, not repair it.**
   - **Repair option, measured (1c).** `` `?([^`\s]+)`? `` in the capture is a one-line change. Over the 72 guides it yields 46 defects across 18 cards in 5 committed guides:
     - `…20261019-0455` (12);
     - `…20261020-1519` (8);
     - `…20261022-0956` (12);
     - `…20261122-2304` (8);
     - the running `…20261125-1444` (6).
   - **Cost of the repair.** Every one of those guides is immutable, so the whole-tree gate turns red unless the boundary moves past `a16669a2` or a per-guide ceiling like `guide-plan-defect-baseline.json`'s is added. Either takes the repair outside the inline bound and adds machinery.
   - **What the 46 defects would have prevented: nothing measured.** All 18 flagged cards are cumulatively `verified` (`finding_guard.py cards`). Two had an earlier bad attempt, but neither was caused by scope:
     - `…0455#IMPL-14` was `partial` on adjudicated reader defect `IV-02`;
     - `…0956#IMPL-14` `failed` because its writer commit was never integrated.
   - **Where the repaired reader goes wrong.** The 10 defects on `…2304#IMPL-5` and `…1444#IMPL-1` name the context re-record outputs: `context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`. `references/review-lifecycle.md` assigns those to the integration boundary ("that re-record writes paths no agent line grants"). The 16.12.27 guide names that omission with its reason, which `impl-guide/SKILL.md` permits ("one left out named with its reason"). The reader cannot tell a reasoned omission from a careless one.
   - **Conclusion.** Repaired, the sweep would refuse 46 times with no measured true positive and at least 10 refusals contrary to the rule. Deleting it removes the false assurance at no measured loss.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `card_source_finding_path_defects`, `card_source_finding_paths`, `SOURCE_REF_LINE` and the six remaining `SourceFindingScopeFloorTests` | about 60 reader lines plus six unit tests, 0.239 s | recorded measured failure: round 17's `IMPL-8` verified `partial` with an omitted `Area` path byte-unchanged; the round-17 test is the executable record of it | `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02`; `test.log` 2b |
| `GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT` and the round-18 entries of `BoundarySkippedGuideTests` | one constant; 6 pinned defects | `boundary_skipped_guide_defects` reads the constant to keep round 18's own guide recorded rather than invisible (round-18 `OP-02`); deleting it would change that pinned record | `test.log` 2c |
| `references/finding_guard.py` Source-ref resolution | none added | it already refuses a backticked ref to an absent finding or report, which this reader never judged | `test.log` 1f |
| whether to delete the whole reader | — | refused: its rule has a recorded failure, and the immutable round-18 outcome reading counts the module's live `_defects` readers, so removing one would change what that reading prints on re-measurement | round-18 outcome report, `OP-02` row |

## Additive recommendations found and dropped

- **Repair the capture and add a baseline ceiling or move the boundary.** Dropped. It is an addition: a new ceiling fixture, or a boundary move that `BoundarySkippedGuideTests` must then pin. It would also need a reason exemption to agree with `impl-guide/SKILL.md`. Measured value: 46 refusals and 0 attributable failures (Question 3).
- **Teach the reader multi-ref Source lines and later Source refs.** Dropped as an addition with no measured failure. It reads only the first `**Source:**` line of a card.
- **Make the reader refuse dangling refs.** Dropped. `finding_guard.py check` already refuses them (1f).

## Open operator questions

none

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `b49ce15190c39f608beec6b7d1e292fd73932151`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v106.md`
