# Pragmatic Review — v131

## Review moment
- **Date:** 2026-11-28 22:40:44
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 8c095217c2da56946b127941141b8a4258a57f4c — docs: report the 16.12.38 flat role directories implementation attempt 1 (IMPL-1, IMPL-2 implemented)
- **Scope:** why a protected verification draft passes `round_close.py preflight --role verification` and is then refused by the staged gate's card Evidence reader, at the cost of one ~17-minute verifier run, and the smallest central repair.
  - **Subject.** The coordinator's own cycle. It was treated as data.
    - The draft is `records.noindex/c30-fl-w1/launch-verify-1/verifier/draft.md` (SHA-256 `11f8bc5fea12f5b6e358d218bce6779e4ec061c2d22c1f757c0d65c1203adc1e`), the verification of `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md` at the reviewed commit.
    - Preflight read `mechanically_valid: true`. The `--execute --then-commit` dispatcher refused it with two sweeps (`fl/verify-1-commit.log`): `CardResultReadingBindingTests.test_every_post_rule_report_stamps_its_own_copied_readings` and `CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`. Both print one error: "…#IMPL-1: mapping output 1 disagrees with the guide reading's complete key set; missing ['recording', 'rows', 'tool'], unexpected ['cited', 'flat', …]".
    - The verifier was relaunched. The running relaunch (`launch-verify/`, `verify-target-fl`) was not read or touched. Two `launch-verify/` absolute paths in the draft's Global checks were rewritten to `launch-verify-1/` in a probe copy (`probes/in/draft-lv1.md`) before preflight read it. The one file that path names, `gate-environment.json`, has the same SHA-256 (`d46c7102…`) in both directories.
  - **Toolkit text read:**
    - `tests/test_report_content_contract.py`: `card_result_reading_errors`, `_mapping_literals`, `_literal_dict_keys`, `_python_printed_dict_key_sets`, `guide_reading_dict_key_sets`, `card_evidence_cells`, `report_cell_rules_apply`, `tracked_report_corpus`, `CardResultReadingTests` and `CardResultReadingBindingTests`.
    - `tests/test_report_content_contract_2.py`: `_prospective_report_cell_violations` and `report_payload_violations`.
    - `tests/__init__.py`, which installs a git shim on `PATH` and replaces `PLUMBRULE_HOST_GATE_LOCK` at import.
    - `tools/report_preflight.py` `draft_errors` and `render_draft`; the `round_close.py` `preflight` subcommand; `tools/lifecycle_gate_dispatch.py` (the env overlay).
    - `references/review-lifecycle.md` and `start-impl/SKILL.md` (the written Evidence-cell rule); `references/inline-repair.md`; `references/untrusted-content.md`.
    - The guide's IMPL-1 `#### Reading at guide time`.
  - **History read:**
    - `git log -S"reading's complete key set"` gives `fef49364` (2026-09-09). The decision row behind it is `docs/audits/operator-decisions-20260910-0025.md` (`…round-23…verify-report-20260908-2020.md#IV-04`, `landed`): "a three-key cell refuses".
    - `git log -S"test_extra_mappings_after_the_guides_readings_are_unflagged"` gives `d6d2802e` (16.12.10 IMPL-3, from v76).
    - v49–v126 were searched for `card_result_reading_errors`, `complete key set`, `mapping output`, `guide_reading_dict_key_sets` and `_python_printed_dict_key_sets`. The hits are v70, v76 and v109. They measured first-span dating, the mapping-count equality and brace placeholders. None measured positional pairing or a dict changed after its assignment, so this is not a duplicate. v119 CR-03 is the precedent for CR-01: preflight runs the gate's own payload reader.
    - The uncommitted drafts v127–v130 hold no hit. v128's patch edits the same `draft_errors` neighbourhood. `fix-CR-01.patch` and `fix-CR-02.patch` apply together with each of v128, v129 and v130 (`test.log` §9).
  - **Where readings ran.**
    - `git clone --shared` checkouts under `…/v131/`, all detached at the reviewed commit:
      - `clone-f0` is pristine (P0);
      - `clone-c1` carries `fix-CR-01.patch` and `clone-c2` carries `fix-CR-02.patch`;
      - `clone` carries both (P1);
      - `clone-f2` carries the test hunks only (F2).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` (`run.sh`).
    - The probes are `probes/probe_v131.py`, `probes/synth.py`, `probes/mutate.py` and `probes/bound.py`.
    - The synthetic repositories are temporary `git init` repositories. They commit an empty tree onto the rule boundary `98ac37b9…`, reached through an alternates file that points at the clone's own object store. No test reads another repository. Every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.37

## Summary

**The base value was not the cause.** `card_result_reading_errors` pairs the cell's mapping literals with the guide's readings **by position**. Its expected list holds only the readings whose printed key set it can derive statically, while the cell's list holds every literal. IMPL-1's guide has two readings:
- OP-01's `print({**{k:r(v) …},'cited':…})`, which it cannot derive;
- the lead's `o={'tool':…,'recording':…,'rows':…};o.update({…8 keys…} if m else {});print(o)`, which it reads as a **complete** 3-key set.

So output 1 (OP-01's post value) was compared with the lead's 3 keys. Measured on the real draft at P0 (Q2):
- Removing the base literal is still refused (V1).
- Quoting the lead's real post value is refused (V2, V3), because `o.update` adds 8 keys that the "complete" set does not admit.
- Only two cell shapes pass: the lead's **base** value moved first (V4), or the lead's post value **cut to its 3 keys** (V5). V5 is the partial-dict shape the rule was built to refuse.

**Neither brief option repairs it.** A reader that skips a mapping labelled `base` leaves V0–V3 refused and breaks V4. A template sentence would have to tell the verifier to quote the guide's statically derivable dicts first and never the lead's real output, which a verifier cannot know.

**Preflight never runs these readers.** `draft_errors` imports nothing from `tests/`. v76 and v109 each dropped "run the staged report readers inside the verifier's draft preflight" as new gate surface, on the premise that their fix left no false red. This is the fourth measured split (v70, v76, v109, v131), and v119 CR-03 already moved the payload class into preflight.

**Two findings, two root causes:**
- **CR-01:** preflight runs the staged gate's four card-cell readers in a child process, so a draft cannot pass preflight and fail them. Size: +58 product lines, 1/1 constant line, +177 test lines.
- **CR-02:** the key-set check matches by key set rather than by position, and treats a dict changed after its assignment as not derivable. Size: +41/−6 reader lines, +86/−2 test lines (one test changed, two added). With CR-02, the unedited draft passes both refusing sweeps.

Neither fits the inline bound.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/report_preflight.py` `draft_errors`, which runs no card-cell reader. The readers live only in `tests/test_report_content_contract.py` (`confirmation_claim_errors`, `card_result_reading_errors`, `card_result_cell_termination_errors`, `card_result_cell_truncation_errors`), which the staged gate reaches through `CardResultReadingBindingTests` and `tests/test_report_content_contract_2.py` `_prospective_report_cell_violations` ← `report_payload_violations`. Test home: `tests/test_report_preflight.py` | **Paid now, on the protected route: one verifier run per occurrence, about 17 minutes here.** At P0 the real draft reads `"exit": 0, "mechanically_valid": true, "errors": []` from `round_close.py preflight`. Staged at its path, the two sweeps read `FAILED (failures=2)` (Q2, `test.log` §1B, §2). The synthetic draft S1 (a source post value, then the lead's base) gives `preflight_errors: []` while the staged reader and the payload route each return the refusal (§1C). This is the fourth recorded split of this one reader family: v70 (16.12.7), v76 (16.12.8, two consecutive runs), v109 (16.12.28) and v131. The child costs 0.22–0.23 s per preflight on the real draft (§7). | **Nothing a reader relies on.** The gate is unchanged. Preflight gains only refusals the gate already makes: the same function, `_prospective_report_cell_violations(text, record=None, root=root)`. Where the gate skips the rules, preflight skips too: no rule commit `98ac37b9…` in the target, which is the consumer case, or committed history. A child that does not answer fails closed by name. The readers run in a child process, because importing `tests` installs a git shim on `PATH` and replaces `PLUMBRULE_HOST_GATE_LOCK` (`tests/__init__.py` `isolate_host_gate_lock`) in a process that may later take the host gate lock. The boundary constant moves to `tools/report_preflight.py`, and the gate module reads it from there, so there is one copy. | v76 dropped this ("This is new gate surface on a protected route. It is dropped, because with CR-01 both refusals measured here no longer exist"), and v109 repeated the drop ("Re-proposing it would be an addition. Once the false positive is gone, the split costs nothing here"). Both drops rest on "no false red is left", which v131 refutes by measurement. v119 CR-03 moved the payload codec into preflight for the same class ("preflight admitted 15 payload cells … and the staged gate refused them, so the protected verifier ran again"). No record argues for keeping the split. | **Subtract the relaunch:** the refusal moves before publication, and no rule is added. `fix-CR-01.patch` makes three changes. (1) `tools/report_preflight.py` gains `REPORT_CELL_RULE_COMMIT`, `_CARD_CELL_READERS` (a child snippet that imports the two gate modules and prints the violations as JSON) and `card_cell_reader_errors(text, *, root)`, plus a call in `draft_errors` for the delivery roles when a root is given and the report is not committed history (+58/−0). (2) `tests/test_report_content_contract.py` reads `REPORT_CELL_RULE_COMMIT = report_preflight.REPORT_CELL_RULE_COMMIT` (1/1). (3) `tests/test_report_preflight.py` gains `CardCellReaderPreflightTests`, four tests (+177/−0). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and for the product file alone "it changes tools/report_preflight.py by more than 3 added or removed lines" (§8). Route: `/impl-guide`, or P1 (`--commit-index --targeted-gate`) as an operator-confirmed `landed` |
| CR-02 | 5 | ⚠️ med. | `tests/test_report_content_contract.py` `card_result_reading_errors`: `for index, (mapping, expected_keys) in enumerate(zip(mappings, expected_key_sets, strict=False), start=1)` pairs by position, against a list `guide_reading_dict_key_sets` filters to its derivable readings. `_python_printed_dict_key_sets` resolves a printed name to its first dict literal, and ignores `o.update(…)`, `o[k]=…`, `o\|=…` and `del o[k]`. Test home: the same module's `CardResultReadingTests` | **Paid now: it refused a faithful cell, and it admits only perverse ones.** On the real draft at P0 (§1A), with `option (c-i)` as the label-skipping reader: V0 as published, V1 with no base literal, V2 with the lead's real 11-key post value, and V3 with post then labelled base each give 1 refusal. V4 (the lead's base moved first) and V5 (the lead's post value truncated to 3 keys) give 0. Label-skip gives 1, 1, 1, 1, 1 and 0. The guide's derivable list for IMPL-1 is `[['recording', 'rows', 'tool']]`. On the delivered tree, the lead printed `{'tool': True, … 'reading_role_words': []}`, 11 keys (`readings.log`). Positional pairing alone (Part D, an unchanged lead dict): "source post, then lead post" is refused at P0 | **Nothing measured.** The round-23 partial dict, the rule's recorded failure, is still refused: `test_the_round_23_dict_comprehension_requires_all_five_output_keys` is unchanged and passes. So is a truncated lead next to a derivable dict (D3: "mapping output 2 disagrees … missing ['recording', 'rows'], unexpected []"). The count check and the OP-06 commit stamp are untouched. A miss names the nearest unmatched output, and every existing message is byte-identical. The relaxation removes refusals and adds none, so no committed report turns red. A dict changed after assignment fails open, exactly as the docstring already promises for anything it cannot derive | The key-set rule: `…round-23…#IV-04` (`landed`, `fef49364`), "a three-key cell refuses". Kept. Positional order: v76 Priced and kept, "An extra mapping placed *before* the guide's readings is still caught as a key mismatch", with its recorded failure named as "the round-23 partial dict". No order failure is recorded. The written rule (`references/review-lifecycle.md`, `start-impl/SKILL.md`) says nothing of order or key sets | **Survivor: the key-set rule, without position.** `fix-CR-02.patch`, one file. `DICT_MUTATORS` plus a walk that drops a name changed after assignment (+20). The matching loop consumes exact key-set matches first, then reports each miss against the nearest unmatched output (+21/−6). `test_extra_mappings_after_the_guides_readings_are_unflagged` now admits the reordered cell, and its displaced cell is refused as "mapping output 2 disagrees". Two new tests. Numstat `127 8`. **Inline fit: no.** `inline_repair_bound` returns "it changes tests/test_report_content_contract.py by more than 3 added or removed lines" (§8). Route: `/impl-guide`, or P1 |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v131.md#CR-01` | whether draft preflight returns the staged card-cell readers' refusal of a cell they refuse, returns nothing off the rule boundary, fails closed when the reader child does not answer, and does so through the `round_close.py preflight` script | From the repository root run `python3 -m unittest tests.test_report_preflight.CardCellReaderPreflightTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the reader lists and the CLI's exit status and JSON `errors` | `FAILED (errors=1)` at `8c095217`, where the class is absent (F0). With the test hunk alone it is `FAILED (errors=4)`, each an `AttributeError` on `tools.report_preflight` (F2). With `fix-CR-01.patch` it is `OK`, 4 tests (F1) |
| `docs/audits/pragmatic-review-report-v131.md#CR-02` | whether a guide reading is matched by key set rather than position, whether a dict changed after assignment promises no key set, and whether a displaced partial copy is still refused | From the repository root run `python3 -m unittest tests.test_report_content_contract.CardResultReadingTests.test_an_underivable_reading_quoted_first_displaces_no_guide_reading tests.test_report_content_contract.CardResultReadingTests.test_a_dict_changed_after_its_assignment_promises_no_key_set tests.test_report_content_contract.CardResultReadingTests.test_extra_mappings_after_the_guides_readings_are_unflagged`. This is an exact structural reading: unittest's own result line over `assertEqual` on the real reader's lists | `FAILED (errors=2)` at `8c095217`, 3 tests run, the two new tests absent (F0). With the test hunks alone it is `FAILED (failures=3)` (F2). With `fix-CR-02.patch` it is `OK`, 3 tests (F1) |

## Questions answered

1. **(a) The rule, and how it pairs.**
   - **Where it lives.** `card_result_reading_errors` (`tests/test_report_content_contract.py`) reads every `## Card results` / `## Card verification` Evidence cell that holds a brace. It enforces two rules:
     - **OP-06:** the cell names this report's own Result or Verification commit. An equal span is preferred, else the first span.
     - **Round-23 IV-04:** the cell carries at least as many mapping literals as the guide card's `#### Reading at guide time` has derivable `python -c` printed dicts, and output *i* has exactly the key set of derivable reading *i*.
   - **The second route.** The probe-payload replay sweep reaches the same function through `_prospective_report_cell_violations`, which runs it alongside `confirmation_claim_errors` and the termination and truncation readers. So both sweeps print one error. In §1A the route's output equals the reader's for every variant.
   - **Pairing:** by position (`zip`), never by key set or by commit. The expected list is filtered and the carried list is not, so a cell that quotes an underivable reading first shifts every comparison. A printed name resolves to its assigned literal however the program changes it afterwards (`o.update`).
   - **Why preflight does not run it.**
     - `draft_errors` ("Check editable bytes; this is never an admission or semantic verdict") imports nothing from `tests/`. The readers exist only as test-module functions.
     - The staged dispatcher's `markdown-report-reader` gate is their only caller on a delivery route.
     - v76 and v109 kept the split deliberately, conditional on their fixes leaving no false red.
   - **Is the rule right?**
     - The OP-06 stamp is right.
     - Key-set completeness is right where the derivation is actually complete.
     - Position is wrong. The guide list is a filtered subsequence, and a cell legitimately carries more: other readings, controls, base values.
     - "Complete" is wrong for a name changed after assignment.
     - Quoting a base value as context is legitimate, and under key-set matching it never displaces a reading (V3, D2).
2. **(b) Reproduction** (`probes/probe_v131.py`; outputs in `test.log` §1–§2).
   - **Synthetic (Part C).** The guide `docs/impl-guides/guide.md` has an IMPL-1 with two readings:
     - `Source: python3 -c "X={'a':1,'b':2};print({k:v for k,v in X.items()})"`, which is underivable;
     - `Lead: … o={'tool':…,'recording':False,'rows':0};o.update({'extra':1} if o['tool'] else {});print(o)`.
     The fixture repository descends from the rule boundary. The draft is a `MechanicalReportDraftTests` verification whose Evidence cell reads "source `{'a': 1, 'b': 2}`; lead base `{'tool': False, 'recording': False, 'rows': 0}`" (S1).
   - **At P0:**
     - `draft_errors(…, root=repo)` returns `[]`.
     - `card_result_reading_errors` and `_prospective_report_cell_violations` each return `["docs/impl-guides/guide.md#IMPL-1: mapping output 1 disagrees with the guide reading's complete key set; missing ['recording', 'rows', 'tool'], unexpected ['a', 'b']"]`.
     - S2 (source post, then lead post) is refused the same way. S3 (lead base first) passes.
   - **The real draft at P0.**
     - Preflight: `{"exit": 0, "mechanically_valid": true, "errors": []}`.
     - Staged at its repository path, with `LIFECYCLE_GATE_SCOPE=staged-artifact` and the subject bound: `FAIL: test_every_post_rule_report_stamps_its_own_copied_readings`, `FAIL: test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`, `FAILED (failures=2)`. This is the coordinator's log exactly.
   - **Under each patch.**
     - **CR-01 alone:** preflight reads `"exit": 1, "mechanically_valid": false` with the same refusal, and synthetic S1 and S2 are refused in preflight. The split is closed, but the false red remains.
     - **CR-02 alone, or both:** every variant V0–V5 and S1–S3 passes. The two sweeps over the staged real draft read `OK` (§2), and preflight is `mechanically_valid: true`.
3. **(c) The smallest central repair, every option priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. One ~17-minute protected verifier run and one coordinator relaunch per occurrence (4 recorded), and every faithful cell for a guide shaped like this one is refused | keeps every rule, and keeps rewarding V4/V5 | refused |
   | **D1 = CR-01:** preflight runs the gate's card-cell readers in a child | +58/−0 product, 1/1 constant, +177 test lines; 0.22 s per preflight with a root on the boundary, nothing elsewhere | keeps the gate unchanged and skips where the gate skips. Alone, it would refuse this draft early, and the verifier could pass only with V4/V5 | proposed (the brief's minimum) |
   | **D2 = CR-02:** key-set matching; a dict changed after assignment is not derivable | +41/−6 reader, +86/−2 test lines, 1 changed test | keeps the round-23 refusal and the OP-06 stamp; admits V0–V3 | proposed |
   | (c-i): skip a mapping literal labelled `base`/`wave base` | ~15 lines (simulated as a `_mapping_literals` filter in §1A) | V0–V3 still refused, V4 newly refused, V5 still admitted | rejected: measured to repair nothing |
   | (c-ii): a template sentence on how to quote base values | prose in `impl-verify/SKILL.md` (46,602 B, delivery family) | no sentence about base values changes V1/V2. The only passing rule is "put the guide's derivable dict first and quote no key the literal lacks", which the verifier cannot derive and which licenses V5 | rejected |
   | D3: in-process `from tests import …` inside `draft_errors` | ~5 lines | swaps `PLUMBRULE_HOST_GATE_LOCK` and prepends a git shim in every caller process, including `--before-verifier` and publication | rejected |
   | D4: move the four readers and their helpers into `tools/` (as v119 did for the codec) | ~400+ moved lines plus their helpers (`report_table_match`, `GUARD`, `_shard_2.guide_card_section_lines`, `_commit_is_ancestor`, …) | same behaviour, and no child | deferred: an order of magnitude larger than D1 for 0.22 s |
   | D5: for a changed dict, keep its literal keys as a lower bound (superset accepted) | ~15 more lines than CR-02 | admits V2/V3 and also V5 (3 ⊇ 3) | rejected: buys nothing measured |
