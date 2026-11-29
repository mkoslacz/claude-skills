# Pragmatic Review — v138

## Review moment
- **Date:** 2026-11-29 09:09:13
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** ccd86ac09cb2133a336e89d699b9d8914ad90f4c — release: 16.12.43 — no test can start a real claude or codex
- **Scope:** why an evidence-only repair round whose waves were prepared in overlapping batches (reserve, reserve, reserve, then close each wave once its writer returned) cannot be admitted to `launch-verify`, and the smallest central repair that admits that one shape while every overlap that can lose or reorder a writer byte stays refused.
  - **Subject.** The consumer cycle `szallas-cr-v5-cycle` ran round 2 of its NOP v5 delivery on 16.12.43 as an evidence-only repair (`round2-attempt-context.json`: `launch_admitted: true`, `inputs.evidence_only: true`, admitted under v136). It prepared ten waves in batches of three. Each prepare reserved its dispatch on top of the previous reservation, and each wave closed standalone at whatever HEAD the later reservations had reached. Every writer receipt is `no-op`.
    - `launch-verify` with all ten collections refuses `WAVE_DRIVER_VERIFY: collections have no sequential base between c95e325a… and 4971b837…`.
    - With only w19's collection it refuses `missing card receipts: IMPL-10, …`.
    - A chained close refused `WAVE_DRIVER_OPERATOR_ACT: previous head c95e325a… is not an ancestor of 4971b837…`.
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `_collect_between_collections` (line 4281 at `ccd86ac0`, the refusal at 4311), `_collection_reached_head`, `_integration_receipt_heads`, `_collection_expected_base`, `operator_act_commits` (4406, the refusal at 4415), `_outcome_collections_with_gaps` (7315, the refusal at 7355), `launch_verify`'s `merge` step, `close_round`'s `operator-acts` step and its final handover (5919, 5972, 5983), `_validate_sibling_runs`.
    - `tools/round_evidence.py`: `generate_round`, `capture`, `gap_collection`, `merge_collections`, `collection_reaches`, `collection_card_coverage`, `admitted_probe`, `repair_dispatch_context`. `tools/worker_terminal_record.py`: `lifecycle_apart` (300), `validate_writer_provenance` (904).
    - `start-impl/SKILL.md` (`### How to launch a guide execution wave`, steps 5 and 8), `impl-guide/SKILL.md` (the plan template), `references/implementation-report-authorship.md`, `references/report-draft-preflight.md` `## Evidence-only repair`, `references/inline-repair.md` and `references/untrusted-content.md`.
  - **Predecessors read:** v136 (the predecessor this follows), v137, and the reports that priced the sequential merge: v7, v56 and v93. Nothing from v49–v137 is repeated. v56 and v93 are quoted in row CR-01.
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v138/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, the patch, the patch minus one conjunct or one hunk) was set with `git checkout ccd86ac0 -- <paths>` and `git apply` (`probes/state.sh`).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, used a fresh `TMPDIR` under the session scratchpad, and had a tripwire `claude`/`codex` first on `PATH` (`run.sh`). The tripwire was never called.
    - The reproduction is synthetic (`probes/probe_v138_overlap.py`). It builds a throwaway repository with the shipped `LAUNCHABLE_GUIDE`, real lifecycle reservation commits, a real integration `capture`, real `generate_round` collections, a real `gap_collection` and the real `admitted_probe`. Only each writer's clean-at-base snapshot is hand-built, with the native reader's key set, because a real writer capture needs a native transcript.
    - Consumer access: `git log`, `git show --stat` and `git merge-base` in its worktree, and a read of the ten `v5r2-wN` run records and `round2-attempt-context.json` (`test.log` §2). Those records were treated as data, and no content read there addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.43

## Summary

