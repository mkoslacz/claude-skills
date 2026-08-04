# Implementation Report — merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246

## Summary
- **Source guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
- **Source report:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
- **Result commit:** `uncommitted` — shared working directory; staged for the orchestrator's commit after the gate block (Part 5 below) ran clean with this report staged
- **Toolkit version:** 5.10.0
- **Runtime and workspace mode:** Claude Code; launch call `Workflow`, chosen over `Agent` because `Workflow` carries a per-agent `effort` parameter and the operator opted into that granularity this turn (`references/runtime-execution.md` Step 2). Workspace mode: shared working directory — a worktree checkout with `core.symlinks=false` materializes every `{skill}/references` symlink as a 13-byte text file and fails the symlink contract test 18 times, so all three rounds ran in the shared tree with serial orchestrator-only integration, never isolated worktrees.
- **Reasoning tier applied:**
  - *Round 1, Workstream A (IMPL-1)* — tier `high` → **Opus 5** at effort **`xhigh`**, per-agent via `Workflow`.
  - *Round 2, Workstream B (IMPL-2, IMPL-3, IMPL-4)* — tier `standard` → **Sonnet 5** at effort **`xhigh`**, per-agent via `Workflow`.
  - *Round 3, Workstream C (IMPL-5, this report)* — tier `standard` → **Sonnet 5** at effort **`xhigh`**, per-agent via `Workflow`.
  - Orchestrating session: model **Opus 5**, effort **`xhigh`** — a live value the operator stated when asked in this turn, deliberately not read from `~/.claude/settings.json` or its equivalents.
  - No tier degraded, no card resolved off-table, and no round kept a mixed bundle, so no uplift is owed.
