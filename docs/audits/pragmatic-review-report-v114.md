# Pragmatic Review — v114

## Review moment
- **Date:** 2026-11-27 02:41:52
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9c9b9cb8fdb50b9f7539b1f4ddd3ef56171e4c97 — docs: G-324 — pragmatic v113 CR-01 queued as a card for the next 16.12.29 package boundary
- **Scope:** one subject: a protected verifier's draft that passes `round_close.py preflight --role verification` and is then refused by the staged verification-role gate on its `Cost vector` field.
  - **The subject.** The first protected verifier of `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md` ran from `launch-verify-attempt1/`. Its `verifier/draft.md` has SHA-256 `9b4a9021d4daca78eb3c32b60c90e25c9344fc1c699b709b923f94454d85550c`. Its own `verifier/preflight.out` reads `"errors":[]`, `"mechanically_valid":true`. The staged dispatcher then failed `tests.test_report_content_contract_2.CostVectorStatesItsNumberTests.test_every_post_boundary_report_states_its_prompt_context_number`: "the `Cost vector` field names no prompt/context byte dimension at all". The field said `prompt bytes 35,477 (the payload)`. The cost was one whole verifier rerun, and the rerun reached a different verdict (IMPL-1 `partial`).
  - **Toolkit text read:**
    - `tools/round_close.py`: the `preflight` command;
    - `tools/report_preflight.py`: `draft_errors`;
    - `tools/lifecycle_gate_dispatch.py`: `GATE_COMMANDS` and `commands_for_gate_ids`;
    - `references/finding_guard.py`: `StagedRole`, `_ROLE_GATES` and `inline_repair_bound`;
    - `tests/gate_scope.py`;
    - `tests/test_report_content_contract.py`: `PROMPT_CONTEXT_DIMENSION`, `CONTEXT_BYTE_VALUE`, `cost_vector_field`, `cost_vector_defect` and `cost_vector_reading`;
    - `tests/test_report_content_contract_2.py`: `CostVectorStatesItsNumberTests`, `CostVectorPredicateTests`, `routing_evidence_contract_defects` and `report_metadata_row`;
    - every corpus-sweep test of the seven gate modules the verification role selects;
    - the `Cost vector` rows of `impl-verify/SKILL.md`, `start-impl/SKILL.md` and `outcome-review/SKILL.md`;
    - `references/review-lifecycle.md` `## Durable evidence and compact projection`, `references/runtime-execution.md` and `references/inline-repair.md`.
  - **History read:**
    - `git log -S'cost_vector_defect'` gives `a2e224e0` ("feat: make a cost receipt state its number [IMPL-11]"). That commit says the reader replaced a template-only check because "every real field omitted the prompt/context dimension", and that "The template check stays — it enforces a different rule".
    - v49 to v113 were searched for `preflight`, `Cost vector`, `cost_vector` and `mechanically_valid`. v75, v76, v80 and v109 measured the same split: a draft that preflight passes and a later reader refuses. v76 dropped running the staged readers inside the verifier's preflight as "new gate surface on a protected route". v109 kept "preflight not running the content readers" as deliberate. `docs/audits/operator-decisions-20261112-0734-guide-me-after-16-12-11.md#G-222` decided no card for one such reader once its producer was fixed. None of them measured the `Cost vector` reader.
    - The evidence runs under `…/evidence/c2*` and `c30-next-20261116` were searched for the reader's two refusal texts. Two earlier staged-gate logs carry it, both on implementation reports that the orchestrator wrote and could edit: `c26-161211-20261111/report-kit-161211/signer-work/staged-gate.err` (v78's report) and `c28-next-20261114/report-kit-v86/signer-work/staged-gate.log` (v86's report). The canonical-layout draft is the first protected author to hit it.
  - **Where readings ran.** Readings ran in fresh `git clone --shared` clones under `…/c30-next-20261116/v114/`.
    - `clone` is at the reviewed commit. `fix.patch` was built and tested there, then reverted before the final gate.
    - `at8af` is at `8af23af142cc028a97d0879b7f1128d75b0da759`, the verifier's own admitted base, with the draft staged at `…-verify-report-20261127-0205.md`.
    - Every Bash command ran with `env.sh` sourced, `PLUMBRULE_HOST_GATE_LOCK` set to the private lock and `TMUX`/`TMUX_PANE` dropped. `records.noindex/` was only read.
    - Every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**The gap is a class, not one reader.** The verification-role gate runs seven gates. Its report-reader gate alone carries 13 corpus sweeps whose role covers a verification report, and `tools/` and `references/` call none of their readers (Q1). Three single-edit mutations of the same draft each pass preflight with `"errors":[]` and fail the gate, on three different readers (P2, M-confirm, M-tier). For this draft, the `Cost vector` reader was the only one that refused it: changing `prompt bytes` to `prompt/context bytes` makes the dispatcher exit 0 (P3).

**The producer is the template.** The `impl-verify/SKILL.md` row says only "retain all local counts and prompt/context bytes". It never shows the form the reader accepts: the label, then a number with its unit. The verifier read that file (`cat impl-verify/SKILL.md` in its native log) and paraphrased the row. The rerun, given the same prompt, wrote `Prompt/context bytes: the dispatch payload 35,477 B`. So the same text produced one refused field and one accepted field. Filled with a number, the template row itself fails the reader at HEAD (F7).

**The fix.** It shows the accepted form in the template, byte for byte in place of the description: `retain local counts; \`prompt/context bytes: N B\``. That is +1/−1 in one file, 0 bytes net, plus an add-only test that fills the shipped row and runs the shipped reader (`fix.patch`). It fits the inline bound (R-bound). Making preflight call the reader instead would move 61 lines of reader code into `tools/`, which today imports nothing from `tests/`, and it would close 1 of 13 sweeps. v76 and v109 already declined to grow preflight that way.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `impl-verify/SKILL.md` report template, the `**Cost vector:**` row's closing clause "retain all local counts and prompt/context bytes" | **The cost is being paid now, on a protected route.** The unchanged draft passes preflight (P1: `"errors":[]`, exit 0) and fails the staged dispatcher at `8af23af1` on exactly this sweep (P2: exit 1, 41 s, `FAILED (failures=1, skipped=24)` in the report-reader gate). A protected verifier's report cannot be edited after it returns, so the only route was a whole verifier rerun: 02:10:08 to 02:19:32 for the rerun's draft. The brief puts the rerun at 12 min and about 340k tokens, and it reached a different verdict. The row's own text fails the reader when filled with a number: `names the prompt/context byte dimension and states no value for it` (F7, HEAD). The same reader refused two earlier implementation-report drafts (c26, c28). The committed corpus shows the label the reader wants: all 343 post-boundary carriers (132 verification, 117 implementation, 94 outcome) write exactly `prompt/context bytes` (R2). | **Nothing.** The new clause keeps every fragment `routing_evidence_contract_defects` pins: `**Cost vector:**`, `wall clock`, `coordination`, `` `unavailable` `` and `prompt/context byte` (`RoutingEvidenceContractTests` pass, F4). The file stays 46,642 B (F6). No fixture records its digest, so no context-budget figure moves. `tools/skill_payload_budget.py` exits 0 (F5). The reader, its corpus sweep and the committed reports are untouched: `cost_vector_reading` stays `0 of 343` (R1). | **None for the descriptive wording.** `a2e224e0` moved enforcement from the templates to the reports because "every real field omitted the prompt/context dimension". It kept the template check for "a different rule", the presence of the fragment, which the new wording keeps. No commit or report gives a reason for describing the dimension instead of showing its form. | **Replace the description with the accepted form.** In `impl-verify/SKILL.md`, `retain all local counts and prompt/context bytes}` becomes ``retain local counts; `prompt/context bytes: N B`}`` (+1/−1, 0 bytes net). `tests/test_report_content_contract_2.py` `CostVectorPredicateTests` gains `test_the_impl_verify_template_row_filled_with_a_number_is_clean` (+11/−0). That test reads the shipped row through `report_metadata_row` and replaces ` N B` with ` 35,477 B`. It then asserts that the shipped `cost_vector_defect` returns `None`. **Inline fit: yes by size and shape.** `inline_repair_bound` returns `None` when the row names `impl-verify/SKILL.md` (R-bound). Two conditions apply. As a `CR-nn` it needs G-64 admission into the running version. Placement forbids committing it while the repair round now in flight runs its wave or `close-round`. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v114.md#CR-01` | whether the shipped `impl-verify/SKILL.md` `Cost vector` template row, with its byte placeholder filled by one number, is a field the shipped `cost_vector_defect` accepts | From the repository root run `python3 -m unittest tests.test_report_content_contract_2.CostVectorPredicateTests.test_the_impl_verify_template_row_filled_with_a_number_is_clean`. This is an exact structural reading: unittest's own result line over an `assertIsNone` on the shipped reader's return value for the shipped row | `FAILED (errors=1)` at `9c9b9cb8`, where the test is absent (F0). With the test alone it is `FAILED (failures=1)`: `'names the prompt/context byte dimension and states no value for it — …' is not None` (F2). With `fix.patch` it is `OK` (F1). |