**Two readers judge one admission, and they disagree on this round.**
- The **union readers** (`validate_writer_provenance` and `collection_card_coverage`, run by `admitted_probe` and before-verifier readiness) prove the writer union produces exactly the admitted tree and that every card has a receipt. They already admit the overlapping round. On the synthetic, `admitted_probe` over both waves' collections plus the final integration reads `OK` at `ccd86ac0` (P0, §3).
- The **ordering readers** (`_collect_between_collections` in `launch-verify`, and `_outcome_collections_with_gaps` in `launch-outcome` and the terminal owner) require each collection's base to descend from the previous collection's reach. They refuse it in every order.
- Ordering has a recorded, measured justification (v56, v93): accepting an overlap "would admit two parallel writers … with no proven order" and "would re-attribute paths between receipts". That holds whenever a writer produced bytes, so it stays.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** The ordering refusal is paid even when the overlap holds only lifecycle records and the later collection's writers produced nothing. That is the case for every wave of the consumer's round: each commit between the bases adds one ledger or decision row under `docs/cycle-state/`, and all ten writer receipts are `no-op`.
  - The fix conditions it with one predicate, `_lifecycle_overlap`, read by both ordering readers. Every other overlap refuses exactly as at 16.12.43, as do a writer with bytes and a product commit inside the overlap.
  - Size: `tools/wave_driver.py` +48/−10, one test file +200/−0.
  - It is outside the inline bound. The route is P1 or the full route.

**Overlapping preparation is not a supported shape** (Q-a). `start-impl/SKILL.md` step 8 says "The wave must be committed before the next one starts", and the non-final close's handover hands over `prepare <guide> <N+1> <integrated head>` ("Prepare and launch the next wave."). CR-01 does not make it supported. It stops a writer-free overlap from costing a whole round.

