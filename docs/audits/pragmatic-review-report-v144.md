# Pragmatic Review — v144

## Review moment
- **Date:** 2026-11-29 18:53:48
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached clone)
- **Commit:** 196a924a7935395e703d1789b049f85c01c2f876 — release: 16.12.48 — findings, cards and verification carry a finding class
- **Scope:** every reader of a lifecycle `**Source:**` or `**Source reports:**` field (guide header, card, delivery-report header, Goal, Handoff Source) in `tools/`, `references/` and the `tests/` helper `StagedFindingClassTests` that a staged gate runs.
  - **Subject.** Two independent reports on 16.12.47/16.12.48, both read as data (`references/untrusted-content.md`):
    - A consumer target-IV replan guide written by `impl-guide` carries a **bare** `**Source:** <verify report path>`. That is the form the template writes (`impl-guide/SKILL.md` line 402 `**Source:** {exact predecessor path or paths}`, and the card form at line 452 `**Source:** {exact report path}#{stable finding ID}`). It could not launch its first wave. Its three attempts ended in, in order: `feedback differs from the admitted attempt; a verification feedback launches with --verification …`, then `repair dispatch requires explicit nonempty --cards`, then `INNER_REDISPATCH: feedback is not this guide's exact verification head`. The consumer named `tools/inner_redispatch.py` ~1136–1145.
    - The 16.12.48 finding-class verifier measured that `report_preflight._guide_cards` and `StagedFindingClassTests.guide_source_reports` read a card's Source refs only from the one physical line that opens the label. `finding_guard._card_source_refs` reads the logical field, so a class-sourced card with a wrapped Source escaped `class_card_errors`.
  - **Toolkit text read:** `tools/round_close.py` (`BACKTICKED`, `goal_source_roots`, `_field`, `_first_fields`, `_entries`, `_source_tuples`, `_visible_fields`, `_package_field`, `_replan_predecessor`, `_guide_links`, `_guide_segments`, `resume_machine`, `render_progress`); `tools/inner_redispatch.py` (`admit`, `amend`, `eff_replan_feedback`, `_feedback_source`); `tools/wave_driver.py` (`_initial_target_iv_feedback`, `guide_source_paths`); `tools/report_preflight.py` (`_tuple`, `standalone_sources`, `source_errors`, `_guide_cards`, `class_card_errors`, `verifier_readiness_errors`); `tools/context_packet.py` (`_source_refs`, `_linked_refs`); `tools/global_gate_resumption.py`, `tools/round_evidence.py` `repair_feasibility`, `tools/pre_admission_report.py`, `tools/reader_adjudications.py`, `tools/outcome_measurement_recovery.py`; `references/finding_guard.py` (`_card_source_groups`, `_card_source_refs`, `_scan_refs`, `GROUPED_REF`); `references/finding-class.md`, `references/inline-repair.md`, `references/goal-loop.md` line 180.
  - **Predecessors read:** `docs/audits/pragmatic-review-report-v143.md`, for its format. `git grep -n -i 'bare.*Source\|Source.*bare' -- docs/audits/` shows no earlier report on this class. The consumer repository was not read.
  - **Where readings ran.** A `git clone --shared` checkout under `…/c30-next-20261116/v144/clone`, detached at the reviewed commit, plus a linked worktree `…/v144/base` at the same commit for unpatched readings. Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and used a fresh `TMPDIR`. Python 3.14.10. Every fixture is synthetic. No `claude` or `codex` was started.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.48

## Summary

**One field, many private parsers.**
- The toolkit writes a lifecycle Source in five surface forms:
  - backticked, for delivery-report tuples;
  - bare, in the `impl-guide` template for both the guide header and the card, and in the Goal `Source reports` copied from it;
  - comma-separated;
  - soft-wrapped, for cards, which `finding_guard` reads;
  - grouped, `path#{CR-01,CR-02}`.
- It reads them through several private parsers instead of one.
- At the reviewed commit, the AST census in the patch finds:
  - **33** code-span-only reads (`BACKTICKED.findall(<Source value>)`) in `tools/`: `round_close` 22, `inner_redispatch` 6, `global_gate_resumption` 3, `round_evidence` 1 and `wave_driver` 1. The orchestrator's figure of 29 is corrected to 33.
  - **4** card or report `**Source:**` line readers that read one physical line, or code spans only.
  - **34** single-physical-line reads of a Source label.