## Questions answered

1. **What the verification-role gate runs that preflight does not.**
   - **The gates.** `_ROLE_GATES[StagedRole.VERIFICATION]` is `lossless`, `markdown-falsifiability-reader`, `markdown-finding-reader`, `markdown-goal-reader`, `markdown-lightweight-reader`, `markdown-report-reader` and `markdown-runtime-reader`. Each one past `lossless` runs whole `unittest` modules with `LIFECYCLE_GATE_SCOPE=staged-artifact`. Corpus sweeps are narrowed to the staged path through `LIFECYCLE_GATE_STAGED_PATHS`.
   - **Preflight.** `round_close.py preflight` calls `report_preflight.draft_errors`, whose docstring reads "Check editable bytes; this is never an admission or semantic verdict". For verification it runs the guard's artifact parse and scope check, `verification_measurement_errors`, the IV-severity read, the carried-IV aliases, `verification_global_checks`, `reader_adjudication_errors`, `remeasurement_declaration_errors`, `repair_invocation_errors`, `source_errors`, `validate_record_bytes`, the cost-receipt check and `global_gate_resumption.report_errors`. Of the gate's `markdown-*` readers it runs none. The lossless `check` gate it also does not run.
   - **The report-reader sweeps that read a staged verification report.** These are the corpus sweeps of `tests.test_report_content_contract`, `_2` and `_3` whose role pattern covers `-verify-report-`. `grep -lw` over `tools/*.py` and `references/*.py` finds 0 callers for every one of their readers (Q1 census):
     - `NamedModelInReportsTests` (`rows_naming_no_model`);
     - `ConfirmationEvidenceInReportsTests` (`confirmation_claim_errors`);
     - `AbsoluteLineRangeInExpectedEffectsTests` (`pins_absolute_line_range`);
     - `BasicRegexAlternationInExpectedEffectsTests` (`basic_regex_alternation_rows`);
     - `ArtifactNamedSymbolResolutionTests` (its own local `_resolves`; `tools/probe_runner.py` has an unrelated function of the same name);
     - `CardResultReadingBindingTests`, `CardResultCellTerminationBindingTests` and `CardResultCellTruncationBindingTests` (the three `card_result_*_errors`);
     - `DirectProtectedAdmissionInVerificationReportsTests` (`direct_protected_admission_corpus_errors`). Preflight's `validate_record_bytes` overlaps it in part, and v80 measured the gap.
     - `CanonicalProbePayloadEvidenceTests` (`report_payload_violations`);
     - `CostVectorStatesItsNumberTests` (`cost_vector_defect`);
     - `BoundDispatchReportTests` (`bound_dispatch_report_errors`);
     - `ProducedReportSectionContractTests` (`produced_section_violates`).
   - **It is a class, measured.** Each of three one-edit mutations of the draft passes preflight with `"errors":[]` and fails the staged dispatcher at `8af23af1`:
     - `Cost vector` (`prompt bytes`, unchanged): `CostVectorStatesItsNumberTests` fails (P2).
     - IMPL-4's Card verification Evidence replaced by "the added rule is already in place beside `**Flat start**`": `ConfirmationEvidenceInReportsTests` and `CanonicalProbePayloadEvidenceTests` fail (M-confirm).
     - The `Reasoning tier applied` field's model names removed, with tier and effort kept: `NamedModelInReportsTests` fails (M-tier).
   - **Only one reader refused this draft.** With `prompt bytes` changed to `prompt/context bytes`, preflight stays clean and the dispatcher exits 0 across all seven gates (348 and 221 tests, P3). The implementation-role preflight has the same split. Its role adds `full_gate_run_errors`, `implementation_authorship.errors`, `implementation_readiness_errors` and `unadmitted_writer_errors`, but none of the corpus-sweep readers. The two earlier refusals of this reader (c26, c28) were implementation drafts.