**The consumer's route** (Q-e). At 16.12.43 there is none without re-running writers. After CR-01, it is one `launch-verify` with the ten collections in wave order, then the closing `launch-outcome` with the same collections.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `_collect_between_collections` (line 4281 at `ccd86ac0`): its refusal `collections have no sequential base between {previous} and {next_base}` (4311) fires whenever `previous` (the reach of the collections so far) is not an ancestor of the next collection's base. Also `_outcome_collections_with_gaps` (7315): `collection … starts before the previous collection reaches …` (7355), which `launch_outcome` and `terminal_owner` both call. Neither reads whether the overlap holds product bytes or whether the later collection's writers produced any. The union readers they sit beside, `round_evidence.admitted_probe` → `collection_reaches` → `worker_terminal_record.validate_writer_provenance` (904) and `collection_card_coverage`, do read both. Test home: `tests/test_wave_driver_routes.py` `WaveDriverRouteTests` | **Paid by every round whose waves were prepared before the previous wave closed, including the writer-free case.** The consumer's round 2 dispatched 10 waves and 10 cards (round 2 of 10). Its evidence-only report is committed (`34decf08`), but no verifier can be launched, so the round yields no verification. Every one of the 13 first-parent commits from `1f1c1c53` to `34decf08` changes one `docs/cycle-state/` or `docs/impl-guides/` file, and every writer receipt reads `no-op` with `final_head == expected_base` (§2). On the synthetic at 16.12.43 (P0, §3), wave 1 reserves `r1`, wave 2 reserves `r2`, a later reservation lands, and both close there. Results: `launch-verify`'s merge refuses `[w1, w2]` and `[w2, w1]` ("no sequential base between <close head> and <r2>", "… and <r1>"); the chained close's `operator_act_commits` refuses ("previous head <close head> is not an ancestor of <r2>"); `launch-outcome` refuses ("… starts before the previous collection reaches <close head>"). Yet `admitted_probe` over `[w1, w2, final]` with IMPL-1 and IMPL-3 reads `OK` | **Nothing a reader relies on.** On the patch (P1, §4), the ordering refusal stays for every overlap the v56/v93 reasons cover. A wave whose writer receipt carries bytes refuses at the merge ("no sequential base") and at the outcome ("starts before"). An overlap holding a product commit refuses at the merge, with `_lifecycle_overlap` reading `False`. A sequential round takes the unchanged path, because the predicate is read only after the ancestry check fails. `merge_collections`' duplicate-owner refusal and the union readers are untouched, and they still run after the merge. `[w2, final]` alone still refuses "missing card receipts: IMPL-1". `operator_act_commits` is unchanged (see `## Priced and kept`). Only the writer-free, lifecycle-only overlap passes: the merge returns `[collect-w1.json, collect-w2.json]` in either order, and the outcome returns `[collect-w1.json, collect-w2.json, collection-outcome-gap-3.json]` with the one gap `<close head>..<head>`. Targeted modules pass (§6) | **For the ordering, kept.** `b98afe38` (2026-10-22, IMPL-10) introduced it. v56 (`ee388edf`) kept it for two same-wave per-card slices: "Accepting them would admit two parallel writers of `app/lib/l10n/*.arb` from one base, with no proven order". v93 (`c05ccab0`) kept it for an act whose base lay inside an earlier collection: "Accepting overlap would re-attribute paths between receipts. `merge_collections`' ownership-overlap and `_writer_precedes` proofs are built on sequence, and wave machinery is frozen outside a consumer failure that needs it (Q-05)". **Both cases involve writer bytes, and both still refuse on the patch.** **For refusing a writer-free, lifecycle-only overlap: none.** `git log -S"no sequential base"` returns `b98afe38`, v7, v56, v93 and v94, and none of them measures this shape. `git grep` of v49–v137 for "prepared before the previous", "overlapping batch" and "batches of three" returns nothing (§1). This is the consumer failure Q-05 asks for | **Survivor: the ordering readers, minus the one overlap the union readers already prove harmless.** (1) Add `_lifecycle_overlap(root, path, base, reached)`. It is true only when every non-integration receipt of the collection reads `collector_status == "no-op"` with `final_head == base`, there is at least one such writer, and `worker_terminal_record.lifecycle_apart(root, base, reached)` holds (`base` is an ancestor of `reached`, and every path between them is under the integration boundary). (2) In `_collect_between_collections`, inside the existing not-an-ancestor branch, a later collection (`index > 0`) for which the predicate holds is appended without a gap. (3) `_outcome_collections_with_gaps` keeps its base sort and tracks the running reach instead of the previous row's: an admitted overlap adds no gap, a reach behind the running one is skipped, and every other message is byte-identical for a sequential round. No new state, step, flag, message or prose. `fix-CR-01.patch` numstat: `48 10` `tools/wave_driver.py`; `200 0` `tests/test_wave_driver_routes.py`. **Inline fit: no.** `inline_repair_bound` returns "it changes tools/wave_driver.py by more than 3 added or removed lines" (§8). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`), or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v138.md#CR-01` | whether `launch-verify`'s merge and `launch-outcome`'s ordering admit a later wave whose base lies inside an earlier collection's reach only when that overlap is lifecycle-only and the wave's writers produced nothing, while a wave with writer bytes, a product commit inside the overlap, a missing card receipt and the chained close's operator-act check still refuse | From the repository root run `python3 -m unittest tests.test_wave_driver_routes.WaveDriverRouteTests.test_waves_prepared_before_the_previous_close_merge_only_across_lifecycle_records tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_outcome_orders_an_overlapping_writer_free_wave_without_a_reversed_gap`. This is an exact structural reading: unittest's own result line over `assertEqual` on the merged and ordered collection names, the admitted writer owners, the outcome gap's base and head, and the predicate's two values, plus `assertRaisesRegex` on each refusal that stays | `FAILED (errors=2)` at `ccd86ac0`, where both tests are absent (F0). With the test hunks alone it is `FAILED (errors=2)` (F2): "WAVE_DRIVER_VERIFY: collections have no sequential base between …" and "WAVE_DRIVER_OUTCOME: collection …/collect-w2.json starts before the previous collection reaches …". With `fix-CR-01.patch` it is `OK` (F1). Each conjunct is load-bearing (F3): without the merge hunk `FAILED (errors=1)`; without the outcome hunk `FAILED (errors=1)`; with the `no-op` conjunct read as `True` `FAILED (failures=2)` ("WaveDriverError not raised"); with `lifecycle_apart` replaced by plain ancestry `FAILED (failures=1)` ("(True, False) != (True, True)") |

