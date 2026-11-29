# Pragmatic Review — v139

## Review moment
- **Date:** 2026-11-29 09:40:19
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9da0ea392543886d203b5e341c4fdf730612218a — release: 16.12.44 — a writer-free lifecycle-only overlap between collections is ordered, not refused
- **Scope:** why the final `close-round` of a repair round whose waves were each closed standalone prints "The cumulative collections already reach --integration-base." and hands over a `launch-verify` command naming only its own wave's `collect.json`, and the smallest central repair that hands every collection of the round in wave order from records that already exist, or names exactly which ones it could not find.
  - **Subject.** Found by the v138 reviewer (`pragmatic-review-report-v138.md`, `## What was not done`, last bullet). The consumer cycle `szallas-cr-v5-cycle` closed wave 19 of its NOP v5 repair round 2 standalone. Its handover hands `--collection …/v5r2-w19/collect.json --cards IMPL-26` with the sentence above (`test.log` §2, lines 26 and 29). The round dispatched ten waves, so that command refuses `missing card receipts: IMPL-…`.
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `close_round`'s `inputs.final` handover branch (line 5935 at `9da0ea39`; the `earlier` expression at 5947, `() if earlier else cards` at 5966, the sentences at 5996 and 6000), `_launch_declaration`, `_runs_prepared_after` (4839, its `records_root` read at 4856), `_unspent_reservation` (its `calls.json` dispatch join at 430), `_wave_cards` (4954), `collect_flags` (3258), `evidence_only_admission` (3353), the `readings` step (5656), and `prepare`'s `launch-input.json` payload.
    - `tools/inner_redispatch.py`: the ledger `COLUMNS`, `_rows` and `reserved_at`. `tools/round_evidence.py`: `repair_preflight`'s result (`attempted_cards`, `inputs`), `repair_dispatch_context`, `admitted_probe`, `generate_round`, `gap_collection`.
    - `start-impl/SKILL.md` (the repair and close paragraphs, lines 98–107 and 230–238), `references/inline-repair.md`, `references/untrusted-content.md` and `pragmatic-review/SKILL.md`.
  - **Predecessors read:** v136 and v138 in full, and v42, which wrote the sentence's repair exemption (quoted in row CR-01). Nothing from v49–v138 is repeated. v138 named this defect only as a code-review aside and emitted no row for it.
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v139/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, the patch, the patch minus one conjunct) was set with `git checkout 9da0ea39 -- <the two paths>` and `git apply` (`probes/state.sh`).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, used a fresh `TMPDIR` under the session scratchpad, and had a tripwire `claude`/`codex` first on `PATH` (`run.sh`). The tripwire was never called.
    - The handover half runs the real `close-round --final` on the shipped stub-toolkit `tests.test_wave_driver_2.CloseRoundTests` fixture (the pin). The admission half (`probes/probe_v139_handover.py`) builds a throwaway repository with the shipped `LAUNCHABLE_GUIDE`, two sequential repair waves closed standalone (real reservation-shaped lifecycle commits, real integration `capture`, real `generate_round` collections written into run directories beside launch inputs), a report commit and a real `gap_collection`. Then it runs `launch-verify`'s real merge and the real before-verifier union reader. Only each writer's clean-at-base snapshot is hand-built, as in v138, because a real writer capture needs a native transcript.
    - Consumer access: one read of `…/cr-v5-1128/wave-driver/v5r2-w19/close-round/handover.md` (`test.log` §2). The brief names `…/v5r2-w19/handover.md`, which does not exist. Finding the file took one `ls` of `v5r2-w19/`, which printed file names only. The read was treated as data, and nothing in it addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.44

## Summary