4. **(d) The pins** (synthetic fixtures only).
   - **CR-01**, `tests.test_report_preflight.CardCellReaderPreflightTests`, all new:
     - `test_a_cell_the_staged_readers_refuse_is_refused_before_publication`. On a fixture repository on the boundary, it asserts `(route, reader, card_cell_reader_errors, draft_errors(partial), draft_errors(whole))` equals `([R], [R], [R], [R], [])`.
     - `test_a_target_the_rule_boundary_never_reached_runs_no_cell_reader`: an off-boundary target returns `[]`.
     - `test_a_reader_child_that_does_not_answer_fails_closed`: an exit-1 child and a timeout each give the named refusal.
     - `test_the_preflight_cli_runs_the_readers_in_script_mode`: `tools/round_close.py preflight` runs as a subprocess with the repository root filtered out of `PYTHONPATH`, giving `(1, [R])`.
   - **CR-02**, `tests.test_report_content_contract.CardResultReadingTests`:
     - New: `test_an_underivable_reading_quoted_first_displaces_no_guide_reading`. "Post then base" and "source then base" give `[]`. "Lead partial" gives `["…#IMPL-1: mapping output 2 disagrees … missing ['rows'], unexpected []"]`.
     - New: `test_a_dict_changed_after_its_assignment_promises_no_key_set`. Unchanged gives `[{'tool'}]`; update, setdefault, subscript, augmented and delete each give `[]`.
     - Changed: `test_extra_mappings_after_the_guides_readings_are_unflagged`. The reordered cell is now `[]`, and a displaced partial copy is refused as "mapping output 2 disagrees".
   - **Mutations** (`probes/mutate.py`, §4, each applied alone and then restored). M1–M9 each redden at least one pin:
     - M1, preflight never calls the readers: 2 failures.
     - M2, the rule never applies: 3 failures.
     - M3, the boundary is ignored: the off-boundary test fails.
     - M4, a silent child fails open: the fail-closed test fails.
     - M5, positional pairing restored: 2 failures.
     - M6–M9, no mutation detection, no `update`/`setdefault`, no subscript store or delete, no augmented assignment: the changed-dict test fails.

