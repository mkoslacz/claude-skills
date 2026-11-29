# Pragmatic Review — v132

## Review moment
- **Date:** 2026-11-29 02:03:53
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 484923a9892858f420c406d261d9442328e36e47 — release: 16.12.38 — flat role directories, one probe run per verification, and five consumer-cycle repairs
- **Scope:** why the 16.12.38 terminal of a stalled two-guide cycle refuses with "Git show refused: … exists on disk, but not in '312460ba…'" once v127's gap deriver runs, and why a refused run still leaves gap residue. This follows up `docs/audits/pragmatic-review-report-v127.md` and its repair `9c54caab` plus `e5a395d4` (G-376).
  - **Subject.** The consumer's token cycle has a first guide (`…-impl-guide-20261127-1640.md`, rounds 1–2) and a target-IV replan guide (`…-1640-verify-report-20261127-2136-impl-guide-20261127-2143.md`), added in `76b66b80` and used for rounds 3–5. The terminal ran from a worktree at `62160107`, with `--guide` set to the replan guide.
    - Run 1 was refused with "lifecycle gap contains non-lifecycle paths: app/test/app_spacing_test.dart".
    - Run 2 added two hand gaps against the first guide. It was refused with "Git show refused: fatal: path '…-2143.md' exists on disk, but not in '312460ba…'".
    - Run 2 left `<context>.gap-collections/capture-outcome-gap-2.json`, and run 1 left an empty `<context>.gap-collections/`.
    - The coordinator's report was treated as data.
  - **Consumer metadata read** (`git log`, `git show --stat`, `git merge-base` and `git diff --name-only` only; no file content; `test.log` §1):
    - `76b66b80` adds the replan guide: one file, 106 lines.
    - `b85b5cd9`, `a50bba48`, `312460ba`, `9553f90f`, `c3f1a47b`, `6d052866`, `80f2ffba` and `4f54525d` all come before `76b66b80`. `48cf868a` does too, while `8a6aa86c` descends from it.
    - `a50bba48..312460ba` holds `6922aebc` (D-09/D-10 register) and `312460ba` (the wave-2 reservation): two `docs/cycle-state/` paths.
    - `c3f1a47b..6d052866` holds `47f2dc1f` and `6d052866`: three `docs/cycle-state/` paths.
    - `80f2ffba..4f54525d` holds round 1's verification report, O(1) and the next reservation: three lifecycle paths.
    - `48cf868a..8a6aa86c` holds round 2's verification, the IV decisions, `98632896` (`docs/conventions.md`, landed by D-16) and `76b66b80` itself.
  - **Toolkit text read:**
    - `tools/terminal_owner.py`: `launch` (the probe-then-derive block), `_subject` and `collect`.
    - `tools/wave_driver.py`: `_outcome_collections_with_gaps`, `_collection_reached_head`, `_collect_between_collections` and `launch_outcome`.
    - `tools/round_evidence.py`: `gap_collection`, `generate_round` (its `integration_only` branch), `ownership_diagnosis` and the `gap` CLI.
    - `references/inline-repair.md` and `references/untrusted-content.md`.
  - **History read:**
    - `git log -S'f"{head}:{guide_ref}"'` returns only `c22609f6` (v22 CR-06, IMPL-6). The read was born with `gap_collection`, and its message gives no reason for it.
    - v49–v131 were searched for "Git show refused", "exists on disk, but not in", `gap_collection`, `gap-collections`, `capture-outcome-gap` and "reads the guide at".
    - The hits are v83 (planning only) and v127, plus **v42 CR-02**. v42 CR-02 met the same Git show refusal in `launch-outcome` when it was handed a predecessor guide's collections, and judged it correct: "a collection of another guide's round cannot be bound to `--guide`". It narrowed only the wording.
    - No report measured the **terminal** over two guides. v127 measured one guide, and its Q5 route already said "Use the **first** guide … `gap_collection` reads the guide at `--head`".
  - **Where readings ran.**
    - A single `git clone --shared` checkout under `…/c30-next-20261116/v132/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, one patch, both patches, one mutation) was set with `git checkout 484923a9 -- .` and `git apply`.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and had a fresh `TMPDIR` under the session scratchpad (`run.sh`).
    - Fixtures are the shipped `tests.test_terminal_owner_2.TerminalOwnerReplanTests` (a real target-IV replan chain whose terminal is bound to the replan guide) and the v127 `MultiRoundTerminalCollectionTests`. All are temporary repositories (`probes/probe_v132.py`).
    - No content read here addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.38

## Summary

**v127's deriver hands the terminal's `--guide` to every gap it derives, and `gap_collection` reads that guide at each range's head (`git show <head>:<guide>`). It then hands the text to a branch that never reads it.**
- With `integration_only=True`, `generate_round` sets `ownership = {}`. It skips `plan_ownership`, `_all_plan_ownership` and `read_plan`. Every captured path is declared with a repair reason, so `ownership_diagnosis` (the only other reader) cannot fire.
- So the read is a pure failure mode. A replan guide is absent at every range before its own commit, and the terminal attests the whole cycle, so a two-guide terminal refuses on the first pre-replan range that is lifecycle-only.

**Two findings, two root causes.**
- **CR-01 (⚠️ med.).** The terminal names no guide to the deriver, and `gap_collection` reads a guide only when one is named.
  - launch-outcome and launch-verify keep their guide read unchanged, which keeps the refusal v42 CR-02 judged correct.
  - Size: `tools/terminal_owner.py` +3/−1 and `tools/round_evidence.py` +2/−1.
- **CR-02 (💡 low).** v127 removes unbound gaps only at the **start** of the next launch. A refusal still leaves its gap directory, and `gap_collection` leaves its capture file. The CLI's rerun then refuses "refusing to replace existing gap collection artifact".
  - The repair: `launch` removes unbound gaps on any refusal, and `gap_collection` removes its own capture and output on any refusal.
  - Size: `tools/terminal_owner.py` +23/−2 and `tools/round_evidence.py` +4/−0.
- Neither fits the inline bound (two code files each). Both take P1 under a G-64 admission, or the full route.

**The consumer has a route on 16.12.38 now** (Q4): hand gaps, against the first guide, for each pre-replan range ending at the **next collection's base**. Run 2's hand gaps stopped at the integration commits (`a50bba48`, `c3f1a47b`) instead. After CR-01, run 2's exact input set should be admitted with no further hand gap.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ⚠️ med. | `tools/terminal_owner.py` `launch`: the call `wave_driver._outcome_collections_with_gaps(root, headed, head, spec["guide"], 0, gap_dir)`; and `tools/round_evidence.py` `gap_collection`: `guide_text = git(root, "show", f"{head}:{guide_ref}")`, whose text reaches only `generate_round(..., integration_only=True)`. Test homes: `tests/test_terminal_owner_2.py`, `tests/test_round_evidence.py` | **Paid by every terminal whose cycle has a target-IV replan guide and a lifecycle-only range before it.** That is the consumer's runs 1 and 2. On the replan fixture (P0, `test.log` §2 R1) the terminal is bound to the replan guide, and its collections leave the lifecycle-only range before that guide's commit uncovered. Launch refuses "WAVE_DRIVER_OUTCOME: Git show refused: fatal: path 'docs/impl-guides/replan-impl-guide-20260101-1400.md' exists on disk, but not in '6902844…'", and every rerun refuses the same way. The text read is never used: `generate_round`'s `integration_only` branch reads no plan (`ownership = {} if integration_only else plan_ownership(guide, wave)`; `agents = {}`). A gap collection records no guide identity (manifest `owner`/`cards: []`/`owned_paths`/`role`). With the terminal's guide unnamed (P1, §3 R1), the same launch passes the collection admission | **Nothing a reader relies on.** The terminal's derived gaps are byte-for-byte the integration-only collections they were. launch-outcome and launch-verify still name their guide, so v42 CR-02's refusal of a predecessor guide's collections in launch-outcome is unchanged. Targeted modules all OK (§6): `test_terminal_owner_2` 11, `test_round_evidence` 231, the gap-route selections of `test_launch_outcome_routes`, `test_wave_driver_routes`, `test_wave_driver_2.LaunchOutcomeTests` and `test_worker_terminal_record.NetZeroWriterUnionTests` (33), `test_terminal_abort_recovery` 13, `test_terminal_owner_3.TerminalOwnerStallTests` 19 and three `TerminalOwnerTests` gap pins | **For the read: none.** It came with `c22609f6`, whose message names the gap routes but not the guide read. **For launch-outcome's refusal it causes: v42 CR-02**, which this keeps. **For the terminal passing its own `--guide`: none.** v127 reused launch-outcome's call signature as it was | **Survivor: the guide read in launch-outcome and launch-verify.** In the terminal, pass `""` for the guide. In `gap_collection`, read the guide only when one is named (`… .decode() if guide else ""`). `fix-CR-01.patch` numstat: `3 1` `tools/terminal_owner.py`; `2 1` `tools/round_evidence.py`; `62 0` `tests/test_terminal_owner_2.py` (new `ReplanChainTerminalGapTests`); `19 0` `tests/test_round_evidence.py` (one new test). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file". Each code file alone is within 3/3, and `tools/terminal_owner.py` alone returns `None`. Route: P1 (`--commit-index --targeted-gate`) under a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`), or the full route |
| CR-02 | 6 | 💡 low | `tools/terminal_owner.py` `launch`: unbound gaps are removed only at the start of the next launch (`if not spec.get("gap_collections"): shutil.rmtree(gap_dir, …)`), never when this launch refuses. `tools/round_evidence.py` `gap_collection`: `capture_path.write_text(…)` precedes the steps that can refuse, and only the checkout is removed in `finally`. Test homes: `tests/test_terminal_owner_2.py`, `tests/test_round_evidence.py`, `tests/test_terminal_owner.py` | **Paid on every refused launch and every refused hand gap.** P0 (§2): R1 leaves `context.gap-collections: ['capture-outcome-gap-1.json']`, the consumer's run-2 shape. R2, a product range, leaves an empty `context.gap-collections`, the run-1 shape. For the terminal this is clutter that the next launch removes. **For the CLI it is a rerun trap.** R3 attempt 1 refuses, attempt 2 refuses "refusing to replace existing gap collection artifact at <out>/collection-hand-gap.json", and `capture-hand-gap.json` stays. v127's report and `9c54caab`'s message say "leaves nothing behind a refused launch". Their pin, `test_a_product_range_between_rounds_is_refused_by_its_paths`, globbed only `collection-*.json` | **Nothing.** A context that already binds `gap_collections` keeps them, so `collect` and abort recovery still read them. `test_terminal_collect_refuses_a_gap_collection_changed_after_launch` now pins that (M3 reddens it). A successful `gap_collection` is unchanged, and so is its refusal to replace an existing artifact (`test_gap_cli_captures_and_collects_one_integration_only_range`, OK) | **For start-of-launch removal: v127 CR-01** (`9c54caab`), kept. **For leaving files on refusal: none.** `c22609f6` added the existence refusal, and nothing removes what a refused call wrote | **Survivor: the start-of-launch removal** (now only for a killed launch or 16.12.38 residue). `launch` becomes a wrapper around `_launch`. On any exception it removes `<ctx>.gap-collections` unless the context on disk binds `gap_collections`. `gap_collection` unlinks its capture and output on any exception. `fix-CR-02.patch` numstat: `23 2` `tools/terminal_owner.py`; `4 0` `tools/round_evidence.py`; `35 10` `tests/test_terminal_owner_2.py` (the v127 pins read the gaps at admission and the residue after refusal, plus one new test); `42 0` `tests/test_round_evidence.py`; `10 0` `tests/test_terminal_owner.py`. **Inline fit: no** ("it changes more than one file plus one added-only test file"; `tools/terminal_owner.py` alone exceeds 3 lines). Route: P1 under G-64, or the full route. It can ride with CR-01 (the patches apply in either order) |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v132.md#CR-01` | whether a terminal bound to a target-IV replan guide derives the lifecycle-only range that ends before that guide existed, and whether a gap collection naming no guide reads none | From the repository root run `python3 -m unittest tests.test_terminal_owner_2.ReplanChainTerminalGapTests tests.test_round_evidence.RoundEvidenceTests.test_a_gap_collection_naming_no_guide_reads_no_plan`. This is an exact structural reading: unittest's own result line over `assertEqual` on the refusal or sentinel text, the derived gap names and the recorded `git show` calls | `FAILED (errors=2)` at `484923a9`, where both tests are absent (F0). With the test hunks alone it is `FAILED (failures=1, errors=1)` (F2): the terminal gets the Git show refusal, and `gap_collection("")` refuses "Git show refused: fatal: path '.' exists on disk, but not in …". With `fix-CR-01.patch` it is `OK` (F1) |
| `docs/audits/pragmatic-review-report-v132.md#CR-02` | whether a refused terminal launch leaves no gap directory, keeps the gaps its context already binds, and whether a refused hand gap leaves nothing its rerun refuses on | From the repository root run `python3 -m unittest tests.test_terminal_owner_2.MultiRoundTerminalCollectionTests tests.test_round_evidence.RoundEvidenceTests.test_gap_cli_refusal_leaves_nothing_its_rerun_trips_on tests.test_terminal_owner.TerminalOwnerTests.test_terminal_collect_refuses_a_gap_collection_changed_after_launch`. This is an exact structural reading: unittest's own result line over `assertEqual` on the directory listing (or its absence), the CLI statuses and the bound gap files' existence | `FAILED (errors=1)` at `484923a9`, where the CLI test is absent (F0). With the test hunks alone it is `FAILED (failures=4)` (F2): the residue lists `capture-outcome-gap-2.json`, `[]` and the derived files, and the CLI rerun refuses. With `fix-CR-02.patch` it is `OK` (F1) |

