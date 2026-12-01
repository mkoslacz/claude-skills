# Pragmatic Review — v157

## Review moment
- **Date:** 2026-12-01 06:54:51
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit)
- **Commit:** 864522f3c6f3fa4bad52e1767067e1f500ea1fc2 — docs: record O(2) of the lifecycle path types cycle after the IMPL-6 repair verification (OP-02 left; target subset empty)
- **Scope:** one class finding in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances"): every reader of a round's commit range admits the same orchestrator integration commits.
  - **Trigger.** The toolkit's own cycle for G-408 item 1 (guide `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md`, ledger `docs/cycle-state/review-cycle-direct-change-20261130-2344-ledger-20261201-0038.md`). After a clean verification and O(2), `launch-outcome` refused: "lifecycle gap contains non-lifecycle paths: tests/test_protected_codex_flow.py". The brief and the records under `records.noindex/c30-ptc-*` were treated as data. Every claim was reproduced before it was believed. The records were read only. No consumer repository was read.
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `_outcome_collections_with_gaps`, `_declared_gate_commits`, `_collect_between_collections`, `_collection_reached_head`, `_collection_expected_base`, `_lifecycle_overlap`, `launch_verify`, `launch_outcome`, `close`, `close_round`, `_attempt_earlier_runs`, `_close_round_step_rows`, `operator_act_commits`, `collect_operator_acts`, `_runs_prepared_after`.
    - `tools/round_evidence.py`: `generate_round`, `integration_boundary`, `parse_integration_repairs`, `gap_collection`, `capture`, `admitted_probe`, the `gap` CLI.
    - `tools/terminal_owner.py` (`launch`, the gap block); `tools/report_preflight.py` (`_skipped_card_errors`, `attempt_base_commit`); `tools/round_close.py` (`resume_machine`, the `resume` next-action text); `references/finding_guard.py` (`inline_repair_bound`).
    - Contracts: `references/implementation-report-authorship.md` (`### Single-pass wave close`, `### A product path outside the agent line`), `start-impl/SKILL.md` (wave integration), `references/runtime-execution.md` (`### Generated round inputs`), `references/protected-delivery-evidence.md`, `outcome-review/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/inline-repair.md`, `references/finding-class.md`, `references/untrusted-content.md`.
    - History: `docs/audits/pragmatic-review-report-v37.md` (CR-02), `-v89.md` (CR-01), `-v127.md` (CR-01), `-v133.md` (CR-01), `-v150.md` (format), `-v154.md` (admission parity), and the commits `b98afe38`, `c765c208` and `ae0a2387`.
  - **Where readings ran.**
    - `…/c30-next-20261116/v157/clone`: the brief's shared clone, detached at the reviewed commit. It was patched in its working tree, and the targeted modules, lint and the patched e2e cells ran there. This report's staged gate also ran there, with the report staged alone: the dispatcher refuses unstaged work, so the patch was set aside in a clone-local stash for the gate and restored afterwards (R11).
    - `…/v157/base`: a second clean shared clone at the reviewed commit. It holds the base readings, with the new e2e module copied in untracked for R4. It is also the clean `--root` for the real-record `launch-outcome` runs (R2).
    - `…/v157/ctl`: a third clean clone with `fix-CR-01.patch` applied. It holds the apply check and the revert controls (R5).
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d` under the system per-user temp directory. Git was 2.54.0 (Apple Git-157), Python 3.14.10.
    - `claude` and `codex` shims that log and exit 97 were first on `PATH`. Their log stayed empty, so no real `claude` or `codex` was started. The readings are in `test.log` (R1–R11).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.56

## Summary

**The refusal is a toolkit defect, and the integration commit was lawful.** Two gap derivers judge the same range by different rules:
- `launch-verify`'s between-collection gap admits every commit between two collections wholesale, with or without a declaration.
- The gap that `launch-outcome` and the terminal owner derive admits a product commit only when it is `landed`, a kept act's declared gate commit, or carries an `Inline-repair:` trailer.

The cycle's commit `903cf12b` was adopted at the final close by `--integration-path`/`--integration-repair`, and it satisfies the first rule and none of the second. So the cycle verified clean and then could not launch its closing outcome. This is reproduced on the real records (R1, R2) and on a synthetic `DeliveryFlowFixture` chain in both layouts (R4).

- **CR-01 (⚠️ med.): one gap rule, two copies.**
  - **The fix.** Both derivers call one predicate, `_gap_commits_admitted`. It adds the adoption the close already records: a gap commit is admitted when, for every non-lifecycle path of its own diff, a supplied collection whose base descends from it carries a declared `integration_repair` row whose reason names the commit by at least 7 hex digits.
  - **What it reads.** The binding comes from the collection bytes and the commit's own diff, and nothing else. No state store is added.
  - **Instances: 2.** Both derivers are in `tools/wave_driver.py`. The terminal owner reaches the second.
- **Patched, the coordinator's unchanged six collections launch the outcome** (R2 `Apatched`, exit 0). The synthetic chain reaches `terminal` in both layouts (R4). The 71 targeted modules are green (R7).
- **There is also a route that needs no toolkit change.** Adding `launch-verify`'s own `integration-collections/collection-between-collections-3.json` passes at the reviewed commit (R2 `C`, exit 0). See question (d).

**Lens note.** The patch is a subtraction of a second rule. `append_gap`'s 92-line admission block becomes a call to the shared predicate. `launch-verify`'s wholesale gap gains the same predicate instead of its own silent rule. That rule is what let the cycle spend a verification on a range its outcome would refuse.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | **The two derivers of a gap between a round's collections judge the same commits by different rules.**<br>• `tools/wave_driver.py:4457` `_collect_between_collections` (`launch-verify`'s merge step, line 7174). For every gap after the first collection it calls `round_evidence.gap_collection` (line 4522). That records every changed path as declared, with the reason "captured by the integration gap collection". So an orchestrator commit between waves is admitted whether or not anything adopted it.<br>• `tools/wave_driver.py:7674` `_outcome_collections_with_gaps` → `append_gap` (refusal at line 7835). It admits a product commit only when it is `landed`, a declared gate commit or inline-trailered. So an integration commit that the final close adopted with `--integration-path`/`--integration-repair` is refused. `tools/terminal_owner.py:1872` reaches the same function.<br>Class: every reader that derives a gap between a round's collections admits a product commit by one rule, so `launch-verify` never admits a range its closing outcome and terminal refuse; sweep: `python3 -c "import ast;f=lambda n:{getattr(c.func,'attr',getattr(c.func,'id',None)) for c in ast.walk(n) if isinstance(c,ast.Call)};[print(f'{p}:{n.lineno}') for p in ('tools/wave_driver.py','tools/terminal_owner.py','tools/round_close.py') for n in ast.parse(open(p).read()).body if isinstance(n,ast.FunctionDef) and 'gap_collection' in f(n) and '_gap_commits_admitted' not in f(n)]"`; instances: 2 | **Paid now by this cycle, and by every cycle whose orchestrator commits a repair between waves.** The cycle is verified clean with O(2) committed, and its closing outcome refuses (R1 A, R2 A).<br>The route is ordinary: `start-impl` has the orchestrator "close it again after your own integration commit", and `references/runtime-execution.md` puts a re-measurement defect into "a second integration-writer commit".<br>**Workaround:** pass `launch-verify`'s between-collection gap collection to `launch-outcome` (R2 C). No contract names that input, so this is why the finding is `⚠️ med.`.<br>**Size:** `fix-CR-01.patch` numstat: `189 92 tools/wave_driver.py`, `7 0 references/implementation-report-authorship.md`, `116 0 tests/test_wave_driver_2.py`, `267 0 tests/test_integration_gap_e2e.py` | **Nothing a reader relies on.** What still holds:<br>• A lifecycle-only range is unchanged.<br>• `landed`, declared-gate and inline-trailer admissions keep their checks, moved verbatim.<br>• A range with no product commit still refuses.<br>• The leading gap (index 0) is unchanged.<br>**One behaviour moves earlier.** `launch-verify` now refuses an unadopted product commit between collections ("change non-lifecycle paths no admission covers: …"). Before, `launch-outcome` refused the same commit only after the verification had been paid for.<br>All 71 targeted modules, the 25 e2e matrix modules among them, are green (R7). Real records: `launch-verify`'s deriver still admits the cycle's round 1 (R3). | **For the outcome gap's strictness:** v37 CR-02, "The refusal keeps an unreviewed code commit from entering an outcome's lifecycle-only gap". It is kept: an adopted commit was declared at the close, measured by its full gate, and merged into the verifier's admission.<br>**For the two derivers:** `b98afe38` (IMPL-10, "commits between two collections are collected through round_evidence collect --integration-only") and `c765c208` (IMPL-15, "derive the lifecycle gaps between rounds … in launch-outcome").<br>**For the admissions moved:** v89 CR-01 (`landed`), v133 CR-01 (declared gate commit), v37 CR-02 (inline trailer). v127 CR-01 made the terminal reuse `_outcome_collections_with_gaps`.<br>**Against one rule: none found.** Searched `git log -S"_collect_between_collections"`, `-S"lifecycle gap contains non-lifecycle"`, `-S"collect_operator_acts"` and `CLAUDE.md`. | **Subtract the second gap rule.**<br>• `append_gap`'s admission block becomes `_gap_commits_admitted(root, start, end, collections, error_prefix=…)`. It keeps the lifecycle, `landed`, declared-gate and inline checks verbatim and adds `_adopted_gap_commits`.<br>• `_collect_between_collections` calls the same predicate for each gap after the first. It adopts from the given collections plus `launch-verify`'s own `collect-final.json` (new `adopting` argument, passed at line 7174 as `adopting=(paths["collect-final"],)`).<br>• `references/implementation-report-authorship.md` gains one paragraph, under `### A product path outside the agent line`, stating the rule and that the REASON names the commit.<br>**Pins:**<br>• `LegacyIntegrationGapTests` and `NewIntegrationGapTests` in the new `tests/test_integration_gap_e2e.py`. They run the full chain to `terminal`, with in-process negative controls for both derivers.<br>• `test_launch_outcome_derives_a_gap_over_an_adopted_integration_commit` in `tests/test_wave_driver_2.py`.<br>**Revert controls (R5):**<br>• C1, no adoption: both derivers refuse the real round 1.<br>• C2, no `launch-verify` call: the sweep prints `tools/wave_driver.py:4457` and the verify-side subtests fail.<br>• C3, a reason need not name the commit: the `unnamed` subtest fails.<br>**Inline fit: no** (R9: "it changes more than one file plus one added-only test file"; the code file alone: "it changes tools/wave_driver.py by more than 3 added or removed lines"). Route: P1 (`--commit-index --targeted-gate`) under G-64, or the full route. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v157.md#CR-01` | top-level functions that derive a gap collection between a round's collections without the shared gap predicate | `python3 -c "import ast;f=lambda n:{getattr(c.func,'attr',getattr(c.func,'id',None)) for c in ast.walk(n) if isinstance(c,ast.Call)};[print(f'{p}:{n.lineno}') for p in ('tools/wave_driver.py','tools/terminal_owner.py','tools/round_close.py') for n in ast.parse(open(p).read()).body if isinstance(n,ast.FunctionDef) and 'gap_collection' in f(n) and '_gap_commits_admitted' not in f(n)]"`, run from the repository root; proxy: an AST census of call names, which matches a module-level function whose body, nested functions included, calls `gap_collection` and never calls `_gap_commits_admitted`; negative control: the patched tree with `launch-verify`'s `_gap_commits_admitted` call renamed (R5 C2) → `tools/wave_driver.py:4457` | 2 instances: `tools/wave_driver.py:4457`, `tools/wave_driver.py:7674`; target: 0 |