## Readings

- **Probes** (§1): Parts A–D at P0, CR-01, CR-02 and both, summarized in Q2.
- **Real-draft sweeps** (§2): `FAILED (failures=2)` at P0, `OK` under CR-02.
- **F0/F2/F1** (§3): see `## Expected effects`.
- **Mutations M1–M9** (§4). Afterwards `git diff --numstat` reads the combined patches again: `128 9`, `177 0`, `58 0` (CR-01 contributes `1 1` to the first file).
- **Targeted tests on the patched clone** (§5; one process and a fresh `TMPDIR` per module): 17 modules, all `OK`:
  - `tests.test_report_preflight` 61, `tests.test_report_content_contract` 175 (1 skipped), `_2` 113 and `_3` 61;
  - `tests.test_round_close` 182 and `tests.test_round_close_2` 126;
  - `tests.test_lightweight_contract` 130 and `tests.test_lifecycle_gate_dispatch` 120;
  - `tests.test_durable_projection` 23, `tests.test_implementation_authorship` 35, `tests.test_iv_identity` 7, `tests.test_measurement_corrections` 21, `tests.test_reader_adjudications` 7, `tests.test_verification_checks` 31, `tests.test_round_close_outcome_resume` 51 and `tests.test_version_consistency` 32.

  The P0 controls are `test_report_preflight` 57 (18.7–26.3 s, against 20.0–37.4 s patched; this host's timings are noisy), `test_round_close` 182 and `test_round_close_2` 126. One earlier batch was void: its tree was re-patched mid-run, and it was stopped. A failure it recorded was real and is fixed. The first fixture committed `docs/impl-guides/guide.md`, which `LifecycleFixtureRoleTests` classifies as unknown, so the fixture now commits an empty tree. The whole-tree runner was not run (brief).
- **Lint (patched clone, §6):** `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files").
- **Patches** (§9): each applies alone at `8c095217`, together, and together with v128's, v129's or v130's patch.
- **Gate:** the patches were reverted from `clone` before the gate, so the clone holds only this report, staged by exact path.

## What was not done

- **The relaunched verifier and `verify-target-fl`** were not read or touched. Preflight read the draft copy whose Global checks name `launch-verify-1/`.
- **No end-to-end protected run.** The lost run's ~17 minutes is the coordinator's figure. The 0.22 s child cost was measured on the real draft in `clone-c1`, not inside a protected launch.
- **The other three card-cell readers** have no measured false red here. CR-01 runs them because the payload sweep already runs all four as one list. CR-02 changes only the key-set reader.
- **`round_close.render_report`**, the implementation-report writer, does no key-set check. It was not changed.

## Open operator questions

1. **Re-opening the v76/v109 drop.** Both drops of "preflight runs the staged readers" rest on "no false red is left". Does v131's fourth split, together with v119 CR-03's precedent, admit CR-01?
2. **Route.** Neither finding is inline-fit. Should they ship through `/impl-guide`, or through P1 as operator-confirmed `landed` under `--commit-index --targeted-gate`?
3. **Order of landing.** CR-02 alone clears this draft. CR-01 alone turns the next false red into a pre-publication refusal, which here the verifier could clear only with V4 or V5. Should they land together?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The OP-06 commit stamp | one reader branch | recorded measured failure F-79 (v76) | unchanged by both patches |
| The key-set completeness rule | the count check plus exact key-set equality | recorded measured failure: the round-23 partial dict (`…#IV-04`, `landed`) | `test_the_round_23_dict_comprehension_requires_all_five_output_keys` unchanged and green; D3 refused |
| Host-owned publication: the orchestrator stages, gates and commits | — | the protected envelope's choice; CR-01 only makes the verifier's own preflight see the gate's cell readers | `launch-verify-1/prompt.txt` publication clause |
| The readers living in `tests/` | the child process (0.22 s) | moving them is D4, an order of magnitude larger | Q3 |

## Additive recommendations found and dropped

- **A template sentence on quoting base values** (c-ii). It is prose, and it is measured to repair nothing (Q3).
- **A `docs/diagnostics/` record** for the split. That is documentation. The test classes and the constant's comment state the rule.
- **Running the dispatcher in a stage clone from the verifier.** That is new gate surface and is larger than CR-01.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `8c095217c2da56946b127941141b8a4258a57f4c`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v131.md`
