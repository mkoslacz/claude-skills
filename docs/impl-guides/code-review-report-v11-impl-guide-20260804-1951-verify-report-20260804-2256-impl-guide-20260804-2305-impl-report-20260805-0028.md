# Implementation Report — v11 round 2, from the independent verification

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md`
- **Source report:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md`
- **Result commit:** `0658fd8` (round 1) and `ffddbea` (round 2); integration in this commit
- **Toolkit version:** 5.10.1 — deliberately unbumped, per the operator's decision recorded in the guide
- **Runtime and workspace mode:** Claude Code. Two launch calls were live — `Agent` (per-agent
  `model`, isolation, no `effort`) and `Workflow` (per-agent `model` **and** `effort`, behind an
  explicit opt-in). The opt-in from the previous round did **not** carry: it is per turn, and a new
  user turn had begun, so it was requested again and granted again before this round launched. No
  coordinate was collapsed silently and no card resolved off-table. Workspace mode: **shared working
  directory**, orchestrator commits — worktrees remain ruled out by the `core.symlinks=false`
  gotcha.
- **Reasoning tier applied:**
  - Round 1 (8 cards, four workstreams) — tier `standard` → **Sonnet 5** at effort **`xhigh`**,
    resolved per card by `Workflow`'s `effort` parameter.
  - Round 2 (4 cards, four workstreams) — tier `high` → **Opus 5** at effort **`xhigh`**, likewise
    per card.
  - Round 3 (integration, `IMPL-15` and `IMPL-16`) ran **sequentially in the orchestrating session**
    — **Opus 5** at effort **`xhigh`**, the same pair, since the plan places it in a single
    sequential owner rather than an agent.
  - The within-row alternative (**Fable 5**) was considered for `IMPL-1` and rejected: the two prior
    cycles on its subject returned `verified` outcomes later found narrow, not `failed` outcomes, so
    the re-attempt reason does not apply; and the guide had already dissolved the design question by
    naming the relative-bound approach the operator chose.
  - No round kept a mixed-tier bundle. No tier degraded.
- **Agent bases:** all eight agents reported the expected base — round 1 four × `e687e1a`, round 2
  four × `0658fd8`. No mismatch.
- **Baseline tests:** 376 Python (at `e687e1a`), 113 Node
- **Final tests:** 397 Python (+21), 119 Node (+6)
- **Branch coverage (changed files):** `references/finding_guard.py` 93% (floor 91); `tools/*` 85%
  (floor 83)
- **Mutation score (changed files):** N/A — no mutation tooling; 17 revert probes stand in
- **Total cards:** 16 | ✅ 16 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-1` | implemented | `ffddbea`; both IV-01/IV-02 observables now return `[]`; `PROBE-A1/A2/A3` all match |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-2` | implemented | `0658fd8`; `PROBE-IMPL-2` match on `test_every_git_call_site_is_isinstance_checked` + 2 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-3` | implemented | `0658fd8`; `PROBE-IMPL-3` match on `test_a_naming_cell_holds_the_card_and_nothing_else` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-4` | implemented | `0658fd8`; `cssStr` no longer returns an entity-encoded payload unchanged |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-5` | implemented | `ffddbea`; `PROBE-C1/C2/C3` hand-measured, all match; `PROBE-C4` refused |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-6` | implemented | `ffddbea`; `PROBE-D1/D2/D3` all match, incl. the ordering guard that did not exist |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-7` | implemented | `0658fd8`; `IMPL-7-B1` match, probed with `base="HEAD~"` — the spelling that passed the old denylist |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-8` | implemented | `0658fd8`; `IMPL-8-B1` match on `test_coverage_source_pins_tools_and_references` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-9` | implemented | `ffddbea`; `PROBE-F9-A/B/C` all match; breach reported, not engineered around |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-10` | implemented | `0658fd8`; `PROBE-F2-IMPL-10` match |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-11` | implemented | `0658fd8`; `PROBE-F2-IMPL-11` match on 2 tests |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-12` | implemented | `0658fd8`; `IMPL-12-B1` match on `test_every_findings_and_effects_table_has_a_separator_row` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-13` | implemented | `0658fd8`; `PROBE-F2-IMPL-13` match on 2 tests |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-14` | implemented | `0658fd8`; `PROBE-F2-IMPL-14A` match |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-15` | implemented | this commit; 397 tests before and after, identical set, behaviour preserved |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-16` | implemented | this commit; all five families live-exact, `memory` re-floored, gate list green |

Fix level: `IMPL-1`, `IMPL-6` and `IMPL-15` were shared-mechanism changes (one fence pattern serving
both ends; one mutation window serving the `finally` and signal paths; one traversal and one
extractor decision replacing two near-copies). The rest were inline.