## Questions answered

1. **(a) Reproduction, both layouts** (`test.log` R4; `python3 -m unittest tests.test_integration_gap_e2e.<Class>`, one process and a fresh `TMPDIR` each).
   - **The chain** (`DeliveryFlowFixture`, `TWO_CARD_PACKAGE`; wave 1 `src/a.py`, wave 2 `src/b.py`):
     1. `prepare` and close wave 1.
     2. The orchestrator commits `src/between.py` through the P1 route (`lifecycle_gate_dispatch.py --commit-index --targeted-gate`).
     3. `prepare` wave 2 on top of it, then writer commits.
     4. A first `close-round 2 --final` whose gate exits 1 (status `failed`).
     5. A second P1 commit, `src/after.py`.
     6. A second final close with `--integration-path`/`--integration-repair` for both paths, each reason naming its commit.
     7. Report, `launch-verify` with the same flags, verification, `observe`, `resume`, `launch-outcome`, the closing outcome and `terminal`.
   - **Every admission point before the outcome accepts the commit, at the reviewed commit, in both layouts:**
     - the P1 commit exits 0;
     - `prepare` exits 0;
     - the second final close exits 0, and its `collect.json` carries `integration_declaration ["src/after.py", "src/between.py"]`;
     - the implementation report publishes;
     - `launch-verify` exits 0, its merge step deriving an integration-only gap collection over the range between the two waves;
     - the verification publishes, `observe` exits 0, and `resume` reads `verify clean`.
   - **The exact refusal**, identical in both layouts (Legacy 34.4 s, New 34.5 s):

     ```text
     AssertionError: integration_gap/launch-outcome: expected exit 0, got 2; wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: src/between.py
     ```

   - The commit after the failed final close (`src/after.py`) is inside wave 2's own integration capture, so every reader admits it. Only the commit between waves is refused, as in the real cycle (`2e9cf089` passes, `903cf12b` refuses).
   - **On the real records** (R1, R2, read-only). At the reviewed commit, the real `launch-outcome` CLI with the coordinator's six collections exits 2:

     ```text
     wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: tests/test_protected_codex_flow.py
     ```

     With round 2's collections only, it fails at `admitted-state`: "round evidence blocked: missing card receipts: IMPL-1".
   - **Patched:** both cells pass in 53.6 s and 54.0 s, through `launch-outcome`, `outcome-publication`, `observe`, `resume` and two `terminal` steps (R4).

