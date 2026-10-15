# Implementation guide — delivery close and Codex parity

**Toolkit version:** 16.2.0
**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md`
**Generated:** 2026-10-15 14:31 CEST
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz scheduled this scope with his codes D7-B (the Codex CLI parity gaps) and D10-A (seven defects the 16.3.0 round measured), and on 2026-10-15 moved it into the 16.3.0 release (`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md`, E-01). Every finding is new to a card. Three open findings of the 16.3.0 verification are carded as second sources of the card that changes their subject: `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-01` (IMPL-3, the final-close readings), `#IV-02` (IMPL-2, the close-round handover) and `#IV-03` (IMPL-1); IV-03's test was already repaired by the selective repair's commit `d85ac8a2`, so its reading prints `1` at this guide's head and IMPL-1 only keeps it. The selective repair's verification (`docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1358.md`) left the 16.3.0 guide's IMPL-5 `partial`: the real `launch-outcome` refuses a verification spanning two waves. Under Mateusz's standing rule to repair a downgrade, that gap is this round's IMPL-12 (`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-12`), which also cards the still-open `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05`; with IMPL-12 verified, OP-05 closes through this guide. Attempted cycles: 0 for every new subject; the 16.3.0 OP-05 was attempted twice (its guide's initial attempt and the selective repair), each converging further. Nothing is proposed as `rejected`, `discharged` or `landed`. Every card runs at `standard`: each is a bounded repair of, or addition to, an existing command, reader or route, and none repeats after a `failed` outcome (IMPL-12 follows two `partial` ones).

One wave of three agents is derived, not chosen: relation 1 refuses a changed module re-owned in a later wave while an earlier agent owns a test module importing it, so every changed Python module has one owner. Agent 1 owns `tools/wave_driver.py` and with it every owned test module importing it at module scope (`tests/test_wave_driver.py`, `tests/test_codex_wave.py`), so it also carries the Codex close cards on `tools/codex_wave.py`; Agent 2's tests live in `tests/test_delegated_pipeline_integrity.py`, which imports only `tools/workflow_codex.py` at module scope, and IMPL-10 keeps the `--seconds 50` text `tests/test_workflow_codex.py` pins, so no agent owns that module; Agent 3's `tests/test_protected_codex_flow.py` imports no other agent's file. `cross_owner_import_relation_defects` over this plan reports no defect. Inside Agent 1, IMPL-6 runs its readings through IMPL-3's `run_guide_reading`, IMPL-7 builds on IMPL-1's `build_protected_launch_bundle`, and IMPL-12 changes the collection both launch routes share, so the agent runs its cards in order.

Context budget: only `references/runtime-execution.md` sits on a mandatory path; IMPL-5 may grow it by at most 150 bytes, inside the 440 B the delivery family's 1.10 floor leaves. `references/implementation-report-authorship.md` (IMPL-8, IMPL-10) is on no mandatory path. The orchestrator re-records the context figures once, at the round's integration.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-01` | `wave_driver.py launch-verify` and `launch-outcome` through `build_protected_launch_bundle`; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-02` | `wave_driver.py close-round` through `close()` and `close_round_admission`; IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-03` | `wave_driver.py close-round --final`'s `readings` step through `run_guide_reading`; IMPL-3, Agent 1 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-04` | `wave_driver.py close-round --final`'s `integration-lane` step through `concurrent_test_run.integration_modules` and `run_modules`; IMPL-4, Agent 1 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-05` | `codex_wave.py close` through `close_wave`, `close_integration` and `_capture_writer`; IMPL-5, Agent 1 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-06` | `codex_wave.py close --integration --final` through `close_steps` and `close_integration`; IMPL-6, Agent 1 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-07` | `wave_driver.py launch-outcome --runtime codex` through `build_protected_launch_bundle`; IMPL-7, Agent 1 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-08` | `wave_driver.py close` through `workflow_codex.close_receipts`, `_close_agent` and `fixed_by_cards`; IMPL-8, Agent 2 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-09` | `wave_driver.py prepare` for a delegated agent through `workflow_codex.stages`; IMPL-9, Agent 2 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-10` | `wave_driver.py prepare`'s delegated launcher brief through `workflow_codex.launcher_brief` and `wait`; IMPL-10, Agent 2 | OP-10 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-11` | `tools/codex_thread.py --task-class verification` through `protected_codex.launch` and `protected_pair`; IMPL-11, Agent 3 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-12` | `wave_driver.py launch-outcome`'s `collect` step through `round_evidence.py collect` and `merge_collections`; IMPL-12, Agent 1 | OP-12 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-03` | `tests/test_report_content_contract.py` `ClosingReadingReuseBindingTests` through `outcome_reports()`; IMPL-1, Agent 1 | IV-03 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-02` | `wave_driver.py close-round` writing `close-round/handover.md`; IMPL-2, Agent 1 | IV-02 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-01` | `wave_driver.py close-round --final`'s `readings` step; IMPL-3, Agent 1 | IV-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05` | `wave_driver.py launch-outcome` through `outcome_launch_plan` and its `collect` step; IMPL-12, Agent 1 | OP-05 reading | Orchestrator integrator |

## Cards

### IMPL-1: One builder assembles both protected launches

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-01`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-03`
**Severity/Priority:** low
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 314.1 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`launch_verify` (`tools/wave_driver.py`, inventory near line 4895, `before_verifier` at 4912, canonical model in the selected call at 4932) and `launch_outcome` (inventory near 5392, envelope at 5403, selected call at 5448, context at 5487, dispatch at 5584 with the family alias at 5591 checked by `validate_verify_call` at 5600) each assemble a preflight inventory, a launch context and a dispatch call. Their envelopes already differ: the verify launch context carries `resolved_model` and `resolved_effort` only, the outcome one also `model` and `effort`. IV-03 is already repaired in the tree: the selective repair's commit `d85ac8a2` made `ClosingReadingReuseBindingTests` call `outcome_reports()`; its reading prints `1` at this guide's head, so this card only keeps it.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-01` — From the repository root: `python3 -c 'import sys,json;sys.path.insert(0,".");from unittest import mock;import tests.test_wave_driver as m;w=m.subject;f=getattr(w,"build_protected_launch_bundle",None);roles=[];wrap=lambda *a,**k:(roles.append(k.get("role")),f(*a,**k))[1];p=mock.patch.object(w,"build_protected_launch_bundle",wrap) if f else mock.patch.object(w,"TOOLKIT_ROOT",w.TOOLKIT_ROOT);load=lambda c,n:json.loads((c.out/(n+".json")).read_text());ok=lambda c:load(c,"inventory")["launch_calls"][0]["parameters"]["model"]==load(c,"launch-context")["protected_dispatch"]["envelope"]["resolved_model"]!="opus"==load(c,"dispatch-calls")[0]["arguments"]["model"];p.start();v=m.LaunchVerifyTests("test_launch_verify_writes_every_launch_input_and_the_dispatch_call");v.setUp();cv=v.launch_verify()[0];o=m.LaunchOutcomeTests("test_launch_outcome_inventory_passes_the_real_protected_preflight");o.setUp();co=o.launch_outcome()[0];p.stop();print("roles="+(str(sorted(roles)) if f else "absent")+";verify="+str(cv==0 and ok(v))+";outcome="+str(co==0 and ok(o)));v.doCleanups();o.doCleanups()' tools/wave_driver.py`

