# Implementation Report — one line model, one answer about what a reader sees

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md`
- **Source report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`
- **Result commit:** the commit this report is staged with
- **Toolkit version:** 5.10.1
- **Runtime and workspace mode:** Claude Code. `Workflow` was used (standing ultracode opt-in,
  stated rather than assumed), four agents over two rounds in a **shared working directory**;
  orchestrator integrates and commits. Isolated worktrees are contraindicated here for the recorded
  symlink reason, so the round used the mitigation `IV-18` prescribes instead: **no agent ran a
  revert probe**, every probe was specified as a JSON spec and executed serially by the
  orchestrator with no agent running.
- **Reasoning tier applied:** Round 1 `standard` and Round 2 `high`, both → **Opus 5** at effort
  **`xhigh`**, resolved per agent by `Workflow`'s `effort` parameter. Workstream A carried a
  knowingly-kept mixed bundle: `IMPL-7` is `standard` and paid the uplift to `high`, because the
  round boundary a split would have cost is not worth paying for three assertions in files the same
  agent was already rewriting. Integration ran in the orchestrating session, **Opus 5** at
  **`xhigh`**. No degradation, no off-table pair.
- **Agent bases:** all four reported `d9b177e`, as expected.
- **Baseline tests:** 465 · **Final tests:** 506 (+41)
- **Branch coverage:** `references/finding_guard.py` 93% (floor 91) · `tools/*` 89% (floor 83)
- **Total cards:** 7 | ✅ 7 | ❌ 0

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-1` | implemented | `_visible_lines(content)`; no line-list entry point survives; `PROBE-A1` under-predicts with zero misses |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-2` | implemented | `QUOTED_BLOCKS` includes `html_block`; `PROBE-A2`/`A3` match; open count unchanged at 199 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-3` | implemented | `--no-relative` pins the namespace; `PROBE-IMPL-3` and `PROBE-V2` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-4` | implemented | both directions of the uncollected rule; `PROBE-IMPL-4-A`/`-B` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | implemented | ceiling, private-surface record, three publishers agreeing; `PROBE-5A`–`5E` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-6` | implemented | concurrency rule with one home, seven-column gate; `PROBE-D1`/`D2` match |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-7` | implemented | payload set compared with `quoting_fixtures()` both ways; `PROBE-IMPL-7` and `PROBE-V3` match |

## The two criticals, measured rather than described

**`IV-01` — one line model.** `_visible_lines` took a caller's pre-split list and rejoined it with
`"\n"`, substituting a real CommonMark newline for each of the eight breaks `str.splitlines()`
invents. It now takes content, and there is no line-list entry point beside it. The `CR-05`
documented-template gate, which was the defeated caller, now rejects a Handoff whose five bullets
are joined by U+2028 — it passed that exact input before.

