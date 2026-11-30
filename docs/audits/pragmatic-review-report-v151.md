# Pragmatic Review — v151

## Review moment
- **Date:** 2026-11-30 10:06:27
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones of the worktree at the commit below; the branch moved to `5ba7aa97` during the review, and all three patches also apply there)
- **Commit:** 4e6cbeb57c652aaca9e67187fc621143e7c608bf — docs: O(2) of the consumer-chain cycle — OP-03 left; IV-01 (med.) carried
- **Scope:** the final close of a multi-wave attempt whose last waves hold only record-only or no-op cards, and the cards and readings a multi-wave final close covers, in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Subject A (consumer report, data).** A consumer re-plan (toolkit 16.12.52): wave 1 holds IMPL-64 (record-only), IMPL-67 and IMPL-68 (code); wave 2 IMPL-65 and wave 3 IMPL-66 (record-only); wave 4 is integration with no agents; budget `kind: planned, feedback: <verify report>`. Every final route was reported refused (A1–A3). The report was treated as a claim set and reproduced on synthetic repositories built as `DeliveryFlowFixture` builds one. No consumer repository was read.
  - **Subject B (this repository, D8-A round 1).** `records.noindex/c30-cce-w2/close-round/required-readings.json` (SHA-256 `ca87c44254994e31c024633333f10d27d336aab6ef3918e4f980f24850f3960d`) and `handover.md` (`866b75c166cc1a1e9fe43df7be22eaf9ebddb36f5917e116ce5324afdcf377b8`), and the runs' `launch-input.json` (R2).
  - **Toolkit text read:**
    - `tools/wave_driver.py` (`no_writer_commit`, `evidence_only_admission`, `close`, `_runs_prepared_after`, `_attempt_collections`, `_combined_round_cards`, `_run_cards`, `final_readings`, `close_round` and both handover branches, `prepare`, `read_wave_agents`, `_initial_target_iv_feedback`, `launch_verify`'s card selection), `tools/round_evidence.py` (`repair_dispatch_context`, `repair_feasibility`, `writer_budget_scope`, `card_sections`, `card_scope_paths`, `plan_ownership`, `wave_card_subset`), `tools/codex_wave.py` (`close_integration`, `_close_final`, `_close_main`), `tools/inner_redispatch.py` (the integration checkpoint), `tools/workflow_codex.py` (`durable`, the record-only brief), `tools/report_preflight.py` (`required_readings_errors`, `finding_classes`), `tools/report_kit.py` (required readings), `references/finding_guard.py` (`inline_repair_bound`).
    - `impl-guide/SKILL.md` (`### Blocked-round re-carding route`, the execution-plan template and its `— Integration` wave), `start-impl/SKILL.md` (the close-round paragraph, the wave gate, the report template), `references/prototype-delivery-phase-machine.md` (`## Delivery-round boundary`), `references/review-lifecycle.md` (record-only closure), `references/report-draft-preflight.md` (`## Evidence-only repair`, the receipt union), `references/execution-cost-controls.md` (`Internal redispatch bound`), `references/runtime-execution.md` (`### Generated round inputs`), `references/finding-class.md`, `references/inline-repair.md`, `references/untrusted-content.md`.
    - Prior records: v57, v71, v98, v116, v136, v139 and v150 of `pragmatic-review-report`, and `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md` (OP-30, OP-31).
  - **Where readings ran.**
    - `…/c30-next-20261116/v151/clone` (110 B root): the shared clone the brief names, with one branch per patch and a combined branch; every patch is built from it.
    - `/private/tmp/claude-501/v151b` (base), `v151c01` (fix-CR-01 alone), `v151c02` (fix-CR-02 alone), `v151p` (all three) and `v151rc` (revert controls): short shared clones for the chain and delivery e2e modules.
    - `tools/workflow_codex.durable` refuses any run directory under `/tmp`, `/private/tmp` or the system temp directory (`DELEGATED_RUN_NOT_DURABLE`), at base and patched alike. So the four modules and two e2e cells that prepare delegated runs ran from the 110 B clone, as did most targeted modules (R7).
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d`. Git `2.54.0 (Apple Git-157)`, Python 3.14.10, ruff 0.16.2, mypy 2.3.0. No real `claude` or `codex` was started. The readings are in `test.log` (R1–R12).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.52

## Summary

**No: "a final close of an attempt is the union of its waves" is not the single invariant.** It is the root cause of B and of half of A1, and it gets one class finding with four instances. Two more root causes are independent of it, so there are three findings. Each was reproduced at `4e6cbeb5` and each patch was measured alone (R12).

- **CR-01 (❌ crit., class, 4 instances): every final-close step that selects cards or writers reads the closing wave's runs only.**
  - The no-writer-commit stop: the consumer's `close-round 3 <wave3 run> --final` exits 3, `close:integrate: wave 3: blocked — no writer commit`, although wave 1 delivered IMPL-67 and IMPL-68 (A1).
  - The required readings and the handover's `--cards`: D8-A round 1's `required-readings.json` holds IMPL-2 and IMPL-3 only, and its handover names `--cards IMPL-3,IMPL-2` (B).
  - The Codex final readings: they take the closing wave's `--cards`, which `wave_card_subset` keeps inside that wave.
- **CR-02 (⚠️ med., singular): the stop counts a card the plan marks `**Record-only.**` as a file owner** when its Scope names a file, which the re-carding route invites. A one-wave re-card round whose readings are all at target cannot close (C2); CR-01 does not fix it.
- **CR-03 (💡 low, singular): the non-final handover hands the template's cardless `— Integration` wave to `prepare`**, which refuses it (A3).
- **A2 is a correct refusal.** Re-closing wave 1 as final would capture waves 2–3's reservation commits as wave 1's bytes, and the refusal says the final close supersedes it.

**The consumer's question.** With `fix-CR-01.patch`, alone or with the others, `close-round 3 <wave3 run> --final` re-run on the unchanged synthetic tree exits 0, writes readings for all five cards and hands waves 1–3's collections (R12). With `fix-CR-02.patch` alone it also exits 0, but its readings cover IMPL-66 only.

**Breakage is clean.** 34 targeted modules, the delivery and chain e2e modules (all of them, one process each) and lint are green on the combined tree (R6–R8). Every refusal the brief names still refuses: a code card whose attempt delivered nothing stops, with and without `--collection`, and so does a delivering run of another attempt (R5).

**Lens note.** Each fix subtracts a second rule that contradicts a first one: a closing-wave reading of an attempt the phase machine reads as one; a Scope owner rule that ignores the plan's own record-only mark; a heading reader beside the agent-line reader `prepare` uses.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/wave_driver.py` and `tools/codex_wave.py`, the final close. Four steps select the attempt's cards or writers from `runs` (the closing run and its `--with-run` siblings) only:<br>• the stop in `close`: `no_writer_commit(combined_declared, inputs.captures, guide_text)` (line 3528);<br>• the required readings in `close_round`: `final_readings(clone, guide, cards)` (5748), with `cards = _combined_round_cards(inputs.cards, runs)` (5439);<br>• the handover's `--cards`: `collect_flags(() if earlier or found else cards, …)` (6055);<br>• the Codex final readings in `_close_final`: `wave_driver.final_readings(…, cards or ())` (2000), fed by the closing wave's `--cards`.<br>Class: a final close reads the attempt's union of waves, so each final-close step that selects cards or writers reads every wave's runs and never only the closing wave's; sweep: `python3 -c "import ast,pathlib as P;S={'close':{'no_writer_commit':0},'close_round':{'final_readings':2,'collect_flags':0},'_close_final':{'final_readings':2}};[print(s) for s in sorted({f'{p}:{c.lineno}' for p in ('tools/wave_driver.py','tools/codex_wave.py') for f in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(f,ast.FunctionDef) and f.name in S for c in ast.walk(f) if isinstance(c,ast.Call) for k in [getattr(c.func,'id',None) or getattr(c.func,'attr',None)] if k in S[f.name] and len(c.args)>S[f.name][k] and 'attempt' not in ast.unparse(c.args[S[f.name][k]])})]"`; instances: 4 | **Paid by every multi-wave attempt whose closing wave delivers no byte while an earlier wave did, and by every attempt prepared with `--cards` per wave** (every repair, every re-plan fed by its verification, a selective first attempt).<br>• The consumer's re-plan has no lawful final close: `close-round 3 c-w3 --final` exits 3, `close:integrate: wave 3: blocked — no writer commit` (R1 A1), while wave 1's receipts carry `src/c67.py` and `src/c68.py`. The handover says to re-plan the wave, which re-creates the shape.<br>• The readings: D8-A's file has 4 rows, all IMPL-2 or IMPL-3, and the handover names `--cards IMPL-3,IMPL-2` (R2). Reproduced (R1 B): `close-round 2 b-w2 --final --collection …/b-w1/collect.json` writes readings for IMPL-2 and IMPL-3 and hands `--cards IMPL-3,IMPL-2`. `required_readings_errors` checks only the listed rows, so IMPL-1's readings reached no before-verifier check, and the signer ran them by hand.<br>**Size:** `tools/wave_driver.py` +112/−6, `tools/codex_wave.py` +18/−2, `start-impl/SKILL.md` 2 lines, byte-neutral | **Nothing a reader relies on.** An attempt whose writers delivered nothing still stops: the test's code-card controls end `blocked` with 0 `gate-run`, discovered and with `--collection`, and so does a delivering run of another attempt. Reverting the union (R5 C1b) or its identity filter (C1e) reddens them. The readings and `--cards` gain only cards the attempt's own runs declared. A one-wave attempt, and an attempt whose earlier waves do not resolve to one run each, read exactly as at 16.12.52. `_attempt_collections` is reused unchanged. Green on the combined tree: `tests.test_wave_driver` 181, `tests.test_wave_driver_2` 114, `tests.test_codex_wave` 75, `tests.test_round_evidence` 234, `tests.test_round_close` 187, every chain and delivery e2e module (R6, R7) | **For the union:** `references/prototype-delivery-phase-machine.md`: "The initial guide prepares round 1; all waves stay inside it." The guide template: "All waves remain inside this guide's initial `/start-impl` attempt". `references/report-draft-preflight.md`: "a union that starts at the last wave cannot hide the earlier waves' missing receipts". v139 CR-01 (`e88e1113`) made the handover's collections read the attempt's runs. It left this sibling unmeasured: "The final close's `readings` step runs `final_readings(clone, guide, cards)` with the run's own card subset". **For the stop (kept):** OP-07/E-02, "round 3 spent about 1.5 h and $57.79 on a gate, report and verification of a tree no writer had changed". The tree is the attempt's, and v57 kept the stop at `--final` because only the final close pays that gate and verification. **Against:** v98 Q2 keeps the stop when "a file-scoped card turns out to need no bytes, and the wave is final", a one-wave round the union still stops. Searched `git log -S` on `def no_writer_commit`, `blocked — no writer commit`, `def _combined_round_cards` (`c50f4d00`, sibling runs only), `final_readings(clone, guide, cards)` and `def _attempt_collections`; `CLAUDE.md`; v57, v71, v98, v116, v136, v139 | **Subtract the closing-wave reading of the attempt.** One helper, `_attempt_earlier_runs`, returns the attempt's earlier-wave runs: the run directories of `--collection`, else what `_attempt_collections` resolves. A run counts only when its launch input declares this run's guide, verification, reader supplement and attempt context, and an earlier wave.<br>(1) `_attempt_writers` turns those runs' collected card receipts into owners that did or did not deliver (changed paths, or a bounded shutdown). `no_writer_commit` takes them beside the closing wave's captures, so an earlier delivery lifts the stop as a sibling's does.<br>(2), (3) `close_round`'s readings and handover read `_combined_round_cards` over every run of the attempt.<br>(4) `_close_final` reads a repair's attempt context (`attempted_cards`).<br>`start-impl/SKILL.md`: "A final wave with / no commits ends" becomes "An attempt with / zero commits ends" (47,549 B before and after).<br>Pins: `test_a_final_close_reads_every_wave_of_its_attempt`, `test_a_repair_s_final_close_reads_every_card_its_attempt_admitted` and `tests.test_delivery_flow_e2e_5` (both layouts). Reverts C1a–C1e each redden one assertion (R5). `fix-CR-01.patch` numstat: `112 6 tools/wave_driver.py`, `18 2 tools/codex_wave.py`, `2 2 start-impl/SKILL.md`, `98 0 tests/test_wave_driver_2.py`, `34 0 tests/test_codex_wave.py`, `262 0 tests/test_delivery_flow_e2e_5.py`. **Inline fit: no** (R9: "it changes more than one file plus one added-only test file"). P1 route |
| CR-02 | 8 | ⚠️ med. | `tools/wave_driver.py` `no_writer_commit` (line 3327). `owners` and `has_file_owner` read each card's Scope through `card_scope_paths` (3347, 3357). A card whose `#### Context` carries the mark `impl-guide/SKILL.md`'s re-carding route writes, `**Record-only.**`, is a file owner whenever its Scope names a file. Class: singular — `no_writer_commit` is the one reader that turns a card's Scope into a byte obligation, and the delegated stop reads the executor's per-card `OK — measure-only` mark, which the record-only brief in `tools/workflow_codex.py` already asks for | **Paid by every re-card round whose attempt holds only record-only cards that name a Scope file and whose readings are at target.** The route derives "`#### Scope` and its agent line from that finding's own repair shape" and says "a card whose reading already returns its target changes no byte". `references/review-lifecycle.md` closes such a card "on the reading, not on new bytes". The stop's own premise is "A measure-only card names no file in its `#### Scope`". The consumer reports that IMPL-66 owns Scope files. Reproduced (R1 C2): a one-wave round of two record-only cards naming `src/a.py` and `src/b.py`, writers complete with no byte, and `close-round 1 p-w1 --final` exits 3, `blocked — no writer commit`. No route is left: re-planning re-creates the shape. The 34 record-only cards in this repository's own guides write `- Files: none`, so none paid it. **Size:** +23/−6 | **Nothing.** A code card that produced no commit beside a record-only one still stops, and one that committed still lifts the stop. The mark counts only in `#### Context`: the same line under `#### Notes` keeps the card an owner (R5 C2). The delegated route is untouched. Over this repository's committed guides the new reader finds the same 34 record-only cards and none that names a Scope file, so no committed guide's owner reading changes (R4). `tests.test_wave_driver` 181 is green | **For the stop:** OP-07/E-02 (CR-01). v71 narrowed the owner rule to file paths on the docstring's word "A measure-only card names no file". v98 dropped "a writer flag that exempts a file-scoped card from the stop" as an addition. The mark here is the plan's: written at guide time, immutable, never the writer's claim. **For the route:** `0f40b333` and `c73c766f` (round 15, 2026-09-07) brought the re-carding route before the stop existed (`4a80224b`, 2026-10-13). **Against:** none found. Searched `git log -S"Blocked-round re-carding route"`, `-S"A record-only re-card closes"`, `-S"Record-only" -- tools/wave_driver.py`, and `git grep` for the mark under `docs` | **Subtract the stop's coverage of a card the plan already says changes no byte.** `_owned_paths(bodies, card)` returns no path for a card whose `#### Context` opens a paragraph with `**Record-only.**` (`RECORD_ONLY_CONTEXT`), and `no_writer_commit`'s two Scope reads go through it. Pin: `NoWriterCommitTests.test_a_card_its_plan_marks_record_only_is_no_owner`. `fix-CR-02.patch` numstat: `23 6 tools/wave_driver.py`, `38 0 tests/test_wave_driver.py`. **Inline fit: no** (R9: "it changes tools/wave_driver.py by more than 3 added or removed lines"). P1 route |
| CR-03 | 6 | 💡 low | `tools/wave_driver.py` `close_round`, the non-final handover (lines 6096–6110). `following = wave + 1` and `re.search(rf"(?m)^### Guide execution wave {following}\b", plan)` name the next heading as the wave to `prepare`. `prepare` launches only a wave with an agent line: `read_wave_agents` refuses "guide has no wave N" (585). The template in `impl-guide/SKILL.md` ends with `### Guide execution wave 4 (sequential) — Integration` and no agent line (598). Class: singular — the non-final handover is the one reader that turns a plan heading into a `prepare` command, while `_attempt_collections` reads headings only below the closing wave, where the template puts no cardless wave, and `tools/inner_redispatch.py` reads the `— Integration` heading to admit its checkpoint | **Paid at the last agent wave's non-final close of every template-shaped guide.** The consumer-shaped wave-3 close hands `prepare <guide> 4 <head>` (R1). `prepare` refuses it either way, exit 2: `WAVE_DRIVER_WAVE: guide has no wave 4`, or, under the consumer's verification-fed budget, `repair dispatch requires explicit nonempty --cards` (R1 A3), a refusal that names `--cards` rather than the missing agent line. **Size:** +8/−3 | **Nothing.** A later wave with an agent line is still handed to `prepare`: `test_close_round_runs_its_steps_in_order_and_stops_at_the_first_failure` asserts `prepare … 2` and passes. No refusal changes | `24ba5f33` (2026-10-13) wrote the heading test. OP-30 of `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md` taught `plan_ownership` that "the impl-guide template mandates a final `### Guide execution wave N (sequential) — Integration`" with no agent, but not the handover. **Against:** none found. Searched `git log -S"Guide execution wave {following}"`, `git grep "Guide execution wave" -- tools` | **Subtract the heading reader from the handover.** The next wave is the smallest later wave with an agent line, read by `tier._agent_entries_by_wave` as `read_wave_agents` reads it. With none, the handover names the final close: "The guide has no agent line after wave N". Pin: `CloseRoundTests.test_a_cardless_integration_wave_is_not_handed_to_prepare`. `fix-CR-03.patch` numstat: `8 3 tools/wave_driver.py`, `22 0 tests/test_wave_driver_2.py`. **Inline fit: no** (R9: "it changes tools/wave_driver.py by more than 3 added or removed lines"). P1 route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v151.md#CR-01` | final-close calls that select cards or writers from the closing wave's runs only | `python3 -c "import ast,pathlib as P;S={'close':{'no_writer_commit':0},'close_round':{'final_readings':2,'collect_flags':0},'_close_final':{'final_readings':2}};[print(s) for s in sorted({f'{p}:{c.lineno}' for p in ('tools/wave_driver.py','tools/codex_wave.py') for f in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(f,ast.FunctionDef) and f.name in S for c in ast.walk(f) if isinstance(c,ast.Call) for k in [getattr(c.func,'id',None) or getattr(c.func,'attr',None)] if k in S[f.name] and len(c.args)>S[f.name][k] and 'attempt' not in ast.unparse(c.args[S[f.name][k]])})]"` — from the repository root; proxy: an AST census of the card or writer selection argument of `no_writer_commit` in `close`, of `final_readings` and `collect_flags` in `close_round` and of `final_readings` in `_close_final`, matching a call whose argument source lacks the substring `attempt`; negative control: the combined patched tree, whose four calls read `{**combined_declared, "agents": [*all_agents, *attempt_agents]}`, `attempt_cards`, `attempt_cards` and `attempt_cards` → no output (R4) | 4 instances: `tools/codex_wave.py:2000`, `tools/wave_driver.py:3528`, `tools/wave_driver.py:5748`, `tools/wave_driver.py:6055`; target: 0 |
| `docs/audits/pragmatic-review-report-v151.md#CR-02` | whether the no-writer-commit stop blocks a writer whose only card is marked `**Record-only.**` and names a Scope file | `python3 -c "import json,sys,tempfile;sys.path.insert(0,'.');from pathlib import Path;from tools import wave_driver as w;b=chr(96);g='### IMPL-1: r\n\n#### Context\n\n**Record-only.** x\n\n#### Scope\n- Files: '+b+'src/a.py'+b+'\n';c=Path(tempfile.mkdtemp())/'c.json';c.write_text(json.dumps({'agent':'Agent 1','produced_entries':{}}));print(w.no_writer_commit({'agents':[{'name':'Agent 1','cards':['IMPL-1']}]},[c],g))"` — from the repository root; an exact reading: the predicate's own return value | `True` at `4e6cbeb5` (R3); target: `False` |
| `docs/audits/pragmatic-review-report-v151.md#CR-03` | handover heading tests that hand the next plan heading, agent line or not, to `prepare` | `python3 -c "import pathlib;[print(f'tools/wave_driver.py:{n}') for n,l in enumerate(pathlib.Path('tools/wave_driver.py').read_text().splitlines(),1) if 'Guide execution wave {following}' in l]"` — from the repository root; proxy: a line holding the substring `Guide execution wave {following}`, the handover's heading test; negative control: the combined patched tree, whose handover reads `tier._agent_entries_by_wave(plan)` → no output (R4) | 1 instance: `tools/wave_driver.py:6099`; target: 0 |

## Questions answered

1. **(a) Reproductions** (`test.log` R1, R2; one process per class, fresh `TMPDIR`; fixture repositories built by `DeliveryFlowFixture`, legacy and layout `new` identical).
   - **Fixture.** A first chain round over a one- or two-card package yields a committed verification `V` with a target `IV-01`. The consumer-shaped re-plan (Source `V`) then has the consumer's exact waves: W1 `IMPL-64` (record-only, `src/r64.py`), `IMPL-67`, `IMPL-68`; W2 `IMPL-65` and W3 `IMPL-66` (record-only); W4 `— Integration` with no agent line. Each wave is prepared as the consumer ran it: budget `kind: planned, feedback: V`, `--verification V`, `--cards <the wave's cards>`. The code writers commit; the record-only writers return complete with no byte. Waves 1–3 close non-final, `ok`.
   - **A1** (`close-round 3 c-w3 --final`):

     ```text
     exit 3
     status: blocked
       step close: blocked — close:integrate: wave 3: blocked — no writer commit
     next_command: none
     ```

   - **A2** (`close-round 1 c-w1 --final`):

     ```text
     exit 1
     failed_step: close:integrate
       step close: failed — close:integrate: WAVE_DRIVER_RERUN: HEAD contains c-w2, c-w3, prepared after this run integrated; a rerun would capture their commits as this wave's. This run's capture and collection stand; close-round --final's full gate supersedes this wave's check
     ```

   - **A3** (`prepare <re-plan> 4 <HEAD>` with the consumer's budget and `--verification V`; then with `--cards IMPL-66`; then with `feedback: initial` and no verification):

     ```text
     exit 2
     stderr(last): wave driver: repair dispatch requires explicit nonempty --cards
     exit 2
     stderr(last): wave driver: WAVE_DRIVER_WAVE: guide has no wave 4
     exit 2
     stderr(last): wave driver: WAVE_DRIVER_WAVE: guide has no wave 4
     ```

     Wave 3's own non-final handover had named that command: `next_command: python3 …/tools/wave_driver.py prepare docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200-impl-guide-20261024-0400.md 4 bd3ccebb8e18ec3529ef4e61ca525108473d6125 --root … --records-root …`.
   - **B** (a first attempt prepared with `--cards IMPL-1`, then `--cards IMPL-3,IMPL-2`; `close-round 2 b-w2 --final --collection …/b-w1/collect.json`, then the same without `--collection`):

     ```text
     B (--collection) readings: ['docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-2', 'docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-3']; handover --cards IMPL-3,IMPL-2
     B (discovered) readings: ['docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-2', 'docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-3']; handover --cards None
     ```

     The D8-A evidence agrees (R2). `c30-cce-w1` declares `cards ['IMPL-1']` and `c30-cce-w2` declares `['IMPL-3', 'IMPL-2']`. The invocation was `close-round 2 c30-cce-w2 --final --collection c30-cce-w1/collect.json …`. `required-readings.json` rows read `IMPL-2, IMPL-2, IMPL-3, IMPL-3`, and the handover hands `--cards IMPL-3,IMPL-2`.
   - **C2** (CR-02's own shape: one wave, two record-only cards naming `src/a.py` and `src/b.py`, no byte): `close-round 1 p-w1 --final` gives `exit 3`, `step close: blocked — close:integrate: wave 1: blocked — no writer commit`.

2. **(b) Root causes, from the owning contracts.**
   - **The contracts read an attempt as one unit.** `references/prototype-delivery-phase-machine.md`: "The initial guide prepares round 1; all waves stay inside it." `impl-guide/SKILL.md`'s template: "All waves remain inside this guide's initial `/start-impl` attempt". `references/report-draft-preflight.md`: the collection proves "the complete terminal writer union" and "requires a manifest-matched receipt for every card". OP-07's stop prices "a gate, report and verification of a tree no writer had changed", and those are attempt-level costs.
   - **The code reads the closing wave.** `close` computes the stop from `combined_declared` (the closing run plus `--with-run` siblings) and `inputs.captures`. `close_round` computes its card set from the same `runs`. `_attempt_collections`, the one attempt reader, feeds only the handover's collections (v139).
   - **Is the union the single invariant?** No. It explains B and the stop's half of A1, and it is CR-01. Two further root causes are independent of it (R12):

     | Re-run on the base-built tree | A1 exit / readings | B readings / `--cards` | C2 exit |
     |---|---|---|---|
     | 16.12.52 | 3 / none | IMPL-2, IMPL-3 / IMPL-3,IMPL-2 | 3 |
     | `fix-CR-01.patch` alone | 0 / all five | IMPL-1..3 / IMPL-1,IMPL-3,IMPL-2 | 3 |
     | `fix-CR-02.patch` alone | 0 / IMPL-66 only | IMPL-2, IMPL-3 / IMPL-3,IMPL-2 | 0 |
     | all three | 0 / all five | IMPL-1..3 / IMPL-1,IMPL-3,IMPL-2 | 0 |

     - **CR-02:** `no_writer_commit` assumes a measure-only card "names no file in its `#### Scope`". The re-carding route derives the record-only card's Scope "from that finding's own repair shape", so a pure re-card round stops even with the union.
     - **CR-03:** the non-final handover reads a heading where `prepare` reads agent lines. That is what sent the consumer to `prepare … 4` (A3), whose refusals are themselves correct: there is no writer to launch.
     - **A2:** `_runs_prepared_after` is right to refuse, and is kept.
   - **The class sweep** (R3, every final-close step that reads only the last run): **4 instances**. `tools/wave_driver.py:3528` (the stop), `:5748` (the readings), `:6055` (the handover's `--cards`) and `tools/codex_wave.py:2000` (the Codex readings).
     - Read and out of the class: `retain`, the writer steps, `integrate`, `collect`, the wave gate and `honouring` are per-wave by contract ("The subject of wave *N*'s entry is the gate run over wave *N*'s own writer set").
     - Also out: `operator-acts` and `_attempt_collections` already read the attempt; `full-gate`, `quality-gate` and `context` read the integrated tree; the handover's `--verification`, `--measurement-repairs` and `--attempt-context` are attempt-wide identity keys.
     - `launch-verify` is not a final-close step: it reads the report's attempted cards unless `--cards` narrows it.
     - Patched: 0. A planted sibling (the readings call put back on `cards`) reads `tools/wave_driver.py:5871` (R4).

3. **(c) The lawful shape and the fix.**
   - **The shape.** A final close whose closing wave holds only record-only or no-op cards closes when a writer of the attempt delivered (CR-01) or the cards are record-only by plan (CR-02). Its readings and handover cover every card of the attempt (CR-01). An attempt with no delivering writer and a code card that produced nothing still stops.
   - **Why the union reads earlier waves' receipts and not their captures.** Every `close`, bare or inside `close-round`, writes the run's `collect.json`, and `launch-verify` already merges it. A receipt's `cards` and `actual_changed_paths` are exactly what `no_writer_commit` reads from a capture.
   - **Why the union keeps earlier owners.** An earlier code owner that delivered nothing keeps the stop when nothing else delivered. So adding CR-02 cannot admit an attempt whose code cards are silent behind a record-only final wave.
   - **Tests added** (all green on the combined tree, R6–R7):
     - `tests.test_wave_driver_2.CloseRoundTests.test_a_final_close_reads_every_wave_of_its_attempt`. Wave 2's writers deliver nothing. A delivering wave-1 receipt closes the attempt `ok` with readings `IMPL-1..3`, no `--cards` when discovered and `--cards IMPL-3,IMPL-1,IMPL-2` with `--collection`. The negative controls, each discovered and with `--collection`, end `blocked` with 0 `gate-run`: a wave-1 code card that produced nothing, and a delivering wave-1 run of another attempt. Two add-only lines enrol it in `PREPARE_CARDS_BY_TEST` and `SECOND_WAVE_TESTS`.
     - `tests.test_codex_wave.CodexWaveCloseTests.test_a_repair_s_final_close_reads_every_card_its_attempt_admitted`.
     - `tests.test_delivery_flow_e2e_5.RecordOnlyFinalWaveTests.test_record_only_final_waves_close_the_attempt` and its layout `new` subclass `RecordOnlyFinalWaveNewLayoutTests`: the consumer's exact wave shape, budget and refusal-free final close, with readings for all five cards and the three waves' collections handed (74.9 s for both).
     - `tests.test_wave_driver.NoWriterCommitTests.test_a_card_its_plan_marks_record_only_is_no_owner`, whose negative control is a code card with no commit beside a record-only one.
     - `tests.test_wave_driver_2.CloseRoundTests.test_a_cardless_integration_wave_is_not_handed_to_prepare`.
   - **The consumer's re-run.** On an unchanged tree, `close-round 3 <wave3 run> --final` succeeds once `fix-CR-01.patch` is installed (R12): exit 0, `ok`, readings for IMPL-64, IMPL-67, IMPL-68, IMPL-65 and IMPL-66, and a handover carrying waves 1–3's `collect.json` with no `--cards`. That holds when each earlier wave has exactly one closed run under the records root (`_attempt_collections`). Otherwise the consumer passes the earlier waves' `collect.json` as `--collection`, which the union reads the same way.

## Readings

- **Base (`4e6cbeb5`):** R1 (A1–A3, B, C2, literal), R2 (the D8-A records), R3 (the sweep and both singular readings).
- **Patched:**
  - R4: sweeps and readings per tree; the CR-01 sweep's planted sibling; the CR-03 reading's planted heading test.
  - R5: revert controls C1a–C1e, C2 and C3 on the combined tree, each alone and restored, plus the base-wave-driver run of the e2e test.
  - R6: e2e modules, one process each. R7: targeted modules. R8: lint. R9: inline bound. R10: `git apply --check`. R11: this report's staged gate.
  - R12: the base-built reproduction trees re-closed with each patch alone and all three.
- **Targeted tests** (R7) on the combined tree (the code is identical at every measured commit; only the CR-01 test changed after the first batches, and its modules were re-run): 34 modules, one process each, a fresh `TMPDIR` each. They are every test module naming `wave_driver` or `codex_wave`, plus `tests.test_round_close_2`, `tests.test_version_consistency` and `tests.test_git_spawn_census`. All exit 0, among them:
  - `tests.test_wave_driver` 181, `tests.test_wave_driver_2` 114, `tests.test_codex_wave` 75, `tests.test_wave_driver_routes` 19;
  - `tests.test_round_evidence` 234, `tests.test_round_close` 187, `tests.test_round_close_2` 130, `tests.test_inner_redispatch` 80;
  - `tests.test_lifecycle_gate_dispatch` 125, `tests.test_report_preflight` 72, `tests.test_workflow_codex` 73;
  - `tests.test_runtime_execution_contract` 317 (`skipped=2`), `tests.test_skill_behaviour` 293, `tests.test_lightweight_contract` 130 (the prose-assertion sweep).
- **E2E** (R6), every delivery and chain module from `/private/tmp/claude-501/v151p`, all exit 0:
  - `tests.test_delivery_flow_e2e` 17 (its two delegated cells from the 110 B clone);
  - `tests.test_delivery_flow_e2e_2`, `_3`, `_4`, `_5`;
  - `tests.test_consumer_chain_e2e` 25, `_2`, `_3`, `_4`, `_5`, `_6`.
  - The host's load average was about 10–18, so `_4`, `_5` and `_6` took 283–387 s.
- **Lint** on the patched clone, all exit 0: `ruff format --check .` ("342 files already formatted"), `ruff check .` ("All checks passed!"), `python3 -m mypy` ("Success: no issues found in 55 source files") and `python3 tools/skill_payload_budget.py`.
- **Corrections while measuring.**
  - `ProseAssertionSubjectTests` first flagged an `assertNotIn` the CR-01 test added. It became one `assertEqual`.
  - The first runs of `tests.test_workflow_codex`, `_reports`, `tests.test_delegated_pipeline_integrity`, `tests.test_wave_driver_2` and two `tests.test_delivery_flow_e2e` cells from `/private/tmp` refused `DELEGATED_RUN_NOT_DURABLE`, identically on the base clone. From the 110 B clone they pass.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. Every module naming the touched tools and every e2e module was run.
- **No verifier ran on the patched synthetic attempt.** `launch-verify` and `before-verifier` were not exercised with the union readings. The union only adds rows of the attempt's own cards, which `required_readings_errors` accepts when the report records them.
- **The Codex close of a selective first attempt still narrows.** With per-wave `--cards` and no attempt context, `_close_final` reads the closing wave's `--cards`: the Codex route keeps no records root to read earlier waves from. The sweep's proxy (the `attempt` name) cannot see this residual. A repair, and a first attempt without `--cards`, read the whole attempt.
- **Unresolved earlier waves fall back.** When an earlier wave has two closed runs, or none, the union holds the closing wave only, as at 16.12.52. The handover then names the unresolved wave.
- **`prepare`'s refusal order is unchanged.** For a cardless wave under a verification-fed budget, `prepare` still reports `--cards` before the missing agent line. CR-03 removes the command that led there.
- **The consumer's guide, budget and record contents were reconstructed** from the report's wave shape. The consumer repository was not read.
- The patches were not re-tested at the moved branch head `5ba7aa97`. They apply there (`git apply --check`).

## Open operator questions

1. **Routes.** No patch fits the inline bound (R9). Land all three through P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission, or through the full route?
2. **CR-02's survivor.** The patch makes the stop read the plan's `**Record-only.**` mark. The alternative is prose: the re-carding route would write `- Files: none` and keep the repair shape in `#### Context`, as all 34 committed re-cards here do. That edits a mandatory-path file and leaves committed consumer guides that name files blocked. Keep the code reading?
3. **The Codex residual.** Should a selective first attempt's Codex final close read the attempt's cards? That needs an input the route does not hold today.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `_runs_prepared_after` (`WAVE_DRIVER_RERUN`) | one refusal when an earlier wave is re-closed as final (A2) | it keeps a rerun from capturing later runs' commits, here waves 2–3's reservations, as the wave's own bytes, and it names the supersession | R1 A2; `d840eeb1` (v14 CR-02) |
| `prepare`'s exact card selection for a verification-fed pass (`repair dispatch requires explicit nonempty --cards`) | one refusal per cardless wave | it is repair dispatch's exact-selection guard. The `initial` spelling derives the cards (`_initial_target_iv_feedback`), and a cardless wave has nothing to prepare | R1 A3; `tools/round_evidence.py:2705` |
| The OP-07 no-writer-commit stop | one stop per attempt whose writers delivered nothing | recorded measured failure, about 1.5 h and $57.79; CR-01 and CR-02 narrow its reading and keep its refusal | `NoWriterCommitTests`, R5 C1b |
| `evidence_only_admission` | one attempt-context read per final close | the admitted evidence-only repair route (v136) | unchanged; `test_an_evidence_only_repair_s_final_close_runs_its_gates_with_no_writer_commit` green |
| `_attempt_collections`'s identity keys and its "exactly one run" rule | none | CR-01 reuses both, so the union never adopts another attempt's run or picks between two runs of one wave | R5 C1e; v139 |

## Additive recommendations found and dropped

- **A `--readings-cards` or `--attempt-cards` flag on `close-round` or the Codex close.** The attempt's own runs and attempt context already hold the union.
- **Letting `prepare` admit a cardless integration wave as an empty run.** The final close already is that wave's integration.
- **Forcing an evidence-only admission onto every re-card round.** The plan's own mark already says what the stop needs to know.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `4e6cbeb57c652aaca9e67187fc621143e7c608bf`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v151.md`
