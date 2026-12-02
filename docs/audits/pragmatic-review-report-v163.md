# Pragmatic Review — v163

## Review moment
- **Date:** 2026-12-02 13:03:07
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit, `main`'s release)
- **Commit:** b10d60b643753bad97c2a3968a500702484b81a9 — release: 16.12.62 — one predicate per repair-round object, and an operator grant continues a spent repair attempt (hotfix)
- **Scope:** one class finding in the 16.12.48 class form (`references/finding-class.md`): the points that decide whether two waves belong to one repair attempt compare its attempt context by path, while every reader of the context reads its content.
  - **Trigger.** A consumer report from abdiag, toolkit 16.12.62, 2026-12-02, package `review-cycle-direct-change-20261201-2140`. One repair attempt ran wave 1 with `--attempt-context rp.json` and wave 3 with `--attempt-context rp3.json`, a fresh `repair-preflight` result at the later head, byte-identical to the first. `prepare` admitted both and `close-round 3 --final` passed. `round_close.py report-kit` then refused: "run directories name different attempt contexts: …/rp.json, …/rp3.json". The repair budget is spent ("exceeds 2/2"), so wave 3 cannot be prepared again with `rp.json`. The intake was treated as data, and every claim was reproduced before it was believed. No consumer repository was read.
  - **Toolkit text read:**
    - Every reader of `attempt_context` under `tools/` and `references/` (`grep -rn -e attempt_context -e attempt-context --include='*.py' tools references`):
      - `tools/report_kit.py` `generate`;
      - `tools/wave_driver.py` `prepare`, `collect_flags`, `evidence_only_admission`, the earlier-run matching in `_attempt_collections` and `_attempt_earlier_runs`, `close_round` (final readings, handover) and `launch_verify`;
      - `tools/round_evidence.py` `effect_first_pass_admission`, `repair_dispatch_context`, `declare` and the `collect` and `plan-admission` commands;
      - `tools/codex_wave.py` launch and final close;
      - `tools/launch_preconditions.py` (the declare relaunch).
    - `tools/round_close.py` and `tools/report_preflight.py` hold no attempt-context reader; publication and preflight never read it.
    - Contracts: `references/measurement-corrections.md` `## One attempt context, bounded worker selections`, `start-impl/SKILL.md`, `references/finding-class.md`, `references/untrusted-content.md`, `pragmatic-review/SKILL.md`.
    - History: `f7290695` (IMPL-9, the report-kit refusal), `e88e1113` and `89bf9f51` (the final close's attempt matching), `docs/audits/pragmatic-review-report-v162.md` (format).
  - **Where readings ran.**
    - `…/c30-next-20261116/v163/clone`: the brief's clone. The reproduction (R1) ran there before any tool was touched, and `fix-CR-01.patch` was written there.
    - `…/v163/ctl`: a fresh clone at the reviewed commit with the patch applied from its file. The cells, the targeted modules, the census and lint ran there (R3, R5).
    - `…/v163/rc` holds the reviewed commit plus only the patch's tests (R4), and the question-3 probe (R6). `…/v163/sc` holds the sweep control (R2). `…/v163/gclone` is the clean clone of the staged gate (R7).
    - Each run used `run-modules.sh`: `env.sh` sourced, `TMUX` and `TMUX_PANE` unset, a private `PLUMBRULE_HOST_GATE_LOCK`, logging `claude`/`codex`/`tmux` shims first on `PATH` and a fresh `TMPDIR`. Git 2.54.0 (Apple Git-157), Python 3.14.10.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.62

## Summary

**One object, two predicates.** An attempt context is a `repair-preflight` result. Every reader of it parses the file and reads its content: `repair_dispatch_context`, `evidence_only_admission`, `final_readings`, `launch-verify`, `codex_wave` and report-kit's card selection. `references/measurement-corrections.md` calls it "an ephemeral command input" that every entry point re-derives. Three points instead decide whether two waves share one attempt by comparing the context's resolved **path**:
- `tools/report_kit.py` refuses run directories naming two paths;
- `tools/wave_driver.py` `_attempt_collections` and `_attempt_earlier_runs` silently drop an earlier wave whose launch input names another path.

So the consumer's final close passed while reading only wave 3. Its handover then asked for the earlier wave's `collect.json` by hand, and report-kit refused the same attempt outright.

- **CR-01 (❌ crit.): one predicate, the context's canonical-JSON SHA-256, at all three points.** Two paths with one result are one context. A context with other content still refuses, now naming each path with its digest and the lawful fix. Instances: 3.
- **What stays refused** is in `## Priced and kept`. It includes report-kit's refusal of two contexts and every content check `repair_dispatch_context` makes.

**Lens note.** CR-01 subtracts the second predicate: path identity, which no reader of the context ever used. The patch adds one 17-line function, `round_evidence.attempt_context_digest`, and one 20-line predicate, `wave_driver.same_attempt`, which replaces the two `keys` tuples. It adds no state, no flag and no registry.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | First found by: consumer — abdiag<br>**Three points decide whether two waves share one repair attempt by the attempt context's resolved path. Every reader of the context reads its content.**<br>• `tools/report_kit.py:300` `generate` adds each resolved path to a set and refuses more than one: "run directories name different attempt contexts".<br>• `tools/wave_driver.py:5084` `_attempt_collections` matches earlier runs on `("guide", "verification", "measurement_repairs", "attempt_context")` by string equality.<br>• `tools/wave_driver.py:5158` `_attempt_earlier_runs` matches them the same way.<br>The last two drop an earlier wave silently, so the final close reads less of the attempt than it ran.<br>Class: every point that decides whether two launch inputs name one attempt context reads the context's content, one digest, never its path; sweep: `python3 -c "import ast,pathlib as P;g=lambda x:isinstance(x,ast.Call) and getattr(x.func,'attr','')=='get';d=lambda f:any(isinstance(c,ast.Call) and getattr(c.func,'id',getattr(c.func,'attr',''))=='attempt_context_digest' for c in ast.walk(f));k=lambda f:any(isinstance(t,ast.Tuple) and any(isinstance(e,ast.Constant) and e.value=='attempt_context' for e in t.elts) for t in ast.walk(f));[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py')) for f in ast.parse(p.read_text()).body if isinstance(f,ast.FunctionDef) and not d(f) for n in ast.walk(f) if (isinstance(n,ast.Compare) and isinstance(n.ops[0],(ast.Eq,ast.NotEq)) and g(n.left) and g(n.comparators[0]) and k(f)) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='add' and n.args and isinstance(n.args[0],ast.Call) and getattr(n.args[0].func,'id','')=='_input_path')]"`; instances: 3 | The consumer's attempt is stuck at report-kit with its budget spent; no implementation report, verification or outcome can follow. Its 16.12.62 final close read wave 3 only: its handover carried no wave-1 `collect.json`, and its card set for the readings omitted wave 1's cards (R1, R6). | Nothing. Each reader keeps its own content checks: `repair_dispatch_context` re-derives the context at the head and refuses one stale or altered, at `prepare`, `collect`, `plan-admission`, `declare` and `launch-verify`. Report-kit keeps refusing two contexts, so one report never mixes two admissions. | **For one context, by content: yes.** `f7290695` (IMPL-9) added the report-kit refusal: "refuse run directories that name different contexts". `references/measurement-corrections.md` `## One attempt context, bounded worker selections`: "Retain the successful `repair-preflight` JSON as an ephemeral command input … Each entry point re-runs the exact ledger/head preflight before dispatch … A missing repair `--cards`, altered/stale context, stale head or BOUND refuses."<br>**For path identity: none.** Searched `git log -S` on the refusal string and on the `keys` tuple (`e88e1113`, `89bf9f51`), CLAUDE.md, the contracts above and v139, v151 and v162. No record says a fresh result at another path is another attempt. | **Read one predicate, `round_evidence.attempt_context_digest`, at all three points.** It is the SHA-256 of the context's canonical JSON. `repair-preflight` prints exactly that form, so for its output the digest equals the file's SHA-256.<br>• (1) report-kit groups contexts by digest. More than one digest refuses: "report-kit: run directories name attempt contexts with different content; prepare every wave of one attempt from one repair-preflight result: {path} (sha256 {digest}), …". An unreadable context refuses by name, as it already did one step later.<br>• (2, 3) `wave_driver.same_attempt` replaces both `keys` tuples. It compares guide, verification and supplement by value and the context by digest, or by path when the context is unreadable.<br>**Not widened:** two contexts naming different `attempted_cards` differ in content and still refuse, as does any other content difference (R3).<br>**Pins:** `tests/test_attempt_context_identity_e2e.py`, Legacy and New: the consumer's two-path attempt reaches report-kit and `launch-verify`, and a context with other content refuses. `tests.test_report_kit` (two paths admitted; the different-content refusal names both digests) and `tests.test_wave_driver_2.AttemptContextIdentityTests`.<br>**Controls:** every pin fails without the fix (R4); the sweep prints the reverted file's two points (R2). |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v163.md#CR-01` | attempt-matching points that compare the attempt context by path | `python3 -c "import ast,pathlib as P;g=lambda x:isinstance(x,ast.Call) and getattr(x.func,'attr','')=='get';d=lambda f:any(isinstance(c,ast.Call) and getattr(c.func,'id',getattr(c.func,'attr',''))=='attempt_context_digest' for c in ast.walk(f));k=lambda f:any(isinstance(t,ast.Tuple) and any(isinstance(e,ast.Constant) and e.value=='attempt_context' for e in t.elts) for t in ast.walk(f));[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py')) for f in ast.parse(p.read_text()).body if isinstance(f,ast.FunctionDef) and not d(f) for n in ast.walk(f) if (isinstance(n,ast.Compare) and isinstance(n.ops[0],(ast.Eq,ast.NotEq)) and g(n.left) and g(n.comparators[0]) and k(f)) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='add' and n.args and isinstance(n.args[0],ast.Call) and getattr(n.args[0].func,'id','')=='_input_path')]"`, run from the repository root; proxy: an AST census of module-level functions under `tools/` that do not call `attempt_context_digest` and either compare two `.get(...)` values beside a key tuple naming `attempt_context` or add an `_input_path(...)` result to a collection; it reads the comparison's shape, never what it admits; negative control: the patched tree with `tools/wave_driver.py` restored to the reviewed commit (R2) → `tools/wave_driver.py:5084`, `tools/wave_driver.py:5158` | 3 instances: `tools/report_kit.py:300`, `tools/wave_driver.py:5084`, `tools/wave_driver.py:5158`; target: 0 |

## Questions answered

1. **What identifies an attempt context: its content.**
   - Every reader parses the file. `repair_dispatch_context` reads `inputs`, `attempted_cards` and `launch_admitted`, and re-derives the result at the head; `evidence_only_admission` reads `launch_admitted` and `inputs.evidence_only`; `final_readings` (`codex_wave`), report-kit's selection and `effect_first_pass_admission` read `attempted_cards` and `inputs.verification`.
   - The path is only carried: `prepare` writes `str(attempt_context.resolve())` into `launch-input.json`, and `collect_flags` hands it on.
   - The contract calls it "an ephemeral command input" re-derived at each entry point (`references/measurement-corrections.md`).
   - **Instances** (points that compare attempt contexts by path), as the sweep prints them at the reviewed commit (R2):

     | Point | Effect at the reviewed commit |
     |---|---|
     | `tools/report_kit.py:300` `generate` | refuses the attempt ("run directories name different attempt contexts") |
     | `tools/wave_driver.py:5084` `_attempt_collections` | silently resolves no earlier wave; the final handover asks for its `collect.json` by hand |
     | `tools/wave_driver.py:5158` `_attempt_earlier_runs` | silently drops the earlier wave from the final close's writers, cards and readings |

     **Count: 3.** Patched: 0.
   - The earliest point that refuses is report-kit. With the fix it refuses only contexts of different content, naming each path, its digest and the fix ("prepare every wave of one attempt from one repair-preflight result"). The two wave-driver points refuse nothing; they now read the same predicate, so they cannot drop a wave report-kit admits.

2. **The predicate: the SHA-256 of the context's canonical JSON** (`round_evidence.attempt_context_digest`).
   - **Why content, not path:** no reader reads the path, and a fresh result at the later head is, by the contract, the same admission re-derived.
   - **Why canonical JSON rather than raw bytes:** every reader reads the parsed value, so two files with one parsed value cannot lead any reader to different decisions. `repair-preflight` prints `canonical_json(result)` with no trailing text, so for the files it writes the digest equals `shasum -a 256` of the file. The consumer's `abb76bff…b45170` therefore reads unchanged. A re-indented copy (`jq .`, a `tee` newline) is the same context, because nothing reads its whitespace.
   - **Not widened:** any content difference, `attempted_cards` included, is a different digest and refuses (R3).

3. **No lawful route at 16.12.62 without a toolkit change** (R6, the probe on the reviewed commit with the consumer's two-path state):
   - **Re-preparing wave 3 from `rp.json`** is refused at the spent cap ("exceeds 2/2"), as the consumer reports.
   - **report-kit with only the later wave's `--run-dir`** exits 0, but its brief lists only `…#IMPL-2`, the card that wave launched: the launched-card filter drops the earlier wave's card (the consumer's IMPL-1). Its report would not cover the attempt.
   - **Rewriting `launch-input.json` to name `rp.json`** edits a run record the driver wrote. That is falsified evidence, not a route.
   - **Replacing `rp3.json` with a symlink to `rp.json`** passes report-kit (exit 0), because `_input_path` resolves the link. It is the path predicate's own blind spot, not a sanctioned route. It also leaves the final close as it ran: that close's readings list only `…#IMPL-2`, and its handover says it "carries no collect.json of earlier wave 1".
   - So the consumer holds at `9169e9f` until the fix ships.

4. **The consumer's command sequence after the fix**, from `9169e9f`, on the release carrying it (R6, R3). `<T>` is the toolkit, `<R>` the records root, `$S/r162` the consumer's scratch directory.
   1. **Re-run the final close** of the same run: `python3 <T>/tools/wave_driver.py close-round 3 wave3-repair1-20261202 --final --root <repo> --records-root <R> --toolkit <T>`, plus the gate flags the 16.12.62 close used. The 16.12.62 close read wave 3 alone (instances 2 and 3), so its readings omit wave 1's cards and its handover carries no wave-1 `collect.json`. On the fixture the patched re-run of a closed final run exits 0; its readings list both waves' cards and its handover carries wave 1's `collect.json`. It re-runs the gate once more.
   2. **report-kit as they ran it:** `python3 <T>/tools/round_close.py report-kit --root <repo> --guide <guide> --run-dir <R>/wave1-repair2-20261202 --run-dir <R>/wave3-repair1-20261202 --collection <R>/wave1-repair2-20261202/collect.json --collection <R>/wave3-repair1-20261202/collect.json …` (their remaining flags unchanged). Patched it exits 0 with both runs naming one result at two paths, and the brief lists the attempt context's cards.
   3. **Write, stage and commit the implementation report** through the dispatcher, as the kit's brief says. Publication and `round_close.py preflight` read no attempt context.
   4. **`launch-verify`** exactly as the re-run handover prints it. It carries `--attempt-context $S/r162/rp3.json` (the final run's), both `collect.json`, and `--verification <head>`. `launch-verify` reads the context by content through `repair_dispatch_context`, so `rp.json` and `rp3.json` are interchangeable; on the fixture it returns `ok`.
   5. **Verification, observe and resume** read no attempt context.

## Readings

- **Reproduction** (`…/v163/clone`, before any tool was touched):
  - R1: `tests.test_attempt_context_identity_e2e.LegacyAttemptContextIdentityTests` at the reviewed commit fails at report-kit with the consumer's message, naming `…-rp1.json` and `…-rp2.json`.
- **Sweep:**
  - R2: the class sweep at the reviewed commit (`rc`, its tools unchanged) prints the three instances; at the patched tree (`ctl`) it prints nothing; with `tools/wave_driver.py` restored (`sc`) it prints `tools/wave_driver.py:5084` and `tools/wave_driver.py:5158`.
- **Patched** (`…/v163/ctl`, the patch applied from its file):
  - R3: the pins, one process each.
    - `tests.test_attempt_context_identity_e2e`: `Ran 2 tests`, `OK` (Legacy and New also alone: 1 test, `OK` each). The cell asserts that the two `repair-preflight` results are byte-identical at two paths, that the final close hands wave 1's `collect.json` on, that report-kit's brief lists `#IMPL-1` and `#IMPL-2`, that `launch-verify` returns `ok` with `--attempt-context` naming the later path, and that a context with other content refuses with both paths and digests. The digest it expects for the `repair-preflight` file is `hashlib.sha256` of the file's bytes, so the canonical form equals the bytes there.
    - `tests.test_report_kit`: `Ran 15 tests`, `OK`. `tests.test_wave_driver_2.AttemptContextIdentityTests`: `Ran 1 test`, `OK`.
  - R5: the targeted modules, the census and lint, one process each.
    - Regression: `tests.test_wave_driver_2` `Ran 118 tests`, `OK`; `tests.test_in_artifact_reader_e2e` (an attempt context through prepare, close and verify) `Ran 2 tests`, `OK`; `tests.test_admission_parity_e2e` `Ran 2 tests`, `OK`; `tests.test_round_evidence` `Ran 234 tests`, `OK`.
    - Census: `tests.test_artifact_layout` `Ran 20 tests`, `OK`; `tests.test_layout_census` `Ran 7 tests`, `OK`; `tests.test_consumer_chain_e2e.ChainCensusTests` `Ran 12 tests`, `OK`; `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` `Ran 9 tests`, `OK`; `tests.test_lifecycle_path_census` `Ran 8 tests`, `OK`; `tests.test_lightweight_contract.ProseAssertionSubjectTests` `Ran 10 tests`, `OK`. The new module is in `tests/artifact_layout.py` `NOT_IN_LANE` as `_SEAM_BUILDS_BOTH`, and `unplaced_modules` reads `[]`.
    - Lint on the nine touched files: `ruff format --check` "9 files already formatted", `ruff check` "All checks passed!". `python3 -m mypy` (the project's `tools`/`references` scope): "Success: no issues found in 57 source files".
    - The logging `claude`/`codex`/`tmux` shims recorded no call.
- **Controls:**
  - R4: the pins at the reviewed commit (`…/v163/rc`).
    - `tests.test_attempt_context_identity_e2e`: `Ran 2 tests`, `FAILED (failures=2)`. Both fail at report-kit with the consumer's message: "report-kit: run directories name different attempt contexts: …-rp1.json, …-rp2.json".
    - `tests.test_report_kit`: `FAILED (errors=2)`. The two-path test fails with that same refusal; the updated different-content test fails on the absent `round_evidence.attempt_context_digest`, so it pins the new message, not the kept refusal.
    - `tests.test_wave_driver_2.AttemptContextIdentityTests`: `FAILED (failures=1)`, `['wave1'] != []`: the earlier wave whose context is a copy is dropped.
- **Question 3** (`…/v163/rc`, `tests/test_v163_probe_e2e.py`, untracked and not in the patch; the consumer's two-path state built at the reviewed commit, then the patched toolkit pointed at it):
  - R6, at the reviewed commit: both closes `ok`. The final close's readings are `['…#IMPL-2']`, and its handover "carries no collect.json of earlier wave 1". report-kit over both runs exits 1 with the consumer's message. Over the later run alone it exits 0 with Card IDs `…#IMPL-2` only. With `rp2.json` a symlink to `rp1.json` it exits 0.
  - R6, patched, the same state: report-kit over both runs exits 0. A re-run of `close-round 2 <final run> --final` exits 0, its readings are `['…#IMPL-1', '…#IMPL-2']`, and its handover carries wave 1's `collect.json`.
- **This report:**
  - R7: the staged dispatcher gate in a fresh clean clone at the reviewed commit, the report staged alone, no commit: exit 0. Gates `lossless`, `markdown-finding-reader`, `markdown-lightweight-reader`, `markdown-falsifiability-reader` and `markdown-report-reader` all passed; the finding guard read the report as the one changed artifact.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner.
- **The consumer's repository was not read.** Question 3 and 4 are derived on the fixture's two-wave attempt, which has the consumer's shape (two waves of one repair attempt, two byte-identical `repair-preflight` results at two paths).
- **The negative control of the end-to-end cell rewrites the later wave's `launch-input.json`** to name a context with other content. No admitted route produces two contents in one attempt (`prepare` re-derives each), so the refusal is reached by that edit; the reader is what it controls.
- **`CHAIN_MATRIX` gains no cell.** Its census pins exactly twelve layout-shape pairs that end at `terminal`, and this cell ends at `launch-verify`. The report is recorded in `NO_CHAIN_SHAPE` with its reason, as v153–v162 were.

## Open operator questions

1. **Route.** Should the patch land through P1 under G-64 as a hotfix from `main` (16.12.63), as v162 did?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| report-kit's refusal of two attempt contexts | one refused kit per mixed attempt | one implementation report covers one admission; IMPL-9 (`f7290695`) | `test_different_attempt_contexts_refuse_and_name_both_paths` (R3) |
| `repair_dispatch_context`'s re-derivation at each entry point | one `repair-preflight` replay per entry point | it is what refuses a stale or altered context, whatever its path | `references/measurement-corrections.md` |
| guide, verification and supplement compared by value in `same_attempt` | unchanged | they are repository refs, not scratch files; no consumer report shows a second spelling | R1 |
| the spent-cap refusal of a third repair dispatch | one refused `prepare` | the round bound; question 3 does not need it lifted | consumer report |

## Additive recommendations found and dropped

- **`prepare` refusing a later wave whose context differs from an earlier wave's.** It would add a cross-run check at dispatch. The context is re-derived there anyway, so a differing one is already stale or altered.
- **Recording the digest in `launch-input.json`.** It would add a second identity field beside the path. The digest is derived from the file every reader already opens.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `b10d60b643753bad97c2a3968a500702484b81a9`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v163.md`
