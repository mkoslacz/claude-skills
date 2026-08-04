# Implementation Report — code-review-report-v11-impl-guide-20260804-1951

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`
- **Source report:** `docs/audits/code-review-report-v11.md`
- **Result commit:** `f03030d` (Round 1) and `15e67fd` (Round 2 + integration)
- **Toolkit version:** 5.10.1
- **Runtime and workspace mode:** Claude Code. The session exposed two sub-agent launch calls —
  `Agent` (per-agent `model`, workspace isolation, **no** `effort`) and `Workflow` (per-agent
  `model` **and** `effort`, gated on an explicit user opt-in to multi-agent orchestration). The plan
  spans two tiers, so `references/runtime-execution.md` Step 2 required asking for the opt-in rather
  than collapsing a coordinate silently; the operator granted it in this turn, so `Workflow` was
  used and **no card resolved off-table**. Workspace mode: **shared working directory**, orchestrator
  commits. Isolated worktrees are ruled out by this repository's own recorded gotcha — a checkout
  with `core.symlinks=false` materializes all 18 `{skill}/references` symlinks as 13-byte text files
  and the symlink contract test fails — so file ownership per round, not isolation, is what made the
  parallelism safe.
- **Reasoning tier applied:**
  - Round 1, all four workstreams — tier `standard` → **Sonnet 5** at effort **`xhigh`**, resolved
    per card by `Workflow`'s own `effort` parameter (not inherited). First-listed combination in the
    advisory calibration table dated 2026-08-03.
  - Round 2, all four workstreams — tier `high` → **Opus 5** at effort **`xhigh`**, likewise
    resolved per card. First-listed combination.
  - The within-row alternative (**Fable 5** at `xhigh`/`high`) was considered for `IMPL-2` and
    `IMPL-3` and **rejected**, with the reason recorded rather than the escalation taken: no prior
    attempt *at this tier* returned a `failed` outcome (the three prior cycles on `IMPL-2`'s subject
    all returned `verified` outcomes that were later found narrow, which is not the same thing), and
    the "complexity a careful reading cannot dissolve" route was disqualified by the plan-time
    reading having dissolved it — `finding_refs` was measured to have exactly two consumers before
    the card was written.
  - No round kept a mixed-tier bundle, so no card paid an uplift and no round boundary was bought.
  - **Orchestrating session's own pair — model and effort, named independently:** the orchestrating
    session runs **Opus 5**, and the operator stated its effort as `Xhigh / ultra code`. `xhigh` is a
    value the chosen call's `effort` parameter accepts, so the effort half **resolves** to `xhigh`
    and the orchestrator's pair is **Opus 5 at `xhigh`**. `ultra code` is a session-mode name and
    **not a point on the effort scale**: it is recorded here verbatim, named explicitly as
    **off-scale**, and was not folded into the model half — the model above is resolved from the
    running session, not inferred from that answer. Because `Workflow` carries a per-agent effort,
    this pair governs the orchestrator only and did not become any agent's effort.
  - No tier degraded; no coordinate went unrecorded.
- **Agent bases:** all eight agents reported the expected base before working — Round 1 four × `f8188ba`,
  Round 2 four × `f03030d`. No mismatch, so no agent was stopped.
- **Baseline tests:** 300
- **Final tests:** 362 (+62 new)
- **Branch coverage (changed files):** `references/finding_guard.py` 93% (floor 91);
  `tools/*` 85% (floor ratcheted 47 → 81 → 83 during this round)
- **Mutation score (changed files):** N/A — no mutation tooling is configured for this repository;
  the revert probes below are the equivalent evidence and are stronger, because each names the exact
  set of tests that stops passing when the fix is removed.
- **Total cards:** 17 | ✅ 17 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. The 17 cards were genuinely disjoint; the guide's
  ownership lanes held and no two cards turned out to be the same defect.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-1` | implemented | `15e67fd`; `PROBE-A1` match on 4 tests incl. `test_a_card_verification_fenced_at_four_to_seven_spaces_closes_nothing` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-2` | implemented | `15e67fd`; `PROBE-B1` match on `test_an_incidental_in_prose_mention_does_not_license_a_downgrade` + 2 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-3` | implemented | `15e67fd`; `PROBE-C1` match on `test_check_fails_when_the_immutability_lookup_times_out` + 1 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-4` | implemented | `f03030d`; `CR-07-empty-base-revert` match on 3 tests, `ran=106` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-5` | implemented | `15e67fd`; `PROBE-B1/B2/B3` all match, incl. `test_a_signal_inside_the_mutation_window_leaves_the_target_byte_identical` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-6` | implemented | `15e67fd`; `PROBE-C1/C2/C3` hand-measured, all match, restore byte-identical |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-7` | implemented | `f03030d`; `PROBE-IMPL-7A` hand-measured, match on 2 tests, restore byte-identical |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-8` | implemented | `f03030d`; `PROBE-IMPL8-COVERAGE-SOURCE` green-control, `ran=314`; exclusion re-run now fails |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-9` | implemented | `f03030d`; `PROBE-IMPL-9-INTEGRATOR` match on `test_ci_runs_the_lossless_guard` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-10` | implemented | `f03030d`; `PROBE-IMPL-10-GOTCHA` match on 2 tests; ceiling probe green-control |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-11` | implemented | `15e67fd`; `PROBE-F-11` match on `test_dropping_the_citation_from_any_one_obligated_skill_reddens_the_sweep` + 1 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-12` | implemented | `15e67fd`; `PROBE-F-12A` and `PROBE-F-12B` both match |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-13` | implemented | `f03030d`; `PROBE-IMPL-13` match on `test_impl_verify_downgrade_words_equal_the_guards_downgrade_set` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-14` | implemented | `f03030d`; `PROBE-IMPL-14` match on `test_review_lifecycle_enumerates_every_guard_accepted_prefix` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-15` | implemented | `f03030d`; `PROBE-IMPL-15` match on `test_step_1_1_obligates_one_expected_effects_row_per_op_nn` |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-16` | implemented | `15e67fd`; `PROBE-F-16` match on 4 tests |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-17` | implemented | `15e67fd`; `test_the_recorded_family_maximum_matches_a_live_remeasure` green across all five families |

Fix level: `IMPL-3` and `IMPL-7` were shared-mechanism fixes (3+ occurrences — five `_git` call
sites swept, eleven numeric CSS interpolation sites routed through one `cssNum` helper). Everything
else was inline or inline+warning.

## Probe results

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `CR-07-empty-base-revert` | `…#IMPL-4` | match | `test_check_rejects_a_whitespace_only_base`, `test_check_rejects_an_explicit_empty_base_instead_of_a_hollow_ok`, `test_open_also_rejects_an_explicit_empty_base` (`ran=106`) |
| `PROBE-IMPL-7A` | `…#IMPL-7` | match (hand-measured) | `esc escapes all five HTML-significant characters`, `a node name of evil" onmouseover="alert(1) renders with no live attribute` |
| `PROBE-IMPL8-COVERAGE-SOURCE` | `…#IMPL-8` | green-control | — (`ran=314`) |
| `PROBE-IMPL-9-INTEGRATOR` | `…#IMPL-9` | match | `test_ci_runs_the_lossless_guard` (`ran=1`) |
| `PROBE-IMPL-10-CEILING` | `…#IMPL-10` | green-control | — (`ran=8`) |
| `PROBE-IMPL-10-GOTCHA` | `…#IMPL-10` | match | `test_the_gotcha_carries_no_inlined_headroom_byte_literal`, `test_the_gotcha_names_the_live_command` (`ran=2`) |
| `PROBE-IMPL-13` | `…#IMPL-13` | match | `test_impl_verify_downgrade_words_equal_the_guards_downgrade_set` (`ran=2`) |
| `PROBE-IMPL-14` | `…#IMPL-14` | match | `test_review_lifecycle_enumerates_every_guard_accepted_prefix` (`ran=3`) |
| `PROBE-IMPL-15` | `…#IMPL-15` | match | `test_step_1_1_obligates_one_expected_effects_row_per_op_nn` (`ran=4`) |
| `PROBE-A1` | `…#IMPL-1` | match | `test_a_card_verification_fenced_at_four_to_seven_spaces_closes_nothing`, `test_a_fence_nested_in_a_list_item_closes_nothing`, `test_an_indented_closer_must_still_match_and_be_long_enough`, `test_visible_lines_strips_a_fence_at_every_indentation` (`ran=356`) |
| `PROBE-B1` (WS-A) | `…#IMPL-2` | match | `test_a_non_iv_finding_row_does_not_license_a_downgrade`, `test_a_ref_inside_a_sentence_is_not_a_naming_cell`, `test_an_incidental_in_prose_mention_does_not_license_a_downgrade` (`ran=356`) |
| `PROBE-B2` (WS-A) | `…#IMPL-2` | **mismatch** | predicted `test_the_contract_states_the_naming_cell_rule`; actual **also** `test_the_recorded_family_maximum_matches_a_live_remeasure` (`ran=356`) |
| `PROBE-C1` (WS-A) | `…#IMPL-3` | match | `test_active_at_ref_separates_an_absent_path_from_a_wedged_git`, `test_check_fails_when_the_immutability_lookup_times_out` (`ran=356`) |
| `PROBE-B1` (WS-B) | `…#IMPL-5` | match | `test_a_baseline_command_that_hangs_is_refused_before_anything_is_written`, `test_a_command_hanging_inside_the_mutation_window_is_refused_and_restores` (`ran=34`) |
| `PROBE-B2` (WS-B) | `…#IMPL-5` | match | `test_the_mutation_arrives_on_a_new_inode_rather_than_in_place` (`ran=34`) |
| `PROBE-B3` (WS-B) | `…#IMPL-5` | match | `test_a_signal_inside_the_mutation_window_leaves_the_target_byte_identical` (`ran=34`) |
| `PROBE-F-11` | `…#IMPL-11` | match | `test_dropping_the_citation_from_any_one_obligated_skill_reddens_the_sweep`, `test_every_skill_that_reads_unauthored_content_cites_the_boundary` (`ran=68`) |
| `PROBE-F-12A` | `…#IMPL-12` | match | `test_every_documented_report_template_passes_the_lossless_check`, `test_template_skills_unions_the_emitters_with_the_delivery_chain` (`ran=20`) |
| `PROBE-F-12B` | `…#IMPL-12` | match | `test_every_documented_report_template_passes_the_lossless_check`, `test_every_template_pairs_each_finding_row_with_an_expected_effect` (`ran=20`) |
| `PROBE-F-16` | `…#IMPL-16` | match | `test_a_deferral_is_a_row_rather_than_prose`, `test_a_partial_run_is_not_a_deferral`, `test_the_deferral_closes_and_reopens_nothing`, `test_the_two_empty_cases_carry_different_handoff_shapes` (`ran=68`) |
| `PROBE-C1/C2/C3` (WS-C) | `…#IMPL-6` | match (hand-measured) | C1: 7 named tests; C2: 3; C3: `a declared preview script must be a contained script, not a node option or an outside path` |

**On the one mismatch, recorded as a mismatch rather than rounded up.** `PROBE-B2` (WS-A) reverts a
sentence in `references/review-lifecycle.md`. Its guard *was* proven — the predicted test reddened —
but the file sits on 16 skills' mandatory invocation path, so removing bytes from it also breaks
`test_the_recorded_family_maximum_matches_a_live_remeasure`, which compares `invocation_bytes()`
against the fixture byte-exactly. The prediction was incomplete, not the fix. The same round shows
the remedy: every probe that scoped its command to the module carrying the guard (`ran=68`, `ran=20`,
`ran=34`) matched, while the full-suite probes on mandatory-path files did not. Recorded as a gotcha
in CLAUDE.md.

**Two probes could not be validated by the runner at all.** `tools/probe_runner.py` resolves
predicted test names only under `tests/`, so both `design-prototype` cards were `refused` with
`predicted-test-unknown`. They were measured by hand instead — snapshot, byte-exact payload, Node
command, reddened set, restore, `cmp` — and both matched their predictions exactly with a
byte-identical restore. No Python test name was fabricated to get the specs accepted.

## Architectural changes

- **`Artifact.finding_refs` → `Artifact.downgrade_refs`.** The set never meant "refs mentioned in
  findings"; it meant "refs licensed to reopen a verified card". Its two consumers were both inside
  `_silent_downgrades`, verified before the rename.
- **`_active_at_ref` joins the `(value, errors)` convention** already used by `_default_base` and
  `_changed_paths`. All five `_git` call sites now route a timeout into the error list; the sweep,
  not the single site, was the deliverable, because this was the third round of finding them one at
  a time.
- **A discovery-derived obligation sweep** (`IMPL-11`) for the untrusted-content boundary, in the
  `version_display_defects` shape: the predicate names the obligated set, so a skill added later is
  covered the moment it exists.
- **`TEMPLATE_SKILLS` is derived, not literal** (`IMPL-12`) — the union of `findings_emitters()` and
  the delivery chain.
- **A second, in-process CLI harness for `tools/probe_runner.py`**, mirroring the guard's
  `run_guard_in_process`. Both shapes are kept deliberately.
- **A deferral row in `outcome-review`** — the eligible-set-empty case now leaves state the graph
  can see, using existing emission machinery and adding no registry.

## Warnings

- **`delivery` has 717 B of context headroom** (start-impl at 77,283 B against 78,000 B) — the
  tightest figure this fixture has recorded. By the fixture's own `headroom_rule` that is noise, not
  budget. The next mandatory-path addition to any delivery skill should re-floor to 86,000 B rather
  than spend it. Re-flooring with no breach is the operator's call, so it was left as recorded.
- **`review` has 3,328 B** against the 62,000 B ceiling `IMPL-10` set. Applying `headroom_rule` to
  the new maximum would give 65,000 B; the operator chose 62,000 B deliberately and it breaches
  nothing.
- **`shellcheck` is not installed on this host**, so that documented gate could not be run. No `.sh`
  file changed in either round, so the gate had no subject — but it was not executed, and that is
  stated rather than implied.
- **`ruff`, `mypy` and `coverage` are absent from this host's default Python 3.14**; they were run
  from a throwaway venv under the scratchpad. No repository file was touched to arrange it.
- Coverage floors moved twice in one round (47 → 81 → 83 for `tools/*`). The second move was forced:
  `IMPL-5`'s new CLI code is exercised only through a real subprocess, which coverage cannot see, so
  `tools/*` fell to 77% and breached the floor `IMPL-8` had just set. The floor was not lowered.

## CLAUDE.md Changes Made

- `## Current state`: the v11 entry now records that all six criticals and ten mediums are
  implemented and awaiting independent verification, with a one-line summary of each change.
- `## Quality gates`: coverage floors 82 → 91 and 47 → 83, mirrored byte-identically into
  `AGENTS.md`, `README.md` and `.github/workflows/tests.yml`.
- `## Gotchas`, six new entries: a probe on a mandatory-path file also reddens the byte-exact budget
  test (scope the command instead); `probe_runner` is Python-only and a Node probe is measured by
  hand; the quality-gate block lives in three files that must stay byte-identical; a CLI tested only
  through a subprocess is invisible to coverage; and `git merge-base origin/main HEAD` resolves to
  `HEAD` on a push to `main`, so it is not a safe universal CI base.

## Deviations from plan

1. **`IMPL-9`'s first implementation was a regression, corrected at integration.** The agent removed
   `github.event.before` entirely, so `git merge-base origin/main HEAD` resolved to `HEAD` on every
   push to `main` — a zero-diff base with no immutability coverage at all, strictly worse than the
   `HEAD^` it replaced. The finding's own recommendation says merge-base is for the
   `before`-**unavailable** cases. Restored `before` as the push path, kept merge-base as the
   fallback, made an unresolvable base fail the step, and made a base equal to `HEAD` announce itself
   with `::notice::` rather than pass silently.
2. **`test_ci_runs_the_lossless_guard` was rewritten**, which no card planned. It pinned the old
   workflow shape and correctly went red when `IMPL-9` landed. It now forbids single-commit ancestry
   **as a class** (`HEAD^`, `HEAD~1`, `HEAD~"1"`, `HEAD^1`) rather than the one spelling that
   happened to be there, and asserts the merge-base, PR-base and announced-empty-range paths.
3. **`IMPL-8`'s CLAUDE.md mirror was deferred to integration** by the guide, because `CLAUDE.md` was
   Workstream F's file in Round 1. Integration also discovered the block is mirrored in **three**
   files, not one.
4. **`IMPL-10` removed both inlined headroom figures**, not only the stale one the finding named.
   The card's own contract assertion says the gotcha "must not carry an inlined headroom byte
   literal" without qualifying which, and leaving `design`'s figure would have left the new test
   asserting a special case.
5. **`IMPL-15` chose the keyed predicate over the card's named fallback**, because the predicate
   resolved unambiguously against both `impl-guide` (true) and `start-impl` (false).
6. **`IMPL-4` also rejects an empty `--base` for the `open` command**, not only `check`. The two
   share the argument and the same fold; gating the fix to `check` would have left the sibling open.
7. **The guide named `tests/fixtures/context-budget.json`;** the real path that `load_fixture()`
   resolves is `tests/fixtures/skill-behaviour/context-budget.json`. The guide was wrong, the
   implementation used the real path.
8. **A vacuous fixture was caught and replaced during `IMPL-1`, by its own author.** The first
   fixture indented the whole block, which is inert for a *second* reason — every lifecycle heading
   regex is column-anchored, so `## Card verification` at 4 spaces is invisible with or without the
   fence rule — and it passed with the fix reverted. It was measured, then replaced with indented
   fence *markers* around column-0 content, the shape that actually leaks. This is the sixth
   instance of the vacuous-guard class this repository has recorded, and the first caught before
   shipping rather than by the next audit.

## Failed / skipped cards

None. All 17 cards implemented; every DoD item is met on the final tree.

Four DoD items read as unmet in the Round 2 agent reports; all four were the *same* deliberate
expected red. `tests/fixtures/skill-behaviour/context-budget.json` was frozen for Round 2 on purpose,
because two agents moved mandatory-path bytes concurrently and neither could leave it correct
without racing the other. `IMPL-17` closed it at integration, and the final tree is green.

## Follow-up
- Run `/impl-verify` to check DoD compliance independently.
- Run `/outcome-review`, then `/redo-code-review`.
- **Version bump not taken.** This round is a behaviour-changing bug-fix round (a patch bump to
  `5.10.2` would be the reading), but `start-impl` requires the operator to approve a bump and no
  approval was given, so `version.txt` and `CHANGELOG.md` are untouched.

## Handoff
- Source: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`
- Scope: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-1`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-2`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-3`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-4`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-5`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-6`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-7`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-8`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-9`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-10`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-11`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-12`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-13`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-14`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-15`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-16`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-17`
- State: `implemented`
- Evidence: `f03030d` and `15e67fd`; `python3 -m unittest discover -s tests -t .` → 362 tests, OK
- Next: `/impl-verify docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`
