# Pragmatic Review — v124

## Review moment
- **Date:** 2026-11-28 17:25:55
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 1c94616cd6a24c9894e4faa452218543bd987f21 — docs: O(2) of the conventions and PR export cycle — OP-03 left (IMPL-3 verified); IV-01..IV-05 held for the target-IV replan
- **Scope:** how `tools/round_close.py` and the outcome contract treat a committed closing outcome that has two `## Measurements` rows for one finding.
  - **Subject.** The coordinator found it. It was treated as data and reproduced here.
    - `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md` (commit `dd814f4f`) is immutable. Its `## Measurements` table has two rows for `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01`. One is `achieved`, the reading of the source's `## Expected effects` row. The other is `A`, the source's goal-level "Closing acceptance (B-14)". It emits `EFF-01` for the second row.
    - The report passed preflight and the staged-role dispatcher. Its commit carries a `Gate-Receipt` for `lossless` and six `markdown-*` readers, with role `outcome-decision-merge`.
    - The brief's `observe --iter 3 … --outcome <that report> --outcome-accounting <EFF-01 accounting> --target-subset "<report>#EFF-01"` refuses with "round close blocked: resume/outcome: duplicate measured finding". So the cycle cannot record the outcome, take the operator's decision on `EFF-01` (D3-A: reject it), or close.
  - **Toolkit text read:**
    - `tools/round_close.py`:
      - `_ClosingOutcomeReplay`: `replay`, `summary`, and the accounting it builds through `_outcome_accounting`;
      - `_replay_outcome_group`: the Measurements loop, `required`, `outstanding`, the EFF mapping, and `finish_outcome(measured_refs=…)`;
      - `_replay_scoped_outcome`, which has the same loop and "duplicate scoped measurement";
      - `_committed_closing_outcomes`, `closing_outcome_owner_errors`, the `preflight` subcommand and `_register_rows`.
    - `tools/report_preflight.py` `draft_errors`, which never reads `## Measurements`.
    - `tools/outcome_measurement_recovery.py` `_source_subject_uncached`, which has its own duplicate refusal, "root outcome measurements contain a duplicate finding".
    - `references/finding_guard.py`, which has no Measurements reader. It sees `EFF-01` only as an emitted finding.
    - `tools/terminal_owner.py:563`, where the terminal calls `round_close.resume_machine`.
    - `outcome-review/SKILL.md` Step 4 and `## Report format`, `references/review-lifecycle.md` `## Expected effects`, `references/inline-repair.md`, and `CLAUDE.md` "Lifecycle".
  - **History read:**
    - `git log -S'duplicate measured finding'` gives `1bd87c5e` (2026-10-02, "retain failed measurement evidence and replay terminal effects"). `-S'duplicate scoped measurement'` gives `37f4c586` (2026-10-19). `-S'contain a duplicate finding'` gives `162b0120` (2026-10-06). None of the three commit messages names a failure that a repeated row caused. Each check is the uniqueness of a `dict` key that one reader added for itself.
    - `-S'Each measured finding gets exactly one class'` in `outcome-review/SKILL.md` gives `484cfd7e` (2026-08-03). That is the writer contract's rule. It is about classes, not rows.
    - v49–v123 were searched for `duplicate measured`, `duplicate scoped measurement`, `contain a duplicate finding`, `Measurements rows`, `one row per finding`, `several measurement rows` and `exactly one class`. Only v72 hit, and only on "exactly one class", in a sentence about verification walks. So this is not a duplicate. `docs/audits`, `docs/impl-guides` and `docs/diagnostics` hold no other mention of the refusal.
  - **Where readings ran.**
    - Every reading ran in fresh `git clone --shared` checkouts under `…/c30-next-20261116/v124/`, each detached at the reviewed commit:
      - `clone-f0` is pristine (F0);
      - `clone-p0` carries only the test hunks of `fix-CR-01.patch` (P0 code);
      - `clone` carries the whole patch (P1);
      - `clone-real` (P1 code) and `clone-d` (P0 code, then P1 code) replay this repository's own canonical-layout ledger and add scratch-only commits.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` under the session scratchpad (`run.sh`).
    - The synthetic fixture is the shipped `tests.test_resume_closures.Cycle`, a temporary Git repository. No reading opened a consumer repository.
    - Every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer. The committed outcome quotes a consumer path as data, and that path was not opened.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.35