- **Agent bases:** Round 1 reported `9e31347` (the guide's own stated base) and matched. Round 2 reported `f3ce83d` (Round 1's result commit) and matched. Round 3 (this agent) reported `e011386` (Round 2's result commit) and matched — the expected base named in this agent's own launch instructions.
- **Baseline tests:** 285 (2 failing) at the guide's base `9e31347`
- **Final tests:** 292 (+7 new: 5 from IMPL-1's constructed fixtures, 1 from Round 2's `IMPL-4` staging-rule test, 1 from this round's Part 1 addition — `test_impl_verify_stages_its_own_report_before_re_running_gates`)
- **Branch coverage (changed files):** N/A in the per-file sense — this round changed no Python production module (test assertions, `SKILL.md` prose, and JSON/Markdown fixtures only). The project-wide gates run clean regardless: `references/finding_guard.py` 93% (≥82% floor), `tools/*` 83% (≥47% floor)
- **Mutation score (changed files):** N/A — no mutation-testing tool is configured for the Python suite; the `design-prototype` Node suite runs its own coverage ratchet (`npm run test:coverage`), reported under Probe/Gate results below
- **Total cards:** 5 | ✅ 5 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — `IMPL-1`..`IMPL-4` each address a distinct, separately measured defect in the same guard file (`tests/test_lightweight_contract.py`); no two cards share one root cause

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-1` | implemented | `f3ce83d` — `resolves_a_tier()` (three shape regexes `TIER_NAME_RESOLVED`/`COORDINATE_BOUND_TO_VALUE`/`COORDINATE_IDENTIFIED`) replaces the retired `EFFORT_CLAIM` keyword match; `rows_resolving_an_effort()` renamed `rows_resolving_a_tier()`; strongest test `tests.test_lightweight_contract.RuntimeExecutionContractTests.test_resolution_is_read_from_the_shape_and_not_from_a_keyword`; suite 285 red → 290 green |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-2` | implemented | `e011386` — `TIER_ROW_EXCEPTIONS`'s `row` now asserted non-blank and a prefix of exactly one row over **all** rows of the report's tier field; strongest test `test_the_recorded_exception_still_names_a_live_defect` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-3` | implemented | `e011386` — the four pins in `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` shortened 437 B → 126 B, each asserted unique against the live `references/runtime-execution.md` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-4` | implemented | `e011386` landed item 1–3 (`start-impl/SKILL.md`'s stage-then-re-run paragraph, `test_start_impl_stages_its_own_report_before_re_running_gates`). This round completed item 4: the identical paragraph added to `impl-verify/SKILL.md`, guarded by the new `test_impl_verify_stages_its_own_report_before_re_running_gates` (see Deviations) |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-5` | implemented | this report — all five family maxima re-derived live with `invocation_bytes()`, `review` confirmed byte-identical (unmoved), `CLAUDE.md` corrected, full gate block run with this report staged (Part 5 below). The version bump to `5.10.1` is deliberately **not** executed by this agent — authorized by the operator but explicitly reserved for the orchestrator per this agent's launch instructions |

Fix level: inline (1 occ.) — every card is a targeted assertion/prose fix inside one shared guard file plus, for `IMPL-4`, its two mirrored `SKILL.md` sites.

## Probe results

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-1-FALSE-POSITIVE` | `…-1246.md#IMPL-1` | match | 6 tests (ran=54) |
| `PROBE-2-FALSE-NEGATIVE` | `…-1246.md#IMPL-1` | match | 5 tests (ran=54) |
| `PROBE-3-TIER-NAME-DISJUNCT` | `…-1246.md#IMPL-1` | match | `test_resolution_is_read_from_the_shape_and_not_from_a_keyword` (ran=54) |
| `PROBE-4-VALUE-BINDING-DISJUNCT` | `…-1246.md#IMPL-1` | match | `test_resolution_is_read_from_the_shape_and_not_from_a_keyword` (ran=54) |
| `IV-P8` | `…-1246.md#IMPL-2` | match (flipped from `green-control`) | `test_the_recorded_exception_still_names_a_live_defect` (ran=55) |
| `IMPL-2-P2` | `…-1246.md#IMPL-2` | match | `test_the_recorded_exception_still_names_a_live_defect` (ran=55) |
| `IV-P1` | `…-1246.md#IMPL-3` | match | `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` (ran=55) |
| `IMPL-3-P2` | `…-1246.md#IMPL-3` | green-control | — (ran=55) |
| `IMPL-4-P1` | `…-1246.md#IMPL-4` | match | `test_start_impl_stages_its_own_report_before_re_running_gates` (ran=55) |
| `IMPL-4-P2` | `…-1246.md#IMPL-4` | match | `test_start_impl_stages_its_own_report_before_re_running_gates` (ran=55) |
| `IMPL-4-P3` | `…-1246.md#IMPL-4` (item 4, `impl-verify/SKILL.md`) | valid (validated only — see Deviations) | not executed |
| `IMPL-4-P4` | `…-1246.md#IMPL-4` (item 4, `impl-verify/SKILL.md`) | valid (validated only — see Deviations) | not executed |

The first ten rows were executed by the round's integrator across Rounds 1–2 and are recorded here
from that record rather than re-executed by this agent. `IMPL-4-P3`/`IMPL-4-P4` are this round's own
specification for the `impl-verify/SKILL.md` addition — each deletes one of the two sentences the new
paragraph carries and predicts `test_impl_verify_stages_its_own_report_before_re_running_gates` reddens.
Both were run with `python3 tools/probe_runner.py --spec {file} --validate-only` and returned `valid`
(target present, payload verbatim and unique, payload non-inert, predicted test known) but deliberately
**not executed**, per this agent's launch instructions. Spec file (not tracked):
`/private/tmp/claude-501/-Users-mkoslacz-Workspaces-claude-claude-skills/5fd8fe13-71f4-45c2-a3e1-ef0c5e55bf9c/scratchpad/impl-verify-staging-probes.json`.

## Architectural changes

None. Every card repairs a mechanism a previous round created — the guide's own "New Patterns This
Guide Introduces" section says the same and this round did not depart from it.

## Warnings

None new. `impl-verify`'s own invocation cost grew to 60,832 B on the `delivery` family's mandatory
path (Part 1's addition), which is still 13,715 B under the family maximum (`start-impl`, 74,547 B) —
real headroom, not a pattern to watch.

## CLAUDE.md Changes Made

- Fixed the stale identifier `POST_RULE_EFFORT_ROW_FLOOR` (renamed to `POST_RULE_TIER_ROW_FLOOR` by
  `IMPL-1`) in the content-guard gotcha, and named the round's other two renames inline
  (`EFFORT_CLAIM`'s retirement, `rows_resolving_an_effort()` → `rows_resolving_a_tier()`) — a
  file-wide search confirmed neither of those two was separately named anywhere else in `CLAUDE.md`,
  so no second edit site existed for them.
- Updated the same gotcha's "three ways to defang this guard" sentence to record that a fourth way —
  an unconstrained `TIER_ROW_EXCEPTIONS` waiver prefix (`"row": ""` satisfying `startswith` for every
  row, `IV-03`) — is now closed by `IMPL-2`'s non-blank-and-unique-prefix assertion, rather than
  leaving the list stale at three.
- Added one new `## Conventions` bullet recording the stage-then-re-run rule as a standing convention
  (a gate whose input includes the round's own artifacts is measured with those artifacts staged),
  naming both `start-impl/SKILL.md` and `impl-verify/SKILL.md` as the two sites that state it.
- Byte delta: `CLAUDE.md` grew from 29,741 B to 31,068 B (+1,327 B). No test enforces a hard cap on
  this file; the growth is kept to the three items the launch instructions named "at minimum," per
  the "keep it surgical" direction.

## Deviations from plan

1. **Part 1 (`IMPL-4` item 4) — decided warranted, added.** The Round 2 agent left this open,
   reasoning that `REPORT_ROLE_NAME` (`-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$`) matches a
   committed verify-report exactly as it matches an implementation report, so a verify-report is
   equally a subject of `NamedModelInReportsTests`; and that `impl-verify`'s own template carries the
   same `Reasoning tier applied` field plus a `Tests passing: N / N` dashboard row that can only be
   filled by running the suite before the report exists — the identical asymmetry `IV-06` found for
   `start-impl`. I re-read `tests/test_lightweight_contract.py`'s `REPORT_ROLE_NAME` and
   `NamedModelInReportsTests.reports()` directly rather than inheriting the claim, and confirmed both
   halves are correct: the regex is filename-role-agnostic, and `impl-verify/SKILL.md` (unlike
   `start-impl/SKILL.md`) states no commit step of its own anywhere, so the ordering rule was entirely
   absent there. Added the identical paragraph `start-impl/SKILL.md` carries (byte-identical text,
   +432 B — the same delta `start-impl` measured, since the added text is the same string) immediately
   before "Run the lossless check before presenting the report," matching `start-impl`'s own placement
   relative to its report template. Guarded in the same card by a new test,
   `test_impl_verify_stages_its_own_report_before_re_running_gates`
   (`tests/test_lightweight_contract.py`), mirroring `test_start_impl_stages_its_own_report_before_re_running_gates`
   with two `assertIn` checks (one per sentence). Two revert probes specified and validated
   (`IMPL-4-P3`, `IMPL-4-P4` above), not executed, per this agent's launch instructions.
2. **Context budget (Part 2).** Confirmed live: only the `delivery` family moved, by +432 B
   (`start-impl/SKILL.md`'s `IMPL-4` addition already on the tree at `e011386`); `impl-verify`'s own
   identical +432 B growth from item 1 above does not change `measured_max_skill` (`impl-verify` at
   60,832 B stays far under `start-impl`'s 74,547 B). `review`, `experience`, `design`, and `memory`
   are byte-identical to their previously recorded figures — confirmed live, not assumed, matching the
   guide's `## Boundary` (no card in this round edits `references/review-lifecycle.md`). No ceiling
   breach; none re-floored.
3. **CLAUDE.md's "two other renames" (Part 3).** A file-wide case-insensitive search for
   `EFFORT_CLAIM` and `rows_resolving_an_effort` in `CLAUDE.md` found zero occurrences outside the one
   content-guard gotcha already being corrected for `POST_RULE_EFFORT_ROW_FLOOR`. Both renames are
   now named inline in that same gotcha (see CLAUDE.md Changes Made above) rather than requiring a
   second edit site, since none existed.
4. **Version bump.** `IMPL-5`'s own Definition of Done lists bumping `version.txt` to `5.10.1` and
   writing the `CHANGELOG.md` entry. This agent's launch instructions explicitly reserve that step for
   the orchestrator ("DO NOT TOUCH version.txt or CHANGELOG.md"), so neither file was touched here —
   a deliberate, instructed deviation from the card's literal DoD text, not an oversight. The suite is
   green, which is the stated precondition for the orchestrator to proceed with the bump.
5. **Gate block ordering.** Run per `IMPL-4`'s own rule, applied to the round that writes it: this
   report was staged with `git add` **before** the gate block ran (see Part 5 / Gate results below),
   never the reverse — reproducing the old order would have repeated `IV-01` verbatim, which is the
   entire reason `IMPL-4` exists.

## Failed / skipped cards

None. All five cards implemented.

## Follow-up

Per the guide's own `## Re-verification` section (`OP-01`/`OP-02` close only through this path):

1. `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md` — a **second**,
   minute-stamped verification of that guide. A `verified` outcome there closes `…-1108.md#IMPL-1`,
   `#IMPL-3`, `#IMPL-4` even though `…-1233.md` recorded `partial` — closure is an optimistic union,
   not a loophole.
2. `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
   (this guide) — checks `IMPL-1`..`IMPL-5` above.
3. Neither run may assume the other's result.

## Handoff
- Source: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-1`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-2`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-3`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-4`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-5`
- State: `implemented`
- Evidence: `uncommitted (orchestrator to commit); strongest test command: python3 -m unittest discover -s tests -t .` — 292 tests, green
- Next: `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`, then `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