## Probe results

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-IMPL-2` | `#IMPL-2` | match | `test_bare_check_fails_when_rev_parse_times_out`, `test_default_base_separates_a_timeout_from_an_absent_work_tree`, `test_every_git_call_site_is_isinstance_checked` (ran=122) |
| `PROBE-IMPL-3` | `#IMPL-3` | match | `test_a_naming_cell_holds_the_card_and_nothing_else` (ran=122) |
| `IMPL-7-B1` | `#IMPL-7` | match | `test_ci_runs_the_lossless_guard` (ran=1) — payload `base="$merged"` → `base="HEAD~"` |
| `IMPL-8-B1` | `#IMPL-8` | match | `test_coverage_source_pins_tools_and_references` (ran=1) |
| `IMPL-12-B1` | `#IMPL-12` | match | `test_every_findings_and_effects_table_has_a_separator_row` (ran=1) |
| `PROBE-F2-IMPL-10` | `#IMPL-10` | match | `test_start_impl_probe_table_carries_target_payload_and_command` (ran=3) |
| `PROBE-F2-IMPL-11` | `#IMPL-11` | match | `test_inserting_any_spelling_into_the_live_gotcha_would_redden_the_real_assertion`, `test_widened_unit_matches_every_spelling_the_house_style_uses` (ran=2) |
| `PROBE-F2-IMPL-13` | `#IMPL-13` | match | `test_the_gotcha_names_the_guards_own_downgrade_prefix`, `test_the_gotcha_states_the_cell_level_naming_rule` (ran=3) |
| `PROBE-F2-IMPL-14A` | `#IMPL-14` | match | `test_impl_guide_warns_against_dropping_a_recommendations_qualifier` (ran=1) |
| `PROBE-A1` | `#IMPL-1` | match | `test_a_closer_indented_past_its_opener_is_content_not_a_closer`, `test_a_column_zero_quote_survives_an_indented_marker_inside_it`, `test_a_tab_indented_marker_cannot_close_a_column_zero_fence` (ran=129) |
| `PROBE-A2` | `#IMPL-1` | match | `test_a_tab_indented_fence_opens_and_closes`, `test_a_tab_indented_quote_closes_nothing` (ran=129) |
| `PROBE-A3` | `#IMPL-1` | match | `test_a_tab_indented_marker_cannot_close_a_column_zero_fence`, `test_indent_width_counts_a_tab_as_a_four_column_stop` (ran=129) |
| `PROBE-D1` | `#IMPL-6` | match | `test_a_command_still_alive_at_close_cannot_outlive_the_restore` (ran=43) |
| `PROBE-D2` | `#IMPL-6` | match | `test_a_second_signal_inside_the_close_is_delivered_after_the_restore` (ran=43) |
| `PROBE-D3` | `#IMPL-6` | match | `test_a_signal_between_mkstemp_and_replace_leaves_no_temporary_behind` (ran=43) |
| `PROBE-F9-A` | `#IMPL-9` | match | `test_dropping_the_boundary_from_any_one_launch_brief_reddens_the_sweep`, `test_no_installed_launch_brief_omits_the_boundary` (ran=19) |
| `PROBE-F9-B` | `#IMPL-9` | match | `test_the_boundary_itself_states_the_propagation_obligation` (ran=19) |
| `PROBE-F9-C` | `#IMPL-9` | match | `test_a_launch_step_never_swallows_its_next_sibling` (ran=11) |
| `PROBE-C1` | `#IMPL-5` | match (hand-measured) | 4 named Node tests incl. `a hostile package.json cannot run its refresh:previews script without the operator opt-in` |
| `PROBE-C2` | `#IMPL-5` | match (hand-measured) | 3 named Node tests |
| `PROBE-C3` | `#IMPL-5` | match (hand-measured) | `an untrusted value is echoed quoted, control-escaped, and bounded` |
| `PROBE-C4` | `#IMPL-5` | **refused** | not executable as written — see below |

**`PROBE-C4` is refused, and the first answer I got was wrong.** Its command is
`node --test test/refresh/`; on this Node the directory form dies with `MODULE_NOT_FOUND` **identically
with and without the mutation**, so it exercises nothing. My first ad-hoc driver reported it as a
`mismatch` — it had parsed the failure line `✖ test/refresh` as a *test name*, so the mismatch was a
statement about my own regex, not about the fix. Checking the baseline run separated the two. The
probe is also redundant with `PROBE-C1`, which targets the same code and matched. This is exactly
the class `probe_runner.py`'s docstring records, and the reason a hand-rolled driver is the last
resort rather than a convenience.

**`IMPL-15` specified no probe, by design.** It is a behaviour-preserving refactor introducing no
rule, so there is nothing whose removal should redden a test. Its evidence is a **green control**:
397 tests before and 397 after, the same set, with `detection_classes` composing `subsection_blocks`
and both fence extractors resolved from one home. A green run here demonstrates the refactor changed
no behaviour — which is the whole claim.

## Architectural changes