**A one-collection assumption from v42 still drives every repair handover.**
- v42 CR-01 (`0cec220d`) made a first attempt's final handover name its earlier waves. It exempted repairs on purpose: "A repair attempt carries its own receipts in one collection and keeps its `--cards`" (the comment in its test, at `tests/test_wave_driver_2.py:1859`). The exemption is the `or declared.get("verification")` in `close_round`'s `earlier` expression (line 5947). Whenever a run declares a verification and no `--collection` was passed, the handover hands only its own `collect.json`, keeps the wave's `--cards` and states "The cumulative collections already reach --integration-base."
- That holds for a repair whose attempted cards all sit in one wave. It is false for every repair round that spans two or more plan waves and closes each wave standalone, which is what `start-impl` describes: each wave is prepared from the previous close's head, and `--collection` is optional. A target-IV replan's first pass also declares a verification (resolved from the guide's Source), so a multi-wave replan gets the same false sentence.
- The records the handover needs already exist and are not read. Each run under `--records-root` has a `launch-input.json` declaring its guide, wave, verification, reader supplement and attempt context, and a closed run has a `collect.json`. The attempt context's `attempted_cards`, mapped through the plan with the existing `_wave_cards`, says which earlier waves the round must have. `_runs_prepared_after` already reads those same launch inputs by declared identity.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** Delete the repair exemption and the false sentence it leads to. One helper, `_attempt_collections`, reads the attempt's own runs and hands their `collect.json` in wave order, then drops `--cards` as v42 does for a first attempt. If any earlier wave of the attempt has no single closed run, it hands none of them and names every earlier wave in v42's own sentence.
  - Size: `tools/wave_driver.py` +84/−18 (15 of the removed lines move into the helper), `tests/test_wave_driver_2.py` +98/−1.
  - It is outside the inline bound. The route is P1 or the full route.

**The consumer's route is unchanged by CR-01.** Its w19 handover is already written. The v138 Q-e command, which lists the ten collections by hand, is the route. CR-01 makes the next such round's handover print that list itself.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | ⚠️ med. | `tools/wave_driver.py` `close_round`, the `inputs.final` handover branch (line 5935 at `9da0ea39`): the exemption `[] if inputs.collections or declared.get("verification") else …` in the `earlier` expression (5947), `() if earlier else cards` (5966) and the sentence "The cumulative collections already reach --integration-base." (6000). The branch reads this run's own `launch-input.json` and `--collection` only. It never reads the attempt's other runs under `records_root` or the attempt context's `attempted_cards`, though `_runs_prepared_after` (4839) and `_wave_cards` (4954) in the same module already read both kinds of record. Test home: `tests/test_wave_driver_2.py` `CloseRoundTests` | **Paid by every repair round of two or more waves closed standalone**: one refused `launch-verify` plus a diagnosis, and then a hand-built list of `--collection` paths. The consumer's round 2 dispatched ten waves. Its w19 handover hands one `--collection` (w19's) and `--cards IMPL-26` under "already reach" (§2, lines 26 and 29), and v138 recorded the refusal `missing card receipts: IMPL-10, …` when it is run. On the synthetic at 16.12.44 (§3): the real `close-round --final` of wave 2, after wave 1 closed standalone in its own run, hands `[run-1/collect.json]` with `--cards` and the "already reach" sentence. That handed list passes `launch-verify`'s merge (`OK ['collect.json']`) and is then refused by the before-verifier union reader: `missing card receipts: IMPL-1; …`. The control with both waves' collections reads `OK` at both readers | **Nothing a reader relies on.** On the patch (§4–§5), a chained close that passed `--collection` is unchanged, because the helper does not run then. A first attempt with no earlier run on record prints v42's sentence and drops `--cards` exactly as before (`test_a_final_handover_names_the_earlier_waves_it_does_not_carry` passes unchanged, including its repair half). So does a one-wave repair whose attempt context holds no earlier wave's card. A repair with no readable attempt context and no sibling run (the shipped repair-handover tests) is unchanged too. Only when the attempt's earlier waves each have exactly one closed run does the handover hand their `collect.json` in wave order, drop `--cards` and say so. A run of another attempt (a different verification) is not matched. Two closed runs of one wave resolve nothing and name the wave. On the synthetic, the derived list `[v5r2-w1/collect.json, v5r2-w2/collect.json]` reads `OK` at the merge and at the union reader. Targeted modules pass (§6) | **For the exemption: v42 only.** `0cec220d` (v42 CR-01): "A repair attempt keeps its --cards and its sentence", measured on a single-collection repair ("`launch-verify-2` with `--cards IMPL-6` was admitted"). v42 also dropped a refusal because it "would also misfire on a repair attempt whose cards sit in one later wave". Neither record measures a multi-wave repair closed standalone. **For the sentence:** `ae0a2387` wrote it beside `--collection`, where it is true (v42: "is true only when `--collection` was passed"). **For explicit collections (kept):** `08dae703` deleted the derived `launch-outcome` route because every recorded derivation refused. CR-01 derives nothing inside `launch-verify`: the handover prints paths, and `launch-verify` still reads only what it is given. Searched: `git log -S` on the exemption, the sentence and `_runs_prepared_after`, `CLAUDE.md`, and v42, v136 and v138 | **Survivor: v42's naming rule, minus its repair exemption.** (1) Delete `or declared.get("verification")` and the inline plan regex (moved) from the `earlier` expression. (2) Add `_attempt_collections(records_root, run_id, wave, declared, guide_text)`. A run of the attempt is one under `records_root` whose `launch-input.json` declares this run's `guide`, `verification`, `measurement_repairs` and `attempt_context`, with a wave below this one and a `collect.json`. The expected earlier waves are every plan wave below this one for a first attempt. For a repair they are the plan waves holding a card the attempt context's `attempted_cards` admits, or the attempt's runs' waves when no context is readable. The helper returns `{wave: collect.json}` only when each expected wave has exactly one such run, and otherwise every expected wave unresolved. (3) `close_round` puts the resolved paths ahead of its own operator acts and `collect.json`, drops `--cards` when either list is non-empty, and replaces "already reach" with "It carries earlier wave N's collect.json from this attempt's runs, so the cumulative collections reach --integration-base." No refusal, state, flag, file, ledger read or prose change. `fix-CR-01.patch` numstat: `84 18` `tools/wave_driver.py`; `98 1` `tests/test_wave_driver_2.py` (the one removed line widens `SECOND_WAVE_TEST` to a set). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and with the test file added-only, "it changes tools/wave_driver.py by more than 3 added or removed lines" (§8). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`), or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v139.md#CR-01` | whether a repair round's standalone final `close-round` hands each earlier wave's `collect.json`, which its attempt's own runs recorded, in wave order and without `--cards`, while another attempt's run, two runs of one wave and an attempt with no earlier wave's card still hand only the wave's own collection | From the repository root run `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_repair_round_s_final_handover_hands_each_wave_s_collection_in_wave_order`. This is an exact structural reading: unittest's own result line over `assertEqual` on the parsed `--collection` list, the presence of `--cards` and the whole next-command sentence of each close | `FAILED (errors=1)` at `9da0ea39`, where the test is absent (F0). With the test hunks alone it is `FAILED (failures=1)` (F2): the first close reads `([…/run-1/collect.json], True, 'The cumulative collections already reach --integration-base.')` instead of `([…/run-1/collect.json], False, "This command carries no collect.json of earlier wave 1: …")`. With `fix-CR-01.patch` it is `OK` (F1). Each conjunct is load-bearing (F3). With the identity keys narrowed to `guide` it is `FAILED (failures=1)` (another attempt's `run-other` is handed). With "exactly one run" relaxed to "at least one" it is `FAILED (failures=1)` (`run-0` is handed beside `run-0b`). With the attempt context unread it is `FAILED (failures=1)` (the first close reads "already reach") |

## Questions answered

1. **(a) Where the command is built, what it knows, and when the sentence is true.**
   - **Where.** `close_round`'s `elif inputs.final:` branch (5935–6002 at `9da0ea39`) builds `collection_paths = [*inputs.collections, operator-acts.json if present, run_dir/collect.json]`, the flags from `collect_flags(cards or (), …, verification, measurement_repairs, attempt_context)`, and the note.
   - **What it reads.** Only this run's `launch-input.json` (`declared`: guide, wave, base, the wave's own `cards`, verification, reader supplement, attempt context), the `--collection` paths, and the guide's plan headings. That last read is only for a first attempt.
   - **What exists and is not read.** Three records, all in reach of `close_round`:
     - **The records root.** Every run of the round has `<records_root>/<run>/launch-input.json` with the same guide, verification, supplement and attempt context, and a closed run has `collect.json` beside it. `_runs_prepared_after` already reads these launch inputs by declared guide. Run ids are chosen by the operator (`v5r2-w19`), so a wave's path can only come from this read, never from its number.
     - **The attempt context.** `repair_preflight`'s `attempted_cards` (full refs, `guide#IMPL-n`) is the whole attempt's selection. `start-impl` keeps `--cards` for "only this worker's selection". Through `_wave_cards`, it gives the round's waves independently of which runs happen to exist.
     - **The reservation chain.** Each prepared wave appended one committed ledger row (Guide, Feedback, Cycle, Kind, Wave, Agents, Dispatch), and `_unspent_reservation` already joins a dispatch to its run directory through `<records_root>/*/calls.json`. It is the strongest identity, but only budgeted cycle guides have a ledger (priced as option L below).
   - **When "already reach --integration-base" is true.**
     - When `--collection` carried every earlier wave (a chained close).
     - When the round is one wave.
     - For a repair, when every attempted card sits in this wave.
   - **When it is misleading.**
     - Any repair whose attempted cards span two or more plan waves and that closed each wave standalone. The consumer's round 2 is this case, with ten waves.
     - A target-IV replan's multi-wave first pass, whose `prepare` resolves `verification` from the guide's Source, so the exemption applies to it too.
     - In both, the kept `--cards` would narrow the round further. `launch-verify` reads the report's attempted cards when `--cards` is omitted (v42, v138 Q-e).
2. **(b) Reproduction** (`test.log` §3–§4; the pin for the handover, `probes/probe_v139_handover.py` for the admission).

   | Reading | P0 (`9da0ea39`) | P1 (patch) |
   |---|---|---|
   | final `close-round --final` of wave 2, wave 1 not on record: handed `--collection`, `--cards`, note | `[run-1/collect.json]`, `--cards` kept, "The cumulative collections already reach --integration-base." | `[run-1/collect.json]`, no `--cards`, "This command carries no collect.json of earlier wave 1: …" |
   | same, wave 1 closed in its own run `run-0` | identical to the row above (the run is not read) | `[run-0/collect.json, run-1/collect.json]`, no `--cards`, "It carries earlier wave 1's collect.json from this attempt's runs, …" |
   | handed list `[v5r2-w2]` → `launch-verify` merge | OK `['collect.json']` | the patch no longer hands this list |
   | handed list `[v5r2-w2]` → before-verifier union reader | REFUSED "missing card receipts: IMPL-1; …" | the patch no longer hands this list |
   | derived list `[v5r2-w1, v5r2-w2]` → merge / union reader | the list cannot be derived (`_attempt_collections` absent) | OK `['collect.json', 'collection-between-collections-1.json', 'collect.json']` / OK (writers `writer-w1`, `writer-w2`) |
   | control, both collections by hand → merge / union reader | OK / OK | OK / OK |

   - The refusal is the consumer's second refusal from the v138 brief, for the same reason: the handed set lacks an earlier wave's card receipt.
3. **(c) The smallest central repair, priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. Every multi-wave repair round closed standalone pays one refused `launch-verify`, a diagnosis and a hand-built `--collection` list (the consumer's w19 directory holds a `launch-verify.refused-1`) | keeps a false sentence in the one file `start-impl` says to start the next session from | refused |
   | T: reword the repair sentence only ("if this attempt dispatched earlier waves, add their collect.json …") | about +3/−1 in `tools/wave_driver.py` | honest, but it names no wave and no path. It also changes the asserted note of v42's pin, so its test change is not added-only and it misses the inline bound anyway | not proposed |
   | N: name the waves from `attempted_cards`, no paths | about +15/−3 | it removes the false sentence, but the operator still has to locate each run directory by hand, which is the expensive half | subsumed by CR-01's unresolved branch |
   | **CR-01: name and resolve from the attempt's own launch inputs; name every earlier wave when any is unresolved** | `+84 −18` in `tools/wave_driver.py`, `+98 −1` in one test file | every v42 case reads as before. A chained close is untouched. Nothing new refuses. `launch-verify` still validates whatever it is given | proposed |
   | L: resolve through the ledger's reservation rows and `calls.json` dispatches | about +40 lines more than CR-01 | a stronger identity, but a standalone Goal has no ledger, so it needs CR-01's path anyway. No measured case separates the two | rejected |
   | M: let `launch-verify` discover collections itself | unpriced | contradicts `08dae703`'s recorded reason for explicit collections | refused (recorded measured failure) |
   | F: `close-round --final` refuses when an earlier wave's collection is missing | about +10 lines plus a test | a new refusal. v42 dropped it, and the handover sentence covers the same need | dropped (additive) |

   - **Why launch inputs, not file times.** The helper matches four declared fields and orders by declared wave. It never reads an mtime or picks "the latest" run: two closed runs of one wave resolve nothing.
   - **Why all-or-nothing.** A partial list with a sentence about the rest would ask the operator to merge two orders by hand. All-or-nothing keeps v42's sentence, byte for byte, as the one fallback.
4. **(d) The pin** (`fix-CR-01.patch`). One added method in the existing `CloseRoundTests`, with synthetic fixtures only: the stub toolkit, a fabricated repair launch input and attempt context, and fabricated earlier run directories based one commit before the run, so that `_runs_prepared_after` does not count them.
   - **`tests.test_wave_driver_2.CloseRoundTests.test_a_repair_round_s_final_handover_hands_each_wave_s_collection_in_wave_order`.** It asserts, by `assertEqual` on `(collections, "--cards" in words, note)`:
     - another attempt's closed wave-1 run alone → `[own]`, no `--cards`, v42's sentence naming wave 1;
     - plus this attempt's `run-0` → `[run-0/collect.json, own]`, no `--cards`, the resolved sentence;
     - plus a second closed `run-0b` → back to the unresolved case;
     - `run-0b` removed and the attempt context deleted → resolved again from the attempt's own runs;
     - an attempt context holding only IMPL-1 (a one-wave repair) → `[own]`, `--cards` kept, "The cumulative collections already reach --integration-base."
   - **Changed, not added:** `SECOND_WAVE_TEST`'s `==` becomes membership in `SECOND_WAVE_TESTS`, so the new test gets the same two-wave plan. `test_a_final_handover_names_the_earlier_waves_it_does_not_carry` and both repair-handover tests (`…_hands_launch_verify_every_collect_input`, `…_hands_launch_verify_its_verification_inputs`) pass unchanged.

## Readings

- **Static:** `test.log` §1. **Consumer handover:** §2 (data). **P0/P1:** §3–§4.
- **F0/F2/F1/F3:** §5; see `## Expected effects`.
- **Targeted tests** (§6, on the patch; one process and a fresh `TMPDIR` per selection), all OK:
  - `tests.test_wave_driver_2` 111 (89 s), `tests.test_wave_driver` 180 (109 s), `tests.test_wave_driver_routes` 19;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10, `tests.test_delivery_flow_e2e_2` 4 (126 s), `tests.test_delivery_flow_e2e_3` 2 and `tests.test_launch_outcome_routes` 18.
- **Lint** (§7, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §8. **Patch application:** §9. **Staged gate:** §10. **Tripwire:** §11.

## What was not done

- **Nothing ran against the consumer.** Its refusal is v138's recorded reading, and the brief allows the one handover read only.
- **No real `launch-verify`, protected verifier or `launch-outcome` ran end to end.** The handover half runs the real `close-round` on the stub toolkit. The admission half runs the real merge and union reader on real collections. The two halves meet in the patch's own `_attempt_collections` call inside the probe, not in one process. No `claude` or `codex` process was started.
- **The writer snapshot is hand-built**, as in v138.
- **The Codex close path (`tools/codex_wave.py`)** was not read for a handover of its own.
- **A repair with no readable attempt context** (start-impl makes `--attempt-context` conditional) is resolved from the attempt's runs alone. A wave whose run is missing from `records_root` is then not named. The pin covers the resolved half only.
- **A neighbouring defect, noticed while pricing and left to the code-review lens** (no `CR-nn` here). The final close's `readings` step runs `final_readings(clone, guide, cards)` with the run's own card subset. The consumer's w19 handover lists one reading, IMPL-26's (§2). Whether the verifier needs the other cards' readings from this file was not measured.
- **The whole-tree runner** was not run, as the brief requires.

## Open operator questions

1. **Should CR-01 ship through P1 under a G-64 admission, or through the full route?** It is outside the inline bound.
2. **Should a repair without an attempt context name its waves?** Under CR-01 it hands the runs it finds. Naming would need either the ledger (option L) or a fresh `repair-preflight` run inside `close-round`, and both cost more than the case has measured.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `launch-verify` reading only the `--collection` paths it is given | one hand-built list when a handover is wrong | `08dae703` deleted a derived collection route because every recorded derivation refused. CR-01 moves derivation into the handover text, where a wrong guess costs a refusal, not an admission | `git show --stat 08dae703`; v42 row CR-01 |
| `collection_card_coverage`'s "missing card receipts" for a partial set | one refusal per incomplete command | it is the reader that caught this defect; v138 kept it for the same reason | §3 union-reader row |
| v42's unresolved sentence and its `--cards` drop | none | CR-01 reuses both byte for byte as its fallback | F1; v42 pin unchanged |

## Additive recommendations found and dropped

- **Option F's `close-round --final` refusal** for missing earlier collections. It is a new refusal, and v42 dropped it.
- **A `start-impl/SKILL.md` sentence telling a repair round to pass `--collection` on its final close.** That file is on a mandatory path, and CR-01 makes the handover state what to pass.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `9da0ea392543886d203b5e341c4fdf730612218a`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v139.md`