Value at emission: At emission head `801e313e`: `roles=absent;verify=True;outcome=True`; after this card: `roles=['outcome', 'verify'];verify=True;outcome=True`.

`docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-03` — From the repository root: `d=$(mktemp -d) && git clone -q --shared . "$d/r" && cd "$d/r" && python3 -c "import pathlib;p=pathlib.Path('tests/test_report_content_contract.py');t=p.read_text();o='for subtree in (\"docs/audits\", \"docs/plumbrule/audits\")';assert t.count(o)==1;p.write_text(t.replace(o,'for subtree in (\"docs/audits\",)'))" && python3 -c "import unittest;s=unittest.defaultTestLoader.loadTestsFromName('tests.test_report_content_contract.ClosingReadingReuseBindingTests');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(s);print(len(r.failures)+len(r.errors))"`

Value at emission: At `9c8eb111`: `0`; at this guide's head `801e313e`: `1`; after this card: `1`.

#### What to do

1. In `tools/wave_driver.py`, add `build_protected_launch_bundle(*, role, …)` that builds the preflight inventory, the launch context and the dispatch call from one specification plus role-specific fields (authority, phase, provenance, source paths, instruction, readiness for `role="verify"` only); it validates the dispatch call with `validate_verify_call` before returning, so a missing binding produces no call.
2. Make `launch_verify` and `launch_outcome` call it exactly once each, with the keyword `role="verify"` or `role="outcome"`, from their existing steps; keep each launcher's step order, artifact names, observation, collection and readiness steps, and each envelope's current fields.
3. Keep the canonical model ID in the inventory's selected call and in the envelope, and the family alias only in the dispatch call's `arguments`; keep `judgment_tier_fields`'s name and signature (IMPL-11 calls it).
4. In `tests/test_wave_driver.py`, add a test that patches `build_protected_launch_bundle` with a recording wrapper, runs both launchers through `LaunchVerifyTests` and `LaunchOutcomeTests`, and asserts the recorded roles and each launch's inventory/envelope/dispatch model fields.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `roles=['outcome', 'verify'];verify=True;outcome=True` at the round's result commit.
- [ ] IV-03's reading prints `1` at the round's result commit.
- [ ] `launch_outcome` no longer repeats `launch_verify`'s inventory, context and dispatch assembly: both call the shared builder and neither carries its own copy of that assembly.
- [ ] The new test passes at the round's result commit and fails against the code at the guide's base; `LaunchOutcomeTests.test_launch_outcome_inventory_passes_the_real_protected_preflight` still passes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Verification readiness never becomes the outcome launch's `before_verifier`.
- A failing step still stops the later steps; a missing binding produces no dispatch call.

#### Test scenarios
- **Unit:** `build_protected_launch_bundle` per role.
- **Integration:** Both launchers through their fixtures with the builder patched.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7, IMPL-12

### IMPL-2: `close-round` reports a partial delegated admission

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-02`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-02`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 314.1 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`CloseReceipts.partial_result` (`tools/workflow_codex.py` 1159) keeps admitted workstreams and refusals and `write_close_record` persists it (1192-1204). `close()` (`tools/wave_driver.py` 2742) refuses only when nothing was admitted and returns `ok` at 3235; `close-round` derives its status from failed or blocked steps (4272-4275) and writes only that status into the handover (4410-4417). `_admit_delegated_run` (3570) restores a refused workstream's prior receipt only when its worktree is gone (3588-3600) and otherwise writes the new record (3602-3604). `tests/test_wave_driver.py` near 7220 expects `close()` to say `ok` for a partial `close.json`.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-02` — From the repository root: `python3 -c 'from tools import wave_driver as w;from tools.workflow_codex import CloseReceipts;r=CloseReceipts();r.append({"workstream":"Agent 1","commits":[]});r.refusals.append({"workstream":"Agent 2","cards":["IMPL-2"],"reason":"fixture refusal"});f=getattr(w,"close_round_admission",None);x=f({"status":"ok"},r,{"partial_result":{"status":"complete"}}) if f else None;print("status="+r.partial_result["status"]+";handover=not-projected;replaced-complete=False" if f is None else "status="+x["status"]+";handover="+";".join(x["handover_refusals"])+";replaced-complete="+str(x["replaced_prior_complete"]))' tools/wave_driver.py`

Value at emission: At emission head `801e313e`: `status=partial;handover=not-projected;replaced-complete=False`; after this card: `status=partial;handover=Agent 2 (IMPL-2): fixture refusal;replaced-complete=True`.

`docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-02` — From the repository root: `python3 -c 'import sys;sys.path.insert(0,".");from pathlib import Path;import tests.test_wave_driver as m;c=m.DelegatedAndSiblingCloseTests("test_close_persists_partial_admission_and_integrates_only_accepted_receipts");c.setUp();L=c.load_launch();a=c.delegate_agent(L,"Agent 1");c.delegate_agent(L,"Agent 2");h=c.commit_in_worktree(Path(a["worktree"]),"src/a.py","accepted\n","accepted");c.save_launch("run-1",L);p=c.admissions({"run-1":c.delegated_receipts({"Agent 1":[h]},({"workstream":"Agent 2","cards":["IMPL-2"],"reason":"fixture refusal"},))});p.start();r=m.subject.close_round(root=c.root,records_root=c.records_root,run_id="run-1",wave=1,inputs=m.subject.CloseInputs(skip_declarations=tuple(n+"=fixture omits "+n for n in ("retain",)+tuple(m.subject.CLOSE_STEPS) if n!="integrate")),workflow_dir=None,toolkit=c.toolkit);p.stop();t=Path(r["handover"]).read_text();c.doCleanups();print("fixture refusal" in t)'` — proxy: the refused workstream's own reason `fixture refusal` as a substring of the handover text; negative control: the same fixture with its refusal tuple emptied, so close refuses nothing -> `False`