## Questions answered

1. **(a) Where the guide is read, which guide should own a range, and launch-outcome.**
   - **The read.**
     - `terminal_owner.launch` probes the given set. On refusal it calls `wave_driver._outcome_collections_with_gaps(root, headed, head, spec["guide"], 0, gap_dir)`.
     - That calls `append_gap(start, end, index)` → `round_evidence.gap_collection(root, guide, wave, start, end, owner, gap_path)`.
     - That captures the range, **writes `capture-<stem>.json`**, then runs `git show f"{head}:{guide_ref}"`, where `head` is the range's end.
     - On the consumer, the range is `a50bba48..312460ba`: run 2's hand gap stopped at `a50bba48`, and tm-w2's base is `312460ba`. `312460ba` precedes `76b66b80`, hence the refusal and the leftover capture.
   - **Which guide should own each range: none needs to.**
     - The text goes to `generate_round(..., integration_only=True)`, which reads no plan.
     - The collection carries no guide identity, so binding each range to "the guide that owned the round" would choose a plan that nothing reads.
     - Collections carry no guide field, so that choice would also need a range-to-guide map built from the chain.
   - **launch-outcome: the same call, a different input.**
     - It passes its physical `--guide`. Its documented collections are `--guide`'s own waves plus its launch-verify final (`round_close.py` next action; the `--collection is required` refusal). Every derived range ends after the guide's commit, so the defect cannot be reached from that input.
     - Handed a predecessor's collections, it refuses the same way. v42 CR-02 judged that refusal correct and kept it, so CR-01 leaves launch-outcome naming its guide.
     - launch-verify's `_collect_between_collections` likewise names the verified guide over its own waves.