2. **The smallest change, priced.**

   | Option | Size | Effect (measured) | What else it moves |
   |---|---|---|---|
   | (a) Preflight calls `cost_vector_defect` | The reader is 61 lines in `tests/test_report_content_contract.py`: `field_bullet_block` 30, `cost_vector_field` 10, `cost_vector_defect` 17 and four one-line patterns (A-price). Moving it to `tools/` and adding a `draft_errors` call for three roles is roughly +65/−58 over three files. | Preflight would refuse this draft. It would still pass the M-confirm and M-tier drafts: 1 of 13 sweeps. | `field_bullet_block` also parses the tier field (3 callers), so either it moves too or it is duplicated. No `tools/` or `references/` module imports `tests/` today (0). v76, v109 and G-222 declined this kind of preflight growth. |
   | (b) **CR-01:** the template shows `prompt/context bytes: N B` | +1/−1, 0 bytes, one file; +11 test lines | The template row, filled, now passes the reader (F7: HEAD refuses, patched `None`). The rerun shows a verifier writes the label when it has it. Still a text instruction: nothing makes a verifier copy it. | Nothing. Byte-neutral on a mandatory-path file, no digest pin, budget gate exit 0. |
   | (c) Widen the reader to accept `prompt bytes` | +3/−1 formatted for the label alone | **The label alone is not enough.** With the label widened in process, the measured draft passes only because `222,386 B` follows later in the field. A field reading `prompt bytes 35,477 (the payload).` is still refused: "states no value for it" (W-1). `CONTEXT_BYTE_VALUE` needs a unit after the number, and `test_a_count_that_carries_no_byte_unit_does_not_discharge` records why. | A second pattern change, against that recorded reason. |
   | (d) The verifier runs the real dispatcher on a `git clone --shared` scratch stage of its rendering | about 1 brief sentence | Covers all 13 sweeps and every other gate, with no reader moved: a clone takes under 1 s (88 MB), and the dispatcher takes 41 s and 48 s here (P2, P3). | New gate surface inside the protected publication step, which today says "after round_close.py preflight … the orchestrator writes, stages, gates and commits". v76 dropped exactly this. Open operator question 1. |