## Questions answered

1. **(a) Is overlapping preparation allowed, and is there a route on 16.12.43?**
   - **Not allowed.** The instructions are sequential throughout:
     - `start-impl/SKILL.md` step 5, "Wait for ALL agents in the wave to complete", and step 8 (line 373), "Start the next wave. The wave must be committed before the next one starts."
     - The guide template's wave headings, e.g. "### Guide execution wave 2 (parallel; after wave 1)" (`impl-guide/SKILL.md:590`).
     - The non-final close's handover, whose only next command is `prepare <guide> <N+1> <integrated head>` with "Prepare and launch the next wave." (`wave_driver.py:5983`).
     - Nothing permits concurrent waves. `--with-run` sibling runs are the one parallel shape, and they must declare "the same guide, wave and base" (`_validate_sibling_runs`).
     - `prepare` does not refuse the overlap. The reservation chain makes it possible: each prepare starts at HEAD, which is the previous wave's reservation. At w2's close its integration capture already listed w3's and w4's worktrees, at `4971b837` and `c95e325a` (§2).
   - **No route at 16.12.43 admits these collections without re-running writers.** Each candidate was measured (P0, §3):
     - **Ordering by base, in either `launch-verify` or `collect`.** The consumer already passed base order, which is wave order, since each reservation lands on the previous one. Both orders refuse on the synthetic. On the consumer the w2/w3 pair cannot chain either way: w2 reaches `c95e325a`, past w3's base `4971b837`, and w3 reaches `b5c46d3e`, past w2's base `1f1c1c53`. `launch-outcome` already sorts by base and refuses too.
     - **One `collect` over all ten writers.** `generate_round` reads one wave's agent lines and refuses "card subset names cards outside wave 2: ['IMPL-1']".
     - **An integration-only re-collection over the whole range.** It refuses card writers ("integration-only collection cannot include card writers"), so the ten card receipts stay missing ("missing card receipts: IMPL-1; …").
     - **The last collection alone, as the w19 handover hands it over.** It refuses "missing card receipts" (§2 shows the handover; the test pins the refusal).
     - **Integration captures re-taken at the next wave's base** in a detached checkout would chain mechanically, but they would record integration heads no close ever had. That falsifies evidence, so it is not a route, and it was not run.
     - **The lawful exit** is a fresh evidence-only repair round over the same ten cards, prepared one wave at a time after each close. That is round 3, ten more dispatches, and the same readings.
2. **(b) Reproduction** (`test.log` §3–§4; `probes/probe_v138_overlap.py`).

   | Reading | P0 (`ccd86ac0`) | P1 (patch) |
   |---|---|---|
   | `launch-verify` merge `[w1, w2]` | REFUSED "collections have no sequential base between `<close head>` and `<r2>`" | OK `[collect-w1.json, collect-w2.json]` |
   | merge `[w2, w1]` | REFUSED "… between `<close head>` and `<r1>`" | OK `[collect-w2.json, collect-w1.json]` |
   | chained `close-round 2 --collection w1` (`operator_act_commits`) | REFUSED "previous head `<close head>` is not an ancestor of `<r2>`" | identical |
   | `admitted_probe [w2, final]`, IMPL-1 and IMPL-3 | REFUSED "missing card receipts: IMPL-1; …" | identical |
   | `admitted_probe [w1, w2, final]` | OK (5 owners) | OK (5 owners) |
   | `launch-outcome` ordering `[w2, w1]` | REFUSED "collection …/collect-w2.json starts before the previous collection reaches `<close head>`" | OK `[collect-w1.json, collect-w2.json, collection-outcome-gap-3.json]` |
   | control, w2's writer with bytes: merge / outcome | REFUSED / REFUSED | REFUSED "no sequential base" / REFUSED "starts before" |
   | control, product commit inside the overlap: merge | REFUSED | REFUSED; `_lifecycle_overlap` reads `False` |

   - Both consumer refusals named in the brief reproduce, plus the chained-close one. The row `admitted_probe [w1, w2, final]` is the measurement behind the summary: only the ordering readers stand between this round and admission.
