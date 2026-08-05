# Implementation Report — stop parsing Markdown, and make partial coverage a failure

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md`
- **Source report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md`
- **Result commit:** `b25801a` (cards), plus the integration commit this report is staged with
- **Toolkit version:** 5.10.1
- **Runtime and workspace mode:** Claude Code. `Workflow` was used (standing ultracode opt-in, stated
  rather than assumed); **single sequential agent**, as the plan required — both cards write
  `references/finding_guard.py` and `tests/test_finding_guard.py`. Shared working directory,
  orchestrator integrates and commits.
- **Reasoning tier applied:** `high` → **Opus 5** at effort **`xhigh`**, resolved per card by
  `Workflow`'s `effort` parameter. `IMPL-2` was planned `standard` and the guide knowingly kept the
  mixed bundle, naming `IMPL-2` as the card paying the uplift and the round boundary as the cost a
  split would have carried. Integration ran in the orchestrating session, **Opus 5** at **`xhigh`**.
  No degradation, no off-table pair.
- **Agent base:** `cc82414`, as expected.
- **Baseline tests:** 446 · **After the two cards:** 458 (+12) · **Final tests:** 465 (+19, the last
  7 from integration). Counted from the artifact — `def test_` across `tests/` at `cc82414`,
  `b25801a` and the working tree — because the baseline figure this report first carried was
  inherited rather than measured, and it was wrong.
- **Branch coverage:** `references/finding_guard.py` 93% (floor 91) · `tools/*` 88% (floor 83)
- **Total cards:** 2 | ✅ 2 | ❌ 0

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-1` | implemented | `b25801a`; `PROBE-P1`/`P2` under-predict, `P3`/`P4` match; all seven fence symbols verified absent by the orchestrator |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-2` | implemented | `b25801a`; `PROBE-P5` match; refusal reproduced independently on all three routes |

## What `IMPL-1` actually removed

`FENCE`, `_opens_fence`, `_is_closer`, `_fence_scan`, `_indent_width`, `CLOSER_INDENT_TOLERANCE` and
`TAB_STOP` are gone — verified by the orchestrator as `hasattr(GUARD, name) is False` for all seven,
not by reading the diff. An `ast` walk over the module finds **0** `.splitlines()` call nodes, which
is `IV-05`'s half and the one the guide warned would survive a partial change.

What replaced them owns no rule: `_read_markdown` runs markdown-it-py's block pipeline and takes both
the line array and the quoted set from the token stream; `_drop_quoted` and `_visible_lines` are
selection, not parsing. The seventh payload — a fence inside a list item, closed at column 0 — now
returns `['- item', '']`, so the `## Findings` heading it used to leave live is quoted, as a renderer
shows it.

A missing dependency fails loud on the first line with the install instruction and never falls back;
the orchestrator reproduced that path directly rather than trusting the test.

## Corpus and open count

`check --root . --base HEAD` → `ok (361 findings, 176 cards, 181 open); compared 361 of 361`. The
open count is **unchanged at 181** and every artifact was compared, which is `IMPL-2`'s own DoD
measured against the round that added it.

## Probe results

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-P1` | `#IMPL-1` | under-prediction | 14 reddened, 9 predicted, **0 predicted-but-not-reddened** |
| `PROBE-P2` | `#IMPL-1` | under-prediction | 6 reddened, 4 predicted, **0 predicted-but-not-reddened** |
| `PROBE-P3` | `#IMPL-1` | match | `test_no_fence_parsing_code_of_this_repository_survives`, `test_the_committed_corpus_carries_the_line_model_defect`, `test_the_line_model_is_commonmarks_and_not_pythons` |
| `PROBE-P4` | `#IMPL-1` | match | `test_a_missing_parser_fails_loud_once_and_never_falls_back` |
| `PROBE-P5` | `#IMPL-2` | match | `test_a_partially_reached_corpus_is_refused_and_names_the_gap` |
| `PROBE-U1` | integration | match | `test_a_baseline_selecting_no_tests_is_refused_not_measured`, `test_a_baseline_that_failed_to_import_is_refused_not_measured`, `test_every_refusal_code_is_both_documented_and_emitted` |
| `PROBE-U2` | integration | match | `test_a_collapse_under_the_mutation_alone_is_refused_and_restores`, `test_every_refusal_code_is_both_documented_and_emitted` |
| `PROBE-U3` | integration | match | `test_a_python3_without_the_parser_is_warned_about_and_still_links` |