- **The fence closer is now relative to its opener.** `FENCE` captures the pad; `_visible_lines`
  records the opener's column and accepts a closer only within CommonMark's three-column tolerance
  *of that column*. `_indent_width` measures the pad in columns on a four-column tab stop, so four
  columns cannot be respelled as one tab.
- **`_git` routing is an executable sweep**, not an enumeration in a report: a test walks the
  module's own AST for call sites and asserts each result is `isinstance`-checked.
- **The untrusted-content boundary propagates.** `references/untrusted-content.md` now states that a
  launched sub-agent inherits nothing, and a derived predicate requires the boundary inside each
  launch brief rather than only in a preamble.
- **A project-supplied previews command requires an operator opt-in** — the `package.json` route out
  of the untrusted prototype root is closed on the same terms as the `prototype.json` route.
- **One traversal and one extractor decision.** `subsection_blocks` is the shared walk;
  `MARKDOWN_BLOCK` and `ANY_FENCED_BLOCK` live together in `contract_support.py` with the reason each
  exists recorded beside them.

## Warnings

- **`vault-review/SKILL.md` is 29,947 B against the 30,000 B per-file target — 53 B, and it holds no
  `TARGET_EXEMPTIONS` entry.** The next editorial line in that file fails
  `tools/skill_payload_budget.py` outright. This is a per-file gate, separate from the family
  ceiling, and it is not resolved by this round.
- `IMPL-6`'s ordering test carries a real timing budget (a 0.6 s clobber delay against a 0.02 s
  poll). A machine stalling ~0.6 s between marker detection and signal delivery could flake it.
- The gap between `tempfile.mkstemp` returning and `adopt_temporary` being called is narrowed, not
  closed; it is documented as such in the docstring rather than left reading as solved.
- The shipped CI template `design-prototype/templates/prototype-refresh.yml` runs bare
  `node tools/refresh.js`; a prototype using the packaged previews route now needs
  `REFRESH_ALLOW_PACKAGE_SCRIPTS: '1'` in that step's `env:`.

## CLAUDE.md Changes Made

- `## Current state`: the v11 entry now records the verification's actual result (12 verified, 5
  partial, 26 new findings, 11 of 16 refs closed) and that a second round implements all 26.
- `## Gotchas`, three entries: the fence closer's **relative** bound with the three-cycle history and
  the corpus-wide measurement rule; a probe command must be executable as written, with the
  directory-form failure and the driver-parsing trap; and trimming vs re-flooring, with both of this
  round's opposite answers and why they differ.

## Deviations from plan

1. **`IMPL-16`'s `memory` re-floor happened at the round-2 boundary, not in round 3**, because the
   breach blocked the round from being committed green. Same for the `delivery` re-floor at the
   round-1 boundary. The decisions are the ones the guide planned; only their timing moved.
2. **An integrator edit caused a breach and was cut rather than accommodated.** Recording `IMPL-12`'s
   owed contract text took 670 B on `references/review-lifecycle.md` and put `memory` 439 B over. It
   was trimmed to 141 B across three iterations rather than the ceiling raised — the opposite call
   from `IMPL-9`'s, and the two are recorded side by side in the family rationale.
3. **`IMPL-1`'s agent added a third revert probe** beyond the two the card named, for the column
   measure — a genuinely independent half, since `len(pad)` would pass every space-only test. It also
   probed two *wrong* implementations (an absolute bound, an exact-indent bound) to prove its green
   control was not decoration.
4. **`IMPL-5` chose the opt-in route** over declaring `package.json` trusted, and the reasoning is in
   `converter-policy.js` rather than in a comment that asserts a boundary without enforcing it.
5. **A round-1 agent returned a placeholder report** — `"invariant": "x"`, `"files_changed": ["b"]` —
   while claiming 4/4. Its work was verified against the tree instead and was correct. Recorded
   because a schema field is not evidence, and the next round's agents were told so explicitly.
6. **`IMPL-12`'s contract-text item was completed by the integrator**, not the card's agent:
   `references/review-lifecycle.md` was another workstream's file that round.

## Failed / skipped cards

None. All 16 implemented.

## Follow-up
- `/impl-verify` on **this** guide, for the 26 `IV-nn` findings.
- `/impl-verify` on the **original** guide (`…-1951.md`) — a re-measurement of `IMPL-8` and `IMPL-17`
  with the gates actually run, which is the contract's named closure path for a card downgraded only
  by an abstention. This is what closes `CR-12` and `CR-34`.
- Then `/outcome-review` and `/redo-code-review`.
- Version stays at `5.10.1` per the operator until the loop closes.

## Handoff
- Source: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md`
- Scope: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-1`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-2`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-3`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-4`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-5`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-6`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-7`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-8`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-9`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-10`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-11`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-12`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-13`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-14`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-15`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md#IMPL-16`
- State: `implemented`
- Evidence: `0658fd8`, `ffddbea` and this commit; `python3 -m unittest discover -s tests -t .` → 397 tests OK; 119 Node tests OK
- Next: `/impl-verify docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md`