3. **(c) The smallest central repair, priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. The consumer's round 2 (10 dispatches, 10 cards, round 2 of 10) yields no verification, and its exit is round 3 with ten more dispatches and the same readings. Every future writer-free overlap pays the same. | keeps the ordering whole | refused |
   | **B: "prepare must follow the previous close", plus a refusal at prepare time** | The instruction already exists (start-impl step 8 and the close handover), so it costs 0 lines of prose. The refusal is about +20–25 lines in `prepare`, plus a test: read the row the HEAD reservation adds, find the run whose `calls.json` carries that dispatch, and refuse while that run has no `collect.json`. | It stops future overlaps before any dispatch. It does **not** admit the consumer's round 2. It also refuses the harmless writer-free overlap. A prepared run that is abandoned before close (it never writes `collect.json`) would block every later prepare of the guide unless another exit rule is added. It is a new refusal, which is an addition. | not proposed (listed under dropped additions) |
   | A1: sort collections by base in `launch-verify` | about +3 lines | changes nothing measured: base order is what the consumer passed, and both orders refuse (P0) | rejected |
   | A2: delete the ordering refusals and let the union readers decide | −12 to −20 lines | breaks v56/v93's recorded justification: two writers with bytes from one base, or re-attributed receipts, would pass the merge | refused (recorded measured failure) |
   | **CR-01: admit an overlap only when it is lifecycle-only and the later collection is writer-free, in both ordering readers** | `+48 −10` in `tools/wave_driver.py`, `+200` test lines | every v56/v93 case still refuses (P1 controls); a sequential round reads the unchanged path; no new state, flag or prose | proposed |

   - **Why no evidence-only flag is read.** The predicate is structural: no-op receipts at their base, plus `lifecycle_apart` over the overlap. It does not depend on the v136 attempt-context entry, so the outcome reader, which has no attempt context, can apply the same rule.
   - **Why order stops mattering.** For writer-free collections over a lifecycle-only overlap, the union readers are what prove completeness, and they are order-free. A writer with bytes still needs order, and it still gets it.
4. **(d) The pins** (`fix-CR-01.patch`; added methods in the existing `WaveDriverRouteTests`, over the shared builder `overlapping_evidence_only_waves`, which uses synthetic fixtures only).
   - **`tests.test_wave_driver_routes.WaveDriverRouteTests.test_waves_prepared_before_the_previous_close_merge_only_across_lifecycle_records`.** It asserts:
     - the merge returns `[collect-w1.json, collect-w2.json]`;
     - `admitted_probe` admits `writer-w1` and `writer-w2`;
     - `[w2, final]` refuses `^missing card receipts: IMPL-1;`;
     - `operator_act_commits(root, later, r2)` refuses `is not an ancestor of`;
     - a writer-bytes wave refuses `no sequential base`;
     - after a product commit, `_lifecycle_overlap` reads `(True, False)` for the lifecycle and the product reach, and the product-reach collection refuses `no sequential base`.
   - **`tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_outcome_orders_an_overlapping_writer_free_wave_without_a_reversed_gap`.** It asserts:
     - `[w2, w1]` orders to `[collect-w1.json, collect-w2.json, collection-outcome-gap-3.json]`, whose one receipt spans `(later, head)`;
     - a writer-bytes wave refuses `starts before`.
   - The existing route tests (`test_between_collection_commit_uses_integration_only_collect_route`, `test_leading_gap_skips_equal_base_and_lifecycle_only_changes`, `test_collection_start_base_is_the_ancestor_of_every_writer_base`) and the `launch-outcome`, terminal and e2e modules pass unchanged (§6).