Both under-predictions are strict supersets: every predicted name reddened, plus five and two more.
That is the harmless direction — the guards catch more of the invariant than the spec claimed — and
it is reported as a mismatch rather than smoothed over, because the runner treats a prediction as a
claim.

### The first run of `P1`–`P5` was not a measurement, and is recorded as such

Run as written, all five returned `mismatch` with an empty reddened set and `ran=1`. The commands
said `python3 -m unittest …`, and this round had just made `markdown-it-py` a **runtime** dependency
of the module under test — the system `python3` does not carry it, so both runs of every probe died
in the loader and the difference of two identical collapses is empty. Five non-measurements printed
as five results. Re-run with an interpreter carrying the dependency, they produced the table above.

## Integration fixes — the round's own breakage, repaired in the round

Introducing the runtime dependency broke two things outside the cards' scope. Both are this round's
doing, so both are fixed here rather than filed.

1. **`tools/probe_runner.py` read a non-measurement as a measurement.** Now refused on both sides:
   `baseline-uncollected:` when the run before the mutation never reached the tests, and
   `probed-uncollected:` when the mutation is what collapsed it. The second half is the one a fix
   derived from the reproduction would have missed — the measured input collapsed symmetrically —
   and it is the worse half, because only one side collapsing yields a *non-empty* difference naming
   `unittest.loader._FailedTest` as though it were an assertion. Two `unittest` collapse shapes are
   recognised (a loader `_FailedTest`, and `Ran 0 tests`); the docstring says plainly that another
   runner's collapse is not covered.
2. **The documented install path stopped yielding a working guard.** README said clone and run
   `install.sh`, which was a complete install until this round. It now names the dependency, and
   `install.sh` warns — never fails — when the `python3` it finds cannot import it.

Each addition carries a contract assertion in the same change and a revert probe that settles it
(`PROBE-U1`/`U2`/`U3`, all match). The two-direction vocabulary sweep already in
`tests/test_probe_runner.py` binds the new refusal codes to the module docstring in both directions
without being asked to.

The install-warning test drives `install.sh` with a **shim `python3` on `PATH`**, one exiting 0 and
one exiting 1, rather than reading the host interpreter — which has the dependency on CI and may not
have it locally, so reading it either way would make one of the two directions vacuous.

## Deviations from plan

1. **The guide asked for a corpus differential test; the implementation delivered a stronger one.**
   `test_every_tracked_artifact_agrees_with_the_rendered_document` compares against the renderer
   rather than against the retired scanner — the retired scanner is exactly the thing whose answers
   were wrong seven times, so agreeing with it would have pinned the defect.
2. **`IMPL-2`'s NFD question was answered with a refusal, not normalisation**, as the card allowed.
   An accented filename is ordinary in this operator's repositories, and a refusal naming the
   unreached path is diagnosable in one read, where a normalisation would silently paper over the
   two other routes that reach the same partial state.
3. **Three integration fixes were made beyond the two cards** — listed above with their probes. They
   repair breakage this round introduced; none of them changes what either card does.

## Warnings

- **`shellcheck` is not installed here**, so that documented gate did not run — and this round
  edited `install.sh`. It is the one gate whose subject changed and whose execution cannot be
  claimed. CI runs it.
- The Node gates were not re-run: no file under `design-prototype/` was touched.
- `coverage` and `markdown-it-py` are absent from the system `python3`; every gate above ran from a
  scratchpad venv, which is now a precondition rather than a convenience.

## Follow-up
- `/impl-verify` on the guide named above.
- Version stays at `5.10.1`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-2`
- State: `implemented`
- Evidence: `b25801a`; 465 tests OK; 8 probes, 6 match / 2 strict under-prediction
- Next: `/impl-verify docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md`