## Summary

**The "one row per finding" rule exists only in the readers, and three of them carry it.** The writer contract, `outcome-review/SKILL.md` Step 4 (`484cfd7e`), says "Each measured finding gets exactly one class". It never says one row. Its template says the table "is **not** parsed by the lossless checker".
- Preflight, the staged gate and `finding_guard` never read the table, so they admit two rows.
- The closing replay (`1bd87c5e`), the scoped replay (`37f4c586`) and the recovery reader (`162b0120`) each refuse any repeated finding ref. Each did it with a `dict` key check of its own, and none of them records a failure.
- So one owner admits the shape and another refuses it after the report is immutable. Nothing at HEAD reaches the closure (Q4).

**One subtraction.** CR-01 replaces the three per-ref refusals with one rule in one helper, `round_close.measured_classes`. The helper refuses only what contradicts the writer contract's "exactly one class":
- a repeated Observable for one finding;
- two non-achieved rows for one finding.

A finding's class is its one non-achieved row's class, else `achieved`. The existing EFF mapping (`measured[ref] == the EFF's class`, one EFF per ref) then binds the EFF to that row with no new code. No contract text changes, and the reader now agrees with the writer.
- Code cost: +33/−10 in `tools/round_close.py` and +6/−4 in `tools/outcome_measurement_recovery.py`.
- The committed report replays. `observe` records O(3). The operator's rejection of `EFF-01` and O(4) then read `cycle_complete: true` on the real ledger (Q1).
- 147 committed outcome reports have a Measurements table. This report is the only one with a repeated finding, and it is admitted (census). Every other report reads the same as before.
- The patch is outside the inline bound.