5. **(e) The consumer's route.**
   - **Now (16.12.43):** none without re-running writers (Q-a). The lawful exit is a fresh evidence-only repair round over the ten cards, prepared strictly after each close.
   - **After CR-01** (`<tk>` = the release carrying it). Every command runs in the consumer worktree at `34decf08eecd81c486975bd76f3ad7cbfcde79ca` with a clean tree. No commit, phase, ledger or Goal edit is needed, and the round stays round 2.
     1. Launch the verifier with all ten collections in wave order. Use w19's integration head and the w19 handover's other flags. Omit `--cards IMPL-26`, so that `launch-verify` reads the report's ten attempted cards. Use a fresh `--out`, because the existing `launch-verify` directory holds the refused run's records. `<C>` stands for `…/figma-parity-captures/backlog/cr-v5-1128`:

        ```text
        python3 <tk>/tools/wave_driver.py launch-verify --root . --guide docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400.md --report docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400-impl-report-20261129-0844.md --head 34decf08eecd81c486975bd76f3ad7cbfcde79ca --wave 19 --integration-base 6f9a841d65ce6e9950bc766ad1725e3729287649 --collection <C>/wave-driver/v5r2-w2/collect.json --collection <C>/wave-driver/v5r2-w3/collect.json --collection <C>/wave-driver/v5r2-w4/collect.json --collection <C>/wave-driver/v5r2-w5/collect.json --collection <C>/wave-driver/v5r2-w6/collect.json --collection <C>/wave-driver/v5r2-w7/collect.json --collection <C>/wave-driver/v5r2-w9/collect.json --collection <C>/wave-driver/v5r2-w10/collect.json --collection <C>/wave-driver/v5r2-w15/collect.json --collection <C>/wave-driver/v5r2-w19/collect.json --verification docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400-verify-report-20261129-0427.md --measurement-repairs docs/impl-guides/code-review-report-v5-impl-guide-20261128-1400-measurement-repairs-20261129-0438.md --attempt-context <C>/round2-attempt-context.json --gate-environment <C>/wave-driver/v5r2-w19/close-round/target-gate.log.environment.json --required-readings <C>/wave-driver/v5r2-w19/close-round/required-readings.json --model <family alias> --effort <effort> --run-nonce <nonce> --target <clean checkout at 34decf08> --out <C>/wave-driver/v5r2-w19/launch-verify-2
        ```

        Derived from the recorded heads (not executed against the consumer), the merge admits each overlap:
        - w3 (`4971b837`), w4 (`c95e325a`), w5 (`05f2ef62`) and w6 (`a465a737`) start inside w2's and w3's reach (`c95e325a`, `b5c46d3e`);
        - w9 (`121a1290`) starts inside w7's reach (`a877fe22`), and w10 (`a877fe22`) and w15 (`9b644614`) inside w9's reach (`52a90fbd`);
        - w7 and w19 start exactly at the reach.

        Every overlap is ledger rows only, and every writer is `no-op`. The final integration capture then spans `6f9a841d..34decf08`, which holds the report alone.
     2. After the verification, run the closing `launch-outcome` with the same ten `--collection` paths. Its ordering reader is the second half of CR-01.
   - **Prevention, unchanged by CR-01:** prepare wave N+1 only from the head that wave N's close hands over. An overlapping round in which any writer produces bytes still refuses, at the chained close or at `launch-verify`, after its writers have run.

## Readings