Value at emission: At `9c8eb111`: `False`; at this guide's head `801e313e`: `False`; after this card: `True`.

#### What to do

1. In `tools/wave_driver.py`, propagate the close step's partial admission into `close()`'s result.
2. Add a production `close_round_admission(close_result, receipts, prior_record)` returning `status` (`partial` while refusals remain, `refused` when nothing was admitted), `handover_refusals` (one `<workstream> (<cards>): <reason>` line per refused workstream, cards comma-joined) and `replaced_prior_complete` (true when a complete prior admission record is replaced; false for a reclaimed worktree's restored receipt).
3. Make `close-round` take its status from that summary and render every refusal line, and the replacement marker, in `close-round/handover.md`; a partial close never hands off as a closed wave.
4. Update the `status: ok` expectation near `tests/test_wave_driver.py` 7220 and add tests for a mixed admission's result and handover, an all-refused close, and a complete-to-partial rerun.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `status=partial;handover=Agent 2 (IMPL-2): fixture refusal;replaced-complete=True` at the round's result commit.
- [ ] IV-02's reading prints `True` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the mixed-admission handover case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Several refused workstreams each keep their cards and reason.
- A reclaimed worktree's restored complete receipt is not marked as a replacement.

#### Test scenarios
- **Unit:** `close_round_admission` over mixed, refused and replaced admissions.
- **Integration:** `close-round` handover over a partial delegated close.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: Final-close readings run through `/bin/sh -c`

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-03`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 314.1 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`close_round` selects readings (`tools/wave_driver.py` 4014), parses them with `guide_readings()` (4019) and runs `subprocess.run(shlex.split(command))` (4044) from the final clone with `READING_TIMEOUT_SECONDS` (4050); a manual reading is recorded without execution. `references/full-measurements.md` 13-18 describes the final gate command, a parsed argv, which this card does not change.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-03` — From the repository root: `python3 -c 'import shlex,subprocess;from pathlib import Path;from tools.wave_driver import guide_readings;cmd="$(printf true) && printf READ_OK";q=chr(96);g="### IMPL-1: shell reading\n#### Reading at guide time\n"+q+"tools/wave_driver.py"+q+" — From the repository root: "+q+cmd+q+"\n";reading=guide_readings(g)[0][1];f=__import__("tools.wave_driver",fromlist=["run_guide_reading"]);runner=getattr(f,"run_guide_reading",None);exec("if runner is not None:\n r=runner(reading,cwd=Path(\".\").resolve())\n print(str(r.returncode)+\":\"+r.stdout.strip())\nelse:\n try:\n  r=subprocess.run(shlex.split(reading),cwd=Path(\".\").resolve(),capture_output=True,text=True,check=False)\n  print(str(r.returncode)+\":\"+r.stdout.strip())\n except FileNotFoundError:\n  print(\"FileNotFoundError\")")' tools/wave_driver.py`

Value at emission: At emission head `801e313e`: `FileNotFoundError`; after this card: `0:READ_OK`.

`docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-01` — From the repository root: `python3 -c 'import sys;sys.path.insert(0,".");import tests.test_wave_driver as m;B=chr(96);C=type("C",(m.CloseRoundTests,),{"READING":m.CloseRoundTests.READING.replace(B+"echo reading-{n}"+B,B+"d=$(mktemp -d) && echo reading-{n}"+B)});c=C("test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings");c.setUp();code,r,_=c.close_round("--final");c.doCleanups();print([r.get("failed_step"),[s["status"] for s in r["steps"] if s["step"]=="readings"]])'`

Value at emission: At `9c8eb111`: `['readings', ['failed']]`; at this guide's head `801e313e`: `['readings', ['failed']]`; after this card: `[None, ['ok']]`.

#### What to do

1. In `tools/wave_driver.py`, add `run_guide_reading(command, cwd, timeout=READING_TIMEOUT_SECONDS)` running `["/bin/sh", "-c", command]` with `cwd`, captured text output and `check=False`, and use it for every command reading of the `readings` step from the final clone root.
2. Keep the empty-output refusal, the exit recording, the timeout and the manual-reading path unchanged.
3. In `tests/test_wave_driver.py`, add a final-close reading with command substitution and `&&` asserting its exact output, plus a manual reading, an empty output, a non-zero exit with output and a timeout.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `0:READ_OK` at the round's result commit.
- [ ] IV-01's reading prints `[None, ['ok']]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the shell-syntax case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A manual reading is never sent to the shell.
- Each reading starts at the final clone root.

#### Test scenarios
- **Unit:** `run_guide_reading` over shell syntax, empty output and timeout.
- **Integration:** `close-round --final`'s `readings` step over a shell reading.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6

### IMPL-4: An integration lane runs the readers a wave can break before the full gate

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 314.1 s, `tests.test_concurrent_test_run` 3.8 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`tools/gate_depth.py` declares cumulative `fast`/`wave` membership (46) and `modules_for_depth` selects it; `references/gate-depth.md` 36-51 says no gate point has earned a depth below `full`. `tools/concurrent_test_run.py` discovers modules (136), runs a selection through `run_modules()` (403), and its `run_gate()` (665-701) erases and combines coverage. `close-round --final` reaches its full gate near `tools/wave_driver.py` 3948, after its `clone` step.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-04` — From the repository root: `python3 -c 'import ast,pathlib;from tools.gate_depth import modules_for_depth;from tools import concurrent_test_run as r;root=pathlib.Path(".");changed=("tools/wave_driver.py","tools/workflow_codex.py","tools/concurrent_test_run.py");names={x[:-3].replace("/",".") for x in changed};hit=lambda n:(isinstance(n,ast.Import) and any(a.name in names for a in n.names)) or (isinstance(n,ast.ImportFrom) and n.module is not None and (n.module in names or (n.module=="tools" and any("tools."+a.name in names for a in n.names))));imp={"tests."+p.stem for p in sorted(root.glob("tests/test_*.py")) if any(hit(n) for n in ast.walk(ast.parse(p.read_text())))};glob={"tests.test_lightweight_contract","tests.test_finding_guard","tests.test_tier_honouring","tests.test_round_close"};ref=sorted(set(modules_for_depth("wave",root)).union(imp,glob));f=getattr(r,"integration_modules",None);print("selector=absent" if f is None else "selector="+("reference-equal" if sorted(f(root,changed))==ref else "differs"))' tools/concurrent_test_run.py`

Value at emission: At emission head `801e313e`: `selector=absent`; after this card: `selector=reference-equal`.

#### What to do

1. In `tools/concurrent_test_run.py`, add `integration_modules(root, changed_paths)` returning, sorted and without duplicates, the cumulative `wave` depth set, every discovered `tests/test_*.py` module whose AST imports a changed Python file anywhere (`import tools.x`, `from tools import x`, `from tools.x import …`, nested imports included), and `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_tier_honouring` and `tests.test_round_close`; refuse a changed path that does not resolve to one file.
2. In `tools/wave_driver.py`, add an `integration-lane` step to `close-round --final` between `clone` and the full gate: it runs that selection in the final clone through `run_modules()` (never `run_gate()`, which would combine coverage from a partial selection) under the host gate lock, with the changed paths `git diff --name-only <wave base>..<integrated head>`; a lane failure ends the close `failed` at `integration-lane` before the full gate.
3. Leave the full gate, the depth declarations and `references/gate-depth.md`'s contract unchanged.
4. In `tests/test_concurrent_test_run.py`, test the union, the forced readers, nested imports and a deleted path; in `tests/test_wave_driver.py`, test the step's order and that a lane failure stops the close before the full gate.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `selector=reference-equal` at the round's result commit.
- [ ] `close_round_plan` for a final close without a target gate returns `['retain', 'close', 'clone', 'integration-lane', 'full-gate', 'quality-gate', 'readings']`.
- [ ] The new tests pass at the round's result commit, and the selector case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A non-Python change still selects the wave set and the four global readers.
- A consumer final close with its own target gate gets no integration lane.

#### Test scenarios
- **Unit:** `integration_modules` over changed paths.
- **Integration:** `close-round --final` step order and a failing lane.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: The Codex close keeps a journal and resumes a partial close

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_codex_wave` 106.9 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`_capture_writer` (`tools/codex_wave.py` 971, 983) always captures the agent's worktree. `close_wave` checks that HEAD equals `base` (1052), captures and proves each agent (1088), then cherry-picks pending writer commits (1100); a retry after a partial cherry-pick fails with `CODEX_WAVE_CLOSE_BASE` (941, 954). `close_integration` re-captures every writer (1148, 1177, 1196). Cherry-pick commits differ from the producing commits (`tests/test_codex_wave.py` 1771); 1859 pins `CODEX_WAVE_CLOSE_BASE`. `references/runtime-execution.md` 284 and 287 say the close re-captures every writer and keeps no state store.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-05` — From the repository root: `python3 -B -c "import inspect;from pathlib import Path;from tools import codex_wave,tier_honouring as t;p=Path.cwd();a=codex_wave.WaveAgent(t.PlanAgent('Agent 1',1,('IMPL-1',),'standard','default','standard'),'agent row',1);c={'agent':'Agent 1','owner':'worker:agent-1','terminal_state':'complete','expected_base':'0'*40,'observed_head':'0'*40,'committed':True,'produced_entries':{},'workspace':str(p/'.probe-agent-1'),'workspace_closeout':'retained-clean','worktree_list':'','captured_at':'2026-10-15T00:00:00+00:00'};k={'base':'0'*40,'records':p/'.probe-records','worktrees':p/'.probe-worktrees','runtime':'codex'};k.update({'retained_capture':c} if inspect.signature(codex_wave._capture_writer).parameters.get('retained_capture') is not None else {});exec('try:\\n _,s=codex_wave._capture_writer(a,**k);v=\\'retained\\' if s==c else \\'recaptured\\'\\nexcept Exception as e:\\n v=type(e).__name__+\\':\\'+str(e).split(\\':\\',1)[0]');print('tools/codex_wave.py capture='+v)"`

Value at emission: At emission head `801e313e`: `tools/codex_wave.py capture=RoundEvidenceError:Git ls-tree refused`; after this card: `tools/codex_wave.py capture=retained`.

#### What to do

1. In `tools/codex_wave.py`, add a per-run close journal under `--records`, bound to guide, wave, base, cards and runtime, recording each successful writer capture and each resulting cherry-pick commit, written atomically.
2. Give `_capture_writer` a `retained_capture` parameter: for an agent whose worktree is gone it validates and returns that journal capture unchanged; an integration re-capture replaces a journal capture only after the new capture succeeds.
3. Let a retried `close` resume only when the commits after `base` are exactly a prefix of the journal's recorded sequence; unjournaled, divergent or out-of-band history still refuses with `CODEX_WAVE_CLOSE_BASE`.
4. In `references/runtime-execution.md`, correct the two statements at 284 and 287 in place, adding at most 150 bytes.
5. In `tests/test_codex_wave.py`, add a reclaimed worktree with a retained capture, capture persistence, a failed re-capture keeping the previous capture, complete and partial retries, exact-prefix resume and divergent-history refusal.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/codex_wave.py`, `tests/test_codex_wave.py`, `references/runtime-execution.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading prints `tools/codex_wave.py capture=retained` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the partial-retry case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A corrupt or mismatched journal refuses by name.
- A retry after every recorded commit applied is idempotent.

#### Test scenarios
- **Unit:** `_capture_writer` with a retained capture.
- **Integration:** `close` retried after a partial cherry-pick.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: The Codex CLI close runs the final gate and readings

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-06`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_codex_wave` 106.9 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

The Codex `close` parser (`tools/codex_wave.py` 1493-1559) defines no `--final` or `--gate-command`, and `_close_main` dispatches only `close_wave` or `close_integration` (1598-1615); the integration close runs the worker-terminal and tier-honouring gates (1201). The Claude route's final close (`tools/wave_driver.py` 3773) runs `round_evidence.py gate-run` for the target argv (3979) and the selected guide readings (4014). `references/full-measurements.md` 13 documents `close-round --final --gate-command`.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-06` — From the repository root: `python3 -c 'import contextlib,io;from tools import codex_wave as c;argv=["close","--guide","g.md","--wave","1","--base","0"*40,"--integration","--integration-base","0"*40,"--final","--gate-command","python3 -c print(7)"];exec("with contextlib.redirect_stderr(io.StringIO()):\n try:\n  c._close_parser().parse_args(argv);flag=\"accepted\"\n except SystemExit:\n  flag=\"refused\"");f=getattr(c,"close_steps",None);print("flag="+flag+";tail="+("absent" if f is None else str(f(integration=True,final=True,target_gate=("python3","-c","print(7)"))[-3:])+";non-final-tail="+str(f(integration=True,final=False,target_gate=None)[-1:])))' tools/codex_wave.py`

Value at emission: At emission head `801e313e`: `flag=refused;tail=absent`; after this card: `flag=accepted;tail=['clone', 'target-gate', 'readings'];non-final-tail=['tier-honouring']`.

#### What to do

1. In `tools/codex_wave.py`, add `--final` and `--gate-command <argv>` to `close`, valid only with `--integration`; `--final` without a gate command refuses by name.
2. Add `close_steps(*, integration, final, target_gate)` returning the plan `_close_main` executes: `capture`, `integration-commit`, `wave-gate`, `tier-honouring` for an integration close, then `clone`, `target-gate`, `readings` when final.
3. Run the final steps after the existing integration steps: a clean clone at the integrated head, the target gate through `round_evidence.py gate-run` (keeping its record, log and environment evidence, also on a non-zero exit), and the selected guide readings through `wave_driver.run_guide_reading` (IMPL-3) with the final close's selection and manual-reading rules; no context-budget or install step.
4. In `tests/test_codex_wave.py`, add parser validation, the final ordering, target-argv forwarding, a failing gate keeping its evidence, selected readings and a missing-reading refusal.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/codex_wave.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: IMPL-3

#### Definition of Done
- [ ] OP-06's reading prints `flag=accepted;tail=['clone', 'target-gate', 'readings'];non-final-tail=['tier-honouring']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the final-close case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The gate command stays a parsed argv, never shell text.
- A selected card with no reading still refuses.

#### Test scenarios
- **Unit:** `close_steps` per mode.
- **Integration:** `close --integration --final` in the close fixture.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: nothing

### IMPL-7: `launch-outcome --runtime codex` assembles the protected app-server launch

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-07`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 314.1 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`launch_outcome` (`tools/wave_driver.py` 5170) imports Claude model resolution and refuses anything but a family alias (5192); its payload already sets `task_class=outcome measurement`, phase `Outcome`, provenance `verification` and the judged tier fields (5413-5417). The protected Codex route is `tools/codex_thread.py --task-class verification` (960-1039), which needs `--cd`, `--log`, `--launch-context` and `--orchestrator-runtime` and accepts `--prompt-file` and `--payload-binding`; `protected_codex.protected_pair` already resolves an outcome envelope to `gpt-6-astra/ultra` from a catalogue offering it. After IMPL-1 both launchers assemble through `build_protected_launch_bundle`.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-07` — From the repository root: `python3 -c 'import sys,json;sys.path.insert(0,".");import tests.test_wave_driver as m;c=m.LaunchOutcomeTests("test_launch_outcome_inventory_passes_the_real_protected_preflight");c.setUp();k=c.directory/"codex-catalogue.json";k.write_text(json.dumps({"runtime":{"version":"codex-cli 0.157.1"},"data":[{"model":"gpt-6-astra","supportedReasoningEfforts":[{"reasoningEffort":"ultra"}]}],"nextCursor":None}));argv=("launch-outcome","--root",str(c.root),"--toolkit",str(c.toolkit),"--source",c.SOURCE,"--verification",c.VERIFICATION,"--guide",m.GUIDE_PATH,"--head",c.head,"--runtime","codex","--codex-catalogue",str(k),"--model","gpt-6-astra","--effort","ultra","--run-nonce","outcome-1","--target",str(c.target),"--out",str(c.out));exec("try:\n code,out,err=m.drive(*argv)\nexcept SystemExit as error:\n code,out,err=error.code,\"\",\"\"");r=json.loads(out) if out.strip() else {};p=c.out/"dispatch-calls.json";calls=json.loads(p.read_text()) if p.is_file() else [];a=calls[0].get("argv",[]) if len(calls)==1 else [];x=c.out/"launch-context.json";e=json.loads(x.read_text())["protected_dispatch"]["envelope"] if x.is_file() else {};c.doCleanups();print((code,r.get("status"),calls[0].get("runtime") if len(calls)==1 else None,next((v for k2,v in zip(a,a[1:]) if k2=="--task-class"),None),e.get("task_class")))' tools/wave_driver.py`

Value at emission: At emission head `801e313e`: `(2, None, None, None, None)`; after this card: `(0, 'ok', 'codex', 'verification', 'outcome measurement')`.

#### What to do

1. In `tools/wave_driver.py`, add `--runtime {claude-code,codex}` (default `claude-code`) and `--codex-catalogue <file>` to `launch-outcome`; for `codex`, `--model` is the Codex model ID and `--effort` its effort, both checked against `protected_codex.protected_pair` for that catalogue, and the Claude alias rule applies only to `claude-code`.
2. Build the Codex launch through `build_protected_launch_bundle` with the same observation, collection, payload and envelope (phase `Outcome`, provenance `verification`, task class `outcome measurement`), and write one dispatch call: `runtime` `codex`, `transport` `app-server`, `catalogue`, and an `argv` running `tools/codex_thread.py --task-class verification` with `--cd`, `--log`, `--launch-context`, `--orchestrator-runtime codex`, `--prompt-file` and `--payload-binding`.
3. Write the launch context with the top-level `task_class` `verification` that `require_protected_launch_context` requires and the envelope task class `outcome measurement`; `tools/codex_thread.py` and `tools/protected_codex.py` stay unchanged, and a refusal there is reported with its exact text, never worked around.
4. In `tests/test_wave_driver.py`, add a `LaunchOutcomeTests` case for `--runtime codex` asserting the step statuses, the written call and its launch context, extending the stub toolkit as needed.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: IMPL-1

#### Definition of Done
- [ ] OP-07's reading prints `(0, 'ok', 'codex', 'verification', 'outcome measurement')` at the round's result commit.
- [ ] The Claude route's outcome launch is unchanged: the existing `LaunchOutcomeTests` pass.
- [ ] The new tests pass at the round's result commit, and the Codex case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An unavailable Codex model or effort refuses before any artifact is written.
- An empty verified-card set or an incomplete collection still refuses.

#### Test scenarios
- **Unit:** The Codex dispatch call's shape.
- **Integration:** `launch-outcome --runtime codex` through the fixture.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-12

### IMPL-8: One `Fixed-by` commit credits every failed card it fixes

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-08`
**Severity/Priority:** low
**Workstream:** B — Delegated stage credit, briefs and launcher wait
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_delegated_pipeline_integrity` 5.4 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`_close_agent` (`tools/workflow_codex.py` 938) parses integration rows, maps each commit to one card and refuses a commit shared by two cards (1057). Its `fixed` credit uses the single card of `commit_records` (1095), so each executor-failed card without that credit is refused (1102-1105); executor-delivery attribution is checked separately (1107-1115). `references/implementation-report-authorship.md` 176-183 states the per-card commit wording and the stage trailer. `tests/test_workflow_codex.py` 1190-1215 pins the shared-commit refusal.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-08` — From the repository root: `python3 -c 'from tools import workflow_codex as w;h="a"*40;f=getattr(w,"fixed_by_cards",None);print("fixed-credit=unavailable" if f is None else "fixed-credit="+",".join(sorted(f([{"commit":h,"cards":["IMPL-1","IMPL-2"],"attribution":"Fixed-by: claude-sonnet-5-5 high (delegated fix stage)"}],["IMPL-1","IMPL-2"]))))' tools/workflow_codex.py`

Value at emission: At emission head `801e313e`: `fixed-credit=unavailable`; after this card: `fixed-credit=IMPL-1,IMPL-2`.

#### What to do

1. In `tools/workflow_codex.py`, track each commit's card set and add `fixed_by_cards(records, failed_cards)`: one `Fixed-by` commit credits every executor-failed card whose integration rows name it; `_close_agent` uses it for the fix-stage credit.
2. Keep the shared-commit refusal, with its exact text, for executor `Executed-by` deliveries, and keep the missing-`Fixed-by` refusal for a failed card no `Fixed-by` row names.
3. In `references/implementation-report-authorship.md`, state the narrow fix-stage exception beside the per-card commit rule, in one sentence.
4. In `tests/test_delegated_pipeline_integrity.py`, add a shared `Fixed-by` commit crediting two failed cards, a shared `Executed-by` commit refused, and a failed card without a `Fixed-by` row refused.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_delegated_pipeline_integrity.py`, `references/implementation-report-authorship.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `fixed-credit=IMPL-1,IMPL-2` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the shared-`Fixed-by` case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Only cards both in the table and executor-failed are credited; repeated rows for one card count once.
- The commit must lie inside `base..HEAD` with exactly one allowed stage attribution.

#### Test scenarios
- **Unit:** `fixed_by_cards` over shared and single commits.
- **Integration:** `_close_agent` over a shared fix commit.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: Integrator and fix briefs state the agent's owned files

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-09`
**Severity/Priority:** low
**Workstream:** B — Delegated stage credit, briefs and launcher wait
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_delegated_pipeline_integrity` 5.4 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`stages()` (`tools/workflow_codex.py` 607) builds the shared workspace wording (637) and renders the integrator and fix briefs (674, 700) without the owned paths that `WaveAgent.files` (`tools/wave_driver.py` 427) carries. `references/runtime-execution.md` 1030-1034 already requires an explicit file list and forbids edits outside it. `tests/test_workflow_codex.py` 254-274 pins the `Assigned workspace:` line exactly.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-09` — From the repository root: `python3 -c 'import tempfile;from pathlib import Path;from types import SimpleNamespace as N;from tests.claude_model_fixture import evidence;from tools import workflow_codex as w;d=Path(tempfile.mkdtemp());own=("src/alpha_owned.py","tests/test_alpha_owned.py");a=N(plan=N(assigned_tier="standard",start_profile="default",cards=("IMPL-1",)),workstream="A",label="Agent 1",files=own);s={"prefix":str(d/"agent"),"stdin":str(d/"executor.txt"),"worktree":str(d/"worktree"),"base":"0"*40,"model":"gpt-6-luna","effort":"max","interpreter":"python3","brief_source":str(d/"source.txt"),"guide":"guide.md"};rows=w.stages(agent=a,spec=s,spec_path=d/"agent.launch.json",model_evidence=evidence(),toolkit=Path(".").resolve(),write=True);print([(x["role"],sum(p in Path(x["brief"]).read_text() for p in own)) for x in rows])' tools/workflow_codex.py` — proxy: each owned path counted by its presence in a rendered brief's text; negative control: the launcher brief rendered by the same call → `0`

Value at emission: At emission head `801e313e`: `[('launcher', 0), ('integrator', 0), ('fix', 0)]`; after this card: `[('launcher', 0), ('integrator', 2), ('fix', 2)]`.

#### What to do

1. In `tools/workflow_codex.py`, add an owned-files section to the integrator and fix briefs from `agent.files`, in a stable order, each path in a code span, followed by: a change needed outside these files is reported with its path and reason, never made by this stage; an empty file list says so explicitly instead of implying unrestricted ownership.
2. Keep the `Assigned workspace:` line and the launcher brief byte-identical.
3. In `tests/test_delegated_pipeline_integrity.py`, render `stages(..., write=True)` into a temporary run directory and assert both writer briefs list every owned path with the outside-scope rule, and the launcher brief lists none.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_delegated_pipeline_integrity.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `[('launcher', 0), ('integrator', 2), ('fix', 2)]` at the round's result commit.
- [ ] The new tests pass at the round's result commit and fail against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A path with spaces or backticks stays one readable entry.
- The brief digests change; `validate_stages` re-renders them.

#### Test scenarios
- **Unit:** `stages()` brief text per role.
- **Integration:** `validate_stages` over a freshly prepared call.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: A launcher waits through several bounded rounds in one call

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-10`
**Severity/Priority:** low
**Workstream:** B — Delegated stage credit, briefs and launcher wait
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_delegated_pipeline_integrity` 5.4 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`launcher_brief()` (`tools/workflow_codex.py` 196) writes `wait --spec <spec> --seconds 50` and tells the launcher to re-issue it after exit 75 (237-238); `wait()` refuses bounds above 60 seconds (1716) and returns 75 on expiry (1731-1732); the generated workflow allows 60 launcher attempts (858-873). `tests/test_workflow_codex.py` 230-234 pins `--seconds 50` and `Exit 75` in the brief, and `references/implementation-report-authorship.md` 154-160 describes the bound and the reattach.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-10` — From the repository root: `python3 -c 'import shlex;from pathlib import Path;from tools.workflow_codex import launcher_brief;s={"prefix":"/tmp/agent","stdin":"/tmp/executor.txt","worktree":"/tmp/worktree","model":"gpt-6-luna","effort":"max","interpreter":"python3","brief_source":"/tmp/source.txt"};b=launcher_brief(Path("/tmp/agent.launch.json"),s,Path(".").resolve());spans=[shlex.split(x) for x in b.split(chr(96))[1::2] if x.strip()];a=next(x for x in spans if x[2:3]==["wait"]);kv=dict(zip(a[3::2],a[4::2]));print(int(float(kv["--seconds"]))*int(kv.get("--rounds","1")))' tools/workflow_codex.py`

Value at emission: At emission head `801e313e`: `50`; after this card: `500`.

#### What to do

1. In `tools/workflow_codex.py`, add `--rounds N` to `wait` (default 1; refuse `N` < 1 and `N` × `--seconds` above 540): it repeats the existing bounded wait up to `N` times inside one call, returns the completion as soon as it exists, and exits 75 only after every round expired, with the output a single wait gives.
2. Make `launcher_brief()` run `wait --spec <spec> --seconds 50 --rounds 10`, keeping the `--seconds 50` and `Exit 75` text, and add: run it as one Bash call with a 600000 ms timeout, and re-issue the same command if the call is cut off before it returns.
3. Update the bound sentence in `references/implementation-report-authorship.md` 154-160.
4. In `tests/test_delegated_pipeline_integrity.py`, assert the brief's wait argv carries `--seconds 50 --rounds 10` and the timeout sentence, that `wait()` with rounds returns at the first completed round, and that 11 rounds of 50 seconds refuse.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_delegated_pipeline_integrity.py`, `references/implementation-report-authorship.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-10's reading prints `500` at the round's result commit.
- [ ] `tests/test_workflow_codex.py` passes unchanged at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the rounds case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A completion during any round returns at once, never after the remaining rounds.
- A terminal `NOT-COMPLETED` receipt and the digest checks are unchanged.

#### Test scenarios
- **Unit:** `wait` with rounds over a completion and an expiry.
- **Integration:** The launcher brief's wait argv.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: The Codex verifier admission binds the attempted cards' judged tier

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-11`
**Severity/Priority:** low
**Workstream:** C — Codex verifier judged tier
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_protected_codex_flow` 30.2 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`judgment_tier_fields` (`tools/wave_driver.py` 3442) derives both tier fields from cards, and `launch_verify` uses it for the Claude route (4707-4711). In the protected Codex route, `AdmissionBroker` (`tools/protected_codex.py` 105-113) collects card IDs from `/impl-verify` results but derives no tier, and `protected_pair` (248) falls back to `high` through `judgment_tiers`; `_judgment_floor` (`tools/protected_runtime_record.py` 875) is shared by every runtime's preflight and admission and stays unchanged. `tests/test_protected_codex_flow.py` 485 and 513 pin the floor and invalid-tier messages.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-11` — From the repository root: `python3 -B -c "from pathlib import Path;from tools import wave_driver,protected_codex,protected_runtime_record,launch_preconditions as lp;g='### IMPL-1: a\\n\\n**Reasoning tier:** standard\\n\\n### IMPL-2: b\\n\\n**Reasoning tier:** high\\n';e={'task_class':'independent verification'};m={'protected_dispatch':{'envelope':e,'instruction':'/impl-verify guide.md report.md'}};c={'runtime':{'version':'codex-cli 0.157.1'},'data':[{'model':'gpt-6-astra','supportedReasoningEfforts':[{'reasoningEffort':'ultra'}]}],'nextCursor':None};f=wave_driver.judgment_tier_fields(g,('IMPL-1','IMPL-2'));exec('def value(fn):\\n try:\\n  x=fn();return \\'/\\'.join(x) if isinstance(x,tuple) else str(x)\\n except Exception as error:\\n  return str(error).split(\\':\\',1)[0]');p=value(lambda:protected_codex.protected_pair(m,c,None,None));r=value(lambda:protected_runtime_record._judgment_floor('codex',e,lp.read_runtime_contract()));assert all(Path(x).is_file() for x in ('tools/wave_driver.py','tools/protected_codex.py','tools/protected_runtime_record.py'));print('tools/wave_driver.py fields='+str(f)+' tools/protected_codex.py pair='+p+' tools/protected_runtime_record.py floor='+r)"` — proxy: a refusal read as the text before its first colon; negative control: the same envelope carrying both tier fields `high` → `gpt-6-astra/ultra`

Value at emission: At emission head `801e313e`: `tools/wave_driver.py fields={'reasoning_tier': 'high', 'required_reasoning_tier': 'high'} tools/protected_codex.py pair=gpt-6-astra/ultra tools/protected_runtime_record.py floor=high/promoted`; after this card: `tools/wave_driver.py fields={'reasoning_tier': 'high', 'required_reasoning_tier': 'high'} tools/protected_codex.py pair=PROTECTED_REASONING_TIER_REQUIRED tools/protected_runtime_record.py floor=high/promoted`.

#### What to do

1. In `tools/protected_codex.py`, make the verification launch derive the attempted cards from the instruction's exact implementation report, read the bound guide at the admitted head and call the existing `wave_driver.judgment_tier_fields` (imported where it is used) before `protected_pair`.
2. Refuse an `independent verification` envelope missing either tier field with `PROTECTED_REASONING_TIER_REQUIRED: …` naming the derived `reasoning_tier` and `required_reasoning_tier` values to add, and fields that differ from the derived ones with `PROTECTED_REASONING_TIER_MISMATCH: …`, both before any thread exists; `protected_pair` itself refuses the missing fields instead of falling back to `high`.
3. Keep `max(judged route, runtime floor)`, the Codex floor `high/promoted` and every non-verification envelope's behaviour unchanged.
4. In `tests/test_protected_codex_flow.py`, add the derived-fields admission, the missing-field and mismatch refusals before thread creation, and an attempted subset of a mixed-tier guide.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/protected_codex.py`, `tests/test_protected_codex_flow.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-11's reading prints `tools/wave_driver.py fields={'reasoning_tier': 'high', 'required_reasoning_tier': 'high'} tools/protected_codex.py pair=PROTECTED_REASONING_TIER_REQUIRED tools/protected_runtime_record.py floor=high/promoted` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the missing-field refusal case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Card IDs are normalised (`IMPL-07` is `IMPL-7`) before the derivation.
- A stronger supplied pair is still admitted when the catalogue offers it.

#### Test scenarios
- **Unit:** `protected_pair` with and without tier fields.
- **Integration:** The protected verification launch over a mixed-tier guide's attempted subset.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: `launch-outcome` collects per wave and names authority `final`

**Source:** `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-12`, `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — Close-round, the shared launch builder and the Codex close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5281 tests in 1825.2s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `801e313eef2a4469d025572640c0ce2fd188cbd2` (log SHA-256 `be71c57b730f83d23e8e49c4c08dcc1ddd9a5b8d0362f9ee0153ed72853c879e`), the selective repair's official gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 314.1 s; seconds from the selective repair's official gate at `801e313e`, retained only to size the run.

#### Context

`launch_outcome` (`tools/wave_driver.py` near 5230-5300) derives `wave, cards = max(waves), ",".join(verified_cards)` and runs one `collect` with them; `round_evidence.generate_round` selects that one wave's agents through `wave_card_subset` before it reads any capture, so verified cards from two waves refuse with `card subset names cards outside wave 2`. `launch_verify` instead takes `--wave` and `--cards` from its caller and merges other waves through `--collection`; `merge_collections` (`tools/round_evidence.py` 4524) merges per-wave collections and refuses a writer two collections admit. The outcome launch context writes `"authority": "closing"` (near 5515) where `launch_verify` writes `final` (5011). OP-05 of the 16.3.0 source stays open on that guide's IMPL-5 (`partial` in the selective repair's verification); its own reading already prints its target, and this card keeps it.

#### Reading at guide time

`docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-12` — From the repository root: `python3 -c 'import sys,json;sys.path.insert(0,".");import tests.test_wave_driver as m;load=lambda c,n:json.loads((c.out/(n+".json")).read_text());nxt=lambda a,k:next((y for x,y in zip(a,a[1:]) if x==k),None);one=m.LaunchOutcomeTests("test_launch_outcome_inventory_passes_the_real_protected_preflight");one.setUp();one.launch_outcome();authority=load(one,"launch-context")["protected_dispatch"]["envelope"].get("authority");one.doCleanups();two=m.LaunchOutcomeTests("test_launch_outcome_inventory_passes_the_real_protected_preflight");two.setUp();v=two.root/two.VERIFICATION;q=chr(96);b=chr(124);row=b+" "+q+m.GUIDE_PATH+"#IMPL-1"+q+" "+b+" verified "+b+" independently read "+b+"\n";v.write_text(v.read_text().replace(row,row+row.replace("#IMPL-1","#IMPL-3")));m.git(two.root,"add","--all","--");m.git(two.root,"commit","--quiet","--message","two-wave verified");two.head=m.git(two.root,"rev-parse","HEAD");two.launch_outcome();plan=[(nxt(s["argv"],"--wave"),nxt(s["argv"],"--cards")) for s in load(two,"steps") if s["argv"][2:3]==["collect"]];two.doCleanups();print((plan,authority))' tools/wave_driver.py`

Value at emission: At emission head `801e313e`: `([('2', 'IMPL-1,IMPL-3')], 'closing')`; after this card: `([('1', 'IMPL-1'), ('2', 'IMPL-3')], 'final')`.

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05` — From the repository root: `python3 -B -c "import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;c=w._parser()._subparsers._group_actions[0].choices;f=getattr(w,'outcome_launch_plan',None);print(('launch-outcome' in c,'missing' if f is None else f()))"`

Value at emission: At emission head `4a10f9c9`: `(False, 'missing')`; at this guide's head `801e313e`: `(True, ('observation', 'capture', 'collect', 'merge', 'launch-preconditions', 'admitted-state', 'preflight', 'launch-context', 'payload', 'dispatch-calls'))`; after this card: `(True, ('observation', 'capture', 'collect', 'merge', 'launch-preconditions', 'admitted-state', 'preflight', 'launch-context', 'payload', 'dispatch-calls'))`.

#### What to do

1. In `tools/wave_driver.py`, inside `launch_outcome`'s existing `collect` step, run one `collect` per wave of the verified cards, in wave order, each with that wave's `--wave` and verified `--cards`, the captures of that wave's writers and `--verification`; record each as its own `steps.json` entry named `collect` carrying its argv, and refuse by name a wave whose collect fails.
2. Merge the per-wave collections and any `--collection` inputs through `merge_collections` before `admitted-state`; keep `outcome_launch_plan()` and every later step unchanged.
3. Write the outcome envelope's `authority` as `final`, the value `references/runtime-execution.md` routes `outcome measurement` at.
4. In `tests/test_wave_driver.py`, add a two-wave verification case that drives the real `tools/round_evidence.py collect` (not the stub) with one writer capture per wave and asserts the launch passes `collect` and `merge`, plus the per-wave argv and the `final` authority; a one-wave launch keeps a single `collect` entry.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: IMPL-1, IMPL-7

#### Definition of Done
- [ ] OP-12's reading prints `([('1', 'IMPL-1'), ('2', 'IMPL-3')], 'final')` at the round's result commit.
- [ ] OP-05's reading prints `(True, ('observation', 'capture', 'collect', 'merge', 'launch-preconditions', 'admitted-state', 'preflight', 'launch-context', 'payload', 'dispatch-calls'))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the two-wave real-`collect` case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A verified card whose wave has no writer capture refuses by name before `admitted-state`.
- A one-wave verification records exactly one `collect` entry, as before.

#### Test scenarios
- **Unit:** Per-wave collect argv and the envelope authority.
- **Integration:** `launch-outcome` over a two-wave verification with the real `collect`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-7
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. The writers run through the delegated Codex pipeline under the operator's executor act `docs/audits/operator-decisions-20261014-1844-codex-delegation.md#X-01` (economy and standard).

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Close-round, the shared launch builder and the Codex close** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-12 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `tools/codex_wave.py`, `tests/test_codex_wave.py`, `references/runtime-execution.md` — complexity: XL — reasoning: standard
- **Agent 2 — Workstream B: Delegated stage credit, briefs and launcher wait** — IMPL-8, IMPL-9, IMPL-10 — files: `tools/workflow_codex.py`, `tests/test_delegated_pipeline_integrity.py`, `references/implementation-report-authorship.md` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: Codex verifier judged tier** — IMPL-11 — files: `tools/protected_codex.py`, `tests/test_protected_codex_flow.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 12 | XL | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md`, `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md`
- Scope: `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12}`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-03`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-02`, `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md#IV-01`, `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05`
- State: `planned`
- Evidence: `801e313eef2a4469d025572640c0ce2fd188cbd2`; each reading re-run at that commit reproduces its value at emission, except IV-03 and the 16.3.0 OP-05, which print their targets there
- Next: `/start-impl docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431.md`