2. **(b) The owning contracts. The commit is lawful.**
   - **Lawful by:**
     - `start-impl/SKILL.md`: "Close the wave, and close it again after your own integration commit".
     - `references/runtime-execution.md` (`### Generated round inputs`): "Any defect found by the orchestrator's re-measurement belongs to a second integration-writer commit with the round reports and is never folded into the writer commit".
     - `references/implementation-report-authorship.md` (`### Single-pass wave close`): "`close-round --collection <earlier-wave-collect.json>` also records each first-parent operator commit after the latest earlier integration head as `orchestrator:operator-act-<commit>`".
     - The same file (`### A product path outside the agent line`): a path outside the agent line "takes an `--integration-repair` adoption … The `collect`, `close` or `close-round` that collects that writer refuses its bytes until each such path is passed as `--integration-path P --integration-repair P=REASON`".
     - `outcome-review/SKILL.md` asks only that "The integration capture is taken after every orchestrator commit the delegation it feeds will run above".
     - Neither `references/protected-delivery-evidence.md` nor `references/prototype-delivery-phase-machine.md` says anything about inter-wave commits.
   - **Which artifact admits it to the outcome's gap:**
     - **At the reviewed commit, none of the six collections the coordinator passed.** Two lawful artifacts that would have covered it were never made:
       1. Wave 2 closed again after `903cf12b`. It is now refused: `_runs_prepared_after` names `c30-ptc-w3`.
       2. `operator-acts.json`. The final close discovers its earlier collections through `_attempt_collections` (`close_round`'s operator-acts step runs only `if has_collections`, line 5478, which is `bool(inputs.collections)`, line 5598), so it never captured `903cf12b`.
     - **One artifact exists and covers it:** `launch-verify`'s `integration-collections/collection-between-collections-3.json`. The round-1 verification's `merged-collection.json` admitted its writer `orchestrator:launch-verify-gap-3`.
     - **After the fix:** the adoption that the final close and `launch-verify` both recorded. Wave 3's `collect.json` and `collect-final.json` carry `integration_declaration` and an `integration_repair` row for `tests/test_protected_codex_flow.py` whose reason ends "(orchestrator integration commit 903cf12b)".
   - **Which point should refuse earlier:** `launch-verify`, for a commit nothing adopted. Its wholesale gap was the second rule. With the patch it refuses before the verifier is paid for (R3 C-reason, C-path).

3. **(c) The readers of a round's commit range** (R1, R3, R6).

   | Reader | What it reads | `903cf12b` at base | In class |
   |---|---|---|---|
   | `close-round` / `close` (`wave_driver.py:3507`) | its own wave, `newest_base..integration head`; `--integration-path` widens the integration writer's boundary and is recorded, never checked against a commit | not read (outside wave 3's range); the declaration is recorded | no: it derives no gap |
   | `close-round` operator-acts (`wave_driver.py:5732`) | each first-parent commit between the earlier collections' reach and the wave base, captured wholesale as a collection | not run: the earlier collections were discovered, not passed | no: it produces a collection, which every reader admits as one (operator question 1) |
   | `launch-verify` between-collection gap (`wave_driver.py:4457`) | `reach..next base` for each collection after the first | **admitted** wholesale (`collection-between-collections-3.json`) | **yes, instance 1** |
   | `launch-verify` integration base and writer union (`_collection_reached_head`, `admitted_probe`) | receipts, and the union against HEAD | admitted through the gap collection | no: consumes whatever collections it is given |
   | `launch-verify` leading gap (index 0) and `report_preflight._skipped_card_errors` | the attempt base up to the first collection, only for receiptless cards | not reached | no: a different range |
   | `launch-outcome` gaps (`wave_driver.py:7674`) | every range between and after the given collections | **refused** | **yes, instance 2** |
   | terminal owner (`terminal_owner.py:1872`) | the same function, on a refused probe | refused (same code) | reached through instance 2 |
   | `resume` (`round_close.resume_machine`) | lifecycle Markdown and the ledger only; no collection, no commit range | not read | no |
   | `round_evidence.py gap` CLI | a hand range the operator names | admits what it is given | no: an explicit hand route (v127) |

   - **Count: 2**, as the sweep prints at base (R6). Patched: 0.
   - **Smallest fix:** `fix-CR-01.patch`. Both derivers decide a product commit through `_gap_commits_admitted`. The adoption binds by commit (a reason word that prefixes it, from a collection whose base descends from it) and by paths (the commit's own `^1` diff, non-lifecycle paths only).
   - **Generated declarations adopt nothing.** The declarations that `gap_collection` and `collect_operator_acts` generate carry fixed reasons that name no commit.
   - **Regression tests in both layouts:** the two e2e cells, plus the in-process test with `unnamed` and `undeclared` controls.

4. **(d) The lawful route from the cycle's unchanged committed state.**
   - **With no toolkit change** (R2 `C`, exit 0, every step `ok` through `dispatch-calls`): add `launch-verify`'s own gap collection ahead of wave 3's collection. It is the exact file the verification's admission merged. In the coordinator's command (`scripts/outcome-launch-c30.sh`, case `ptc`), the collections become:

     ```text
     --collection $N/c30-ptc-w1/collect.json
     --collection $N/c30-ptc-w2/collect.json
     --collection $N/c30-ptc-w3/launch-verify/integration-collections/collection-between-collections-3.json
     --collection $N/c30-ptc-w3/collect.json
     --collection $N/c30-ptc-w3/launch-verify/collect-final.json
     --collection $N/c30-ptc-r2-w2/collect.json
     --collection $N/c30-ptc-r2-w2/launch-verify/collect-final.json
     ```

     - Here `N=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`, and the gap file's SHA-256 is `8051c6a93d6a5179a8fb71cb84a91a8185ae50244acf0ac34ac0634d9e8b2ada`.
     - Everything else in that command stays as it is: `--root`, `--source`, `--verification` (the 0602 report), `--guide`, `--head 864522f3…`, `--ledger`, `--model opus --effort high`, a fresh `--run-nonce`, `--target` and `--out`.
     - This route is admitted by the code at the reviewed commit, but no contract names it: the refusal text and `resume`'s next action name only "each close-round collect.json … and the launch-verify collect-final.json".
   - **After the fix:** the coordinator's unchanged six collections launch the outcome (R2 `Apatched`, exit 0, with `--root` a clean clone at `864522f3` and the patched toolkit). This is the route the contract text names.

## Readings

- **Base:**
  - R1: the real records through `_outcome_collections_with_gaps`, cases A–D.
  - R2: the real `launch-outcome` CLI, A/B/C at base and A patched.
  - R3: both derivers on the real round-1 ranges with doctored adoptions, at base and patched.
  - R4: the e2e cells, base and patched.
  - R6: the sweep.
- **Patched:**
  - R5: revert controls C1–C3.
  - R7: targeted modules.
  - R8: lint.
  - R9: the inline bound.
  - R10: the apply check.
  - R11: this report's staged gate.
- **Targeted tests** on the patched clone (R7), one process and a fresh `TMPDIR` each. They cover every module that imports `wave_driver` or `terminal_owner` or names `implementation-report-authorship`, plus the e2e matrix and the lint censuses. All exit 0, among them:
  - `tests.test_wave_driver` 181, `tests.test_wave_driver_2` 117, `tests.test_wave_driver_routes` 19, `tests.test_launch_outcome_routes` 18, `tests.test_global_gate_resumption` 18;
  - `tests.test_terminal_owner` 47, `_2` 11, `_3` 47, `tests.test_round_evidence` 234, `tests.test_lifecycle_gate_dispatch` 125;
  - `tests.test_runtime_execution_contract` 317 (`skipped=2`), `tests.test_lightweight_contract` 130 (including the prose-assertion sweep), `tests.test_git_spawn_census` 42;
  - the 25 e2e modules, each alone, and `tests.test_integration_gap_e2e` 2.
- **Lint** on the patched clone: `ruff format --check .`, `ruff check .` and `python3 -m mypy` (R8).

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. `tests.test_terminal_bootstrap_sandbox` was not run: it starts the real `claude` CLI.
- **`close-round --final` still reads no between-wave range when it discovers its earlier collections.** Its operator-acts step runs only with an explicit `--collection`. The patch moves the refusal of an unadopted commit to `launch-verify`, which is after the final close's gate and the report. Making the final close apply the same predicate would cost a guard analysis per final close (operator question 1).
- **A later round's collection can adopt an earlier gap commit**, but only by naming that exact commit in its reason. The rule asks for a collection whose base descends from the commit, not for the next one. The real cycle's adoption sits in the next collection.
- **The real cycle was not re-launched.** R2's patched run used the patched toolkit against a clean clone at `864522f3` and wrote only to a temporary `--out`. No protected owner was started.
- The consumer repositories were not read.

## Open operator questions

1. **The final close's operator acts.** Should `close-round --final` also capture or check the attempt's between-wave commits when it discovers its earlier collections itself? Today that happens only with an explicit `--collection`.
2. **Route.** `fix-CR-01.patch` does not fit the inline bound (R9). Should it land through P1 under G-64, or through the full route?
3. **This cycle.** Launch its closing outcome now through the no-change route in (d), or wait for the fix and use the unchanged six collections?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| the outcome gap's refusal of an unadopted product commit | about 25 lines of checks | v37 CR-02: it "keeps an unreviewed code commit from entering an outcome's lifecycle-only gap"; the patch keeps it and only adds the adoption the close recorded | R3 C-reason, C-path |
| `collect_operator_acts` capturing every inter-wave commit wholesale | one collection per final close with `--collection` | a documented operator act (`implementation-report-authorship.md`); its collection is a collection to every reader, so it does not split the gap rule | `test_operator_acts_start_after_writer_only_collection` |
| `round_evidence.py gap` | a hand CLI | the explicit hand route v127 names; an operator act, not a derived gap | v127 CR-01 |
| the leading gap (index 0) in `launch-verify` | one branch | it serves receiptless cards from the attempt base and filters lifecycle paths; a different range | `test_launch_verify_fills_a_leading_product_gap_before_preflight` |

## Additive recommendations found and dropped

- **A new `integration_commit` field in the collection schema.** The REASON already names the commit, and a new key would add a second record of the same fact.
- **Teaching `resume` to read collections.** `resume` reads no commit range, and the phase oracle does not need one.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `864522f3c6f3fa4bad52e1767067e1f500ea1fc2`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v157.md`