- **Static:** `test.log` §1. **Consumer records:** §2 (data). **P0/P1:** §3–§4.
- **F0/F2/F1/F3:** §5; see `## Expected effects`.
- **Targeted tests** (§6, on the patch; one process and a fresh `TMPDIR` per selection), all OK:
  - `tests.test_wave_driver_routes` 19 (11 s), `tests.test_launch_outcome_routes` 18 and `tests.test_global_gate_resumption` 18;
  - `tests.test_round_close_outcome_resume` 51, `tests.test_wave_driver_2` 110 (89 s), `tests.test_terminal_owner` 47 (99 s) and `tests.test_wave_driver` 180 (59 s);
  - `tests.test_delivery_flow_e2e_2` 4, `tests.test_delivery_flow_e2e_3` 2 and `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.
- **Lint** (§7, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §8. **Patch application:** §9. **Staged gate:** §10. **Tripwire:** §11.

## What was not done

- **Nothing ran against the consumer.** Its merge decisions in Q-e are derived from recorded heads and bases plus `git show --stat` and `git merge-base`. The brief allows no `git diff` there, and no test may read another repository. So `lifecycle_apart` over the consumer's ranges is inferred from `--stat`: every changed path is under `docs/cycle-state/` or `docs/impl-guides/`.
- **No real `launch-verify`, before-verifier preflight, protected verifier or `launch-outcome` ran end to end.** The synthetic exercises the same merge and ordering functions, `merge_collections` and the union admission (`admitted_probe`), but not the stubbed launch steps that follow. No `claude` or `codex` process was started, and the tripwire log is absent (§11).
- **The writer snapshot is hand-built.** A real writer `capture` needs a native transcript. The snapshot carries the native reader's keys for a clean writer at its base; the consumer's `capture-agent-2.json` has the same key set (§2). Everything after it is real code.
- **The Codex close path (`tools/codex_wave.py`)** was not read for an ordering reader of its own.
- **The consumer's guide and reports were not read**, as the brief requires. So "every writer receipt is complete and clean" rests on the collections' `no-op` receipts.
- **The whole-tree runner** was not run, as the brief requires.
- **A handover defect, noticed while pricing and left to the code-review lens** (no `CR-nn` here). `close_round`'s final handover sets `earlier = []` whenever the run declares a verification (`if inputs.collections or declared.get("verification")`, `wave_driver.py:5919`). So a repair round's standalone final close prints "The cumulative collections already reach --integration-base." and hands over only its own `collect.json` with `--cards IMPL-26`, as v5r2-w19's `handover.md` does on lines 26 and 29 (§2). Following it produces the brief's second refusal. Fixing it is a text and selection change, outside this subtraction.

## Open operator questions

1. **Should CR-01 ship as a 16.12.43 hotfix through P1 under a G-64 admission, or through the full route?** It is outside the inline bound.
2. **Should the chained close's `operator_act_commits` take the same predicate?** It is kept here (see `## Priced and kept`): at that step the wave's own writers are not yet captured, so the writer-free half of the predicate cannot be read. The consumer's route uses standalone closes and does not need it.
3. **Is option B wanted as a separate, additive change?** It would stop the overlap at prepare time instead of admitting its writer-free case. It cannot rescue round 2, and it needs an exit for abandoned prepared runs.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The ordering refusals in `_collect_between_collections` and `_outcome_collections_with_gaps`, for every overlap except the lifecycle-only, writer-free one | one refused `launch-verify` or `launch-outcome` per overlapping round with writer bytes | recorded measured failures v56 (two parallel `*.arb` writers from one base) and v93 (re-attributed receipts); CR-01 leaves both refusing | `ee388edf`, `c05ccab0`; P1 controls (§4) |
| `operator_act_commits`' ancestry refusal in a chained `close-round` | refuses a chained close of an overlapping round, writer-free or not | it runs before the wave's writers are captured, so it cannot tell a writer-free wave from one with bytes, and admitting a lifecycle-only overlap there would let a byte-producing wave reach its gates before the merge refuses it; the standalone-close route avoids it | P0/P1 "chained close-round" rows |
| `collection_card_coverage`'s "missing card receipts" for a partial set of collections | one refusal when a wave's collection is omitted | it is the only reader that binds earlier waves' cards; the w19-only refusal is correct | P0/P1 `[w2, final]` row |
| `merge_collections`' duplicate-owner refusal | none here | the consumer's integration owners carry their wave number (`integration-w3-b5c46d3efde5` and `integration-w4-b5c46d3efde5` share a head but not an owner) | §2 |

## Additive recommendations found and dropped

- **Option B's prepare-time refusal** (Q-c). It is a new refusal, and it admits nothing the consumer needs.
- **A sentence in `start-impl/SKILL.md` naming the writer-free exception.** That file is on a mandatory path, step 8 stays true as written, and CR-01 adds no supported shape.
- **Base-sorting inside `launch-verify`.** It measured no effect (option A1).

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `ccd86ac09cb2133a336e89d699b9d8914ad90f4c`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v138.md`
