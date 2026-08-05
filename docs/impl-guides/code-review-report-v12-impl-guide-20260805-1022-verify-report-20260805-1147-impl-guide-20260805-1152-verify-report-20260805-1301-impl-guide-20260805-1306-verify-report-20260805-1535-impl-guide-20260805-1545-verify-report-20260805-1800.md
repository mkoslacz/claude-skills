# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-05 17:52:28
- **Branch:** main
- **Commit:** `3cea08449c3ce877856d494ab8bed0adcc434ab2` — feat: one line model, one answer about what a reader is shown [IMPL-1..IMPL-7]
- **Impl guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-impl-report-20260805-1730.md`
- **Source reports:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.10.1
- **Reasoning tier applied:**
  - This verification: tier `high`, resolved to **Opus 5**. The floor holds — the strongest tier any
    card was implemented at was `high`, and `economy` is forbidden for a verification card outright.
    The effort half was **not carried on this round's launch call**: the orchestrator used the call
    that carries no per-agent `effort` parameter, so per `references/runtime-execution.md` the effort
    is inherited from the orchestrating session's own live value. That value is not observable from
    inside a launched agent, so it is **recorded as inherited-and-unobserved rather than invented**,
    and no substitute model was chosen to make the pair look resolved.
  - Implementation, read from the implementation report: Round 1 `standard` and Round 2 `high`, both
    resolved to **Opus 5** at effort `xhigh` per agent via `Workflow`; integration in the
    orchestrating session, **Opus 5** at `xhigh`. Workstream A was a knowingly-kept mixed bundle —
    `IMPL-7` is a `standard` card uplifted to `high` — which the report names, as the mixed-bundle
    rule requires.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 7 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 32 |
| DoD points met | 32 (100%) |
| Tests required | 7 (one revert-probe set per card) |
| Tests existing | 7 (100%) |
| Tests passing | 506 / 506 |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 91) · `tools/*` 89% (floor 83) |
| Mutation score (changed files) | N/A — no mutation tooling configured |
| New findings (holistic audit) | 1 |

## Completion score: 100%

Calculate: (7 * 1.0 + 0 * 0.5) / (7 - 0) * 100 = 100%. The one finding below is holistic and
downgrades no card.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-1` | verified | `3cea084`; AST sweep over `references/finding_guard.py` yields **0** `splitlines()` call nodes and `_visible_lines(content: str)`; re-measured the `CR-05` gate against `parse_artifact` on all eight breaks plus a newline control — agreement 9/9, U+2028 reports 1 field and INACTIVE; `PROBE-VK-SECOND-LINE-MODEL` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-2` | verified | `QUOTED_BLOCKS` holds `html_block`; re-measured a `## Card verification` table inside `<!-- -->`, `<pre>`, `<script>`, `<style>` and `<textarea>` — renderer emits no `<h2>` and `parse_artifact` returns `verifications={}` in all five; open-count delta re-derived by restoring the two-element set in-process: **199 → 199**, symmetric difference empty on open findings, findings, cards and active artifacts; `PROBE-VA-QUOTED-BLOCKS` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-3` | verified | rebuilt the NFD fixture by hand under `core.precomposeunicode` `true` **and** `false` — both exit 1 with `reached only 2 of the 3`; `PARTIAL_REACH_CAUSES` carries three causes asserted against the routes both ways; `PROBE-VB-NO-RELATIVE` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-4` | verified | drove `uncollected_reason` with five real command outputs — absent interpreter, shell error, non-`unittest` runner, total silence, SIGKILL — all refused; a real `discover` run with one unimportable module among four is **measured** (`ran=16`, `collapsed=1`) and the all-broken control is refused (`ran=4`); `PROBE-VI-NO-COMPLETION-LINE` and `PROBE-VJ-OVER-REFUSAL` match and redden disjoint sets |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | verified | `markdown-it-py>=3,<5`; all three publishers read `python3 -m pip install markdown-it-py` — README `## Installation`, `install.sh`'s warning, and the guard's `ImportError` message — and the test asserts the publisher **set**, not two names; `PrivateSurfaceTests` derives the surface from the guard's own AST both ways; `PROBE-VG-README-INSTALL` and `PROBE-VH-GUARD-MESSAGE` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-6` | verified | the concurrency rule has exactly one home (`references/review-lifecycle.md`), asserted as a one-element list; the seven-column gate derives its vocabulary from `probe_runner.REQUIRED_FIELDS` and both delivery templates; `PROBE-VE-CONCURRENCY` match (3 tests), `PROBE-VF-FOUR-COLUMN` strict under-prediction (5 reddened, 4 predicted, zero misses), and `PROBE-VL-THIS-REPORTS-OWN-TABLE` giving the forward rule its first live subject — this report; budget fixture re-measured and green in the 506 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-7` | verified | both iterated constants are now derived — `RETIRED_SYMBOLS` against the retirement commit's own diff, the payload record against `quoting_fixtures()` — and `PROBE-VC-RETIRED-SYMBOL` / `PROBE-VD-PAYLOAD-ENTRY` each redden exactly their own test and no other; the nesting branch is documented as defensive **and** measured over the corpus by `test_no_quoted_range_overlaps_or_runs_past_the_document` |

---

## Probe results

Twelve probes re-executed independently by this verification, serially, in one shared tree with no
other agent running — the rule `IMPL-6` added. Every one ran through
`tools/probe_runner.py --spec …`; none was hand-driven. `$PY` below is
`/private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/56a1cfd6-61a1-4f55-8718-72449090f494/scratchpad/venv-d/bin/python`,
the venv interpreter that carries `markdown-it-py` and `coverage`; the system `python3` on this host
carries neither and would collapse every run in the loader. `git status --porcelain` was empty after
each spec.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-VK-SECOND-LINE-MODEL` | `IMPL-1` | `references/finding_guard.py` | `return _drop_quoted(*_read_markdown(content))` → `return _drop_quoted(*_read_markdown("\n".join(content.splitlines())))` | `$PY tools/probe_runner.py --spec probe-V-K.json --root .` | match | `test_no_fence_parsing_code_of_this_repository_survives`, `test_the_handoff_gate_reads_what_the_graph_reads`, `test_the_helper_reads_the_same_document_as_the_production_path` (ran=3) |
| `PROBE-VA-QUOTED-BLOCKS` | `IMPL-2` | `references/finding_guard.py` | `QUOTED_BLOCKS = frozenset({"fence", "code_block", "html_block"})` → `QUOTED_BLOCKS = frozenset({"fence", "code_block"})` | `$PY tools/probe_runner.py --spec probe-V-A.json --root .` | match | `test_a_card_verification_no_reader_is_shown_closes_nothing` (ran=5) |
| `PROBE-VB-NO-RELATIVE` | `IMPL-3` | `references/finding_guard.py` | `"--no-relative",` → *(deletion)* | `$PY tools/probe_runner.py --spec probe-V-B.json --root .` | match | `test_diff_relative_no_longer_empties_the_changed_set` (ran=2) |
| `PROBE-VI-NO-COMPLETION-LINE` | `IMPL-4` | `tools/probe_runner.py` | `if ran is None:` → `if ran is None and False:` | `$PY tools/probe_runner.py --spec probe-V-I.json --root .` | match | `test_a_baseline_from_a_runner_this_one_cannot_read_is_refused`, `test_a_baseline_the_shell_never_ran_is_refused`, `test_a_baseline_whose_interpreter_does_not_exist_is_refused`, `test_every_reason_the_function_can_return_is_measured_here` (ran=64) |
| `PROBE-VJ-OVER-REFUSAL` | `IMPL-4` | `tools/probe_runner.py` | `if collapsed >= ran:` → `if collapsed >= 1:` | `$PY tools/probe_runner.py --spec probe-V-I.json --root .` | match | `test_a_run_that_executed_is_classified_as_collected`, `test_one_unimportable_module_among_many_is_measured_not_refused` (ran=64) |
| `PROBE-VG-README-INSTALL` | `IMPL-5` | `README.md` | `python3 -m pip install markdown-it-py` → *(deletion)* | `$PY tools/probe_runner.py --spec probe-V-G.json --root .` | match | `test_every_publisher_of_the_install_command_agrees`, `test_readme_publishes_an_install_command_for_the_declared_dependency` (ran=14) |
| `PROBE-VH-GUARD-MESSAGE` | `IMPL-5` | `references/finding_guard.py` | `"Install it with: python3 -m pip install markdown-it-py",` → `"Install it with: pip install markdown-it-py",` | `$PY tools/probe_runner.py --spec probe-V-G.json --root .` | match | `test_every_publisher_of_the_install_command_agrees`, `test_the_published_command_targets_the_interpreter_install_sh_probes` (ran=14) |
| `PROBE-VE-CONCURRENCY` | `IMPL-6` | `references/review-lifecycle.md` | the seven-line `- **A probe mutates the working tree, so probes never run concurrently against a shared one.**` bullet → *(deletion)* | `$PY tools/probe_runner.py --spec probe-V-E.json --root .` | match | `test_the_probe_concurrency_rule_has_exactly_one_home`, `test_the_probe_contract_forbids_a_shared_tree`, `test_the_rule_sits_in_the_section_that_owns_the_probe_contract` (ran=40) |
| `PROBE-VF-FOUR-COLUMN` | `IMPL-6` | `start-impl/SKILL.md` | the documented seven-column probe header → a four-column `Probe / Card / Verdict / Reddened` header | `$PY tools/probe_runner.py --spec probe-V-E.json --root .` | mismatch | `test_a_four_column_probe_table_is_a_defect`, `test_a_probe_table_written_since_head_carries_the_documented_columns`, `test_the_committed_corpus_carries_the_defect_this_rule_post_dates`, `test_the_documented_columns_cannot_collapse`, `test_the_documented_template_row_passes_both_predicates` (ran=40) |
| `PROBE-VC-RETIRED-SYMBOL` | `IMPL-7` | `tests/test_finding_guard.py` | `"FENCE",` → *(deletion)* | `$PY tools/probe_runner.py --spec probe-V-C.json --root .` | match | `test_no_fence_parsing_code_of_this_repository_survives` (ran=2) |
| `PROBE-VD-PAYLOAD-ENTRY` | `IMPL-7` | `tests/test_finding_guard.py` | the whole `"v12 IV-02 HTML comment": ("HTML_BLOCK_QUOTE", …)` entry → *(deletion)* | `$PY tools/probe_runner.py --spec probe-V-C.json --root .` | match | `test_every_recorded_payload_agrees_with_the_renderer` (ran=2) |
| `PROBE-VL-THIS-REPORTS-OWN-TABLE` | `IMPL-6` | this report, staged | this table's seven-column header → a four-column `Probe / Card / Verdict / Reddened (set difference)` header | `$PY tools/probe_runner.py --spec probe-V-L.json --root .` | match | `test_a_probe_table_written_since_head_carries_the_documented_columns` (ran=5) |

`PROBE-VL-THIS-REPORTS-OWN-TABLE` is worth its own sentence, because it is the first time the forward
half of `IMPL-6`'s gate has had a subject at all. That rule sweeps artifacts added under `docs/`
since `HEAD`, and the implementation report correctly noted the set was **empty at emission by
construction** — nothing new existed yet. This report, staged, is the first such artifact. Dropping
one column from its table reddens exactly the forward rule and nothing else, so the rule is not
merely well-anchored in its two predicates; it demonstrably bites on a real report.

`PROBE-VF-FOUR-COLUMN` is the one non-`match`, and it is a **strict under-prediction of mine, not a
defect of the implementation**: I predicted four tests and five reddened, with zero
predicted-but-not-reddened. The fifth is
`test_a_probe_table_written_since_head_carries_the_documented_columns`, and the reason is
instructive — mutating only `start-impl/SKILL.md` makes the two delivery templates disagree, so
`documented_probe_columns()` fails its own cross-template equality *inside every one of the five
tests that call it*. The gate is therefore stronger than my prediction, not weaker. A prediction
naming all five, or a payload mutating both templates together, would have matched.

---

## Per-card verification

### IMPL-1 — Delete the second line model ✅

**Status:** `_visible_lines` takes content, no second line model survives anywhere in the guard, and
the `CR-05` documented-template gate now rejects the exact Handoff it used to pass.

**DoD checklist:**
- [x] one line model: no code path reaches a parse whose line array came from `str.splitlines()` —
      independently re-measured with an AST walk over `references/finding_guard.py`: **0**
      `splitlines()` `ast.Call` nodes, and `inspect.signature(_visible_lines)` is `(content: str)`.
      The module's one surviving `"\n".join(...)` is `_parse_cards`' `segment` at
      `references/finding_guard.py:543`, which feeds `_extract_refs` — a regex over text, not a
      parse — and whose input array came from `_read_markdown` in the first place.
- [x] the `CR-05` gate rejects a Handoff whose bullets are joined by U+2028 — re-measured directly
      rather than read: for each of the eight `str.splitlines()`-only breaks, `handoff_fields`
      (the gate) and `parse_artifact` (the graph) return the **same** field set, 1 field, and the
      artifact is INACTIVE. The `"\n"` control returns all five and is active. 9/9 agree.
- [x] an assertion compares the helper and the production path on all eight characters —
      `tests/test_finding_guard.py::test_the_helper_reads_the_same_document_as_the_production_path`
      runs three legs per character, the third reconstructing the retired entry point so the fixture
      cannot be merely *shaped* like the failure; and
      `tests/test_lightweight_contract.py::test_the_handoff_gate_reads_what_the_graph_reads` asserts
      the gate/graph agreement per separator with the newline control beside it.
- [x] `check --root . --base HEAD` still `ok`; open count before and after — re-run here:
      `ok (379 findings, 183 cards, 199 open); compared 365 of 365`, exit 0. The report's before/after
      claim of 199/199 is confirmed under IMPL-2 below by a direct in-process delta.
- [x] full suite green; `ruff`, `mypy` clean — 506 tests OK; `ruff format --check` 105 files already
      formatted; `ruff check` all passed; `mypy` no issues in 4 source files.

**Tests:** Unit ✅ (the two agreement tests above, plus
`test_the_committed_corpus_carries_the_line_model_defect`, which pins the payload's shape to a
tracked guide). Integration ✅ (`parse_artifact` end-to-end per separator). E2E N/A.

**Edge cases:**
- ✅ all eight `splitlines`-only breaks — swept, not sampled.
- ✅ the `"\n"` control — without it the empty answers would be indistinguishable from a fixture that
  never parses.
- ✅ `visible()` in the test module now *refuses* a line carrying one of the eight breaks, so the
  retired entry point cannot be reintroduced through a test helper either.

**Architecture:** ✅ the change is inside the guard's parse layer; both call sites moved with it.

**Notes:** `_visible_lines` now has no caller inside `references/finding_guard.py` — its two callers
are test modules. That is what the card asked for (one line model, callers updated) and is not a
deviation.

---

### IMPL-2 — Stop deciding what a reader sees with an allowlist ✅

**Status:** `html_block` is in `QUOTED_BLOCKS`, the five HTML shapes are inert, the decision *not* to
invert the allowlist is stated with its reason, and the corpus did not move.

**DoD checklist:**
- [x] a lifecycle table inside an HTML comment creates no identity, asserted against the renderer —
      re-measured: `markdown_it.MarkdownIt("commonmark").render()` emits **no** `<h2>` and
      `parse_artifact` returns `verifications={}`. The repository's own assertion
      (`test_a_lifecycle_table_inside_an_html_block_closes_nothing`) carries a control built from the
      same template with both delimiters emptied, which *does* register the verification — so the
      empty results are the block type working rather than a table that never parses.
- [x] the same for `<pre>`, `<script>`, `<style>`, `<textarea>` — re-measured all four independently:
      renderer `<h2>` count 0, `verifications={}`, heading absent from `_visible_lines`, artifact
      still active in every case.
- [x] the open-count delta over this repository is reported with the artifacts that moved — the
      strongest available measurement, taken here rather than trusted: `analyze()` was run twice in
      one process, the second time with `QUOTED_BLOCKS` restored to the two-element set. **199 open
      both ways**, and the symmetric difference is empty for the open set, the finding set, the card
      set and the active-artifact set. Zero artifacts moved. The 25
      `<!-- start-impl-record-evidence: … -->` blocks carried no lifecycle identity, so bringing them
      into the quoted set took nothing away.
- [x] changing the preset reddens at least one test —
      `test_the_parser_is_configured_as_the_commonmark_preset` compares the *configuration* (options
      plus the active core, block and inline rule lists) rather than the name, asserts equality
      against both `MarkdownIt("commonmark")` and `MarkdownIt()`, and asserts **inequality** against
      `zero`, `js-default` and `gfm-like`. That last half is what makes it capable of failing; the
      spelling change `IV-07` measured genuinely reddens nothing because the two are the same parser.
- [x] full suite green.

**Tests:** Unit ✅. Integration ✅ (`parse_artifact` per delimiter). Corpus ✅ — two sweeps hold the
set from both sides: a renderer differential over every tracked `*.md` fails when a type *missing*
from the set leaves quoted text live, and `test_no_line_a_reader_is_shown_is_quoted` fails when a
type *wrongly in* it swallows a line the parser handed to an `inline` token.

**Edge cases:**
- ✅ all five HTML block openers.
- ✅ the un-delimited control.
- ✅ the artifact stays active — proving the block *closed* rather than swallowing the document.

**Architecture:** ✅ the set stays an allowlist, and the module says so and says why: deriving
quoted-ness from the renderer would mean rendering twice and mapping HTML back to source lines,
which is a rule of ours about HTML instead of a rule of ours about Markdown. The card asked for a
decision and a statement of it; both exist.

---

### IMPL-3 — Make the reach guards fire off macOS, and close the third route ✅

**Status:** the normalisation mismatch is constructed rather than provoked, `diff.relative` is pinned
at the call site, and the message names three causes asserted against three routes.

**DoD checklist:**
- [x] the NFD guard fails without the fix on a platform where `core.precomposeunicode` is unset —
      demonstrated by unsetting it, not by reasoning, and re-demonstrated here: I rebuilt the fixture
      by hand (write the decomposed name to the worktree, exclude it, `hash-object -w`, then
      `update-index --cacheinfo` under the precomposed name) and ran the shipped `check` under
      `core.precomposeunicode` `true` **and** `false`. Both exit 1 with
      `reached only 2 of the 3 lifecycle artifacts`. The fixture no longer depends on the option, and
      the repository's own test sweeps both settings as separate routes.
- [x] a test covers `diff.relative=true` and fails without the change —
      `test_diff_relative_no_longer_empties_the_changed_set` asserts the *same* outcome from both
      settings rather than a difference between them; `PROBE-VB-NO-RELATIVE` reddens exactly it.
- [x] the message names all three causes — `PARTIAL_REACH_CAUSES` holds three, and the sweep asserts
      the cause set against the route set **both ways**: a cause with no route fails the set
      comparison, a route with no cause fails the per-route `assertIn`, and emptying the tuple fails
      both.
- [x] full suite green.

**Tests:** Unit N/A. Integration ✅ — four routes (symlinked directory, NFD under precomposing Git,
NFD under non-precomposing Git, partially ignored tree), each asserting the count, the unreached
path, and its own cause clause.

**Edge cases:**
- ✅ `diff.relative` both `false` and `true`.
- ✅ the mechanism chosen is pinning rather than refusing, and the module says why: an operator's own
  `diff.relative` preference keeps working everywhere else, and `status --porcelain` needs no
  equivalent because it always prints repository-root-relative paths.

**Architecture:** ✅ the pin is on the one call that needed it, with the reason recorded at the call.

---

### IMPL-4 — Derive the uncollected refusal from the invariant it states ✅

**Status:** both directions are derived from the invariant and both were re-measured here against
real command output rather than against fixtures.

**DoD checklist:**
- [x] a command that produces no completion line is refused, with a test per cause — re-measured by
      running the commands: `python3.99 -m unittest …` (absent interpreter), a nonexistent command
      (shell error), `echo 'ok 1 - some tap output'` (non-`unittest` runner), `true` (total silence)
      and a self-`SIGKILL` (killed process). All five refuse, all five with the general-case reason.
      The function's shape is now "default is refusal; the only way out is positive evidence", with
      the two named shapes demoted to recognised sub-cases.
- [x] a discover run with one unimportable module among many is **measured**, not refused — built a
      temporary tree with three good modules (15 tests) and one that raises on import: `ran=16`,
      `collapsed=1`, `uncollected_reason` returns `""`. The all-broken control (`ran=4`,
      `collapsed=4`) is refused. The rule is a proportion against the run's own reported count, so it
      needs no knowledge of how large the suite should be.
- [x] the existing four uncollected tests still pass — green inside the 506.
- [x] the two-direction refusal-vocabulary sweep still holds —
      `test_every_reason_the_function_can_return_is_measured_here` compares the reasons extracted
      from the shipped function against the reasons the measured outputs actually produce, with a
      non-empty anchor on both halves; `PROBE-VI` reddens it.
- [x] full suite green.

**Tests:** Unit ✅. Integration ✅ (real subprocess output, not synthesised strings).

**Edge cases:**
- ✅ `Ran 0 tests` (selected nothing) is distinguished from `None` (said nothing) — the whole of
  `IV-04`.
- ✅ multiple `Ran N tests` lines are summed rather than read off the first, and `ran_count` reads the
  same function, so "how many tests ran" has one answer in the module.

**Architecture:** ✅ contained to `tools/probe_runner.py`.

**Notes:** the two probes redden **disjoint** sets, which is what the card's "neither may redden the
same test as the other" asked for; I confirmed that independently rather than reading it off the
implementation report.

---

### IMPL-5 — Give the dependency a ceiling and the install instruction a guard ✅

**Status:** ceiling present, private surface derived and resolved, and three publishers — not two —
asserted as a set.

**DoD checklist:**
- [x] the dependency carries a ceiling — `pyproject.toml` declares `markdown-it-py>=3,<5`, with the
      reason for `<5` rather than `<4` recorded at the declaration: the environment resolves 4.2.0,
      and a `<4` bound would exclude the only version anything here has been measured against. A
      second test asserts the *installed* version satisfies the declared range, which is what stops
      the bound being tightened to a number nobody runs.
- [x] a test names each private attribute the guard reads and fails if one stops resolving —
      `tests/test_dependency_contract.py::PrivateSurfaceTests` derives the imports, the attribute
      reads and the constructor arity from the guard's **own AST**, asserts each recorded set against
      that derivation in both directions, and then resolves every piece against the installed
      library on a live parse.
- [x] deleting README's install-block additions reddens a test — `PROBE-VG-README-INSTALL` match; the
      second half of `IV-11` (the "why it is a runtime dependency" paragraph) has its own assertion,
      whose subjects are the guard's real filename and `install.sh`, both checked to exist.
- [x] `install.sh` and README name the same command — and so does the third publisher. All three read
      `python3 -m pip install markdown-it-py`: `README.md:68`, `install.sh:111`, and
      `references/finding_guard.py:32`. `test_every_publisher_of_the_install_command_agrees` asserts
      the publisher **set** `{README.md, install.sh, finding_guard.py}` and the command set, so a
      fourth publisher cannot appear unnoticed. `PROBE-VH-GUARD-MESSAGE` confirms the third one is
      guarded: reverting it to a bare `pip` reddens two tests.
- [x] full suite green.

**Tests:** Unit ✅ 20 in a new module owned by this workstream alone, as the card required.

**Edge cases:**
- ✅ the interpreter is derived from `install.sh`'s own probe rather than spelled as the literal
  `python3`, so changing what `install.sh` checks forces both published commands to follow.
- ✅ the dependency name is read out of `pyproject.toml` rather than restated, so renaming the package
  makes README stale here instead of leaving an instruction for a package nobody depends on.

**Architecture:** ✅ new file, no ownership collision.

**Notes:** the third publisher was found at integration by the workstream that could not touch the
file it lives in, and the fix widened the assertion from two names to a set. The implementation
report says so plainly and also corrects `IV-11`'s false claim in this round's text rather than by
editing a committed report — which is what `IV-11` asked for.

---

### IMPL-6 — Make the round's own execution rules enforceable ✅

**Status:** the concurrency rule is stated once where the probe contract lives, and the seven-column
probe table now has a gate that rejected this round's own report on its first run.

**DoD checklist:**
- [x] the concurrency rule is stated once, in the file that owns the probe contract — it sits in
      `references/review-lifecycle.md` immediately after the revert-probe specification bullet, and
      `test_the_probe_concurrency_rule_has_exactly_one_home` asserts the list of homes is exactly
      `["references/review-lifecycle.md"]`. The choice is the right one: that file, not
      `runtime-execution.md`, is where "the author specifies; whoever integrates the round runs it"
      already lives.
- [x] deleting either addition reddens a test — `PROBE-VE-CONCURRENCY` reddens three;
      `PROBE-VF-FOUR-COLUMN` reddens five. Neither addition is the sixth guard shape (text with no
      guard at all). And the forward half is no longer subject-free:
      `PROBE-VL-THIS-REPORTS-OWN-TABLE` drops a column from *this report's* staged probe table and
      reddens exactly `test_a_probe_table_written_since_head_carries_the_documented_columns`.
- [x] the context-budget fixture is re-measured and rewritten if a family moved —
      `tests/fixtures/skill-behaviour/context-budget.json` changed in this commit, and
      `test_the_recorded_family_maximum_matches_a_live_remeasure`, a byte-exact equality against a
      live `invocation_bytes()`, is green in the 506.
- [x] full suite green; `python3 tools/skill_payload_budget.py` clean — re-run here, exit 0, two
      recorded exemptions both still live (`design-prototype` 39,579 B; `vault-review` 30,166 B).

**Tests:** Unit ✅ 40 in `tests/test_runtime_execution_contract.py`.

**Edge cases:**
- ✅ the anti-collapse anchor lives **outside** the artifact being measured: the required column
  vocabulary is asserted against `tools/probe_runner.py`'s `REQUIRED_FIELDS` both ways, so narrowing
  both delivery templates together still fails, and a new required spec field fails until the table
  gains its column.
- ✅ both predicates are pinned in both directions — the four-column committed artifact and 16
  committed reports fail them, the documented worked row passes them — so the forward sweep being
  empty at emission is not this repository's sweep-of-already-clean-files shape.
- ✅ the committed floors are floors rather than equalities, because `docs/` is immutable and can only
  grow.

**Architecture:** ✅ the assertion went to `tests/test_runtime_execution_contract.py`, avoiding the
file workstream A owned, exactly as the card directed.

**Notes:** `vault-review/SKILL.md` sits at 30,166 B against the 30,000 B per-file target on a
**recorded exemption** rather than on headroom. The gotcha in CLAUDE.md still says it sits at
29,947 B with no exemption entry; that line is stale, and it is listed under Suggested CLAUDE.md
Updates rather than emitted as a finding.

---

### IMPL-7 — Give the two remaining vacuous guards their subjects ✅

**Status:** both iterated constants are now derived from the artifact in both directions, the corpus
sweep gained a line-level sibling with floors, and the defensive branch is documented *and* measured.

**DoD checklist:**
- [x] emptying either iterated constant fails its test — measured, not read.
      `PROBE-VC-RETIRED-SYMBOL` (drop one entry from `RETIRED_SYMBOLS`) reddens exactly
      `test_no_fence_parsing_code_of_this_repository_survives`; `PROBE-VD-PAYLOAD-ENTRY` (drop one
      entry from the payload record) reddens exactly
      `test_every_recorded_payload_agrees_with_the_renderer`. Each reddens its own test and no other,
      which is the card's own wording. `RETIRED_SYMBOLS` is compared against the module-level names
      the retirement commit `b25801a` removed and never brought back, derived by diffing that
      commit's parent against the **working tree** — so a reinstated symbol leaves the derived set
      and fails the equality as well as the `hasattr` leg. The payload record is compared against
      `quoting_fixtures()`, itself derived by predicate from the module's own fixtures, both ways.
- [x] the corpus sweep's asserted subject count is floored and reported —
      `test_every_tracked_artifact_agrees_with_the_rendered_document` now floors the compared count
      at 200 with a message naming the total, in addition to its live/quoted floors. `IV-08`'s other
      half — "compare the visible-line set" — is answered by the new
      `test_no_line_a_reader_is_shown_is_quoted`, which asks the question of **every line of every
      tracked file** (68,143 lines across 450 files) rather than of six heading texts in 203 files,
      and floors both halves so an empty quoted map or a parse with no inline tokens cannot satisfy
      it with nothing.
- [x] the nesting branch is either guarded or documented as defensive — both. `_read_markdown`'s
      docstring states plainly that `setdefault` and `min(end, len(lines))` have no reachable input
      here and why (CommonMark gives these three token types no children), and
      `test_no_quoted_range_overlaps_or_runs_past_the_document` measures that claim over the whole
      corpus instead of leaving it in prose — so a preset or block type that ever did nest two
      quoted ranges fails there first, at which point the two expressions acquire a subject.
- [x] full suite green.
- [x] the seven/eight docstring discrepancy is gone — the docstring no longer states a count at all;
      it states the derivation, which is the form that cannot go stale.

**Tests:** Unit ✅. Corpus ✅ three sweeps, each with floors.

**Edge cases:**
- ✅ adding a quoting fixture without recording its renderer outcome fails.
- ✅ trimming a payload leaves a fixture uncovered and fails.
- ✅ recording a symbol that was never retired fails.

**Architecture:** ✅ confined to `tests/test_finding_guard.py` and the guard's docstring.

**Notes on the evidence rather than the code.** The implementation report's probe table attributes
`PROBE-V3` to this card, but its payload targets `references/finding_guard.py`'s partial-reach
computation — `IMPL-3`'s territory — and it reddened 33 tests against a prediction of one. So the
round's own record covers only *one* of `IMPL-7`'s two constants with a correctly attributed probe.
The card's DoD is nevertheless met: I supplied the missing measurement myself above, and both
constants behave as required. No finding is emitted for the mis-attribution, and the reason is
structural rather than charitable — the implementation report is committed and therefore immutable,
so a finding about it would be the shape that has no legal repair: unclosable work no card could
ever retire. It is recorded here, where it is readable, and under Implementation cleanliness below.

---

## Holistic audit

### Consistency across cards — ✅

The four workstreams touched disjoint files by design, and the one place that boundary bit —
workstream C finding a third publisher of the install command inside a file workstream A owned — was
resolved at integration by the orchestrator rather than by an agent reaching across the line. The
resulting assertion is stronger than either workstream would have written alone: it asserts the
publisher set rather than two names, and says in its own docstring that being written for two is why
the third survived.

Workstream A's four cards ran sequentially within the workstream, as the plan required; nothing in
`references/finding_guard.py` shows a merge artifact, and `ruff`/`mypy` are clean.

### Regressions — ✅

- Full suite: **506 tests, OK**, under `coverage run --branch`.
- `python3 references/finding_guard.py check --root . --base HEAD` →
  `ok (379 findings, 183 cards, 199 open); compared 365 of 365`, exit 0.
- `ruff format --check .` → 105 files already formatted. `ruff check .` → all checks passed.
- `mypy` → no issues in 4 source files.
- `tools/skill_payload_budget.py` → exit 0.
- Coverage floors: `references/finding_guard.py` **93%** (floor 91); `tools/*` **89%** (floor 83).
- No card in any committed report is downgraded by this verification, so no `IV-nn` downgrade row is
  owed. All seven outcomes are `verified`.

Two documented gates were **not** executed here and neither was executed by the round:

- `shellcheck` is not installed on this host, and this round edited `install.sh`. `bash -n install.sh`
  parses. CI installs shellcheck and runs it. This is stated in the implementation report's Warnings
  and is repeated rather than discovered.
- The Node gates under `design-prototype/tools` were not re-run because nothing under
  `design-prototype/` was touched by this commit — confirmed against `git show --stat 3cea084`.

### Missed aspects — ⚠️

Seventeen of the source report's eighteen findings became cards and all seventeen are closed by the
seven cards above. `IV-13` has no card and stays open, exactly as the guide's triage records: it
names a ref inside a committed, immutable guide, so no card can close it, and the lossless check
refused a draft that listed it in Scope. That is the check working, not a gap.

The one aspect neither the source report nor the guide covered, and which this verification hit as a
hard failure rather than predicted, is the chained-artifact filename limit — `IV-01` below. The
implementation report recorded it as a forward-looking warning; it is no longer forward-looking.

The one non-card item the round added on its own initiative — `tests/test_foreign_repo_gate.py` — is
addressed under Security & performance below, because it is the round's most consequential addition
and the scope of this verification asks whether it is a real gate.

### Implementation cleanliness — ✅

- No debug code, no commented-out blocks, no bare TODOs introduced.
- Every new rule of consequence carries its reason at the site rather than in a commit message —
  `QUOTED_BLOCKS`' comment states what the set *means* and why it was not inverted; the
  `pyproject.toml` ceiling states why `<5` and not `<4`; the guard's `ImportError` message states why
  `python3 -m pip` and not `pip`.
- Documentation moved with the code: README's install block and its explanatory paragraph both
  changed and both now have assertions.
- One evidence defect, recorded and deliberately not made a finding: the implementation report's
  `PROBE-V3` row is attributed to `IMPL-7` while its payload probes the partial-reach computation
  (see the IMPL-7 notes). The report is committed and immutable; a finding would be permanently
  unclosable. The substance it was supposed to evidence is measured in this report instead.

### Quality metrics — ✅

Branch coverage on the round's own subjects, measured here rather than copied:
`references/finding_guard.py` 93% (627 stmts, 37 missed, 278 branches, 21 partial);
`tools/probe_runner.py` 88%; `tools/skill_payload_budget.py` 95%; `tools/*` aggregate 89%. Both
floors hold with headroom. The implementation report's figures reproduce exactly. Mutation testing is
not configured in this repository.

Test count moved 465 → 506 (+41). The additions are concentrated where the round's risk was:
`tests/test_dependency_contract.py` (new, 593 lines), `tests/test_runtime_execution_contract.py`
(new, 465 lines), `tests/test_foreign_repo_gate.py` (new, 252 lines), and 777 added lines in
`tests/test_finding_guard.py`.

### Security & performance of new code — ✅

No new inputs, endpoints, queries or unbounded loops. `probe_runner`'s command bound and containment
refusal are untouched by this round and still covered.

**The foreign-repository gate is a real gate.** The scope of this verification asks specifically, so
I measured it rather than reading it:

- **It goes red when the fix is reverted.** `PROBE-VA-QUOTED-BLOCKS` restores the two-element
  `QUOTED_BLOCKS` and reddens exactly `test_a_card_verification_no_reader_is_shown_closes_nothing`,
  and nothing else in the module. That is the transition the module's docstring claims: at `d9b177e`
  the hidden table closed `CR-01` and `check` printed `ok (1 findings, 1 cards, 0 open)`.
- **Its five cases assert five distinct real outcomes.** I rebuilt each fixture repository myself and
  read the shipped `check`'s actual output:
  1. control → exit 0, `ok (1 findings, 0 cards, 1 open); compared 1 of 1`;
  2. hidden table → **exit 1**, `docs/impl-guides/…-verify-report-20260101-1000.md: Handoff Scope
     exact refs differ: expected []` — the test's second branch, and it does name the artifact;
  3. NFC Polish filename → exit 0, `compared 2 of 2` — the reach half really is exercised;
  4. dangling source ref → exit 1, `…#IMPL-1: missing source finding
     docs/audits/code-review-report-v9.md#CR-99`;
  5. rewritten committed report → exit 1, `committed lifecycle artifact is immutable; write a new
     file`.
  None of the five is satisfied by a guard that refuses everything (cases 1 and 3 forbid it), and
  none by a guard that accepts everything (cases 2, 4, 5 forbid it). The two-branch shape of case 2
  is correct rather than lax: it accepts either legal answer (quote the comment, or refuse the
  artifact by name) and rejects only the behaviour it was written against.
- It uses `sys.executable` rather than a bare `python3`, which on this host is the difference between
  measuring the guard and measuring an import error.

---

## Findings (sorted by severity)

Findings ready to be passed to `/impl-guide` as input for the next iteration. One finding, holistic,
downgrading no card.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Blocked lifecycle | ❌ crit. | holistic | `docs/impl-guides/` artifact naming scheme | The chained naming scheme has exceeded what the filesystem will store. This report's own filename is **237 bytes** against a 255-byte limit on a single path component, and writing it through the ordinary editor path failed outright with `ENAMETOOLONG` — the write goes via a `<name>.tmp.<pid>.<hash>` sibling, 263 bytes, so the file had to be composed elsewhere and moved into place. The **next** hop is not writable at all by any means: `…-verify-report-20260805-1800-impl-guide-YYYYMMDD-HHMM.md` computes to **259 bytes**. The implementation report recorded this as a forward-looking warning at 236 bytes; it is no longer forward-looking, and the lifecycle deadlocks on this chain at the next artifact | Replace the accumulating chain with a bounded identity before the next hop: keep one stable lineage stem plus the round's own role and minute stamp (e.g. `v12-r5-verify-report-20260805-1800.md`), and record the full ancestry in the artifact's `Source:` field, which already carries exact paths and has no length limit. Add a test that fails when any tracked path component exceeds a recorded ceiling, so the limit is a red suite rather than a failed write |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01` | the longest tracked path component under `docs/` | `git ls-files -z -- 'docs/*' \| tr '\0' '\n' \| awk -F/ '{print length($NF), $NF}' \| sort -rn \| head -1` | 237 bytes (this report), with the next lifecycle hop computing to 259 against a 255-byte limit and the ordinary editor write path already failing at 263 |

## Recommendation

- ⚠️ **Requires fixes** — 1 finding to address. All seven cards are implemented and independently
  verified with no regressions and no card downgraded, so the *implementation* half of this iteration
  is complete; what remains is a blocker the cards did not scope and this round hit while writing its
  own artifact. Run
  `/impl-guide docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md`
  to generate the fix card — and note that the guide it produces is itself the artifact `IV-01` says
  cannot be written under the current scheme, so the naming change has to land in the same breath.

`IV-13` remains open by construction and is an operator call, not this skill's: either it is carried
as permanent open work, or it is closed by a `## Finding decisions` row in `docs/audits/`. No
rejection is proposed here.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **ADD** — the artifact-naming ceiling (`IV-01`). It belongs in `## Gotchas` as a hard limit, not as
  a style note: a chained lifecycle name is a path component, path components cap at 255 bytes on
  this filesystem, and the ordinary editor write path spends another 26 bytes on a temp sibling. The
  practical ceiling for a writable artifact is therefore ~229 bytes, not 255.
- The `## Gotchas` entry beginning "`finding_guard` ignores fenced and indented code blocks" should
  gain one clause: the quoted set is now three block types, and `html_block` is in it because an HTML
  comment renders invisibly while its contents were live to the guard.

### Pattern Clarifications
- **`## Gotchas`, the trimming-vs-re-flooring entry** is now stale in its measured figure: it says
  `vault-review/SKILL.md` sits at 29,947 B against the 30,000 B target *with no `TARGET_EXEMPTIONS`
  entry*, so "the next editorial line in that file fails the budget outright". It now sits at
  30,166 B **with** a recorded exemption. The rule the entry teaches is unchanged; the number and the
  exemption status are wrong and should be re-measured rather than re-remembered.

### New Patterns to Document
- **Measure the toolkit against a repository that is not itself.** `tests/test_foreign_repo_gate.py`
  is the first module here that builds a foreign repository and runs the shipped `check` against it.
  It exists because `IV-02` reached `ok` and exit 0 on this repository's own corpus — a corpus large,
  self-consistent, and written by the same hands as the checker — and was found by an adversarial
  audit instead. A defect that only shows on someone else's repository had no gate at all. Where a
  new guard's subject is "what an operator meets", this module is the shape to extend.
- **A probe mutates the working tree, so probes never run concurrently against a shared one.** Now
  stated in `references/review-lifecycle.md` and asserted; CLAUDE.md's parallelisation bullet should
  point at it, and should record that isolated **worktrees** are contraindicated here for the
  symlink reason while `git clone --local` is not.
- **The seven-column probe table is now enforced forward.** A report added under `docs/` since `HEAD`
  must carry the documented columns and must name the reddened set, in backticks, rather than a
  count. This is the first rule in the toolkit that reads a *report's* probe table rather than a
  template's.

## Suggested Memory Updates

Nothing personal or feedback-worthy surfaced that is not already recorded.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md`

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-impl-report-20260805-1730.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-3`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-4`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-6`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-7`, IV-01
- State: `verified`
- Evidence: `3cea084`; 506 tests OK under `coverage run --branch`; `finding_guard.py check --root . --base HEAD` → `ok (379 findings, 183 cards, 199 open); compared 365 of 365` at `HEAD`, and `ok (380 findings, 183 cards, 183 open); compared 366 of 366` with this report staged — 17 refs closed, 1 opened; 12 probes re-executed independently, 11 match and 1 strict under-prediction with zero misses, working tree byte-identical after every one
- Next: `/impl-guide docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md`