3. **Is the template explicit about the wording? No.**
   - **`impl-verify/SKILL.md`.** The row is "{independent token, spend, wall clock, and coordination evidence; runtime-only token/spend may be literal `unavailable`; retain all local counts and prompt/context bytes}". It uses the phrase only as something to retain. It never says the field must carry that label, or that a number with a byte unit must follow it. The `prompt/context bytes` phrase is in the row only because `routing_evidence_contract_defects` pins the fragment `prompt/context byte`. That check enforces presence in the template, not the form of a report's field.
   - **The protected prompt.** `launch-verify-attempt1/prompt.txt` (35,477 B) contains neither `Cost vector` nor `prompt/context` (0 hits). The template is the only producer text the verifier had.
   - **The other two producers.**
     - `start-impl/SKILL.md` reads "every local action and prompt/context byte remains separately countable".
     - `outcome-review/SKILL.md` reads "retain local counts, timings, and prompt/context bytes".
     - The reader covers both roles, and both rows describe the dimension without showing its form. The protected outcome owner has not been measured hitting it; implementation drafts have (c26, c28). They are left to the next guide (Open operator question 2), because one row per file keeps CR-01 inside the inline bound.

## Readings

- **P1:** at `8af23af1`, `python3 tools/round_close.py preflight --draft <attempt-1 draft.md> --artifact-path …-verify-report-20261127-0205.md --role verification --root .` gives `{"errors":[],…,"mechanically_valid":true,…}` and exit 0.
- **P2:** the unchanged draft staged at that path: `lifecycle_gate_dispatch.py --root . --path <it> --execute` gives exit 1 in 41 s. The first four gates are `OK`. The report reader gives `FAIL: test_every_post_boundary_report_states_its_prompt_context_number … 'names no prompt/context byte dimension at all' is not None` and `Ran 348 tests … FAILED (failures=1, skipped=24)`.
- **P3:** the same draft with only `; prompt bytes 35,477 (the payload)` changed to `; prompt/context bytes 35,477 (the payload)`. Preflight gives exit 0. The dispatcher gives exit 0 in 48 s; the report reader gives `Ran 348 tests … OK (skipped=24)` and the runtime reader `Ran 221 tests … OK (skipped=16)`.
- **M-confirm:** P3's draft with IMPL-4's Card verification Evidence replaced. Preflight gives `"errors":[]`. The dispatcher gives exit 1: `ConfirmationEvidenceInReportsTests…` and `CanonicalProbePayloadEvidenceTests…`, `FAILED (failures=2, skipped=24)`.
- **M-tier:** P3's draft with the tier field's `claude-opus-5-5`, `model: opus` and `gpt-6-luna` removed. Preflight gives `"errors":[]`. The dispatcher gives exit 1: `NamedModelInReportsTests…` "the `Reasoning tier applied` field names no model at all".
- **Q1 census:** 0 `tools/*.py` or `references/*.py` files name each of the 13 readers above. The verification gate list is the seven IDs in Q1.
- **R1:** `cost_vector_reading()` at `9c9b9cb8` gives `0 of 343 post-boundary \`Cost vector\` carrier(s) state no prompt/context byte number`. It gives the same with `fix.patch`.
- **R2:** of the 343 carriers, every one matches the dimension as exactly `prompt/context bytes`: verification 132, implementation 117, outcome 94.
- **Rerun:** `launch-verify/args.json` was written at 02:10:08 and `verifier/draft.md` at 02:19:32. Its field reads `Prompt/context bytes: the dispatch payload 35,477 B and the three source-tuple originals 222,386 B`. Its `prompt.txt` holds 0 `prompt/context` or `Cost vector` hits.
- **W-1:** with `PROMPT_CONTEXT_DIMENSION` widened in process to admit `prompt bytes`, the attempt-1 draft's field gives `None`. The synthetic `coordination: one verifier launch; prompt bytes 35,477 (the payload).` gives "names the prompt/context byte dimension and states no value for it". An earlier add-only test of that shape failed for the same reason, so option (c) was discarded.
- **F0:** at `9c9b9cb8`, the Expected-effects command gives `FAILED (errors=1)`.
- **F2:** with the test alone it gives `FAILED (failures=1)` and `AssertionError: 'names the prompt/context byte dimension and states no value for it — a local count is discharged by its number, never by naming the file that holds it' is not None`.
- **F1:** with `fix.patch` (numstat `1 1 impl-verify/SKILL.md`, `11 0 tests/test_report_content_contract_2.py`), it gives `OK`.
- **F3:** `CostVectorPredicateTests`, `CostVectorStatesItsNumberTests` and `CostVectorReadingTests` with `fix.patch` give `OK`.
- **F4:** `RoutingEvidenceContractTests` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` with `fix.patch` give `Ran 14 tests … OK`.
- **F5:** `tools/skill_payload_budget.py` with `fix.patch` exits 0. Its largest is `impl-guide` at 47,953 B, and `impl-verify` is unchanged.
- **F6:** `impl-verify/SKILL.md` is 46,642 B at HEAD and 46,642 B patched. Neither its SHA-256 nor its blob ID appears under `tests/`, `tools/`, `references/` or `.plumbrule/`.
- **F7:** the shipped template row, read through `report_metadata_row` with ` N B` replaced by ` 35,477 B` and passed to `cost_vector_defect`. At HEAD this gives "names the prompt/context byte dimension and states no value for it — …". Patched, it gives `None`.
- **F8:** the measured wording `…; prompt bytes 35,477 (the payload) plus the three originals 222,386 B read in full` gives `'names no prompt/context byte dimension at all'`. `fix.patch` does not change this, because the reader is unchanged.
- **A-price:** `field_bullet_block` 30, `cost_vector_field` 10, `cost_vector_defect` 17, and `COST_VECTOR_FIELD_BULLET`, `PROMPT_CONTEXT_DIMENSION`, `CONTEXT_BYTE_VALUE`, `NO_MANDATORY_FAMILY` 1 each: 61 lines. 0 `tools/` or `references/` modules import `tests`. `field_bullet_block(` has 3 call sites.
- **D-price:** `git clone --shared` plus a detached checkout at `8af23af1` takes under 1 s and 88 MB; the dispatcher takes 41 s (P2) and 48 s (P3).
- **R-bound:** `inline_repair_bound([('1','1','impl-verify/SKILL.md'),('11','0','tests/test_report_content_contract_2.py')], <row naming impl-verify/SKILL.md>)` gives `None`.
- **R-lint:** `ruff format --check` and `ruff check` are clean on `tests/test_report_content_contract_2.py`.

## Open operator questions

1. **The class gap has now cost four protected or gated retries.** These were v76 (card Evidence), v80 (the admission record), v109 (a placeholder in Evidence) and this run. Each time the instance was fixed at its producer or reader, and the split stayed. Option (d) closes the whole class for one dispatcher run, 41 to 48 s, inside the verifier. It is new gate surface on the protected publication step, which v76 dropped. Should it stay dropped?
2. **The same wording in `start-impl/SKILL.md` and `outcome-review/SKILL.md`.** Two implementation drafts hit this reader. A protected outcome owner has not been measured hitting it. A byte-neutral reword of each row would be one more file each, outside this finding's inline bound. The next guide decides.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `cost_vector_defect`'s exact label and its unit-after-number value rule | 0 lines changed | The unit rule has a recorded reason (`test_a_count_that_carries_no_byte_unit_does_not_discharge`: "2 retries" must not answer a byte question). Widening the label alone does not admit the measured paraphrase (W-1). All 343 committed carriers already use the label. | `a2e224e0`; R2; W-1 |
| `draft_errors` not running the `markdown-*` readers | 0 lines | Its docstring scopes it to editable bytes, v76 and v109 kept the split, and G-222 decided the analogous v80 case as "the staged gate's refusal is enough". Moving one reader closes 1 of 13 (option a). | `tools/report_preflight.py`; v76; v109; G-222 |
| `routing_evidence_contract_defects`' template fragment check | 0 lines | It still pins the fragment presence that `a2e224e0` kept on purpose, and CR-01's wording satisfies it (F4). | `a2e224e0`; F4 |

## Additive recommendations found and dropped

- **Moving `cost_vector_defect` into `tools/report_preflight.py` and calling it from `draft_errors`** (option a). Dropped as additive and as 1 of 13. G-222's precedent applies.
- **A dispatcher run on a scratch stage clone inside the verifier** (option d). Dropped as new protected gate surface, by v76. It is carried as Open operator question 1 because the recurrence count has grown since.
- **Naming the `prompt/context bytes` form in the protected dispatch prompt (`wave_driver.py`'s envelope).** Dropped. It would be a second carrier of a rule the template already carries.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `9c9b9cb8fdb50b9f7539b1f4ddd3ef56171e4c97`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v114.md`