2. **(b) Synthetic reproduction** (`probes/probe_v132.py`; `test.log` §2–§3).
   - **R1, the two-guide chain.** The fixture is `TerminalOwnerReplanTests`: a first guide `first-guide.md`, a target-IV replan guide `replan-impl-guide-20260101-1400.md` added after round 5, round 6 on it, and the terminal bound to the replan guide. C1 covers commit 1→2. The range 2→3 holds 7 `docs/` lifecycle paths, and the replan guide is absent at commit 3. C2 covers 3→HEAD.
     - **P0:** "WAVE_DRIVER_OUTCOME: Git show refused: fatal: path 'docs/impl-guides/replan-impl-guide-20260101-1400.md' exists on disk, but not in '69028445…'". Residue `['capture-outcome-gap-1.json']`; the rerun refuses the same way.
     - **P1:** "fixture: collection admission passed" (the sentinel standing for `admit_capability`); residue absent; the rerun gives the sentinel again.
   - **The stop kind.** This fixture's stop is BOUND (6 of 6), not a stall. `launch`'s collection block runs after `_subject` without reading the stop reason, so the stall gives the same path (`TerminalOwnerStallTests`, 19 OK on P1). The consumer's own stall was not rebuilt.
   - **R2, a product range between rounds** (the v127 fixture). P0: "lifecycle gap contains non-lifecycle paths: app/r1_integration.txt" and residue `[]`, an empty directory (run 1's shape). P1: the same refusal, residue absent.
   - **R3, the hand `gap` CLI with the replan guide over a pre-replan range.**
     - **P0:** attempt 1 refuses with the Git show line. Attempt 2 refuses "refusing to replace existing gap collection artifact at <out>/collection-hand-gap.json", and `['capture-hand-gap.json']` is left.
     - **P1:** both attempts give the Git show line, and `[]` is left. A named guide is still read, so the CLI still needs the first guide for such a range.
   - **R4, the 16.12.38 route.** The same range captured by hand with `--guide first-guide.md` exits 0, and the terminal reaches the sentinel on P0 with no residue.
3. **(c) The smallest central repair.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines; every multi-guide terminal needs one hand gap per pre-replan uncovered range, ending exactly at the next collection's base; refused runs leave files and the CLI rerun trap | keeps every refusal | refused |
   | D1: derive each range against the guide that owned it (the brief's proposal) | a range→guide map from the resume chain (collections name no guide), an estimated 20+ lines in the deriver plus a new parameter, and still a read of a plan nothing uses | v42's refusal unchanged | rejected: an addition to feed an unused input |
   | D2: delete the read in `gap_collection` for every caller | `+6 −7` in one file (measured as a first draft) | also removes the incidental refusal v42 CR-02 kept for launch-outcome; what launch-outcome does next with a predecessor's collections was not measured | rejected |
   | D3: pass the cycle's first guide from the terminal (`machine.terminal_package_context.first_guide`) | 1 line, inline-sized | still reads an unused plan, at the physical path the guide has at each old head; a moved guide refuses again | rejected |
   | **D4 = CR-01**: the terminal names no guide; `gap_collection` reads one only when named | `+3 −1` and `+2 −1` | launch-outcome and launch-verify unchanged; the terminal's gaps identical | proposed |
   | **E1 = CR-02**: remove unbound gaps on any refused launch; `gap_collection` removes its own capture and output on refusal | `+23 −2` and `+4 −0` | bound gaps kept for collect and recovery; successful captures unchanged | proposed |
   | E0: only fix the pin's glob | 1 line | documents the residue instead of removing it | rejected |

4. **(d) The consumer's route.** Every command runs in the linked worktree at `62160107`, with `<tk>` the resolved toolkit and every output **outside** `<ctx>.gap-collections/`, which `launch` deletes before reading `collected`.
   - **On 16.12.38, now.**
     1. Keep run 2's set: 8 wave `collect.json` and 5 `collect-final.json`. Replace its two hand gaps so that each **ends at the next collection's base**, not at the integration commit: `b85b5cd9 → 312460ba` and `9553f90f → 6d052866`. Alternatively, keep both and add `a50bba48 → 312460ba` and `c3f1a47b → 6d052866`.
     2. Add one hand gap for round 1→2: `<round 1 final_head> → <round 2 first wave base>`, inferred `80f2ffba → 4f54525d`.
     3. Every such gap uses `--guide docs/impl-guides/operator-findings-20261127-1332-design-token-migration-impl-guide-20261127-1640.md --wave 0`, a distinct `--owner orchestrator:terminal-hand-gap-<n>` and a fresh `--output`.
        - Ranges ending at or after `76b66b80` (round 2→3 from `48cf868a` to `8a6aa86c`, which carries D-16's landed `docs/conventions.md`; later rounds; the tail) are left to the deriver. The replan guide exists at their heads.
        - If a refused hand gap leaves `capture-*.json`, use a new `--output` (CR-02).
     4. The same context can be relaunched. The leftover `capture-outcome-gap-2.json` and the empty directory are removed by the next launch (`if not spec.get("gap_collections")`), because no context bound them.
     5. Run `python3 <tk>/tools/round_close.py terminal --context <ctx> --timeout 60`, then `--collect`.
   - **With CR-01:** run 2's exact input set (its two hand gaps included) should be admitted. The deriver captures `a50bba48 → 312460ba`, `c3f1a47b → 6d052866` and round 1→2 without reading a guide. The two round-1 product ranges (`app/test/app_spacing_test.dart`, `a50bba48`; the `c3f1a47b` goldens) still need their hand gaps, as run 1 showed. With CR-02, a refusal leaves nothing.
   - **Not measured on the consumer.**
     - Each reached head and base above is inferred from commit subjects and the two refusals. The coordinator should read them from the collections before running `gap`.
     - Whether a later check in the terminal also reads the replan guide at an old commit is not known: no consumer launch ran here.
5. **(e) The pins.**
   - **CR-01** (both new, added-only):
     - `tests.test_terminal_owner_2.ReplanChainTerminalGapTests.test_a_range_before_the_replan_guide_exists_is_derived`: the terminal is bound to the replan guide, which is absent at the range's head; the sentinel and `collection-outcome-gap-1.json` are derived.
     - `tests.test_round_evidence.RoundEvidenceTests.test_a_gap_collection_naming_no_guide_reads_no_plan`: no `git show` call, and the receipt covers `alpha.txt` at the head.
   - **CR-02, new:**
     - `tests.test_terminal_owner_2.MultiRoundTerminalCollectionTests.test_a_gap_refused_after_its_capture_leaves_no_residue`: `generate_round` refuses, and the directory is absent;
     - `tests.test_round_evidence.RoundEvidenceTests.test_gap_cli_refusal_leaves_nothing_its_rerun_trips_on`: refused, then `[]`, then the rerun exits 0.
   - **CR-02, changed:**
     - In `MultiRoundTerminalCollectionTests`, `launch_to_capability` records the derived gaps at admission. `test_the_lifecycle_range_between_rounds_is_derived` and `test_a_product_range_between_rounds_is_refused_by_its_paths` also read the residue (`None`). `test_a_capture_of_that_range_admits_the_cycle` and `test_a_collection_without_an_integration_receipt_still_counts` read the gaps at admission.
     - `tests.test_terminal_owner.TerminalOwnerTests.test_terminal_collect_refuses_a_gap_collection_changed_after_launch` gains an added-only check that the bound gap survives (`[True]`).
   - **Mutations** (§5, each alone on its patch):
     - M4 (the terminal passes its `--guide` again) reddens the terminal pin.
     - M5 (read the guide when none is named) reddens both CR-01 pins.
     - M1 (the wrapper removes nothing) reddens three `MultiRoundTerminalCollectionTests`.
     - M2 (keep the capture) reddens the CLI pin.
     - M3 (remove bound gaps too) reddens the bound-gap check (`[True]` ≠ `[False]`).

## Readings

- **Probes:** P0 `test.log` §2 and P1 (both patches) §3.
- **F0/F2/F1:** §4; see `## Expected effects`.
- **Mutations:** §5.
- **Targeted tests** (§6, both patches; one process and a fresh `TMPDIR` per selection):
  - `tests.test_terminal_owner_2` 11 and `tests.test_round_evidence` 231;
  - the gap-route selections, 33;
  - `tests.test_terminal_abort_recovery` 13;
  - three `TerminalOwnerTests` gap pins;
  - `tests.test_terminal_owner_3.TerminalOwnerStallTests` 19;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.
  - All OK.
  - One environment note: with `TMPDIR` inside the enclosing `claude-skills` checkout, `RoundEvidenceTests.test_codex_degradation_requires_a_structured_override` errored at the **pristine** commit too. It read `…/claude-skills/docs/cycle-state/decisions.md` from the enclosing repository. Every recorded run therefore uses a scratchpad `TMPDIR` outside any repository.
- **Lint** (§7, both patches): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Patches** (§8): each applies alone to `484923a9`, and they apply together in either order. The SHA-256 and numstat of each are in §8.

## What was not done

- **No consumer content was read**, and no consumer command beyond the four metadata forms ran. The ranges in Q4 are inferred from subjects and the two refusals.
- **The terminal past the collection admission.** A sentinel replaced `admit_capability`, so no owner was launched (no sessions).
- **launch-outcome handed a predecessor guide's collections with the read removed (D2).** It was not measured, which is why D2 is rejected rather than proposed.
- **The consumer's exact stall** was not rebuilt. The shipped replan fixture stops at BOUND.
- **The whole-tree runner** (brief), the rest of `tests.test_terminal_owner`, and `tests.test_terminal_bootstrap_sandbox` (a real CLI start) were not run.

## Open operator questions

1. **Should CR-01 and CR-02 ship as a 16.12.38 hotfix through P1 under a G-64 admission, or through the full route?** Neither fits the inline bound.
2. **Should the consumer take the Q4 route now** (2 replaced plus 1 new hand gap, all against the first guide), or wait for CR-01, after which run 2's set should pass unchanged?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| launch-outcome's and launch-verify's guide read in `gap_collection` | one `git show` per derived gap | v42 CR-02 judged the resulting refusal of a predecessor guide's collections correct; CR-01 leaves it | v42 CR-02 |
| The start-of-launch removal of unbound gaps | one `rmtree` | it clears a killed launch's files and the 16.12.38 residue the consumer holds now | v127 CR-01 |
| `gap_collection`'s refusal to replace an existing artifact | one existence check | it protects a successful capture; CR-02 only stops a refused call from leaving one | `c22609f6`, `test_gap_cli_captures_and_collects_one_integration_only_range` |
| The `gap` CLI's required `--guide` | one argument | documented commands (v127 Q5) pass it; it is still read when named | v127 Q5 |

## Additive recommendations found and dropped

- **D1, a range-to-guide map for the deriver.** It is an addition that feeds an input nothing reads.
- **A guide-identity check in launch-outcome** that replaces the incidental Git show refusal v42 relied on. It is not measured here, and it belongs to its own finding if a consumer meets it.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `484923a9892858f420c406d261d9442328e36e47`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v132.md`
