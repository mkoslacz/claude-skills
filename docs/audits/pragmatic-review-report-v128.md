# Pragmatic Review — v128

## Review moment
- **Date:** 2026-11-28 20:50:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9f07f7ebbfda1cb0313db93fd0421c264f8c168f — docs: record G-371 and G-372 (flat role directories: operator answers D4-A, D5-A at 20, D6-A and the promotion defaults)
- **Scope:** why a protected `/impl-verify` ran its whole managed-probe set twice, once batched and once per card, and whether the `## Probe results` `Command` cell contract is the cause.
  - **Subject.** The consumer session "Software factory workflow" reported it on 16.12.35. The operator's words: "niech nie uruchamia dla każdej z kart bo powinno to iść raz dla całości". The report was treated as data.
    - 19:18–19:52: one `scratch_workspace.py run-probes` call with 13 `--spec`. It ran 98 probes, all `match`, with 98 restorations verified. `full.json` `batch_evidence.duration_seconds` is 2015.16.
    - 19:54–20:24: the same 98 probes ran again as 13 per-card calls. The durations in `b2/r01.json`–`r13.json` sum to 1800.8 s. Verdicts and reddened sets are identical probe for probe, and all 13 generated-spec SHA-256 values equal the batch's.
  - **Consumer evidence read** (only the brief's paths):
    - `full.json` and `b2/r01–r13.json`, parsed with `python3 -I`.
    - The published verification report (244,258 B), its `## Probe results` section only. That section is 102,678 B. Its 98 `Command` cells hold 42,140 B, 430 B each, one per-card call per row.
    - Bounded `rg` reads of the verifier transcript. Its own measurements, quoted from tool results:
      - "Measure probe table column sizes" printed `6:134064` and `335855 …/draft.md`.
      - The next steps were "Read draft part 1", "Split generated specs per card with short paths" and "Re-run probes per card with short commands".
      - The thinking blocks are empty in the transcript, so the motive is read from those step names. The final reply says the 244,258 B report was still "more than this agent can echo back byte for byte".
  - **Toolkit text read:**
    - `impl-verify/SKILL.md` `## MUTATION-PROBE WORKSPACE` and the `## Probe results` template.
    - `start-impl/SKILL.md` `## Probe results` and `references/review-lifecycle.md` `## Expected effects` (the probe bullets).
    - `references/managed-probe-worktrees.md`.
    - `references/scratch_workspace.py` (`_run_probes`, `main`'s `run-probes` parser).
    - `tools/report_preflight.py` (`probe_payload_errors`, `draft_errors`, `render_draft`).
    - `tests/test_report_content_contract_2.py` `report_payload_violations`.
    - `tests/test_runtime_execution_contract.py` (`MANAGED_PROBE_COMMAND`, `rows_recording_a_count`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it`, `test_every_documented_managed_route_uses_the_fixed_grammar`).
    - `references/inline-repair.md`, `references/untrusted-content.md`.
  - **History read:**
    - `git log -S'not only \`ran=\`'` gives `b35377a4`, "docs: make the probe row's Command and Reddened cells re-runnable". That commit implements `…-verify-report-20260819-0450.md#IV-01`: "every `Command` cell named the inner `python3 -m unittest …` command rather than the mandated `run-probes` invocation".
    - v49–v126 were searched for `Command cell`, `` Command` cell ``, `run-probes`, `per-spec`, `--spec`, `Probe results`, `batch argv`, `generated-specs` and `per card`. The hits:
      - v97 (an overlay refusal), v111 (a `rebind` command), v119 (the payload codec; its dropped option (c) was "`run-probes --json` emits each probe's canonical cell"), v122 (the release line).
      - The `per card` hits concern card walks.
      - None prices the `Command` cell or a batch re-run, so this is not a duplicate. v127 is not committed.
  - **Where readings ran.**
    - Three `git clone --shared` checkouts under `…/c30-next-20261116/v128/`, all detached at the reviewed commit:
      - `clone-f0` stays pristine (P0);
      - `clone-p2` carries only the test hunk (F2);
      - `clone` carries `fix-CR-01.patch` (P1).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` (`run.sh`).
    - The probes are `probes/probe_v128.py`, `probes/generated_subset.py`, `probes/mutate.py` and `probes/bound.py`. Every fixture is synthetic, and no test reads another repository. All commands and outputs are in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.37

## Summary

**The second run was paid for formatting.** No reader reads a `## Probe results` `Command` cell against any run. The rule that a row repeats its batch's whole argv is prose only.
- The template says "`Command` is only that `run-probes` call" and "Keep the exact invocation, not only `ran=`". Its worked row shows `--spec <source-relative-spec-path> [--spec <path> ...]`.
- So a batch of N specs puts all N `--spec` arguments into every row. In the synthetic reproduction a cell costs `356 + 50·N` B, and the consumer's draft carried 134,064 B of Command cells in 335,855 B.
- The verifier's only other legal way to a shorter cell was to run every card again: +1,801 s, with identical verdicts.

**Nothing would have refused a shorter cell** (Q2). At P0, preflight's `draft_errors` and the staged gate's `report_payload_violations` admit all seven forms:
- the full batch argv;
- a per-spec argv;
- a `batch-1 --spec …` reference, declared or undeclared;
- a reference to a foreign spec;
- a declaration that is not `run-probes`;
- `echo fabricated`.

The recorded justification (`IV-01`, `b35377a4`) is re-runnability, and a declared batch keeps it.

**One subtraction.** CR-01 writes the batch's exact call once and has each row cite its own spec of it, so the attempted set runs once.
- The section gains a `Probe batch \`batch-1\`: \`<call>\`` line, and each row's Command cell is `batch-1 --spec <spec>`. The consumer's table would hold about 7 KB of Command bytes instead of 134 KB, at no added run.
- The template says "Never re-run to shorten a row".
- The reference form is bound: preflight and the staged gate share one reader. It refuses an undeclared batch, a spec outside the batch, a twice-declared batch and a declaration that is not `run-probes … --json`. Every other cell form is read exactly as at 16.12.37.
- `impl-verify/SKILL.md` stays byte-neutral (46,602 B), so no context-budget figure moves.
- Not inline: `inline_repair_bound` names four changed files.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ⚠️ med. | `impl-verify/SKILL.md` `## Probe results` prose ("`Command` is only that `run-probes` call", "Keep the exact invocation, not only `ran=`") and its worked row's `--spec <source-relative-spec-path> [--spec <path> ...]`. With them, every row of an N-spec batch repeats all N `--spec` arguments, and no shorter form is admitted. Reader home: `tools/report_preflight.py` beside `probe_payload_errors`, called from `draft_errors` and from `tests/test_report_content_contract_2.py` `report_payload_violations`. Test home: `tests/test_report_preflight.py` | **Paid now, per batched verification, in one of two currencies.** (a) **Bytes:** a Command cell is `356 + 50·N` B on the synthetic shape (Q2: 406 B at N=1, 1,006 B at N=13, 1,656 B at N=26), times R rows. The consumer's 13-spec, 98-row draft carried 134,064 B of Command cells in 335,855 B. (b) **Time:** the verifier instead re-ran all 98 probes per card to get one-spec commands. That took 13 more owner allocations and 1,800.8 s against the batch's 2,015.2 s, and produced byte-identical verdicts and reddened sets. The published report still carries 42,140 B of Command cells (430 B × 98), 244,258 B in all. A per-spec argv can never cite the batch's own run: `run-probes` refuses a `--generated-specs` mapping that names an undeclared spec ("generated inputs must name unique declared probe specs", Q2c) | **Nothing a reader relies on.** No reader binds a Command cell to a run at 16.12.37 (Q2b, P0: 7/7 forms admitted by both readers). `rows_recording_a_count` reads the cell only to pick a Reddened vocabulary, and a `batch-1 --spec …` cell falls back to the default vocabulary like any non-managed cell. The worked row and `VERIFIER_PROBE_COMMAND` are unchanged, so `test_delivery_report_templates_retain_probe_capacity_and_closeout` and the managed-route grammar sweep hold. The clauses "not the inner test command", "never the spec's", `predicted_reddened_tests`, `run-probes`, "staged" and "index" stay, so `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` and `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state` pass. Full argv and per-spec cells read exactly as before | **Kept and reused:** `…-verify-report-20260819-0450.md#IV-01` via `b35377a4`, "a row nobody could re-run" (the inner `unittest` command). A declared `run-probes … --json` batch is re-runnable, and a declaration naming the inner command now refuses. **For repeating the batch argv in every row: none.** The pins assert the route and clauses, never one argv per row. **For a per-card re-run: none.** `impl-verify` line 91 gives the verifier "one unique `verifier:<identity>` for its serial spec batch", and the only re-run rule (`review-lifecycle.md` line 443) is for an attribution a batch leaves ambiguous. All 98 probes matched, so none was ambiguous | **Survivor: one batch run per verification, declared once.** The rows stop carrying the batch argv: `Probe batch \`batch-1\`: \`<call>\`` is written once, and each row writes `batch-1 --spec <spec>`, with the clause "Never re-run to shorten a row". `probe_command_errors` refuses an undeclared batch, a foreign spec, a twice-declared batch and a declaration that is no `run-probes … --json` call. It is wired into `draft_errors` (beside the payload reader, under the same committed-history exemption) and into the staged gate's `report_payload_violations`. `fix-CR-01.patch` numstat: `4 5` `impl-verify/SKILL.md` (byte-neutral, 46,602 B before and after), `55 1` `tools/report_preflight.py`, `2 1` `tests/test_report_content_contract_2.py`, `132 0` `tests/test_report_preflight.py` (new `ProbeBatchReferenceTests`, five tests). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file". The route is P1 (`--commit-index --targeted-gate`, after a G-64 admission, `docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`) or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v128.md#CR-01` | whether a `## Probe results` row may cite its own spec of a batch declared once (`Probe batch \`batch-1\`: \`<call>\`` plus `batch-1 --spec <spec>`), with draft preflight and the staged gate agreeing. Both must refuse an undeclared batch, a foreign spec, a twice-declared batch and a declaration that is no `run-probes … --json` call, leave every other Command form unread, and the verification template must state that form and "Never re-run to shorten a row" | From the repository root run `python3 -m unittest tests.test_report_preflight.ProbeBatchReferenceTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on both readers' error lists and on the template's extracted forms | `FAILED (errors=1)` at `9f07f7eb`, where the class is absent (F0). With the test hunk alone it is `FAILED (failures=3)`: the refusals are empty lists and the template lacks the form (F2). With `fix-CR-01.patch` it is `OK` (F1) |

## Questions answered

1. **(a) Who owns the rule.**
   - **The row contract.**
     - The shape is owned by `references/review-lifecycle.md` line 423 ("`Probe results`: use exact seven columns ordered; zero rows = no claim/evidence; prose claim fails").
     - The cell meanings are in the two delivery templates:
       - `impl-verify/SKILL.md` lines 535–551;
       - `start-impl/SKILL.md` lines 574–589.
     - Command exactness is only prose: line 544 says "`Command` is only that `run-probes` call, not the inner test command", and line 547 says "Keep the exact invocation, not only `ran=`". The worked row (line 539) carries the full grammar with `[--spec <path> ...]`.
   - **Its readers.**
     - `report_preflight.probe_payload_errors` (from `draft_errors`) decodes the Payload cell only.
     - The staged gate's `report_payload_violations` checks the seven columns and replays each payload against the target blob.
     - `rows_recording_a_count` reads Command only to choose the Reddened vocabulary.
     - The template pins check the route and clauses in the prose.
     - **None compares a Command cell with any run.**
   - **Probe batching.**
     - The grammar is owned by `references/managed-probe-worktrees.md` line 13 (`--spec <source-relative-spec-path> [--spec <path> ...]`), with "closes its verifier batch" at line 94.
     - The mechanism is `scratch_workspace._run_probes`: "Run one serial spec batch through the sole managed child boundary". It allows one reset per spec and keeps the per-spec selections and `generated_specs` digests in its JSON.
     - Impl-verify's instruction is line 91: "give this fresh verifier one unique `verifier:<identity>` for its serial spec batch".
     - The only re-run rule is `review-lifecycle.md` line 443: "An attribution a batch leaves ambiguous … is settled by re-running each mutation alone".
   - **No text tells the verifier to run probes per card. No text forbids a batch row from naming its batch.** But the template admits no shorter form. With nothing to read but "only that `run-probes` call" and the worked row's repeated `--spec`, a verifier that wants a smaller report has exactly two moves: repeat the batch argv, or re-run per card.
2. **(b) Reproduction** (`probes/probe_v128.py`; P0 in `probes/out/p0.txt`, P1 in `probes/out/p1.txt`).
   - **Bytes as a function of N.** These use the consumer's argv shape: an absolute interpreter, `--generated-specs`, `--capability`, three limits and 42-character spec paths.

     | N | batch-argv cell (B) | 98 rows (B) | per-spec cell (B) | 98 rows (B) |
     |---|---|---|---|---|
     | 1 | 406 | 39,788 | 395 | 38,710 |
     | 2 | 456 | 44,688 | 395 | 38,710 |
     | 4 | 556 | 54,488 | 395 | 38,710 |
     | 8 | 756 | 74,088 | 395 | 38,710 |
     | 13 | 1,006 | 98,588 | 395 | 38,710 |
     | 26 | 1,656 | 162,288 | 395 | 38,710 |

     So `cell(N) = 356 + 50·N` B and `table(N, R) = R·cell(N)`. A reference cell `batch-1 --spec <spec>` is 59 B, and 98 of them are 5,782 B. One declaration line at N=13 is 1,029 B, so the total is 6,811 B. On the consumer's real draft the Command column was 134,064 B, which is 1,368 B per row with its longer interpreter and toolkit paths.
   - **What the readers accept at P0** (the `MechanicalReportDraftTests` verification draft, rendered with its draft check bypassed so that each reader reads the same bytes). All seven forms are admitted by both `draft_errors` and `report_payload_violations`: `preflight=[] staged=[]` for the full batch argv, a per-spec argv, a declared reference, an undeclared reference, a reference to a foreign spec, a declaration of `python3 -m unittest`, and `echo fabricated`.
   - **A per-spec argv cannot cite the batch's run** (`probes/generated_subset.py`, a temporary Git repository). `_run_probes` with one `--spec` and the batch's two-spec generated mapping exits 1 with "ScratchWorkspaceSafetyError:generated inputs must name unique declared probe specs", with `allocation_attempted False`. To make a per-spec argv honest, the verifier had to split the mapping into `g01.json`–`g13.json` and run again, which is exactly what it did.
3. **(c) The smallest central repair is CR-01.**
   - **At P1** (`probes/out/p1.txt`): full argv, per-spec argv, a declared reference and `echo fabricated` stay `[]` in both readers. The other three refuse with the same text in both:
     - undeclared: "Probe results row 1: .plumbrule/verifier-specs/r1v-impl-01.json is no --spec of a declared Probe batch batch-1" (and row 2);
     - foreign: row 2 only, naming `r1v-impl-14.json`;
     - not `run-probes`: "Probe batch batch-1: one \`run-probes … --json\` call each".
   - **Falsifiability is kept.**
     - A reference row binds to the one declaration in its own section, and a fabricated reference refuses.
     - The declaration is re-runnable and is the run's exact call, which is IV-01's bar.
     - The payload replay still binds every row to the target bytes.
     - Free-form cells are no weaker than at 16.12.37, where they were not read either. Reading them would be an addition (see below).
   - **Every option, priced, including doing nothing:**

     | Option | Price per batched verification (consumer: N=13, R=98) | Keeps / breaks | Verdict |
     |---|---|---|---|
     | D0a: do nothing, repeat the batch argv | 0 s extra; Command cells `R·(356+50·N)` B, 134,064 B measured (40% of a 335,855 B draft) | keeps everything; the report grows with N×R | refused |
     | D0b: do nothing, re-run per card (what happened) | +1,800.8 s, +13 owner allocations and closeouts; 42,140 B of Command cells, 244,258 B report | identical verdicts; the first 2,015 s run is discarded as evidence | refused, the operator's complaint |
     | **D1 = CR-01**: declare once, rows cite `batch-N --spec`, bound by one shared reader | 0 s extra; about 5.8 KB of cells + about 1.4 KB of declaration; +55/−1 code, +132 test, byte-neutral template | refuses a dangling or foreign reference and a non-`run-probes` declaration; other forms unchanged | proposed |
     | D2: D1's prose without the reader | same bytes and time; −55 code lines | a dangling `batch-N` would be admitted, as every form is at P0 (Q2); fails the brief's "a fabricated row must still refuse" | rejected |
     | D3: bind rows to the run's `full.json` digest | +1 field; but `full.json` (654,409 B) lives in the verifier's scratchpad and is never committed | no later reader can re-derive anything from a digest of an absent file | rejected: unverifiable |
     | D4: per-spec argv per row, reader checks membership | about 38.7 KB of cells, and a declaration is still needed | a per-spec argv against the batch's generated mapping is refused by `run-probes` itself (Q2c), so the cell names a run that never happened | rejected |
     | D5: drop the Command column | the seven-column contract, report_kit, both templates and their pins | breaks IV-01's re-runnability | rejected |

4. **(d) The instruction side is needed, and it is most of the fix.**
   - At P0 no reader touches Command, so the verifier's behaviour came entirely from the template text. A reader that admits a reference while the template still says "only that `run-probes` call" and shows the repeated `--spec` would be a mechanism nobody is told about.
   - CR-01's template lines now read: "A batch writes ``Probe batch `batch-1`: `<call>` `` once; its rows `batch-1 --spec <spec>`" and "Never re-run to shorten a row".
   - The change is byte-neutral. "Keep the exact invocation, not only `ran=`" is folded into "`Command` is that `run-probes` call". The green-control and staged-input sentences take `start-impl`'s shorter wording, so the delivery context figures do not move.
   - `impl-verify` line 91 already makes the verifier's probes one serial batch. Nothing needs adding there.
5. **(e) The pins** (`tests.test_report_preflight.ProbeBatchReferenceTests`, all new):
   - `test_a_row_citing_its_spec_of_the_declared_batch_passes_both_readers` (positive; already `([], [])` at P0).
   - `test_a_row_bound_to_no_declared_run_refuses_in_both_readers`: a foreign spec and an undeclared batch, with exact texts in both readers.
   - `test_a_declaration_that_is_no_single_run_probes_call_refuses`: the inner `unittest` command, a missing `--json`, and a twice-declared batch.
   - `test_a_command_cell_in_any_other_form_is_left_unread`: full argv, per-spec argv and free text stay `([], [])` (the non-regression).
   - `test_the_verification_template_names_the_form_the_reader_admits`: the template's own declaration and cell example, filled in, pass both readers, and its only re-run sentence is "Never re-run to shorten a row".
   - **Mutations** (`test.log` §4, each alone, then restored):
     - M1 drops the membership check and reddens the bound-to-no-run test.
     - M2 drops the `run-probes`/`--json` check and reddens the declaration test.
     - M3 unwires the staged gate and reddens both refusal tests.
     - M4 rewrites the template's re-run sentence and reddens the template test.

## Readings

- **P0/P1 probes** (`test.log` §5): the B1 table is identical at P0 and P1. In B2 only `reference-undeclared`, `reference-foreign-spec` and `reference-not-run-probes` move, from `[]` to the refusals quoted in Q3.
- **F0/F2/F1** (§1–§3): see `## Expected effects`.
- **Mutations M1–M4** (§4). After all four, the clone's diff is again `4 5` / `2 1` / `132 0` / `55 1`.
- **Targeted tests, `fix-CR-01.patch`** (§6; one process and a fresh `TMPDIR` per module). These are the touched modules, every module that pins the probe templates or the context budget, and the readers of `draft_errors`:
  - `tests.test_report_preflight` (62), `tests.test_report_content_contract_2` (113), `tests.test_report_content_contract` (173), `tests.test_report_content_contract_3` (61) and `tests.test_report_kit` (13);
  - `tests.test_runtime_execution_contract` (316), `tests.test_falsifiable_card_contract` (210) and `tests.test_skill_behaviour` (293);
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` (10) and `tests.test_round_close.MechanicalReportDraftTests` (12);
  - `tests.test_delivery_flow_e2e` (17), `tests.test_finding_guard_2` (191), `tests.test_round_close` (182) and `tests.test_round_close_2` (126);
  - `tests.test_verification_checks` (31), `tests.test_worker_terminal_record` (74), `tests.test_version_consistency` (32), `tests.test_implementation_authorship` (35), `tests.test_reader_adjudications` (7), `tests.test_measurement_corrections` (21) and `tests.test_iv_identity` (7).

  All 21 runs are OK, 1,986 tests in total. The whole-tree runner was not run (brief).
- **Lint (patched clone, §7):** `ruff format --check .` ("330 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 54 source files"), all exit 0. `tools/skill_payload_budget.py` reports the same largest skill (`impl-guide`, 47,953 B) as at P0. `impl-verify/SKILL.md` is 46,602 B in both.
- **R-bound** (`probes/bound.py`): `inline_repair_bound` over the patch numstat returns "it changes more than one file plus one added-only test file".
- **Patch:** `fix-CR-01.patch` passes `git apply --check` in `clone-f0` at the reviewed commit (§8).
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path (§9).

## What was not done

- **No consumer command was run, and the consumer's draft was not rebuilt.** The figure of about 7 KB of Command bytes for the consumer's table is computed from the measured cell shape: 98 × 59 B plus one declaration of about the measured 1,368 B batch cell. It is not measured on its report.
- **`start-impl/SKILL.md` was not changed.** The reader already admits the form in implementation reports, because `draft_errors` covers both roles. Documenting it there as well needs +79 B net after the same byte-neutral trims, and `start-impl` sits 451 B under the 48,000 B target. That would move the delivery context figures and needs the two-pass re-record (operator question 1).
- **The verifier's motive is read from its step names.** The transcript's thinking blocks are empty, and no other part of the transcript was read.

## Open operator questions

1. **Should `start-impl`'s template state the same form?** An integrator batch has the same `R·(356+50·N)` cost. It costs +79 B in a file 451 B under target, plus a context-budget re-record.
2. **Should CR-01 go through P1 after a G-64 admission, or through the full route?** It does not fit the inline bound.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The `Command` column and its `run-probes` bar (`b35377a4`, IV-01 of `…-0450`) | one cell per row | a row must name a re-runnable `run-probes` call, not the inner test command; CR-01 keeps that bar for both its declaration and full-argv cells | Q1, Q3 |
| `run-probes`' declared-only `--generated-specs` rule | one validation | it is why a per-spec argv cannot cite the batch's run, which keeps a cited command honest | Q2c |
| The ambiguous-attribution re-run rule (`review-lifecycle.md` line 443) | one re-run per ambiguous batch | it is the only legitimate re-run of a measured batch, and it did not apply here: 98/98 `match` | Q1 |
| The payload replay in the staged gate | one blob read per row | it is what binds every row, of any Command form, to the target bytes | Q3 |

## Additive recommendations found and dropped

- **Reading free-form Command cells against a run.** No run record is committed, so there is nothing to read them against (D3). Any such reader would be a new mechanism.
- **Making `run-probes --json` emit canonical rows.** v119 already priced and dropped this as its option (c).
- **A prose note in `managed-probe-worktrees.md` that a batch is run once.** `impl-verify` line 91 already says "its serial spec batch", and CR-01's template clause covers the re-run.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `9f07f7ebbfda1cb0313db93fd0421c264f8c168f`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v128.md`