**Meanwhile at HEAD:** the decision can be recorded now, and so can O(3), but the cycle cannot close. Only `resume --outcome` can close it, and that refuses until CR-01 ships. That history then replays to `cycle_complete` under CR-01 with no further write (Q4).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `_replay_outcome_group` ("resume/outcome: duplicate measured finding") and `_replay_scoped_outcome` ("resume/outcome: duplicate scoped measurement"), and `tools/outcome_measurement_recovery.py` `_source_subject_uncached` ("root outcome measurements contain a duplicate finding"): three hand-copied per-ref uniqueness refusals over `## Measurements`, stricter than the writer contract (`outcome-review/SKILL.md` Step 4, "exactly one class") and read by no draft-time owner. Test homes: `tests/test_resume_closures.py`, `tests/test_outcome_measurement_recovery_refusals.py` | **Paid now by a running cycle.** At `1c94616c`, `resume --outcome` over the committed canonical-layout outcome exits 1 with "round close blocked: resume/outcome: duplicate measured finding", with or without its accounting. The brief's `observe --iter 3` exits 1 with the same line. `resume` without `--outcome` exits 1 with "resume: O(2) cardinality/digest does not bind the reconstructed canonical set; …", because `EFF-01` entered the open set. The terminal calls the same `resume_machine`. The same committed bytes pass `round_close.py preflight` (`mechanically_valid: true`, `errors: []`) and the staged gate (the commit's `Gate-Receipt`). On the shipped fixture, a one-row and a two-row outcome get identical preflight errors, dispatcher exit 0 and `finding_guard check` exit 0, and only `resume` differs (exit 0 vs exit 1) | **Nothing a reader relies on.** Still refused, with the same text: an identical repeated row, one Observable with two classes (`achieved` and `A`), and two non-achieved rows for one finding (`A` and `C`). These are the three shapes that would give a finding two classes or one EFF two subjects. Unchanged: every one-row report (146 of 147 committed outcomes with a table), every message, the EFF mapping, `required`/`admitted`/scope coverage, the accounting (one row per emitted EFF; `consumed == typed`) and `finish_outcome(measured_refs=frozenset(measured))`, which takes refs only. The recovery reader's `test_duplicate_measurement_refuses` (an identical row) still refuses | **For a finding having exactly one class:** `484cfd7e`, kept as the rule the helper enforces. **For refusing a second row:** none. `1bd87c5e`, `37f4c586` and `162b0120` add the check without naming a failure. v49–v123, `docs/audits`, `docs/impl-guides` and `docs/diagnostics` record none | **Survivor: one helper, `round_close.measured_classes(rows)`.** It reads `(ref, observable, class)` rows and returns `dict[ref, class]`, or `None` for a repeated `(ref, whitespace-normalised Observable)` or a second non-achieved row for one ref. A non-achieved row's class wins over `achieved`, whatever the row order. The three callsites keep their shape checks and their own refusal text. They build triples, call the helper, and raise their existing duplicate message on `None`. Recovery keeps `set(measured_refs) == root_selected`. No contract, template, preflight or state change. `fix-CR-01.patch` numstat: `33 10` `tools/round_close.py`; `6 4` `tools/outcome_measurement_recovery.py`; `149 12` `tests/test_resume_closures.py` (one fixture parameter whose default writes byte-identical bytes, two new TestCases); `8 0` `tests/test_outcome_measurement_recovery_refusals.py` (one new test). **Inline fit: no** (R-bound: "it changes more than one file plus one added-only test file"; the code file alone changes by more than 3 lines; and a `CR-nn` is no running cycle's `IV`/`EFF`). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v124.md#CR-01` | whether a closing outcome that measures one finding on two Observables (one `achieved`, one `A` with its EFF) replays with the EFF queued and closes to `cycle_complete` after an operator rejection, while a repeated row, one Observable with two classes and two non-achieved rows still refuse with the existing duplicate text, in the closing, scoped (through the shared rule) and recovery readers | From the repository root run `python3 -m unittest tests.test_resume_closures.MeasuredClassesTests tests.test_resume_closures.SeveralMeasurementRowsResumeTests tests.test_outcome_measurement_recovery_refusals.PartialSourceEligibilityRefusalTests.test_a_second_observable_for_one_finding_is_no_duplicate tests.test_outcome_measurement_recovery_refusals.PartialSourceEligibilityRefusalTests.test_duplicate_measurement_refuses`. This is an exact structural reading: unittest's own result line over `assertEqual` on the helper's returned mapping, the resume JSON's `cycle_complete`, `effect_pending` and `spent_rounds`, and the refusal raised by the public `resume` | `FAILED (errors=3)` at `1c94616c` ("Ran 4 tests"): the three new names are absent, and the existing identical-row pin passes (F0). With the test hunks alone it is `FAILED (failures=2, errors=9)` ("Ran 6 tests"). The eight helper subtests raise "module 'tools.round_close' has no attribute 'measured_classes'". The recovery positive raises "outcome recovery: root outcome measurements contain a duplicate finding". Both resume positives fail with "round close blocked: resume/outcome: duplicate measured finding". The negative and the identical-row pin pass (F2). With `fix-CR-01.patch` it is `OK` (F1) |

## Questions answered

1. **(a) The shape reproduces, and the owners disagree** (`probes/probe_v124.py`; `probes/out/a-p0.txt` at P0 code, `probes/out/a-p1.txt` at P1).
   - **The fixture.** The shipped `Cycle` builds one verified card for `OP-01`, then O(1) and O(2). Then come two variants of one closing outcome:
     - `one-row`: `A` on "closing acceptance over a fresh review";
     - `two-rows`: `achieved` on "product marker", plus that same `A` row.
     Each emits `EFF-01` (class `A`, Closed finding `OP-01`), with its accounting. Each owner reads the same bytes.
   - **Preflight** (`report_preflight.draft_errors`, the `round_close.py preflight` reader) gives the same two errors for both variants: "Source must be an exact comma-separated tuple of code spans" and "verification report has no parseable current protected-admission envelope". Those are fixture-shape errors that do not depend on Measurements. On the real committed outcome, `round_close.py preflight --role outcome --root .` prints `"errors":[]`, `"mechanically_valid":true` and exits 0.
   - **The staged dispatcher.** `lifecycle_gate_dispatch.py --path <outcome> --execute` exits 0 for both variants ("Ran 335 tests … OK (skipped=36)", "Ran 37 tests … OK (skipped=1)").
   - **`finding_guard`.** `check --base HEAD~1` exits 0 for both ("finding guard: ok (2 findings, 1 cards, 1 open)"). `open` lists `…outcome-review-source-20260101-1600.md#EFF-01` as `unplanned` for both.
   - **`resume --outcome`.** At P0, `one-row` exits 0 with `cycle_complete: false` and `effect_pending` holding `EFF-01`. `two-rows` exits 1 with "round close blocked: resume/outcome: duplicate measured finding". So three owners admit the shape and one refuses it, after the report is committed and can no longer change. At P1, both variants give the same exit 0 and the same JSON.
   - **The real artifacts** (`probes/out/r0.txt`, `clone-f0` and `clone` before the patch). `resume --outcome <report> --outcome-accounting <accounting-3.json>` exits 1 with the duplicate line. The brief's `observe --iter 3 …` exits 1 with the same line.
2. **(b) The smallest central repair is in the reader. It needs no contract text.**
   - **Who owns the rule.** "One row per finding" has no prose owner.
     - `outcome-review/SKILL.md` Step 4 owns "Each measured finding gets exactly one class", which is about classes.
     - Its `## Report format` allows "One `EFF-nn` row may cover several rows" and says the table "is **not** parsed by the lossless checker".
     - `references/review-lifecycle.md` states row cardinality only for `## Expected effects` ("no duplicate subject and one row per `## Findings` row") and none for Measurements.
     - The per-row form exists only in the three readers. CR-01 makes the reader enforce the writer's rule and nothing more. So the outcome-review skill stays the owner, its text already states the combined rule, and the reader becomes the one executable copy of it.
   - **Do the replay, the accounting and `finding_guard` agree?**
     - At HEAD they agree on `EFF-01`: one emitted finding, one accounting row, one open ref.
     - They disagree only on whether the report can be read. `_ClosingOutcomeReplay` (through `_replay_outcome_group`) refuses before the accounting is consulted. `finding_guard` and preflight never read the table.
     - `_outcome_accounting` is keyed by emitted EFF refs, so CR-01 does not change it. `summary()` still requires `consumed == typed`.
     - The phase machine's `finish_outcome` takes `measured_refs` as a set, and the patch does not change that set.
     - The scoped replay and recovery have the same per-ref refusal. CR-01 routes both through the helper, so all readers that parse the table now share one rule.
   - **The real report under P1** (`probes/out/r1.txt`, `probes/out/real-chain.txt`, `clone-real`).
     - `resume --outcome … --outcome-accounting …` exits 0 with `cycle_complete: false` and `effect_pending: [{"refs": ["…canonical-layout-20261128-1326.md#EFF-01"], …}]`, and `next_action` reads "plan the remaining emitted effects; success is not established".
     - The brief's `observe --iter 3` exits 0 (cardinality 66). `EFF-01` is in O(3)'s entered set and target subset.
     - A scratch `rejected` row for `EFF-01` is then committed (the operator's D3-A, simulated in that clone only). `finding_guard open` drops `EFF-01`.
     - `observe --iter 4` exits 0 (cardinality 65, `EFF-01` left, target `**empty**`).
     - `resume --outcome` then exits 0 with `cycle_complete: True`, `effect_pending: []`, `spent_rounds: 2` and `next_action` "cycle complete: clean verification chain and achieved closing outcomes; no terminal is owed (an attestation runs only on operator request)".
   - **Census** (`probes/census.py` over every tracked `outcome-review-*.md`, with resume's own `_register_rows`; `probes/out/census.txt`). "outcome reports with a Measurements table: 147; with a repeated finding: 1". The one is the subject, and P1 admits it. A naive line count also flagged `…round-17-package-20260908-0414.md`. Its repeated lines belong to later tables that `_register_rows` excludes, so it is not affected.
3. **(c) The pins.** All five are new. Mutation readings are in `probes/out/mutations.txt`.
   - **Positive, the subject's shape:** `tests.test_resume_closures.SeveralMeasurementRowsResumeTests.test_an_achieved_row_beside_an_unmet_acceptance_queues_its_effect_and_a_rejection_completes`.
     - The outcome has (`achieved`, "product marker") and (`A`, "closing acceptance over a fresh review").
     - Public `resume` gives `(False, [[EFF-01]])` for (`cycle_complete`, the effect queue).
     - A committed `rejected` row and then O(3) give `(True, [], spent_rounds unchanged)`.
   - **Positive, the brief's first negative (two `achieved` rows on different Observables): it should not refuse.** Both readings moved, and the finding has one class, `achieved`. Pin: `…SeveralMeasurementRowsResumeTests.test_two_achieved_rows_on_distinct_observables_complete_without_an_effect`. No EFF is emitted, no accounting is passed, and `resume` gives `(True, [])`.
   - **Negative, three subtests:** `…SeveralMeasurementRowsResumeTests.test_a_repeated_row_or_two_unmet_rows_for_one_finding_refuse`. An identical repeated row, one Observable with `achieved` and `A`, and `A` plus `C` on two Observables each make public `resume` refuse with "resume/outcome: duplicate measured finding".
   - **The rule itself, eight subtests:** `tests.test_resume_closures.MeasuredClassesTests.test_each_finding_gets_one_class_from_its_rows`. The cases are one row; an unmet row after an achieved one; an unmet row before an achieved one; two achieved rows; two findings; a repeated row; one Observable (whitespace-normalised) with two classes; and two unmet rows.
   - **Recovery, positive:** `tests.test_outcome_measurement_recovery_refusals.PartialSourceEligibilityRefusalTests.test_a_second_observable_for_one_finding_is_no_duplicate`. Root 2's outcome gains a second `achieved` row for `OP-01` on another Observable, and `_source_subject(live=False)` does not raise. The existing `…test_duplicate_measurement_refuses` (an identical row) is unchanged and green.
   - **Changed fixture:** `tests.test_resume_closures.Cycle.add_effect_outcome` gains `rows` and returns `None` accounting when nothing is non-achieved. Its default writes byte-identical bytes. The five `EffectDecisionResumeTests` that use it pass unchanged.
   - **Mutations** (each alone, then restored; the six named tests):
     - M1: dropping the `(ref, observable)` uniqueness reddens the repeated-row and same-Observable cases, plus the recovery identical-row pin.
     - M2: admitting two unmet rows reddens the two-unmet cases.
     - M3: "first row wins" reddens the resume positive and "unmet after achieved".
     - M4: not normalising whitespace reddens "one observable, two classes".
     - M5: recovery keeping per-ref uniqueness reddens the recovery positive.
4. **(d) A route at HEAD records the decision but cannot close the cycle** (`probes/out/route-d.txt`, `clone-d`, P0 code).
   - A scratch `rejected` row for `EFF-01` is committed first. Then:
     - D1: `resume --outcome` exits 1 with the duplicate line.
     - D2: `resume` without `--outcome` exits 1 with "O(2) cardinality/digest does not bind …".
     - D3: `observe --iter 3` without `--outcome` exits 0 and writes O(3) with an `**empty**` target. `EFF-01` never enters it.
   - After that O(3) is committed:
     - D5: `resume` exits 0 with `phase: verify clean`, `cycle_complete: False` and `next_action` "closing outcome committed, launch none: rerun resume with --outcome for each, in root order: docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md".
     - D6 and D7: that rerun exits 1 with the duplicate line, with or without accounting.
   - So the operator's D3-A and the observation can be recorded now. The closure cannot be recorded, and the terminal reads the same `resume_machine`.
   - With CR-01's code applied over that exact history (D8), `resume --outcome` exits 0 with `cycle_complete: True` and `spent_rounds: 2`. No further write is needed.
   - The other orders also refuse:
     - A second, one-row closing outcome for the same head would be refused as "committed closing report omitted from explicit replay", because the original has findings and its source is pending. Naming both replays the original and refuses.
     - A worktree detached before `dd814f4f` has no committed outcome to replay. Its attestation would not bind the branch.
   - The trade between the two histories: in the decision-first one (D3), `EFF-01` never appears in a ledger row. In the CR-01 history (Q2), O(3) enters it and O(4) shows it leaving. The second keeps the emission visible in the ledger. The first is the only one that can be written before CR-01 ships.
5. **Every option, priced, including doing nothing.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | C0: do nothing (16.12.35) | 0 lines. The canonical-layout cycle cannot replay its committed outcome or complete, and its terminal cannot attest. The report is immutable, so no later edit can help. The first outcome writer to attach a goal-level acceptance to a finding hits the same refusal after commit, and nothing warns at draft time | keeps every refusal; strands one cycle for good | refused |
   | **C1 = CR-01**: one helper enforcing "exactly one class per finding", used by the closing, scoped and recovery readers | +39/−14 code lines in two files, +157/−12 test lines, 0 contract lines, 0 ledger writes, 0 new state | admits only the subject's shape and two-achieved rows; keeps every existing refusal text and every one-row report byte-identical; the real cycle closes | proposed |
   | C2: preflight refuses the shape going forward, plus a one-off admission for committed reports | preflight gains a Measurements reader (about +15 lines). The one-off needs a named-path or decision-word exemption the replay consults (about +20 lines plus contract text): a registry of exceptions that `CLAUDE.md` forbids without a measured failure. And the replay still needs a combination rule for the admitted report, which is C1 anyway | it would also forbid a shape the writer contract permits (a goal-level acceptance attached to its finding), so the next author has to drop one reading | rejected: two mechanisms, and C1 is still inside it |
   | C3: delete the per-ref check, last row wins | about −3 lines per reader | a finding's class would depend on row order, so (`A`, `achieved`) on one Observable could close as `achieved`, and an identical repeated row would pass silently | rejected: loses the one guarantee the writer contract states |
   | C4: C1 plus a writer-contract sentence in `outcome-review/SKILL.md` | about +250 B on a mandatory-path file (41,157 B now). That moves recorded context-budget figures and needs the two-pass re-record (`CLAUDE.md` Gotchas) | Step 4's "exactly one class" already states what C1 enforces | rejected: an addition no reader needs |
   | C5: C1 plus binding each EFF's `## Expected effects` Observable to its non-achieved row's Observable | about +8 lines | at most one non-achieved row per finding, and one EFF per ref, already make that binding unique. In the subject the two texts are identical | rejected: no reading it would change |

## Readings

- **R0/R1, real artifacts** (`probes/out/r0.txt`, `probes/out/r1.txt`; `test.log` §1). The refusal at `1c94616c` and the replay under P1.
- **(a) owners** (`probes/out/a-p0.txt`, `probes/out/a-p1.txt`; §2).
- **The real chain to `cycle_complete`** (`probes/real_chain.sh`, `probes/out/real-chain.txt`; §3).
- **(d) routes at HEAD** (`probes/route_d.sh`, `route_d2.sh`, `route_d3.sh`; `probes/out/route-d.txt`; §4).
- **Census** (`probes/census.py`, `probes/out/census.txt`; §5).
- **F0/F2/F1** (§6): see `## Expected effects`.
- **Mutations M1–M5** (`probes/mutations.py`, `probes/out/mutations.txt`; §7). After the run, the clone's diff is byte-identical to the patch.
- **Targeted tests, `fix-CR-01.patch`** (`probes/targeted.out`; §8; one process and a fresh `TMPDIR` per module). These modules are the touched test modules, the modules that exercise the three readers' Measurements tables, and the prose-assertion sweep:
  - `tests.test_resume_closures` 33;
  - `tests.test_round_close_outcome_resume` 51;
  - `tests.test_round_close_effect_branch` 23;
  - `tests.test_outcome_measurement_recovery` 12, `_2` 4 and `_refusals` 25;
  - `tests.test_terminal_effect_gate` 14;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10;
  - `tests.test_round_close_2` 122 and `tests.test_round_close` 180;
  - `tests.test_terminal_owner` 47;
  - the three `tests.test_delivery_flow_e2e*`, with 17, 4 and 2 tests.

  All 14 modules are OK, 544 tests in total.
- **Lint (patched clone, §9):** `ruff format --check .` ("330 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 54 source files"), all exit 0.
- **R-bound** (`probes/bound.py`; §10): `inline_repair_bound` over the numstat gives "it changes more than one file plus one added-only test file". Over the code file alone it gives "it changes tools/round_close.py by more than 3 added or removed lines".
- **Patch:** `fix-CR-01.patch` passes `git apply --check` at the reviewed commit in `clone-f0` (§11).
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path (§12).

## Open operator questions

1. **Release CR-01 as a 16.12.36 hotfix through P1 or the full route?** It does not fit the inline bound. Until it ships, the cycle can record D3-A and O(3) but cannot close (Q4).
2. **Which history should the canonical-layout ledger keep?** It can be decision-first now (D3: `EFF-01` never in a row), or wait for CR-01 and then do O(3) with `--outcome`, the rejection, and O(4), so that the row shows `EFF-01` entering and leaving. Both reach `cycle_complete` under CR-01.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The shape checks beside each duplicate refusal ("incomplete or unsupported measurement", the five-class set) | one condition per reader | they reject a malformed row before any class is read; CR-01 keeps them byte-identical | `tests.test_round_close_outcome_resume` |
| "committed closing report omitted from explicit replay" | one loop over committed closing outcomes | it is what stops a corrected second outcome from hiding the original, so the original's readings stay accounted for | Q4 |
| The EFF mapping (`measured[ref] == class`, one EFF per ref, `carried == outstanding`) | one loop | with at most one non-achieved row per finding, it is what binds the EFF to that row; no new binding code is needed | Q2, C5 |
| The draft-time blind spot (preflight never reads Measurements) | 0 lines | after CR-01, the only shapes resume refuses are the three that contradict "exactly one class". A draft-time copy would be an addition | Q1, C2 |

## Additive recommendations found and dropped

- **A draft-time Measurements reader in preflight.** That is an addition. After CR-01 the gap covers only shapes the writer contract already forbids.
- **A sentence in `outcome-review/SKILL.md` naming several rows per finding.** It is documentation on a mandatory-path file, and Step 4 already states the rule (C4).
- **Backfilling a decision row or a second outcome for the canonical-layout cycle in the toolkit.** That is operator and coordinator work. Q4 names the routes and what each one leaves in the ledger.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `1c94616cd6a24c9894e4faa452218543bd987f21`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v124.md`