- A bare value reads as empty under every code-span-only reader.

**Two visible failures share that one cause.**
- A bare-Source target-IV replan cannot launch its first wave. The synthetic reproduction gives the consumer's three refusals verbatim.
- `round_close.py resume` refuses the same replan with `verification must name the exact current guide, implementation and previous head`.
- A template-shaped (bare), wrapped or grouped class card returns `[]` from `class_card_errors`, so the 16.12.48 class gate is bypassed.
- Progress (`_source_tuples`/`_entries`) was already form-complete for bare values. It is the only canonical path reader.

**The subtraction.**
- **CR-01 (❌ crit.).** It folds the private parsers into two readers:
  - `round_close.source_entries` for path tuples, the grammar `goal_source_roots` already had. Its logical-field form `source_field` joins wrapped lines.
  - `finding_guard._card_source_refs`/`_card_source_groups` for a card's refs.
- A census test fails when a new site reads a Source value by another route.
- `tools/` shrinks by a net 10 lines (+137 −147). The pins are one new test module.
- The first-pass command is `--verification <head> --cards <wave cards>`, and an end-to-end test pins it.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | 33 code-span-only Source reads in `tools/` (for example `tools/inner_redispatch.py:1136`/`1139` in `admit`, `tools/wave_driver.py:1399` `_initial_target_iv_feedback`, `tools/round_close.py:6053`/`6081` `_replan_predecessor`, `5961` `_guide_links`). One-physical-line card and report readers: `tools/report_preflight.py:729` `_guide_cards`, `2454` `verifier_readiness_errors`, `tools/context_packet.py:541` `_source_refs`, and `tests/test_falsifiable_card_contract.py:7711`/`7734` `StagedFindingClassTests`. Single-line `_first_fields(…).get("Source")` and `_field(…, "Source reports")` reads in `round_close` and `wave_driver`. | **A blocked delivery cycle and a bypassed gate.** A guide written by the toolkit's own template cannot start its replan's first wave (R1: the consumer's three refusals, reproduced literally). `resume` refuses it too (R2). The consumer cannot repair a committed immutable guide in place, so it pays a new replan guide plus a round. Separately, `class_card_errors` returns `[]` for a bare, wrapped or grouped class card (R3), so 16.12.48's class gate does not run on the template's own card form. Upkeep: 44 sites each re-derive one grammar, and 16.12.36 already met the bare/backticked split once (`goal_source_roots`, "backticked or bare") without moving its siblings. Class: every reader of a lifecycle Source field reads every surface form the toolkit writes, through one shared reader; sweep: `git grep -n -E -e 'BACKTICKED\.findall\(.*"Source' -e '[^a-z]_field\([^)]*"Source( reports)?"' -e 'get\("Source"\)' -e 'startswith\("\*\*Source:\*\*' -- tools/ tests/test_falsifiable_card_contract.py`; instances: 43 | **Nothing.** With `fix-CR-01.patch`, every touched module passes (R6): `test_round_close` 187, `test_round_close_2` 130, `test_inner_redispatch` 80, `test_wave_driver` 180, `test_wave_driver_2` 111, `test_report_preflight` 66, `test_context_packet` 54, `test_falsifiable_card_contract` 225, the outcome, resume and recovery modules, and others, all `OK`. The one red, `test_round_evidence`'s `test_codex_degradation_requires_a_structured_override`, is identical at the base commit (R7). It reads `…/claude-skills/docs/cycle-state/decisions.md` above the clone, so it depends on the environment. A backticked Source still prepares the same first wave (R1) | **For several parsers: none.** No comment or commit gives a reason. `goal_source_roots`'s docstring already states the bare form is written ("`references/goal-loop.md` copies them from the first guide's bare `**Source:**`"). **Kept as validators, not readers:** `report_preflight._tuple`/`source_errors` and `pre_admission_report._canonical_source_tuple` require the exact one-line backticked tuple the report writer emits. That is the writer contract, so they stay strict. Searched: `git grep -n 'BACKTICKED.findall' -- tools references`, every `"Source"`/`"Source reports"` literal handed to a call (AST), `git log -S'goal_source_roots' --oneline` | **Fold the private parsers into two readers.** Path tuples go through `round_close.source_entries(value)` (code spans, else comma items; `goal_source_roots` and `_entries` delegate to it). `source_field(text, label)` reads the first field with its soft-wrapped continuation, ending where `finding_guard` ends a card Source group. `_visible_fields` joins continuations for Source labels, so `_package_field` does too. Card refs go through `finding_guard._card_source_refs`/`_card_source_groups`: in `_guide_cards`, in `context_packet._source_refs` and in the test helper. Move all 44 divergent sites (33 code-span reads in `tools/`, the test helper's 1, 4 line readers, 6 single-line `.get`/`_field` reads); the `_visible_fields` join covers `_package_field` and `outcome_measurement_recovery`'s wrapper. Add `tests/test_source_field_census.py`, whose AST census fails on a new code-span-only Source read, an unlisted `**Source:**` line reader, or an unlisted single-line Source read. Each allowlisted scope states its reason. `fix-CR-01.patch` numstat: `tools/` +137 −147 over 7 files; tests +5 −6 in `tests/test_falsifiable_card_contract.py` and +644 for the new module. **Inline fit: no.** The bound is one file within ±3 lines plus one added-only test file; this patch changes 8 existing files. Route: `/impl-guide` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v144.md#CR-01` | Source-field reads by a divergent route (code spans only, one physical line, or a private `**Source:**` line test) | `git grep -n -E -e 'BACKTICKED\.findall\(.*"Source' -e '[^a-z]_field\([^)]*"Source( reports)?"' -e 'get\("Source"\)' -e 'startswith\("\*\*Source:\*\*' -- tools/ tests/test_falsifiable_card_contract.py` proxy: one physical line that holds a code-span extraction of a Source value, a single-line field read of a Source label, or a test for a `**Source:**` line prefix (it misses a call split over lines, which the exact AST census `python3 -m unittest tests.test_source_field_census.SourceFieldCensusTests` reads); negative control: the two lines `return source_entries(_logical_field(text, label))` and `roots = source_field(goal_text, "Source reports")` -> 0 matches | 43 instances: `tests/test_falsifiable_card_contract.py:7711`, `tools/context_packet.py:541`, `tools/global_gate_resumption.py:159`, `tools/global_gate_resumption.py:234`, `tools/global_gate_resumption.py:239`, `tools/inner_redispatch.py:784`, `tools/inner_redispatch.py:957`, `tools/inner_redispatch.py:1137`, `tools/inner_redispatch.py:1140`, `tools/inner_redispatch.py:1225`, `tools/inner_redispatch.py:1304`, `tools/outcome_measurement_recovery.py:614`, `tools/reader_adjudications.py:60`, `tools/report_preflight.py:436`, `tools/report_preflight.py:729`, `tools/report_preflight.py:1029`, `tools/report_preflight.py:2456`, `tools/round_close.py:1617`, `tools/round_close.py:5523`, `tools/round_close.py:5547`, `tools/round_close.py:5575`, `tools/round_close.py:5576`, `tools/round_close.py:5781`, `tools/round_close.py:5961`, `tools/round_close.py:5983`, `tools/round_close.py:6053`, `tools/round_close.py:6081`, `tools/round_close.py:6161`, `tools/round_close.py:6193`, `tools/round_close.py:6231`, `tools/round_close.py:6580`, `tools/round_close.py:6623`, `tools/round_close.py:6628`, `tools/round_close.py:7919`, `tools/round_close.py:8157`, `tools/round_close.py:8170`, `tools/round_close.py:8354`, `tools/round_close.py:8534`, `tools/round_close.py:8626`, `tools/round_close.py:8948`, `tools/round_evidence.py:2698`, `tools/wave_driver.py:1400`, `tools/wave_driver.py:4076`; target: 4 exceptions: `tools/outcome_measurement_recovery.py:614` (its local `_field` wraps `_visible_fields`, which joins Source continuations after the fix), `tools/reader_adjudications.py:60` (a one-line Verification-moment item whose path pattern reads backticked, bare and comma forms alike), `tools/report_preflight.py:436` (`standalone_sources`, the report validator's line selector feeding the strict `_tuple` contract), `tools/report_preflight.py:1029` (`source_errors`, a writer-contract validator; at the result it sits one line lower, at 1030) |

## Questions answered

1. **(a) The class: census and classification** (R4).
   - **The invariant.** Every reader of a lifecycle Source field reads every form the toolkit writes, through one shared reader. The written forms are backticked tuples (delivery reports), bare guide and card Sources (`impl-guide/SKILL.md` lines 402 and 452), bare Goal `Source reports` (`references/goal-loop.md` line 180), soft-wrapped and abbreviated card refs (`finding_guard`), and grouped refs (`GROUPED_REF`).
   - **The census is mechanical.** The pin module's `census()` and `single_line_reads()` walk the AST of `tools/*.py`, `references/*.py` and `tests/test_falsifiable_card_contract.py`. Run against the unpatched tree, they return:
     - **33 code-span-only Source reads in `tools/`**, listed in R4: `round_close` 22, `inner_redispatch` 6, `global_gate_resumption` 3, `round_evidence` 1, `wave_driver` 1. The test helper adds 1 (`:7734`). The orchestrator's figure of 29 is short by 4. The shapes a line grep misses are calls split over lines (`inner_redispatch` 783/1136/1139/1224/1303), a value passed through a variable (`round_close` 5838 `source_fields[0]`, 5987 `declared_roots`), and `standalone_sources` values (`round_close` 6319, 7468).
     - **4 `**Source:**` line readers**: `report_preflight._guide_cards` (729, one physical line, code spans only), `report_preflight.verifier_readiness_errors` (2454/2456), `context_packet._source_refs` (541, which joins wrapped lines but reads code spans only, so a bare or grouped ref is missed) and the test helper (7711).
     - **34 single-physical-line reads of a Source label**, overlapping the above; 6 of them are not also code-span reads. They include `_first_fields(…).get("Source")` in `_source_tuples`, `replan_source`, `dangling_source` and `wave_driver.guide_source_paths`, and `_field(…, "Source reports")` at `round_close` 5983, 6580 and 8948.
   - **Canonical at the reviewed commit.**
     - For cards: `finding_guard._card_source_refs`/`_card_source_groups`, which read the logical field in bare, backticked, wrapped, grouped and abbreviated forms.
     - For path tuples: the grammar of `goal_source_roots`/`_entries` (code spans, else comma items). It reads bare and backticked forms, but its callers hand it one physical line.
     - Progress (`_source_tuples`) was the only form-complete path reader for bare values (R2: `test_progress_reads_the_same_bare_source` passes at the base).
   - **Validators, deliberately strict.** `report_preflight._tuple`, `source_errors` and `pre_admission_report._canonical_source_tuple` check that a delivery report carries the exact tuple its writer emits. A wrapped or bare *report* Source fails preflight before commit. That is correct, and they stay as they are.

2. **(b) Synthetic reproductions** (R1–R3, run on the base worktree with the pin module copied in).
   - **`wave_driver.prepare` first pass.** The fixture is a replan guide with `**Source:** <head>` (bare), committed alongside its predecessor guide, its head verification (one `IV-01`) and a parent cycle. Its request has `feedback: <head>`. `…/v144/scratch/repro_prepare.py` replays the consumer's three attempts:
     - Bare: 1 → `WaveDriverError: INNER_REDISPATCH: feedback differs from the admitted attempt; a verification feedback launches with --verification docs/impl-guides/old-impl-guide-20261128-1000-verify-report-20261128-1200.md`; 2 (`--verification`) → `RoundEvidenceError: repair dispatch requires explicit nonempty --cards`; 3 (`--verification --cards IMPL-1,IMPL-2`) → `InnerRedispatchError: INNER_REDISPATCH: feedback is not this guide's exact verification head`.
     - Backticked: steps 1 and 2 give the same refusals, and step 3 → `PREPARED`.
     - Patched: bare and backticked both reach `PREPARED` at step 3.
     - `_initial_target_iv_feedback(…, {"feedback": "initial"})` returns `None` for the bare guide at the base and the head path once patched.
   - **`round_close.py resume`.** The fixture is `build_replan_history` with the replan guide's Source made bare.
     - Base: `RoundCloseError: resume: verification must name the exact current guide, implementation and previous head`.
     - Patched: phase `implement`, spent 5 of 6, next attempt 6.
     - The predecessor-head retirement check fails at the base with `resume: ledger Current guide differs from requested guide`. Patched, it refuses as intended with `already starts the replan guide`.
   - **`progress`.** `_source_tuples` reads the bare Source at the base too, so this path does not reproduce the failure.
   - **`class_card_errors`.** The fixture is a class report with `CR-01` (2 instances) and a card whose Scope omits `src/b.py`. At the base:
     - bare `**Source:** docs/audits/class-report.md#CR-01` → `[]`;
     - grouped `` `…#{CR-01,CR-02}` `` → `[]`;
     - wrapped `` `docs/audits/other.md#CR-09`,\n`…#CR-01` `` → only `IMPL-1: cited source docs/audits/other.md is not readable`. The `CR-01` omission is lost.
     - `_guide_cards` reads the wrapped pair as `('…#CR-01',)`, the bare and grouped forms as `()`, and `` `…#CR-01`, `#CR-02` `` as one ref.
     - Patched: all six forms read `(…#CR-01, …#CR-02)`, and the omission is reported for all three forms.

3. **(c) The smallest central repair** (`fix-CR-01.patch`).
   - **Which grammar, and why.** For path tuples (headers, reports, Goal, Handoff) it reuses `goal_source_roots`' grammar, now named `source_entries`. These values are bare paths and `none` without a `#ID`. `finding_guard`'s ref scanner reads only `path#ID` refs, so it cannot read a path tuple.
   - For a card's refs it reuses `finding_guard._card_source_refs`/`_card_source_groups`. The lifecycle graph already reads cards that way, and it alone handles grouped and abbreviated refs.
   - The continuation rule in `source_field` uses `finding_guard`'s own `BLOCK_OPENER` and `CARD_FIELD`, so a wrapped field ends at the same place for both readers.
   - **Moved:** all 33 code-span reads, the 4 line readers, and every single-line Source read except the 4 listed exceptions.
   - **Census:** `SourceFieldCensusTests` has three live-tree assertions and two planted-shape controls. The planted file proves the census sees each divergent shape (R5).
   - **The first-pass command for a target-IV replan:** `wave_driver.py prepare <replan guide> <N> <base> --execution-budget <request with feedback=<head>> --verification <head> --cards <wave N cards>`. It takes both `--verification` and `--cards`. `TargetIVReplanFirstPassTests` pins it end to end for a bare and a backticked Source, asserting the ledger row `(<replan>, <head>, planned, Agent 1,Agent 2)`.

4. **(d) Pins** (all in the new `tests/test_source_field_census.py`, synthetic, 18 tests; 13 fail and 9 error at the base, all `OK` patched):
   - `SourceFieldCensusTests`: `test_no_source_value_is_read_by_a_code_span_only_route`, `test_no_source_label_is_read_as_one_physical_line`, `test_the_census_sees_each_divergent_shape`, `test_the_single_line_census_sees_a_planted_read`.
   - `SourceFieldFormTests`: `test_every_written_form_of_a_path_tuple_reads_the_same`, `test_a_continuation_stops_at_the_next_field_and_at_a_blank_line`, `test_progress_and_goal_readers_join_a_wrapped_source`, `test_progress_and_resume_read_one_grammar`.
   - `CardSourceFormTests`: `test_every_written_card_source_form_names_its_refs`, `test_a_wrapped_or_grouped_class_source_cannot_escape_its_card_check`.
   - `PacketCardSourceFormTests`: `test_a_bare_card_source_packets_its_finding`, `test_a_grouped_card_source_fails_closed_to_a_full_read`.
   - `TargetIVReplanFirstPassTests`: `test_a_bare_source_replan_prepares_its_first_wave`, `test_a_backticked_source_replan_prepares_the_same_first_wave`, `test_a_bare_source_resolves_the_initial_first_pass_feedback`.
   - `BareSourceReplanResumeTests`: `test_resume_admits_a_bare_source_replans_first_attempt`, `test_a_bare_source_replan_still_retires_its_predecessor_head`, `test_progress_reads_the_same_bare_source`.
   - Changed: `tests/test_falsifiable_card_contract.py` `StagedFindingClassTests.guide_source_reports` and `source_tuple_members` now read through `_guide_cards` and `source_entries`.

5. **Options priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. Every bare-Source replan (the template's own form) blocks at its first wave and at `resume`. Each costs a new backticked replan guide plus a round, and the class gate skips template-shaped cards | keeps 44 divergent sites | refused |
   | D1: patch the consumer's site (`inner_redispatch.admit` 1136–1145) | about +2 −6 lines | `prepare` passes, but `_initial_target_iv_feedback`, `_replan_predecessor` and `_guide_links` still read empty, so `resume` still refuses (R2), and the class gate is still bypassed (R3). It fixes one instance of a class (G-391) | rejected |
   | D2: make the writers backtick (`impl-guide` template, `goal-loop`) | about 4 template lines plus a template test | committed bare guides stay unlaunchable because they are immutable, and wrapped or grouped card Sources still escape | rejected |
   | D3: make `finding_guard` the one reader for every Source | larger: path tuples have no `#ID`, so `_scan_refs` would need a path-tuple mode in the integrity guard | widens the guard's surface for a grammar it does not own | rejected |
   | **D4 (CR-01): `source_entries`/`source_field` for path tuples, `finding_guard` for card refs, plus an AST census** | `tools/` net −10 lines over 7 files; one 644-line pin module | one grammar per field kind; a new private parser reddens the census | proposed |

## Readings

- **Reproductions:** `test.log` R1 (prepare, three attempts, base and patched), R2 (resume and progress), R3 (card forms and `class_card_errors`), R4 (census at the base), R5 (pin module at the base: `FAILED (failures=13, errors=9)`; patched: `OK`).
- **Targeted tests** on the patched clone, each in its own process with a fresh `TMPDIR` (R6):
  - `test_source_field_census` 18, `test_context_packet` 54, `test_report_preflight` 66, `test_global_gate_resumption` 18, `test_inner_redispatch` 80 and `test_falsifiable_card_contract` 225 (6 skipped);
  - `test_wave_driver` 180, `test_wave_driver_2` 111, `test_wave_driver_routes` 19;
  - `test_round_close` 187, `test_round_close_2` 130, `test_round_close_effect_branch` 23, `test_round_close_outcome_resume` 51, and `test_round_close_outcome_recovery`, `_2` and `_3` (5, 3 and 1);
  - `test_outcome_measurement_recovery` 12, `_2` 4, `_refusals` 25;
  - `test_goal_loop_contract` 29 and `test_reader_adjudications` 7.
  - All are `OK`. The test-module sweeps also pass: `test_gate_reader_scope_contract`, `SplitShardCollectionTests` and `ProseAssertionSubjectTests`, 34 tests, `OK`.
  - `test_round_evidence`: 234 tests, 1 error (R7). The same test errors at the base, because it reads outside the clone.
- **Lint** on the patched clone (R8): `ruff format --check .` ("334 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files").
- **Patch application:** `git apply --check` and `git apply --cached --check` both succeed at `196a924a`. Applied to the base, the pin module is `OK` and the bare replan reaches `PREPARED` (R9).

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. Every touched module and the test-module sweeps were run.
- **The consumer repository was not read.** Its report was taken as data, and every claim was re-measured on synthetic fixtures.
- **A real `wave_driver.py prepare` CLI run with a launch** was not made. `prepare` was called in-process with the suite's model catalogue, and no agent was started.
- **`context_packet`'s grouped card Source still degrades to a full read.** Its own cross-reference scan (`_linked_refs`) refuses the grouped token as `unsupported identity '{OP-01}'`. That fails closed and loses nothing, so it is pinned as-is (`test_a_grouped_card_source_fails_closed_to_a_full_read`) and not widened here.
- **`reader_adjudications`' three `Source reports` reads** (lines 60, 320 and 666) keep their path regex. It reads backticked, bare and comma forms, but a soft-wrapped Goal `Source reports` would be read as its first line only. No writer wraps that item. They are allowlisted, with a stated reason, in `SINGLE_LINE_SOURCE_READS`.

## Open operator questions

1. **Should CR-01 go through `/impl-guide` as one card?** It is one root cause, but the change spans 8 existing files, which is outside the inline bound. Should the consumer's blocked replan wait for that release, or be re-planned now with a backticked Source as a workaround?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The strict report-Source validators (`report_preflight._tuple`, `source_errors`, `pre_admission_report._canonical_source_tuple`) | three regex checks per report preflight | they enforce the writer contract (one line of backticked members). A bare or wrapped *report* Source is refused before commit, so readers never meet one | R6: `test_report_preflight` 66 `OK` unchanged |
| `context_packet._linked_refs`' refusal of grouped tokens | a full read instead of a packet for a grouped card Source | it fails closed, with no loss | `PacketCardSourceFormTests` |

## Additive recommendations found and dropped

- **Name `--cards` in the first refusal.** `feedback differs …; a verification feedback launches with --verification <head>` names only one of the two flags a target-IV first pass needs, so the consumer spent a second attempt to learn about `--cards`. Improving the message is an addition. Routed to the code-review lens.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `196a924a7935395e703d1789b049f85c01c2f876`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v144.md`