**`IV-02` — what a reader is shown.** `QUOTED_BLOCKS` was an allowlist of two, so a
`## Card verification` table inside an HTML comment was live to the guard while the renderer emitted
no `<h2>`. It now includes `html_block`. **The open count did not move: 199 before, 199 after**, and
`compared 364 of 364`. The 25 `<!-- start-impl-record-evidence: … -->` blocks already in
`docs/impl-guides/` carry no lifecycle identity, so bringing them into the quoted set took nothing
away — which is the measurement the card demanded rather than a number accepted silently.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A1` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-1` | `references/finding_guard.py` | `return _drop_quoted(*_read_markdown(cont…` → `return _dr…` | `python3 tools/probe_runner.py --spec probe-IMPL-1.json` | mismatch | `test_no_fence_parsing_code_of_this_repository_survives`, `test_the_handoff_gate_reads_what_the_graph_reads`, `test_the_helper_reads_the_same_document_as_the_production_path` |
| `PROBE-A2` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-2` | `references/finding_guard.py` | `QUOTED_BLOCKS = frozenset({"fence", "cod…` → `QUOTED_BLO…` | `python3 tools/probe_runner.py --spec probe-IMPL-2.json` | match | `test_a_lifecycle_table_inside_an_html_block_closes_nothing`, `test_every_recorded_payload_agrees_with_the_renderer` |
| `PROBE-A3` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-2` | `references/finding_guard.py` | `_COMMONMARK = MarkdownIt(PRESET)⏎` → `_COMMONMAR…` | `python3 tools/probe_runner.py --spec probe-IMPL-2.json` | match | `test_a_lifecycle_table_inside_an_html_block_closes_nothing`, `test_every_recorded_payload_agrees_with_the_renderer`, `test_the_parser_is_configured_as_the_commonmark_preset` |
| `PROBE-IMPL-3` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-3` | `references/finding_guard.py` | `"--no-relative",⏎` → `*(deletion)*` | `python3 tools/probe_runner.py --spec probe-IMPL-3.json` | match | `test_diff_relative_no_longer_empties_the_changed_set` |
| `PROBE-IMPL-4-A` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-4` | `tools/probe_runner.py` | `ran = reported_test_count(output)⏎    if…` → `ran = repo…` | `python3 tools/probe_runner.py --spec probe-IMPL-4-A.json` | match | `test_a_baseline_from_a_runner_this_one_cannot_read_is_refused`, `test_a_baseline_the_shell_never_ran_is_refused`, `test_a_baseline_whose_interpreter_does_not_exist_is_refused`, `test_every_reason_the_function_can_return_is_measured_here` |
| `PROBE-IMPL-4-B` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-4` | `tools/probe_runner.py` | `collapsed = len(COLLECTION_FAILURE.finda…` → `collapsed …` | `python3 tools/probe_runner.py --spec probe-IMPL-4-B.json` | match | `test_a_run_that_executed_is_classified_as_collected`, `test_one_unimportable_module_among_many_is_measured_not_refused` |
| `PROBE-5A` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | `README.md` | `python3 -m pip install markdown-it-py⏎` → `*(deletion)*` | `python3 tools/probe_runner.py --spec probe-IMPL-5.json` | match | `test_every_publisher_of_the_install_command_agrees`, `test_readme_publishes_an_install_command_for_the_declared_dependency` |
| `PROBE-5B` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | `README.md` | ``finding_guard.py` — the lossless check …` → `*(deletion)*` | `python3 tools/probe_runner.py --spec probe-IMPL-5.json` | match | `test_readme_says_why_the_dependency_is_a_runtime_dependency` |
| `PROBE-5C` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | `install.sh` | `install it:  python3 -m pip install mark…` → `install it…` | `python3 tools/probe_runner.py --spec probe-IMPL-5.json` | match | `test_every_publisher_of_the_install_command_agrees`, `test_the_published_command_targets_the_interpreter_install_sh_probes` |
| `PROBE-5D` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | `pyproject.toml` | `"markdown-it-py>=3,<5"` → `"markdown-…` | `python3 tools/probe_runner.py --spec probe-IMPL-5.json` | match | `test_the_dependency_carries_a_ceiling` |
| `PROBE-5E` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5` | `tests/test_dependency_contract.py` | `"StateCore.tokens[].map",⏎` → `*(deletion)*` | `python3 tools/probe_runner.py --spec probe-IMPL-5.json` | match | `test_the_recorded_attribute_reads_are_exactly_the_guard_s` |
| `PROBE-D1-CONCURRENCY-RULE` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-6` | `references/review-lifecycle.md` | `- **A probe mutates the working tree, so…` → `*(deletion)*` | `python3 tools/probe_runner.py --spec probe-IMPL-6.json` | match | `test_the_probe_concurrency_rule_has_exactly_one_home`, `test_the_probe_contract_forbids_a_shared_tree`, `test_the_rule_sits_in_the_section_that_owns_the_probe_contract` |
| `PROBE-D2-FOUR-COLUMN-TABLE` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-6` | `start-impl/SKILL.md` | `\| Probe \| Card \| Target \| Payload (o…` → `\| Probe \…` | `python3 tools/probe_runner.py --spec probe-IMPL-6.json` | match | `test_a_four_column_probe_table_is_a_defect`, `test_a_probe_table_written_since_head_carries_the_documented_columns`, `test_the_committed_corpus_carries_the_defect_this_rule_post_dates`, `test_the_documented_columns_cannot_collapse`, `test_the_documented_template_row_passes_both_predicates` |
| `PROBE-IMPL-7` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-7` | `tests/test_finding_guard.py` | `"CR-01 tab-indented block": (⏎          …` → `*(deletion)*` | `python3 tools/probe_runner.py --spec probe-IMPL-7.json` | match | `test_every_recorded_payload_agrees_with_the_renderer` |
| `PROBE-V2` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-3` | `references/finding_guard.py` | `unreached = sorted(discovered - reachabl…` → `unreached …` | `python3 tools/probe_runner.py --spec probe-impl2-revert.json` | match | `test_a_partially_reached_corpus_is_refused_and_names_the_gap` |
| `PROBE-V3` | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-7` | `references/finding_guard.py` | `unreached = sorted(discovered - reachabl…` → `unreached …` | `python3 tools/probe_runner.py --spec probe-impl2-empty.json` | mismatch | `test_a_clean_subdirectory_root_passes_and_reaches_every_artifact`, `test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade`, `test_a_non_iv_finding_row_does_not_license_a_downgrade`, `test_a_ref_inside_a_sentence_is_not_a_naming_cell`, `test_a_repository_with_no_artifacts_compares_zero_and_stays_ok`, `test_a_subdirectory_root_reports_the_same_downgrade_error`, `test_a_subdirectory_root_still_demands_a_complete_handoff`, `test_a_subdirectory_root_still_refuses_a_tampered_committed_artifact`, `test_accepts_a_downgrade_whose_findings_name_every_card`, `test_accepts_a_multi_guide_downgrade_named_by_exact_refs`, `test_accepts_a_new_verification_repairing_a_committed_failure`, `test_accepts_a_new_verification_repairing_a_committed_partial`, `test_accepts_a_partial_downgrade_carrying_an_iv_finding`, `test_accepts_a_reopening_verification_carrying_an_iv_finding`, `test_accepts_a_single_guide_downgrade_via_bare_id_beside_another_guide`, `test_an_artifact_this_round_just_wrote_is_reached`, `test_an_incidental_in_prose_mention_does_not_license_a_downgrade`, `test_check_accepts_a_branch_name_as_an_explicit_base`, `test_check_accepts_a_relative_ref_as_an_explicit_base`, `test_check_names_what_the_base_comparison_reached`, `test_counts_a_grouped_findings_ref_for_every_listed_card`, `test_ignores_a_card_mention_outside_the_findings_section`, `test_rejects_a_bare_id_downgrade_spanning_two_guides`, `test_rejects_a_committed_mutation_at_a_non_ascii_path`, `test_rejects_a_committed_rename_of_a_committed_artifact`, `test_rejects_a_committed_rename_with_edits_in_one_commit`, `test_rejects_a_committed_typechange_to_symlink`, `test_rejects_a_downgrade_named_only_outside_finding_rows`, `test_rejects_a_downgrade_whose_findings_cover_only_one_card`, `test_rejects_a_reopening_verification_that_emits_no_finding`, `test_stays_silent_when_both_verifications_are_uncommitted`, `test_treats_not_checked_as_an_abstention_not_a_downgrade`, `test_treats_partial_as_a_downgrade_of_a_verified_card` |

Sixteen probes, executed serially by the orchestrator. **Fourteen match; two are strict
under-predictions with zero predicted-but-not-reddened** — `PROBE-A1` reddened 3 where 2 were
predicted and `PROBE-V3` reddened 33 where 1 was predicted, both because the guards catch more of
the invariant than the spec claimed.

`PROBE-5A` and `PROBE-5C` were **refused** on their first execution with `predicted-test-unknown`,
correctly: integration renamed the test they predicted. They are reported above at their re-run
verdicts, and the refusal is worth recording rather than hiding — it is the runner declining to
measure against a name that no longer exists, which is `IV-04`'s own rule working on this round.

**The working tree was byte-identical after every one of the sixteen.** `git status --porcelain`
was captured after each spec and all nine snapshots share one checksum
(`6db0f4391cc43df3485c2a8858dbbf19`), unchanged again after the two re-runs. That is the restore
invariant measured across a whole run rather than asserted once.

## Integration work beyond the cards

**A third publisher of the install command.** Workstream C found that
`references/finding_guard.py`'s `ImportError` message still named a bare `pip` after `IV-16` moved
README and `install.sh` to `python3 -m pip` — and could not touch it, because workstream A owned that
file. That message is read at the single moment the guard will not start, so an operator following
the instruction they were actually shown landed back in the same failure. Fixed at integration, and
the guard extended: `test_every_publisher_of_the_install_command_agrees` now asserts the **set** of
publishers, so a fourth cannot appear unnoticed. The two-publisher spelling is exactly why the third
survived.

**A foreign-repository gate.** `tests/test_foreign_repo_gate.py` is new and is the round's most
consequential addition. Every other suite here measures the toolkit against the toolkit's own
corpus, which is why `IV-02` reached `ok` and exit 0 on that corpus and was found by an adversarial
audit instead. The new module builds a small repository from scratch and runs the shipped `check`
against it: derivation of one open finding, the hidden-table case, a Polish (NFC) report filename, a
dangling source ref, and a rewritten committed report.

It needed no revert probe, because **it was written red**: at `d9b177e` the hidden-table case failed
with `ok (1 findings, 1 cards, 0 open)`. It is green now, and the transition is the measurement.

**Two probe specs** (`IMPL-3`, `IMPL-7`) were written by the orchestrator after workstream A was
stopped — see Deviations.

## Deviations from plan

1. **Workstream A was stopped before it finished.** All four of its cards' code and tests were in
   the tree and green (176/176 on its own module, plus the foreign gate at 5/5), and what remained
   was probe specification. The orchestrator stopped the agent and wrote `probe-IMPL-3.json` and
   `probe-IMPL-7.json` itself, extracting both payloads from the files with an
   exactly-once assertion rather than retyping them. Tree consistency after the stop was verified
   before continuing: all three of A's files parse, 207 tests green across the two modules it owned.
2. **The dependency ceiling is `<5`, not `<4`** — workstream C measured that the environment resolves
   `markdown-it-py` 4.2.0, so a `<4` bound would exclude the only version anything here has been
   measured against.
3. **Workstream D extended its ownership** to `tests/fixtures/skill-behaviour/context-budget.json`,
   which its own DoD required: the recorded family maximum is a byte-exact equality, so any edit to
   `references/review-lifecycle.md` reddens the suite until the fixture is rewritten.
4. **Workstream B changed `ran_count` beyond the literal card text**, to read the same
   `reported_test_count` its new classification uses — two answers to "how many tests ran" in one
   module is the same defect class the card exists to fix.
5. **`IV-13` has no card and stays open**, as the guide's triage records: it names a ref inside a
   committed immutable guide, and the lossless check refused a draft that listed it in Scope.

## Warnings

- **`shellcheck` is not installed on this host**, and this round edited `install.sh`. It is the one
  documented gate whose subject changed and whose execution cannot be claimed. `bash -n` parses; CI
  installs shellcheck and runs it.
- The Node gates were not re-run: nothing under `design-prototype/` was touched.
- Every gate above ran from a scratchpad venv, which is now a precondition rather than a
  convenience — the system `python3` here carries neither `coverage` nor `markdown-it-py`.
- **Artifact filenames are approaching a hard limit.** This report's name is 236 bytes; macOS and
  most filesystems cap a path component at 255. Two more lifecycle hops on this chain will fail to
  write. It is recorded here rather than fixed, because renaming the scheme is not this round's
  scope — but it is a real ceiling, not a style preference.

## Follow-up
- `/impl-verify` on the guide named above.
- Version stays at `5.10.1`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-3`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-4`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-5`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-6`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md#IMPL-7`
- State: `implemented`
- Evidence: 506 tests OK; 16 probes, 14 match / 2 strict under-prediction; foreign-repo gate 5/5
- Next: `/impl-verify docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md`
