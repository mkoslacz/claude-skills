# Implementation guide — delegation, readiness and cost

**Toolkit version:** 16.3.1
**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md`, `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md`
**Generated:** 2026-10-19 04:55 CEST
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz scoped this round to bundles B1–B9 of the backlog's §3 and nothing from §4 (`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md`, B-01, E-01), extended it by the research-helper route (B-14, OP-35) and by the facts the 16.3.1 round's own close recorded (B-15, OP-36 to OP-38). The 16.3.1 verification `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md` left two target IVs open: `IV-02` is OP-07's own subject (the wave gate refuses the sequential re-delivery `collect` admits) and is carded as IMPL-3's second `**Source:**`; `IV-01` (a promoted-profile package's Codex terminal owner resolves Sol, not Astra) touches no OP's file and becomes its own card, IMPL-29. The severity filter is `low`, so all 38 OP findings and both IVs clear it; every one of the 40 refs is carded. Nothing is proposed `rejected`, `discharged` or `landed`, and this guide writes no decision row.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| OP-01 executor-declared failure starts the fix stage | 16.3.0 `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md` added the rule | its card verified; OP-01 is a fresh finding on the relay framing that rule reads | 0 (converged) |
| OP-07 / IV-02 sequential same-agent re-delivery | 16.3.1 `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504.md#IMPL-15` admitted it in `collect` | `verified` in `…-verify-report-20261019-0203.md`; IV-02 is the fresh wave-gate half | 0 (converged) |
| OP-32 PHPUnit prediction identity | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-4` | `verified`; OP-32 is the remaining data-set form (C-04) | 0 (converged) |
| OP-36 the final close's integration lane | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-16` | `verified`; OP-36 is the fresh environment leak | 0 (converged) |
| OP-37 operator commits between waves | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-10` | `verified`; OP-37 is the fresh writer-only reach | 0 (converged) |
| OP-26, OP-27 collection coverage cost | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-15` | `verified`; the cost is fresh | 0 (converged) |
| OP-28 review-evidence Git reads | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-11` | `verified`; the second measurement is fresh | 0 (converged) |
| IV-01 the terminal owner's Codex pair | 16.3.1 `…-impl-guide-20261016-0504.md#IMPL-1` | `verified`; IV-01 is its unmet edge case | 0 (converged) |
| every other subject (OP-02 to OP-06, OP-08 to OP-25, OP-29 to OP-31, OP-33 to OP-35, OP-38) | none in this repository's guides | not attempted | 0 |

No subject reaches the non-converging gate, and no subject's earlier cycles were paperwork-only: each changed a tool or test file. `finding_guard.py open --root .` at `f3ef13fe539c5443f50dc81d9ad08d8600f02199` lists 92 open refs; the only other open ref near one of these subjects, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04` (an unnamed integration snapshot's boundary in `collect`, `partial`), states a different requirement from OP-30 (admitting the template's declared integration wave) and is not carried; `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01` (a skipped test counted as collected) is likewise a different requirement from OP-33's skip reason.

Every card runs at `standard`: none repeats after a recorded `failed` or `partial`, and none is named as an architectural change; each extends an existing command, reader or contract row. Standard cards are delegated to Codex `gpt-6-luna` at `max` under the operator's executor act `docs/audits/operator-decisions-20261018-2055-codex-delegation.md#X-02` (economy and standard).

The waves are derived from relation 1 as `cross_owner_import_relation_defects` reads it, not chosen. `tests/test_round_evidence.py` imports `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tools/launch_preconditions.py` and `references/finding_guard.py` at module scope, and nearly every other test module this round needs imports `tools/round_evidence.py`, so the collection component (Agent 1) runs first and is the only owner of `tools/round_evidence.py` and `tools/worker_terminal_record.py`; `tests/test_review_cycle_phase_contract.py` imports both, so OP-20's card joins Agent 1, which also puts it before IMPL-22, whose tests drive the phase contract through `round_close` replay. In wave 2 one component agent owns `tools/round_close.py`, `tools/report_preflight.py`, `tools/context_packet.py`, `tools/wave_driver.py`, `tools/workflow_codex.py`, `tools/delegated_routing.py` and `tools/inner_redispatch.py`, because their test modules import one another's subjects in a cycle (`tests/test_wave_driver.py` imports `tools/round_close.py`, `tests/test_round_close_2.py` imports `tools/report_preflight.py` and `tools/context_packet.py`, `tests/test_inner_redispatch.py` imports `tools/wave_driver.py`, and IMPL-19 needs IMPL-17's ledger reader), and OP-04 changes `round_close` and `wave_driver` together. `tests/test_worker_terminal_record.py`, which IMPL-23 changes, imports `tests/test_runtime_execution_contract.py`, which OP-35 must change (its `TASK_CLASSES` pins the routing rows) and which imports `references/scratch_workspace.py` and `tools/probe_runner.py`; so OP-35 joins the wave-2 agent and the probe and scratch-workspace owner (Agent 2) runs in wave 1. The protected Codex modules' tests import `tools/wave_driver.py`, `tools/report_preflight.py`, `tools/context_packet.py` and `tools/round_close.py`, so their agent runs in wave 3. Two findings therefore split across two cards each, both citing the same source ref: OP-29 (capacity readiness in wave 1, IMPL-8; its protected launch wiring in wave 3, IMPL-27) and OP-24 (the owner deadline in wave 3, IMPL-26; `launch-outcome`'s explicit `--timeout` in wave 2, IMPL-16), because `references/scratch_workspace.py` and `tools/wave_driver.py` can each have only one owner whose importers all run later.

Context budget (CLAUDE.md's live one-liner and the 1.10 floor at `f3ef13fe539c5443f50dc81d9ad08d8600f02199`): the delivery family's largest invocation is `start-impl` at 238,023 B against a 262,000 B ceiling, leaving 158 B before the floor needs a higher ceiling; the review family's is `redo-code-review` at 191,687 B against 214,000 B (2,858 B). `start-impl/SKILL.md` and `references/worker-execution-protocol.md` reach `start-impl`, so IMPL-23 and IMPL-24 keep both byte-neutral; `references/measurement-corrections.md` reaches `impl-verify` 42 B below the maximum, so IMPL-24 leaves it unchanged and states the supplement obligation in the on-demand `references/report-draft-preflight.md`. `review-cycle/SKILL.md` (IMPL-17) and `references/operator-intake-research.md` (IMPL-25) reach invocations 50,144 B and 20,739 B below the delivery maximum. `references/runtime-execution.md` reaches both families' largest invocation, so IMPL-25 carries the open operator decision A-27 and sits in wave 2. The integration writer re-records the context figures once, at the round's integration, and updates CLAUDE.md's recorded figures at the release step. `impl-guide/SKILL.md` is 152 B under its 48,000 B payload target and no card edits it.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-01` | the generated delegated Workflow (`workflow_codex.py render_workflow`) and the retained-route reader `delegated_routing.stage_due` behind `wave_driver.py close`; IMPL-10, Agent 4 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-02` | `wave_driver.render_brief` for every writer brief and `workflow_codex.stages` for the integrator brief; IMPL-10, Agent 4 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-03` | `tier_honouring` through `delegated_routing.executor_choice_proof` in `close`'s honouring step; IMPL-11, Agent 4 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-04` | `wave_driver.py close` and `close-round` through `round_close.integrate`; IMPL-15, Agent 4 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-05` | delegated close (`workflow_codex.close_receipts`, `_close_agent`) in `close-round`; IMPL-10, Agent 4 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-06` | `wave_driver.py close`'s retain step (`retain_workflow_records`); IMPL-11, Agent 4 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-07` | `close`'s gate step (`worker_terminal_record.py`) over the manifest `round_evidence.py collect` writes; IMPL-3, Agent 1 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-08` | draft preflight and the signer, `--before-verifier` with `assert_verifier_readiness`, and `context_packet.protected_payload`; IMPL-23, Agent 4 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-09` | the same readiness hooks; IMPL-24, Agent 4 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-10` | the same readiness hooks and `round_close.resume_machine`; IMPL-24, Agent 4 | OP-10 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-11` | `round_close.py correct-supplement`, read back by resume, progress and readiness; IMPL-21, Agent 4 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-12` | draft preflight, `attempt_lineage`, progress and resume through `round_close.superseded_report`; IMPL-20, Agent 4 | OP-12 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-13` | `round_close.py progress` and `resume` through `_resume_package_tuple`; IMPL-20, Agent 4 | OP-13 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-14` | `report_preflight.chain_head_errors` through `round_close._continued_initial_attempt`; IMPL-19, Agent 4 | OP-14 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-15` | the same continuation reader and `inner_redispatch.admit`; IMPL-19, Agent 4 | OP-15 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-16` | the same continuation reader and `inner_redispatch.cycle_ledgers`; IMPL-19, Agent 4 | OP-16 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-17` | `inner_redispatch.admit`, `amend`, `pending_records` through `cycle_ledgers`; IMPL-17, Agent 4 | OP-17 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-18` | public `round_close.py resume --outcome … --outcome-accounting …`; IMPL-22, Agent 4 | OP-18 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-19` | the same resume's closing replay; IMPL-22, Agent 4 | OP-19 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-20` | the phase contract's `_accept_target_iv_guide`, reached by resume and `/impl-guide` replans; IMPL-5, Agent 1 | OP-20 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-21` | `protected_gate_evidence.py bind`, embedded by `context_packet.protected_payload` into the protected Codex verifier's prompt; IMPL-28, Agent 5 | OP-21 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-22` | `codex_thread.run_thread` for every task class and `protected_codex.launch`; IMPL-26, Agent 5 | OP-22 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-23` | `protected_gate_evidence.read` in the protected Codex verifier's same-head reading; IMPL-28, Agent 5 | OP-23 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-24` | `codex_runtime.FreshAppServer` under `protected_codex.launch` and `--collect-native` (IMPL-26, Agent 5); `wave_driver.py launch-outcome --runtime codex` (IMPL-16, Agent 4) | OP-24 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-25` | `inner_redispatch.protected_hunt` inside `assert_verifier_readiness` on both runtimes; IMPL-18, Agent 4 | OP-25 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-26` | `round_evidence.collection_card_coverage` inside `collect`, `admitted_probe` and `admitted_state`; IMPL-1, Agent 1 | OP-26 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-27` | the protected launch's repeated readiness, broker and admission derivations; IMPL-2, Agent 1 | OP-27 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-28` | `review_evidence.py build`; IMPL-9, Agent 3 | OP-28 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-29` | `ProtectedWorkspace.capacity_readiness` (IMPL-8, Agent 2), called by `protected_codex.launch` before the app-server starts (IMPL-27, Agent 5) | OP-29 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-30` | `round_evidence.py collect --wave N` over a declared integration wave; IMPL-4, Agent 1 | OP-30 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-31` | `round_evidence.py plan-admission`, `declare`, `collect` and round_close's package check through `plan_ownership`; IMPL-4, Agent 1 | OP-31 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-32` | `tools/probe_runner.py run-probes` scoring PHPUnit predictions; IMPL-6, Agent 2 | OP-32 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-33` | the skip reason of the 15 sandbox-guarded entrypoint tests; IMPL-7, Agent 2 | OP-33 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-34` | `tools/probe_runner.py run-probes`'s `temp-root-contained` refusal; IMPL-6, Agent 2 | OP-34 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-35` | `tools/launch_preconditions.py rung`, which Step 2 of `references/runtime-execution.md` obliges before every cardless launch; IMPL-25, Agent 4 | OP-35 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-36` | `close-round --final`'s `integration-lane` step before `full-gate` and `quality-gate`; IMPL-12, Agent 4 | OP-36 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-37` | `launch-verify --integration-base` and `close-round`'s `operator-acts` step; IMPL-13, Agent 4 | OP-37 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-38` | `close-round`'s `readings` step, `codex_wave.py`'s equivalent and `preflight --required-readings`; IMPL-14, Agent 4 | OP-38 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01` | `round_close.py terminal` for a Codex Review Cycle package through `terminal_owner._resolved_pair`; IMPL-29, Agent 5 | IV-01 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-02` | the `gate` step of `wave_driver.py close` and `close-round`; IMPL-3, Agent 1 | IV-02 reading | Orchestrator integrator |

## Cards

### IMPL-1: `_writer_precedes` reads one memoized `diff-tree` per commit pair

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-26`
**Severity/Priority:** medium
**Workstream:** A — Collection, provenance, plan ownership and the phase contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_evidence` 280.5 s; seconds from that run, retained only to size the run.

#### Context

When an earlier writer's head is not an ancestor of the later base — always so after cherry-picked integration — `_writer_precedes` (`tools/round_evidence.py` near 4419-4496) derives every delta from two full `ls-tree -r` reads through `tree` (101-109): for the produced range, each landing commit, each writer commit and each writer-by-landing pair, with no memo, about 2 + 2L + 2W + 2WL full-tree reads per directed check. On SPA's 69-writer collection that is about 5,898 reads and about 9.8 minutes per coverage pass, which one protected launch runs about seven times (E-22). The research prototype `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/research/b5b8b9/coverage_prototype.py` returned the same verdict with one memoized `diff-tree` per commit pair in 11.8 s; it is reference material only.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-26` — Read how: `python3 -B -c 'import os,subprocess,tempfile,collections; from pathlib import Path; from tools import round_evidence as e; r=Path(tempfile.mkdtemp()); env={**os.environ,"GIT_CONFIG_GLOBAL":os.devnull,"GIT_AUTHOR_NAME":"t","GIT_AUTHOR_EMAIL":"t@t","GIT_COMMITTER_NAME":"t","GIT_COMMITTER_EMAIL":"t@t"}; g=lambda *a: subprocess.run(["git","-C",str(r),*a],check=True,capture_output=True,text=True,env=env).stdout.strip(); w=lambda n,t:((r/n).write_text(t),g("add",n),g("commit","-qm",n),g("rev-parse","HEAD"))[3]; g("init","-q","-b","main"); B=w("seed.txt","s\n"); W=[w(f"f{i}.txt",f"{i}\n") for i in range(1,5)]; g("checkout","-q","-b","landing",B); U=w("other.txt","o\n"); [g("cherry-pick",c) for c in W]; N=g("rev-parse","HEAD"); H2=w("f1.txt","changed\n"); F=["f1.txt","f2.txt","f3.txt","f4.txt"]; col={"manifest":{"workers":[{"owner":"writer-a","cards":["IMPL-1"],"owned_paths":F},{"owner":"writer-b","cards":["IMPL-1"],"owned_paths":["f1.txt"]}]},"receipts":[{"owner":"writer-a","cards":["IMPL-1"],"actual_changed_paths":F,"expected_base":B,"final_head":W[-1]},{"owner":"writer-b","cards":["IMPL-1"],"actual_changed_paths":["f1.txt"],"expected_base":N,"final_head":H2}]}; c=collections.Counter(); P=subprocess.Popen; subprocess.Popen=type("C",(P,),{"__init__":lambda s,a,*x,**k:(c.update(["tree" if {"ls-tree","diff-tree","cat-file"}&set(a) else "git"]) if list(a[:1])==["git"] else None,P.__init__(s,a,*x,**k))[1]}); s={"v":"ok"}; exec("try: e.collection_card_coverage(col,[\"IMPL-1\"],root=r)\nexcept e.RoundEvidenceError as x: s[\"v\"]=str(x)"); print(f"tree_reads={c["tree"]} git_processes={c["tree"]+c["git"]} verdict={s["v"]}")' tools/round_evidence.py` — from the repository root

Value at emission: At `34b66b56`: `tree_reads=60 git_processes=93 verdict=ok`; after this finding: `tree_reads=10`

#### What to do

1. In `tools/round_evidence.py`, replace each delta `_writer_precedes` builds from two `tree()` reads with one `git diff-tree -r -z --no-renames <a> <b>` parsed into today's `{path: (old, new)}` shape: a gitlink is `commit`, every other mode `blob`, an all-zero object id means absent.
2. Memoize those deltas and the `rev-list --parents -n 1` lookups by resolved root and full SHAs in a bounded LRU shared across pairs within one process; a failed Git call is never cached.
3. Keep `_writer_precedes`'s logic, verdicts and refusal texts unchanged: every existing `_writer_precedes` behaviour test in `tests/test_round_evidence.py` stays byte-identical, and the prototype is not copied.
4. Add tests to `tests/test_round_evidence.py` for the counts and shapes below; `tests/test_round_evidence.py` keeps `RoundEvidenceTests` (`setUp`, `same_card_repair`, `repair_snapshots`) and the module-level `guide`, which OP-07's reading imports.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-26's reading prints `tree_reads=` at most `10` with `verdict=ok` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the tree-read count test fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A delta over a gitlink reports `commit` for that path and a deleted path reports it absent, so a sequential delivery through a submodule bump or a deletion keeps today's verdict.
- An unproven sequential delivery (the later writer started from different bytes) is still refused with today's message.
- A second check over the same commit pair starts no new tree-reading Git process.

#### Test scenarios
- **Unit:** the OP-26 fixture (four writer commits cherry-picked after an unrelated landing commit) starts at most 10 tree-reading Git processes and returns `ok`; the same fixture with the second writer cut from different bytes refuses as today.
- **Integration:** `collection_card_coverage` over a two-writer collection returns the same verdict before and after, with the memo hit counted on the second call.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: One protected launch derives provenance and card coverage once

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-27`
**Severity/Priority:** medium
**Workstream:** A — Collection, provenance, plan ownership and the phase contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_evidence` 280.5 s; seconds from that run, retained only to size the run.

#### Context

Within one protected launch process the same strict provenance and card coverage are derived again over identical full SHAs and receipts: readiness before the app-server, `AdmissionBroker.__init__`, readiness after the catalogue, and inside the paid session `admit`, `produce_record` and `protected_envelope_value` (`tools/protected_codex.py` 160, 170-211, 374-395) (E-22). `_writer_provenance` lives in `tools/worker_terminal_record.py` (727-840) and `collection_card_coverage` and `collection_reaches` in `tools/round_evidence.py` (4499-4640). Two identical `collection_reaches` calls start the same 110 Git processes each (E-04).

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-27` — Read how: `python3 -B -c 'import os,subprocess,tempfile; from pathlib import Path; from tools import round_evidence as e; r=Path(tempfile.mkdtemp()); env={**os.environ,"GIT_CONFIG_GLOBAL":os.devnull,"GIT_AUTHOR_NAME":"t","GIT_AUTHOR_EMAIL":"t@t","GIT_COMMITTER_NAME":"t","GIT_COMMITTER_EMAIL":"t@t"}; g=lambda *a: subprocess.run(["git","-C",str(r),*a],check=True,capture_output=True,text=True,env=env).stdout.strip(); w=lambda n,t:((r/n).write_text(t),g("add",n),g("commit","-qm",n),g("rev-parse","HEAD"))[3]; g("init","-q","-b","main"); B=w("seed.txt","s\n"); W=[w(f"f{i}.txt",f"{i}\n") for i in range(1,5)]; g("checkout","-q","-b","landing",B); U=w("other.txt","o\n"); [g("cherry-pick",c) for c in W]; N=g("rev-parse","HEAD"); H2=w("f1.txt","changed\n"); F=["f1.txt","f2.txt","f3.txt","f4.txt"]; X={"schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean","collector_status":"normal"}; R=[{**X,"owner":"writer-a","cards":["IMPL-1"],"actual_changed_paths":F,"expected_base":B,"final_head":W[-1]},{**X,"owner":"writer-b","cards":["IMPL-1"],"actual_changed_paths":["f1.txt"],"expected_base":N,"final_head":H2},{**X,"owner":"writer-c","cards":["IMPL-2"],"actual_changed_paths":["other.txt"],"expected_base":B,"final_head":U}]; col={"manifest":{"workers":[{"owner":x["owner"],"cards":x["cards"],"owned_paths":x["actual_changed_paths"]} for x in R]},"receipts":R,"writers":[{"owner":x["owner"],"terminal_receipt":x} for x in R]}; n=[0]; P=subprocess.Popen; subprocess.Popen=type("C",(P,),{"__init__":lambda s,a,*x,**k:(n.__setitem__(0,n[0]+(list(a[:1])==["git"])),P.__init__(s,a,*x,**k))[1]}); k=[]; [(n.__setitem__(0,0),e.collection_reaches(r,col,H2,required_cards=["IMPL-1","IMPL-2"]),k.append(n[0])) for _ in range(2)]; print(f"first_call_git={k[0]} second_identical_call_git={k[1]}")' tools/round_evidence.py` — from the repository root

Value at emission: At `34b66b56`: `first_call_git=110 second_identical_call_git=110`; after this finding: `second_identical_call_git=0`

#### What to do

1. In `tools/worker_terminal_record.py`, give `_writer_provenance` a process-local, bounded success memo keyed by the resolved root and its exact inputs (full SHAs, canonical JSON digests of the receipts and the manifest, sorted cards); a refusal is never cached.
2. In `tools/round_evidence.py`, give `collection_card_coverage` the same kind of memo and add `clear_derivation_cache()`, which empties both memos, for tests.
3. HEAD, report bytes, the collection, the native record and the catalogue are still read on every call; do not memoize `chain_head_errors` or any Markdown parse.
4. Add the tests below to `tests/test_round_evidence.py`, including one once-per-launch assertion driven through `round_evidence.main(["admitted-state", "--probe", …])`; `tests/test_protected_codex_flow.py` is Agent 5's in wave 3 and is not touched here.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/worker_terminal_record.py`, `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-27's reading prints `second_identical_call_git=0` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the second-call count test fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A receipt whose canonical digest differs by one byte misses the memo and is derived again.
- A refused derivation is refused again on the next identical call, starting its Git processes again.
- `clear_derivation_cache()` makes the next identical call start Git processes again.

#### Test scenarios
- **Unit:** two identical `collection_reaches` calls: the second starts 0 Git processes; after `clear_derivation_cache()` it starts the first call's count again.
- **Integration:** `round_evidence.main(["admitted-state", "--probe", …])` over a two-writer collection derives `_writer_provenance` once per distinct input set.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The wave gate admits the sequential re-delivery `collect` proves

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-07`, `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-02`
**Severity/Priority:** medium
**Workstream:** A — Collection, provenance, plan ownership and the phase contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_evidence` 280.5 s, `tests.test_worker_terminal_record` 30.3 s; seconds from that run, retained only to size the run.

#### Context

`collect` admits a path claimed by several writers of one agent when `_writer_precedes` proves their sequential delivery (`tools/round_evidence.py` near 4310-4340, 16.3.1's IMPL-15), while the wave gate's `normalize_ownership` admits an overlap only between one writer and one integration owner (`tools/worker_terminal_record.py` 388-401, `_overlaps`) (E-12). 16.3.1's wave 1 re-delivered workstreams P and A: the full-wave collect over seven writers exited 0 and the wave gate over that collection's manifest exited 1 with ten `ownership overlap` refusals, so the wave's record was rebuilt by hand as three disjoint sub-gates. IV-02 re-ran that gate on the retained inputs and still reads `(1, 10)` at `f3ef13fe539c5443f50dc81d9ad08d8600f02199`; its manifest (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/r1631/w1-integration/manifest.json`) predates any agent field, and its overlapping writers claim one identical card set each, and every writer head it names is still an object in this repository. The inherited requirement is B-10 of `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md`: one admission for the whole re-delivering wave, no receipt rewritten.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-07` — Read how: `python3 -B - tools/worker_terminal_record.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d7_gate_vs_collect.py` — from the repository root; proxy: gate errors are printed by their text before the first colon; negative control: unproven (the second writer started from different bytes) → collect exit 1, gate refused (ownership overlap)

Value at emission: At `34b66b56`: `picked: collect exit 0, gate refused (ownership overlap); unproven: collect exit 1, gate refused (ownership overlap)`; after this finding: `picked: collect exit 0, gate admitted; unproven: collect exit 1, gate refused (ownership overlap)`

`docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-02` — From the repository root: `python3 -c "import subprocess,sys;E='/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/r1631/w1-integration';r=subprocess.run([sys.executable,'tools/worker_terminal_record.py','--manifest',E+'/manifest.json','--terminal-records',E+'/terminal-records.json','--changed-inventory',E+'/changed-inventory.nul','--expected-base','8a74099ef0cfeeb94970e196b2804df7441cd3d6','--workspace-mode','isolated','--root','.'],capture_output=True,text=True);print((r.returncode,r.stderr.count('ownership overlap')))"` proxy: counts the substring `ownership overlap` in the gate's stderr; negative control: the same command over the disjoint W1a inputs in `E+'/w1a'` -> `(0, 0)`

Value at emission: At `edbc0d4edf5c9e2c83b00b7d92af83a0d996ff4f`: `(1, 10)`

#### What to do

1. In `tools/round_evidence.py`, make `generate_round` write each writer's agent (the agent line it was collected for) into its manifest worker entry.
2. In `tools/worker_terminal_record.py`, change `normalize_ownership`, `_overlaps` and `collect_receipts` so a path several writers of one agent claim is admitted only when the one shared `_writer_precedes` proves each later writer's base contains the earlier delivery; overlaps between distinct agents and unproven chains still refuse `ownership overlap`, and the one-writer-plus-integration-owner allowance is unchanged. Reach `_writer_precedes` without a module-scope import cycle (`tools/round_evidence.py` imports `tools/worker_terminal_record.py` at module scope): one predicate, never a copy.
3. A manifest entry without an agent field (every manifest written before this card, the IV-02 inputs included) reads its writers that claim one identical non-empty card set as one agent; the gate still needs the sequential proof for each such overlap.
4. Keep `tests/test_worker_terminal_record.py` unchanged — its `test_only_one_integration_amendment_to_one_writer_may_overlap` cases carry no agent and no proof and stay refused — and add the tests below to `tests/test_round_evidence.py`, which imports both modules.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `picked: collect exit 0, gate admitted; unproven: collect exit 1, gate refused (ownership overlap)` at the round's result commit.
- [ ] IV-02's reading prints `(0, 0)` at the round's result commit, and its negative control over the disjoint `w1a` inputs still prints `(0, 0)`.
- [ ] The new tests pass at the round's result commit, and the admitted sequential re-delivery case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Two writers of distinct agents claiming one path are refused `ownership overlap` even when one's base contains the other's delivery.
- A later writer whose base does not contain the earlier delivery is refused `ownership overlap`.
- A writer plus one integration owner on one path is admitted exactly as today, with or without an agent field.

#### Test scenarios
- **Unit:** `normalize_ownership` over three writers of one agent proven sequential admits; the same with one unproven link refuses naming the path.
- **Integration:** the public `collect` followed by the wave gate over its own manifest and terminal records for a sequential same-agent re-delivery exits 0 on both; the same with the second writer cut from different bytes exits 1 on both.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: The template's integration wave and a record-only files cell pass plan ownership

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-30`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-31`
**Severity/Priority:** low
**Workstream:** A — Collection, provenance, plan ownership and the phase contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_evidence` 280.5 s; seconds from that run, retained only to size the run.

#### Context

`plan_ownership` refuses "guide has no agents in wave N" for a wave without agent lines (`tools/round_evidence.py` 1515-1516), while the impl-guide template mandates a final `### Guide execution wave N (sequential) — Integration` with none (`impl-guide/SKILL.md` 597-598, 632), and `--integration-only` ignores the plan and admits a product path only with a declaration and a repair reason per path (4126, 4803) (E-25). SPA's wave 11 changed 25 product paths, all inside the guide's agent-line union, and needed a separate hand collection. The same reader refuses an agent line whose files cell is `none` ("files cell must contain exact backticked paths", 1506-1511), which `plan_admission`, `declare`, `collect` and round_close's package check all reach, while every delivery reader admits a zero-file card; the lifecycle defines record-only cards (`references/review-lifecycle.md` 178-180) (E-25). The test-side guide reader in `tests/test_runtime_execution_contract.py` already reads an exact `none` cell through its own `_is_none_field`; that module is Agent 4's this round, so this card matches its form without editing it.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-30` — Read how: `python3 -B -c 'import re,subprocess,tempfile;from pathlib import Path;from tools import round_evidence as r;f=chr(96)*3;guide="**Start profile:** default\n\n"+re.search(f+r"markdown\n(## Execution plan\n.*?)\n"+f+r"\n",Path("impl-guide/SKILL.md").read_text(),re.S).group(1);d=tempfile.mkdtemp();g=lambda *a:subprocess.run(["git","-C",d,*a],check=True,capture_output=True,text=True).stdout.strip();g("init","-q");g("config","user.email","t@e.invalid");g("config","user.name","t");Path(d,"guide.md").write_text(guide);g("add",".");g("commit","-qm","guide");base=g("rev-parse","HEAD");Path(d,"docs/impl-guides").mkdir(parents=True);Path(d,"docs/impl-guides/note.md").write_text("integrated\n");g("add",".");g("commit","-qm","integration");head=g("rev-parse","HEAD");snap=r.capture(Path(d),base,integration_owner="orchestrator:integration-w4");exec("def collect(w):\n try:\n  o=r.generate_round(Path(d),guide,w,[snap],head)\n  return \"admitted \"+str([x.get(\"role\") for x in o[\"manifest\"][\"workers\"]])\n except Exception as e:\n  return type(e).__name__+\": \"+str(e)[:90]");print("; ".join("wave "+str(w)+" -> "+collect(w) for w in (4,3,9)));__import__("shutil").rmtree(d)' tools/round_evidence.py` — from the repository root; proxy: `re.search` selects the template's execution-plan block as the input guide, and the verdicts are printed exactly; negative control: wave 9, which the template does not declare → RoundEvidenceError: guide has no agents in wave 9

Value at emission: At `34b66b56`: `wave 4 -> RoundEvidenceError: guide has no agents in wave 4; wave 3 -> RoundEvidenceError: captures do not cover every wave agent exactly once; retry with --cards <card ids> to coll; wave 9 -> RoundEvidenceError: guide has no agents in wave 9`; after this finding: `wave 4 -> admitted ['integration']`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-31` — Read how: `python3 -B -c 'from tools import round_evidence as r;b=chr(96);guide=lambda cell,scope:"**Start profile:** default\n\n## Execution plan\n\n### Guide execution wave 1\n- **Agent 1 — Workstream A: record** — IMPL-1 — files: "+cell+" — complexity: S — reasoning: standard\n\n### IMPL-1: Record-only card\n\n#### Context\n**Record-only.**\n\n#### Scope\n- Files: "+scope+"\n- New files: none\n";exec("def admit(c,s):\n try:\n  a=r.plan_admission(guide(c,s),1)\n  return \"agents=%s refusals=%d\" % (a[\"agents\"],len(a[\"refusals\"]))\n except Exception as e:\n  return type(e).__name__+\": \"+str(e)");p=b+"src/a.py"+b;print("; ".join("files "+c.replace(b,"")+" with Scope Files "+s.replace(b,"")+" -> "+admit(c,s) for c,s in (("none","none"),("none",p),(p,p))))' tools/round_evidence.py` — from the repository root

Value at emission: At `34b66b56`: `files none with Scope Files none -> RoundEvidenceError: files cell must contain exact backticked paths; files none with Scope Files src/a.py -> RoundEvidenceError: files cell must contain exact backticked paths; files src/a.py with Scope Files src/a.py -> agents=['Agent 1'] refusals=0`; after this finding: `files none with Scope Files none -> agents=['Agent 1'] refusals=0; files none with Scope Files src/a.py -> agents=['Agent 1'] refusals=1; files src/a.py with Scope Files src/a.py -> agents=['Agent 1'] refusals=0`

#### What to do

1. In `tools/round_evidence.py`, read a plan heading `### Guide execution wave N … — Integration` with no agent bullet as a declared integration wave: plain `collect --wave N` admits integration captures there with the union of every agent line's ownership plus the integration boundary and declared repairs as their boundary, and refuses named writer captures and `--cards` for that wave; `--integration-only` keeps its semantics.
2. Make `plan_ownership` separate "guide declares no wave N" from "wave N declares no agent line", so an undeclared wave is refused naming it as undeclared.
3. Add one predicate `_is_none_field` to `tools/round_evidence.py` reading an exact `none` files cell as no owned path, the same cell form the test-side reader admits; `plan_admission` refuses `none` on an agent whose card names a Scope path; a record-only writer's empty capture is a no-op receipt and any byte it produces refuses; `repair_guide_text.append_reader` replaces a `none` cell instead of appending to it.
4. Update `references/historical-reader-adjudication.md` to state the `none` cell form for a record-only card (A-20). Do not edit `impl-guide/SKILL.md`: it is 152 B under its payload target.
5. Add the tests below to `tests/test_round_evidence.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `references/historical-reader-adjudication.md`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

The source Area for OP-31 also names `impl-guide/SKILL.md` as context; it is left out because it is 152 B under its payload target and its template already states the integration wave.

#### Definition of Done
- [ ] OP-30's reading prints `wave 4 -> admitted ['integration']` at the round's result commit, keeps wave 3's refusal, and names wave 9 as undeclared.
- [ ] OP-31's reading prints `files none with Scope Files none -> agents=['Agent 1'] refusals=0; files none with Scope Files src/a.py -> agents=['Agent 1'] refusals=1; files src/a.py with Scope Files src/a.py -> agents=['Agent 1'] refusals=0` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the integration-wave and `none` cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A named writer capture or `--cards` on a declared integration wave is refused naming the wave.
- An integration capture on a declared integration wave touching a path outside every agent line and the declared repairs is refused naming the path.
- A record-only writer whose capture changes one byte is refused.

#### Test scenarios
- **Unit:** `plan_ownership` over the template's plan: wave 4 is a declared integration wave, wave 9 is undeclared; `plan_admission` over a `none` cell with and without a Scope path.
- **Integration:** `collect --wave 4` over one clean integration capture of the template's guide admits it; `repair_guide_text.append_reader` over a `none` cell yields exactly the reader path.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: A direct-only target-IV replan ignores refs a queued effect batch owns

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-20`
**Severity/Priority:** medium
**Workstream:** A — Collection, provenance, plan ownership and the phase contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_review_cycle_phase_contract` 25.8 s; seconds from that run, retained only to size the run.

#### Context

A direct-only target-IV replan requires `pointers.target_open_refs` to equal exactly its IVs (`references/review-cycle-phase-contract.py` 5559-5564, `_accept_target_iv_guide`), while `finish_scoped_outcome` adds each emitted scoped EFF to `target_open_refs` and queues its batch in `outcomes.effect_pending` (6289-6338) (E-17). Any EFF a scoped outcome emits while IVs are open therefore blocks the IV replan the cycle owes, although the effect machine owns the queued EFF; SPA's replan was refused with exactly "a direct-only target-IV replan requires its IVs to be the only remaining target-open refs" (E-03). Coverage floor for this file: 85%.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-20` — Read how: `python3 -B - references/review-cycle-phase-contract.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/g4_direct_replan_beside_eff.py` — from the repository root; proxy: a refusal is printed by its class and its first 58 characters; negative control: op-open (OP-01 still target-open, no queued EFF) → refused (ScopeViolation: a direct-only target-IV replan requires its IVs to be the )

Value at emission: At `34b66b56`: `scoped-eff=refused (ScopeViolation: a direct-only target-IV replan requires its IVs to be the ); no-scoped=admitted; op-open=refused (ScopeViolation: a direct-only target-IV replan requires its IVs to be the )`; after this finding: `scoped-eff=admitted, EFF still queued and target-open; no-scoped=admitted; op-open=refused (ScopeViolation: a direct-only target-IV replan requires its IVs to be the )`

#### What to do

1. In `references/review-cycle-phase-contract.py`, change the direct-only branch of `_accept_target_iv_guide` to compare `target_open_refs` minus the refs of every batch in `outcomes.effect_pending` against the replan's IVs; `next_target_open_refs` keeps those EFF refs and `effect_pending` is untouched; any other target-open ref still refuses with today's message.
2. Leave the carried, historical and direct-origin branches unchanged.
3. Add the tests below to `tests/test_review_cycle_phase_contract.py`, keeping `CONTRACT`, `SOURCE`, `SOURCE_OP_01`, `GUIDE`, `CARDS`, `CARD_A`, `CARD_B`, `IMPL_1`, `terminal_package_context`, `entering_accounting` and `target_iv_replan_evidence`, which OP-20's reading imports.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-20's reading prints `scoped-eff=admitted, EFF still queued and target-open; no-scoped=admitted; op-open=refused (ScopeViolation: a direct-only target-IV replan requires its IVs to be the )` at the round's result commit.
- [ ] `references/review-cycle-phase-contract.py` keeps its 85% branch-coverage floor in the integrated run.
- [ ] The new tests pass at the round's result commit, and the scoped-EFF case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An open original OP beside the IVs still refuses the direct-only replan.
- The queued EFF batch stays in `effect_pending` and in `target_open_refs` after the replan is admitted.

#### Test scenarios
- **Unit:** `_accept_target_iv_guide` with IVs plus one queued scoped EFF admits; with IVs plus an open OP refuses.
- **Integration:** the real phase machine: scoped outcome emits EFF-01 while IV-01 is open, then the direct-only IV replan is admitted and EFF-01 remains queued.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: PHPUnit data-set predictions match, and the temp-root refusal states only what it knows

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-32`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-34`
**Severity/Priority:** medium
**Workstream:** B — Probe runner and managed-workspace capacity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_probe_runner` 43.6 s; seconds from that run, retained only to size the run.

#### Context

The observed PHPUnit identity keeps PHPUnit's displayed argument export after the data-set name (`PHPUNIT_FAILURE`, `tools/probe_runner.py` 373-379; `failing_test_identities` 1691-1707), and singleton predictions are compared through `method_name` (1279-1292, 3100-3105), so a prediction in PHPUnit's own identity form, `Class::method with data set "name"`, never matches `… with data set "name" ('during')`; SPA's protected V3 had three such false mismatches among 32 PHPUnit probes (E-26). The dotted-suffix collapse is already repaired at HEAD (C-04). Separately, every predicted probe with an empty reddened set under a contained temporary root is refused "so a test asserting behaviour outside a Git work tree cannot observe its own subject" (`temp_root_containment`, 1860-1893, 3110), a cause the runner never checks; SPA met it on four ordinary PHPUnit `--filter` probes (E-27).

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-32` — Read how: `python3 -B -c 'import json,sys,tempfile,pathlib; from tools import probe_runner as p; r=pathlib.Path(tempfile.mkdtemp()); (r/"src").mkdir(); (r/"src/A.php").write_text("GUARD\n"); b=r/"vendor/bin/phpunit"; b.parent.mkdir(parents=True); b.write_text("#!"+sys.executable+"\nimport pathlib,sys\nif \"GUARD\" in pathlib.Path(\"src/A.php\").read_text(): print(\"OK (2 tests, 2 assertions)\"); sys.exit(0)\nprint(\"There was 1 failure:\\n\\n1) \"+pathlib.Path(\"observed.txt\").read_text()+\"\\nFailed.\\n\\nFAILURES!\\nTests: 2, Assertions: 2, Failures: 1.\"); sys.exit(1)\n"); b.chmod(0o755); C="Tests\\Mobile\\Account\\PasswordChangeRevocationTest::testPasswordChangeTimingControls with data set \"during authentication and insertion\""; D="Tests\\Unit\\PriceTest::testRounding with data set \"v1.2\""; cases=[("Tests\\Unit\\PriceTest::testPlain","testPlain","plain-bare"),(C+" (\x27during\x27)",C,"spa-shape"),(D+" (1.5, \x27a.b\x27)",D,"dotted"),(D+" (1.5, \x27a.b\x27)",D.replace("v1.2","v1.3"),"negative-control")]; out=[]; [((r/"observed.txt").write_text(o), (r/"probes.json").write_text(json.dumps({"probes":[{"probe_id":"P","target_path":"src/A.php","payload_old":"GUARD\n","payload_new":"","command":"vendor/bin/phpunit","predicted_reddened_tests":[pr]}]})), out.append(n+"="+p.execute(p.load_spec(r/"probes.json"),r)[0].verdict)) for o,pr,n in cases]; print(" ".join(out))' tools/probe_runner.py` — from the repository root

Value at emission: At `34b66b56`: `plain-bare=match spa-shape=mismatch dotted=mismatch negative-control=mismatch`; after this finding: `plain-bare=match spa-shape=match dotted=match negative-control=mismatch`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-34` — Read how: `python3 -B -c 'import json,os,sys,tempfile,pathlib; from tools import probe_runner as p; r=pathlib.Path(tempfile.mkdtemp()).resolve(); t=r/"child-tmp"; t.mkdir(); (r/"target.txt").write_text("GUARD\n"); (r/"suite.py").write_text("print(\"Ran 1 test in 0.001s\");print();print(\"OK\")\n"); (r/"probes.json").write_text(json.dumps({"probes":[{"probe_id":"P","target_path":"target.txt","payload_old":"GUARD\n","payload_new":"","command":sys.executable+" suite.py","predicted_reddened_tests":["test_guard"]}]})); os.environ.update(TMPDIR=str(t),TMP=str(t),TEMP=str(t)); x=p.execute(p.load_spec(r/"probes.json"),r)[0]; print(x.verdict+";", x.reasons[0].replace(str(t),"<TMP>").replace(str(r),"<ROOT>"))' tools/probe_runner.py` — from the repository root

Value at emission: At `34b66b56`: `refused; temp-root-contained: the effective temporary root <TMP> resolves inside the probe root <ROOT>, so a test asserting behaviour outside a Git work tree cannot observe its own subject and an empty difference cannot be told from a suppressed one; target.txt was restored byte-for-byte`; after this finding: `refused; temp-root-contained: no test reddened while the effective temporary root <TMP> resolves inside the probe root <ROOT>, so this empty difference cannot be told from a suppressed one; possible causes: a subject that must live outside a Git work tree (run-probes --capability external-temporary-storage), or a predicted failure that did not occur; target.txt was restored byte-for-byte`

#### What to do

1. In `tools/probe_runner.py`, make `failing_test_identities` keep a PHPUnit failure as `Class::method` plus ` with data set ` and the data-set key (`#N` or the quoted name), dropping PHPUnit's displayed argument export.
2. Make `method_name` apply its legacy rule to the part before ` with data set ` and re-append the key, never splitting inside it; a bare `method` prediction still does not match a data-provider case and grouped plans stay unittest-only (A-21). Update the module's Spec format docstring with the form.
3. Rewrite the `temp-root-contained` refusal reason to state only what the runner established and name both possible causes with the remedy hint, exactly the after-value of OP-34's reading; keep the `temp-root-contained:` prefix, every verdict, and the conservative refusal itself, and say in the docstring and module paragraph that the runner knows only the containment and the empty result.
4. Add the tests below to `tests/test_probe_runner.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-32's reading prints `plain-bare=match spa-shape=match dotted=match negative-control=mismatch` at the round's result commit.
- [ ] OP-34's reading prints `refused; temp-root-contained: no test reddened while the effective temporary root <TMP> resolves inside the probe root <ROOT>, so this empty difference cannot be told from a suppressed one; possible causes: a subject that must live outside a Git work tree (run-probes --capability external-temporary-storage), or a predicted failure that did not occur; target.txt was restored byte-for-byte` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the data-set match case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A prediction naming another data-set key (`v1.3` for an observed `v1.2`) is a `mismatch`.
- A data-set key holding dots (`"v1.2"`) is never split by `method_name`.
- A bare `method` prediction against a data-provider failure is a `mismatch`.

#### Test scenarios
- **Unit:** `failing_test_identities` over PHPUnit output with `#0`, a quoted name and an argument export; `method_name` over a dotted key.
- **Integration:** `execute` over singleton PHPUnit predictions in PHPUnit's identity form returns `match`; a contained temporary root with an empty reddened set returns `refused` with the new reason and restores the target.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: The entrypoint tests' skip reason is the sandbox probe's own refusal

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-33`
**Severity/Priority:** low
**Workstream:** B — Probe runner and managed-workspace capacity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_managed_probe_entrypoint_contract` 162.1 s; seconds from that run, retained only to size the run.

#### Context

The skip condition `_sandbox_boundary_available` (`tests/test_managed_probe_entrypoint_contract.py` 42-56) is a capability probe that swallows every `ScratchWorkspaceSafetyError` from `_child_sandbox_executable()`, including the nested `sandbox_apply: Operation not permitted` refusal on Darwin (`references/scratch_workspace.py` 2553-2613), but its reason on the 15 decorated tests is the constant "the managed child boundary is macOS-only; run() refuses before allocation off Darwin" (E-27). The test module is the subject; no production code changes.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-33` — Read how: `python3 -B -c 'import importlib; from unittest import mock; from references import scratch_workspace as s; e=s.ScratchWorkspaceSafetyError("generic child probes cannot nest the native filesystem-write boundary"); p=mock.patch.object(s,"_child_sandbox_executable",side_effect=e); p.start(); t=importlib.import_module("tests.test_managed_probe_entrypoint_contract"); print(str(t._SANDBOX_BOUNDARY_AVAILABLE)+";", t._SANDBOX_BOUNDARY_SKIP_REASON)' tests/test_managed_probe_entrypoint_contract.py` — from the repository root

Value at emission: At `34b66b56`: `False; the managed child boundary is macOS-only; run() refuses before allocation off Darwin`; after this finding: `False; managed child boundary unavailable on this host: generic child probes cannot nest the native filesystem-write boundary`

#### What to do

1. In `tests/test_managed_probe_entrypoint_contract.py`, replace `_sandbox_boundary_available()` with `_sandbox_boundary_refusal()`, which returns the probe's own refusal text or `None`; keep `_SANDBOX_BOUNDARY_AVAILABLE` (true exactly when the refusal is `None`) and the 15 decorators' condition, and make `_SANDBOX_BOUNDARY_SKIP_REASON` read `managed child boundary unavailable on this host: <refusal>`.
2. Leave the sibling Darwin-only skips, whose condition and reason agree, unchanged.
3. Add one exact `assertEqual` test of the reason for a patched refusal.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_managed_probe_entrypoint_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-33's reading prints `False; managed child boundary unavailable on this host: generic child probes cannot nest the native filesystem-write boundary` at the round's result commit.
- [ ] The new test passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- On a host whose sandbox nests, `_SANDBOX_BOUNDARY_AVAILABLE` is true and the 15 tests run as today.
- An off-Darwin host's refusal text reaches the reason verbatim.

#### Test scenarios
- **Unit:** with `_child_sandbox_executable` patched to raise one `ScratchWorkspaceSafetyError`, the reason is exactly `managed child boundary unavailable on this host: ` plus its text.
- **Integration:** not testable beyond the unit case, because the real nested refusal depends on the host sandbox; the reading reproduces it by patching the same function.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: Protected workspace readiness measures capacity before any owner turn

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-29`
**Severity/Priority:** medium
**Workstream:** B — Probe runner and managed-workspace capacity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_protected_workspace` 30.0 s, `tests.test_scratch_workspace_contract` 140.6 s; seconds from that run, retained only to size the run.

#### Context

Protected workspace readiness checks the sandbox, Git administration and process supervision but not capacity (`tools/protected_workspace.py` 230-320); capacity is checked only inside the allocator at each `run-probes` or `run-measurement` call (`references/scratch_workspace.py` 4251, the four refusals `duplicate-owner`, `max-live-owners-exceeded`, `max-managed-bytes-exceeded`, `min-free-bytes-reserve`), with limits the model picks per call (`tools/protected_workspace.py` 410-417, 558-565) (E-24). SPA's paid Astra/ultra verification passed its gates and then had its managed allocation refused `min-free-bytes-reserve` (free 2,633,859,072 B below an estimate of 1,564,073,984 B plus a model-chosen reserve of 2,000,000,000 B), figures knowable before the thread; it was published with 62 cards not checked and cost about 62 minutes. This card delivers the readiness check and its pinned limits; IMPL-27 (wave 3) makes `tools/protected_codex.py` call it before the app-server starts, because that module's tests import modules wave 2 changes.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-29` — Read how: `python3 -B - tools/protected_workspace.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t9_capacity_readiness.py` — from the repository root; proxy: a refusal is printed by its code before the first colon, and the check is looked up by name; negative control: reserve 1 → absent today; admitted with the estimate once the check exists

Value at emission: At `34b66b56`: `capacity readiness before the owner turn: absent`; after this finding: `reserve 1: admitted, estimate <bytes>; reserve free: PROTECTED_CAPACITY_UNAVAILABLE`

#### What to do

1. In `references/scratch_workspace.py`, extract the allocator's four refusals into `capacity_refusal(...)` and make the allocator call it with byte-identical refusal reasons and evidence.
2. In `tools/protected_workspace.py`, add `ProtectedWorkspace.capacity_readiness(limits, dependency_overlays=())`, which measures the same checkout estimate (`_estimate_checkout_capacity`) and free space and refuses `PROTECTED_CAPACITY_UNAVAILABLE: free F < N×estimate E + reserve R (shortfall S); free at least S bytes`, returning the estimate and free bytes when admitted.
3. Pin the documented limits (`max_live_owners` 1, `max_managed_bytes` 1,000,000,000, `min_free_bytes` 100,000,000) as the workspace's limits unless the host passes others, and make `run-probes` and `run-measurement` refuse a model call whose three limits differ from the pinned ones; update `PROMPT_BRIDGE` to say the limits are the pinned ones (A-16).
4. Update `references/managed-probe-worktrees.md` to document the readiness check, the pinned limits and the refusal.
5. Add the tests below to `tests/test_protected_workspace.py` and `tests/test_scratch_workspace_contract.py`; `references/scratch_workspace.py` keeps its 83% coverage floor.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/scratch_workspace.py`, `tools/protected_workspace.py`, `references/managed-probe-worktrees.md`, `tests/test_protected_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-29's reading prints `reserve 1: admitted, estimate <bytes>; reserve free: PROTECTED_CAPACITY_UNAVAILABLE` (with this repository's estimate in place of `<bytes>`) at the round's result commit.
- [ ] The allocator's four refusal reasons are byte-identical, and `references/scratch_workspace.py` keeps its 83% coverage floor in the integrated run.
- [ ] The new tests pass at the round's result commit, and the capacity readiness case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A model call carrying the pinned limits is admitted; one carrying a larger reserve or byte budget is refused before any allocation.
- With free space exactly equal to N×estimate plus the reserve, readiness admits.
- A dependency overlay's bytes count toward the estimate readiness measures.

#### Test scenarios
- **Unit:** `capacity_refusal` returns each of the four reasons for its boundary input and `None` inside them.
- **Integration:** `ProtectedWorkspace.capacity_readiness` over a real checkout with reserve 1 admits with the estimate, and with a reserve equal to the free space refuses `PROTECTED_CAPACITY_UNAVAILABLE` naming the shortfall.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-27

### IMPL-9: `review_evidence.py build` measures its range once

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-28`
**Severity/Priority:** low
**Workstream:** C — Review evidence
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_review_evidence` 21.6 s; seconds from that run, retained only to size the run.

#### Context

`build` measures the range (`tools/review_evidence.py` 675) and then runs `validate_record`, which recomputes the same measurement from the same full SHAs (515-534), a second whole-source read that cannot disagree; 16.3.1's IMPL-11 batched each measurement's Git reads but kept both (E-23). One measurement of SPA's range takes 15.6 s at HEAD.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-28` — Read how: `python3 -B -c 'import io,json,tempfile,contextlib,pathlib,subprocess; from tools import review_evidence as r; n=[0]; P=subprocess.Popen; subprocess.Popen=type("C",(P,),{"__init__":lambda s,a,*x,**k:(n.__setitem__(0,n[0]+("cat-file" in a and "--batch" in a)),P.__init__(s,a,*x,**k))[1]}); d=pathlib.Path(tempfile.mkdtemp()); (d/"j.json").write_text(json.dumps({"judgments":[{"rule":x,"subject":"empty diff HEAD..HEAD","decision":"not-applicable","evidence":"the reviewed range changes no path at all"} for x in r.RULES],"comment_decisions":[]})); o=io.StringIO(); cm=contextlib.redirect_stdout(o); cm.__enter__(); bc=r.main(["build","--root",".","--base","HEAD","--head","HEAD","--decisions",str(d/"j.json")]); b=n[0]; n[0]=0; f=chr(96)*3; (d/"r.md").write_text("## Diff review evidence\n\n"+f+"json\n"+o.getvalue().rstrip("\n")+"\n"+f+"\n"); vc=r.main(["validate-report","--root",".","--report",str(d/"r.md")]); cm.__exit__(None,None,None); print(f"build exit={bc} source-population reads={b}; validate-report exit={vc} source-population reads={n[0]}")' tools/review_evidence.py` — from the repository root; proxy: a started Git process is counted when its argv list holds both tokens `cat-file` and `--batch`; negative control: validate-report (one measurement by construction) → source-population reads=1

Value at emission: At `34b66b56`: `build exit=0 source-population reads=2; validate-report exit=0 source-population reads=1`; after this finding: `build exit=0 source-population reads=1; validate-report exit=0 source-population reads=1`

#### What to do

1. In `tools/review_evidence.py`, move `validate_record`'s checks after its measurement into `_validate_against(record, measurement)`; `validate_record` keeps measuring and then calls it.
2. Make `build` run the shape checks and `_validate_against` on the measurement it just computed; `validate` and `validate-report` keep recomputing, and the measurement schema and values are unchanged.
3. Add the tests below to `tests/test_review_evidence.py`, one of them running the script as a real subprocess with the repository root filtered out of `PYTHONPATH` (the `tools/*.py` script-mode rule).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/review_evidence.py`, `tests/test_review_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-28's reading prints `build exit=0 source-population reads=1; validate-report exit=0 source-population reads=1` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the one-read build case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A record `build` produced still fails `validate` when one of its judgments is edited afterwards.
- `validate-report` still performs exactly one measurement.

#### Test scenarios
- **Unit:** `_validate_against` refuses a record whose metrics differ from the measurement it is given.
- **Integration:** `python3 tools/review_evidence.py build` as a real subprocess starts one `git cat-file --batch` and exits 0.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: A delegated writer reports a pending-only card `OK`, and an unreadable or failing relay starts the fix stage

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-01`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-02`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-05`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_delegated_pipeline_integrity` 9.5 s, `tests.test_workflow_codex` 245.0 s, `tests.test_wave_driver` 438.7 s; seconds from that run, retained only to size the run.

#### Context

OP-01: the generated Workflow starts `fix` after a passing integrator only when `previous.match(/CODEX-FINAL-BEGIN\n([\s\S]*?)\nCODEX-FINAL-END\n/)` finds the relayed executor report (`tools/workflow_codex.py` 997-1002, `render_workflow`), and `stage_due` reads the same relay up to `"\nCODEX-FINAL-END\n"` and raises `DELEGATED_RETURN_INCOMPLETE` without it (`tools/delegated_routing.py` 338-356). Of 25 measured relays 13 end exactly at `CODEX-FINAL-END` with no newline and 1 lost the END line, so `fix` ran once of the three times an executor failure was decisive and spa-w1b P's close refused `STAGE_RECORD_MISSING` (E-06). The native retry branch already reads through `_executor_report_lines` (C-05). OP-02: the writer brief offers `{card}: {OK or FAILED}` and a terminal state of `complete` or `blocked` (`tools/wave_driver.py` 1124, 1133, `render_brief`) and says an unrun check is pending (1152-1154) but never says what a pending-only card reports, while Codex's interface section claims the sandbox permits every assigned test command (`tools/workflow_codex.py` 100, `executor_text`); close correctly demands a `Fixed-by` commit for each executor-`FAILED` card (1231-1236), so spa-w1 A's pending-only IMPL-14 forced the 3,610 s relaunch spa-w1b (E-07, C-01). OP-05: close refuses any integration-table row whose `Measured at` is outside `base..HEAD` (1172-1181, `_close_agent`), and the integrator brief offers no row for a negative control measured at the base (802, 820) (E-10). All three edit `stages()`, so they are one card.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-01` — Read how: `python3 -B - tools/workflow_codex.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d1_relay_framing.py` — from the repository root; proxy: a `stage_due` refusal is printed by its code before the first colon; negative control: ok-control (a relay framed as the wrapper writes it, every card OK) → workflow ["launcher","integrator"], stage_due not owed

Value at emission: At `34b66b56`: `ends-at-END: workflow ["launcher","integrator"], stage_due ValueError DELEGATED_RETURN_INCOMPLETE; END-dropped: workflow ["launcher","integrator"], stage_due ValueError DELEGATED_RETURN_INCOMPLETE; ok-control: workflow ["launcher","integrator"], stage_due not owed`; after this finding: `ends-at-END: workflow ["launcher","integrator","fix"], stage_due owed; END-dropped: workflow ["launcher","integrator","fix"], stage_due owed; ok-control: workflow ["launcher","integrator"], stage_due not owed`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-02` — Read how: `python3 -B -c 'import re;from pathlib import Path;from tools import wave_driver as w;b=chr(96);g="**Start profile:** default\n\n### IMPL-1: Card\n\n#### Scope\n- Files: "+b+"a.py"+b+"\n- New files: none\n\n## Execution plan\n\n### Guide execution wave 1\n- **Agent 1 — Workstream A: a** — IMPL-1 — files: "+b+"a.py"+b+" — complexity: S — reasoning: standard\n";a=w.read_wave_agents(g,1)[0];print("; ".join(str(rt)+" "+str([s for line in w.render_brief(guide_path=Path("guide.md"),guide=g,wave=1,base="0"*40,agent=a,prefix="",brief=Path("brief.txt"),executor_runtime=rt).splitlines() for s in re.split(r"(?<=\.) ",line) if s.startswith(("A check it did not run","The pinned workspace-write sandbox"))]) for rt in ("codex",None)))' tools/wave_driver.py` — from the repository root; proxy: sentences of the generated brief selected by their opening words; negative control: the native brief (`executor_runtime=None`) → one item only, no Codex interface sentence

Value at emission: At `34b66b56`: `codex ['A check it did not run is pending for final-integration: never report it as passed or as a product defect, and never widen your sandbox to run it.', "The pinned workspace-write sandbox already permits the project's assigned test commands."]; None ['A check it did not run is pending for final-integration: never report it as passed or as a product defect, and never widen your sandbox to run it.']`; after this finding: `A check it did not run is pending for final-integration: never report it as passed, as a product defect or as a card failure, and never widen your sandbox to run it.`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-05` — Read how: `python3 -B - tools/workflow_codex.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d5_base_control.py` — from the repository root; proxy: a refusal is printed by its code before the first colon; negative control: foreign-control (a `control` row measured at a commit that is neither the base nor inside base..HEAD) → DELEGATED_MEASURED_AT. The fixture refuses a run directory under the system temporary directory, so run it from a checkout outside it

Value at emission: At `34b66b56`: `base-control=DELEGATED_MEASURED_AT; base-test=DELEGATED_MEASURED_AT; foreign-control=DELEGATED_MEASURED_AT`; after this finding: `base-control=admitted; base-test=DELEGATED_MEASURED_AT; foreign-control=DELEGATED_MEASURED_AT`

OP-05's fixture refuses a run directory under the system temporary directory (`workflow_codex.durable`), so it is run from a checkout outside it, as the source records (E-04).

#### What to do

1. In `tools/workflow_codex.py`, add `final_block_lines(text)`, which reads a relayed final block by its marker lines: exactly one `CODEX-FINAL-BEGIN` line and exactly one `CODEX-FINAL-END` line after it (trailing spaces and tabs ignored), launcher lines after END ignored, `None` otherwise, the lines between going through the shared `_executor_report_lines`. Make the JavaScript `render_workflow` emits apply the same line rule and start `fix` when the block is unreadable, names a `FAILED` card or ends `blocked`; the wrapper's strict `.out` reader is unchanged.
2. In `tools/delegated_routing.py`, make `stage_due`'s relay fallback use `final_block_lines` and treat an unreadable block as owed.
3. In `tools/wave_driver.py`, change `render_brief`'s Test scope sentence to `A check it did not run is pending for final-integration: never report it as passed, as a product defect or as a card failure, and never widen your sandbox to run it.`, and say that a card whose every check that ran passed is `OK` while checks are pending (listed under `Pending integration checks`), that `FAILED` means a check that ran failed after the change or a DoD item is unmet for another reason, and that pending checks never make the terminal state `blocked`. Keep the `{OK or FAILED}` placeholder byte-identical: the fake executor in `tests/test_workflow_codex.py` reads it.
4. In `tools/workflow_codex.py`, change `executor_text`'s sentence to `The pinned workspace-write sandbox may deny a capability a check needs (process inspection, a path outside the worktree); the Test scope runner then leaves that check pending.`; make the integrator brief name its workstream's exact `writer_checks.py --ledger <ledger> pending` command and re-run each listed check at the card's commit as a `test` or `reading` row, and say an executor-declared `FAILED` card or `blocked` state also starts the fix stage; make the fix brief say it runs for either cause. Close's executor-`FAILED` ⇒ `Fixed-by` rule is unchanged (C-01).
5. In `tools/workflow_codex.py`, make `_close_agent` admit a Kind `control` row: a negative control whose `Measured at` is the run's base or a commit inside `base..HEAD`, with its real exit and observation; it never counts as the card's `test` or `reading` row and never fails the re-measurement; `test` and `reading` rows still need `Measured at` inside `base..HEAD`. Name the form in the integrator and fix briefs.
6. Update `references/execution-cost-controls.md` with "never a card failure" beside its pending-check rule, and `references/implementation-report-authorship.md` with the `control` row form.
7. Add the tests below to `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py` and `tests/test_wave_driver.py`, keeping `_stage_due_case`, `_close_fixture` and `ROOT` in `tests/test_delegated_pipeline_integrity.py`, which OP-01's and OP-05's readings import, and `render_brief`'s keyword signature, which OP-02's reading calls.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/delegated_routing.py`, `tools/wave_driver.py`, `references/execution-cost-controls.md`, `references/implementation-report-authorship.md`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `ends-at-END: workflow ["launcher","integrator","fix"], stage_due owed; END-dropped: workflow ["launcher","integrator","fix"], stage_due owed; ok-control: workflow ["launcher","integrator"], stage_due not owed` at the round's result commit.
- [ ] OP-02's reading prints `codex ['A check it did not run is pending for final-integration: never report it as passed, as a product defect or as a card failure, and never widen your sandbox to run it.', 'The pinned workspace-write sandbox may deny a capability a check needs (process inspection, a path outside the worktree); the Test scope runner then leaves that check pending.']; None ['A check it did not run is pending for final-integration: never report it as passed, as a product defect or as a card failure, and never widen your sandbox to run it.']` at the round's result commit.
- [ ] OP-05's reading prints `base-control=admitted; base-test=DELEGATED_MEASURED_AT; foreign-control=DELEGATED_MEASURED_AT` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the END-dropped, pending-only and base-control cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A relay holding two `CODEX-FINAL-BEGIN` lines is unreadable and starts `fix`.
- A relay framed exactly as the wrapper writes it, every card `OK`, starts no `fix` stage.
- A `control` row measured at a commit that is neither the base nor inside `base..HEAD` is refused `DELEGATED_MEASURED_AT`.
- An executor-declared `FAILED` card still needs a `Fixed-by` commit at close.

#### Test scenarios
- **Unit:** `final_block_lines` over a relay ending at END with no newline, one with a launcher trailer, one with END dropped and one with two BEGIN lines; `stage_due` over each with the `.out` absent.
- **Integration:** the generated Workflow run against the fake executor with an unreadable relay calls `["launcher","integrator","fix"]`; delegated close over an integrator table holding a base `control` row admits it.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-11

### IMPL-11: Honouring reads the launcher that started the wrapper, and retain keeps a resumed pipeline

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-03`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-06`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_delegated_routing` 2.7 s, `tests.test_tier_honouring` 16.9 s, `tests.test_wave_driver` 438.7 s, `tests.test_workflow_codex` 245.0 s; seconds from that run, retained only to size the run.

#### Context

OP-03: for a top-level Codex executor record, `executor_choice_proof` takes the session from the kept launcher stage record and refuses `EXECUTOR_INVOCATION_MISMATCH … a new cycle invocation needs a new operator act` when it differs from the act's (`tools/delegated_routing.py` 406-418, 486-497, `_launcher_session`), but the kept launcher record is whichever transcript retain copied, a reattaching one included (E-08). spa-w1e's executor was started on 2026-10-16 by session 52d785a9 under act X-01; a later session reattached, honouring refused, and the close passed only with `--skip honouring=<reason>`. The starting launcher's transcript holds exactly one `wrapper started` result; a reattaching one holds none (measured on three transcripts). OP-06: `retain_workflow_records` reads one Workflow directory, requires every pipeline's launcher transcript in it, and refuses to overwrite a kept record with different bytes (`tools/wave_driver.py` 2232-2236, 2257-2264, 2341-2354); `resume --from-role integrator` renders no launcher, so it can never be retained, and a launcher resume conflicts with the first attempt's records (E-11); `references/implementation-report-authorship.md` 150-176 documents the route. Both change `retain_workflow_records`, so they are one card, after IMPL-10's edits to the same files.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-03` — Read how: `python3 -B - tools/delegated_routing.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d3_reattach_session.py` — from the repository root; proxy: a refusal is printed by its code before the first colon; negative control: start-B (a launcher of the other session whose own Bash call printed `wrapper started`) → EXECUTOR_INVOCATION_MISMATCH

Value at emission: At `34b66b56`: `reattach-B=EXECUTOR_INVOCATION_MISMATCH start-B=EXECUTOR_INVOCATION_MISMATCH start-A=admitted`; after this finding: `reattach-B=EXECUTOR_SESSION_UNPROVEN start-B=EXECUTOR_INVOCATION_MISMATCH start-A=admitted`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-06` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d6_resume_retain.py` — from the repository root; proxy: a refusal is classified by the substrings `found 0` and `overwrite`; negative control: first-run (the first attempt's own retain) → retained integrator,launcher,writer

Value at emission: At `34b66b56`: `first-run=retained integrator,launcher,writer; integrator-only=WAVE_DRIVER_RETAIN (launcher transcript absent); launcher-resume=WAVE_DRIVER_RETAIN (kept record would be overwritten)`; after this finding: `retained`

#### What to do

1. In `tools/delegated_routing.py`, make a launcher stage record prove the executor's session only when its own transcript ran this run's launch (the generated `workflow_codex.py launch --spec <spec>` call returning `wrapper started`); change `executor_choice_proof` to read the session from that record and refuse `EXECUTOR_SESSION_UNPROVEN: <record> reattached to a wrapper it did not start; retain the starting launcher's record` when the kept launcher record only reattached. A launch another session started still refuses `EXECUTOR_INVOCATION_MISMATCH`.
2. In `tools/wave_driver.py`, change `retain_workflow_records` so the starting launcher's transcript is the launcher record and a reattaching one is kept beside it; a stage before the resumed one keeps its kept record and needs no transcript in this Workflow directory; a resumed stage's new transcript replaces that stage's kept record, which is kept as `<stem>.<role>.attempt-<n>.jsonl`; conflicting bytes for one stage attempt still refuse.
3. Make `--workflow-dir` repeatable on the retaining commands, so a resume in another session also reads the original run's directory; `resume_workflow`'s route checks (`DELEGATED_RESUME_ROUTE`) are unchanged.
4. Update `references/implementation-report-authorship.md` with the resumed-pipeline retain rule.
5. Add the tests below; launcher fixtures in `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py`, `tests/test_wave_driver.py` and `tests/test_workflow_codex.py` that model a starting launcher now carry its `wrapper started` result. Keep `DelegatedRoutingTests` (`setUp`, `executor_act`, `top_level_codex_record`, `launch_record`) and `SESSION`, and `NativeRecordRetentionTests` (`setUp`, `delegated_run_without_fix`, `transcript`, `result_event`) and `stage_task`, which OP-03's and OP-06's readings import.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/wave_driver.py`, `references/implementation-report-authorship.md`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py`, `tests/test_wave_driver.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `reattach-B=EXECUTOR_SESSION_UNPROVEN start-B=EXECUTOR_INVOCATION_MISMATCH start-A=admitted` at the round's result commit.
- [ ] OP-06's reading prints `retained` with the kept roles for both resumes and no `WAVE_DRIVER_RETAIN`, and its first-run control is unchanged, at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the reattach and integrator-resume cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A cross-session resume whose starting launcher record is kept passes honouring under the act that covered its launch.
- A new delegated launch in a later session still needs that session's own act.
- Two different transcripts for one stage attempt still refuse retain.

#### Test scenarios
- **Unit:** `executor_choice_proof` over a reattaching launcher of another session, a starting launcher of another session and a starting launcher of the act's session.
- **Integration:** `retain_workflow_records` over a first attempt then an integrator-only resume, and over a first attempt then a launcher resume read from two Workflow directories.

#### Dependencies
- Blocked by: IMPL-10
- Blocks: nothing

### IMPL-12: The final close's integration lane runs in its own process

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-36`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_wave_driver` 438.7 s, `tests.test_concurrent_test_run` 5.4 s; seconds from that run, retained only to size the run.

#### Context

`close-round --final`'s `integration-lane` step calls `concurrent_test_run.run_modules` and then `report(...)` in the orchestrator's own process (`tools/wave_driver.py` `run_integration_lane`, near 4070); `report()` calls `_module_level_census`, whose first `importlib.import_module("tests.gate_scope")` runs `tests/__init__.py`'s `install_developer_git_on_path()`, prepending a temporary `plumbrule-suite-git-*` directory to that process's `os.environ["PATH"]`. The following `full-gate` and `quality-gate` steps start `gate-run` with no `env=` override (`StepLog.command`), so `round_evidence.full_gate_identity` records the shim's `git`; the shim is removed at exit, and the next `gate-reuse` v3 re-probe resolves another `git` and refuses. Measured on 2026-10-19 (`records.noindex/spa-w2/close-round/full-gate.log.environment.json`): the verifier spent about 34 minutes re-running whole-tree gates it could have reused (E-31). `tools/concurrent_test_run.py main` has no argument selecting modules today.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-36` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/op36_gate_env_leak.py` — from the repository root

Value at emission: At `34b66b56`: `ok-control: resolves /usr/bin/git; after-census: leaked_shim=True, gate-run resolves /Applications/Xcode.app/Contents/Developer/usr/bin/git; after-cleanup: gate-run would now resolve /usr/bin/git, matches recorded=False`; after this finding: `ok-control: resolves /usr/bin/git; after-census: leaked_shim=False, gate-run resolves /usr/bin/git; after-cleanup: gate-run would now resolve /usr/bin/git, matches recorded=True`

#### What to do

1. In `tools/wave_driver.py`, make `run_integration_lane` start the selected integration modules and their census through a child process (`python3 tools/concurrent_test_run.py --root <clone> …` with the selected modules), parsing its exit code and tail output into the step's `StepResult`, under the same host-gate lock call; no code the lane runs can mutate the close-round process's own `os.environ` any more. `full-gate` and `quality-gate` are unchanged.
2. In `tools/concurrent_test_run.py`, add the argument that selects exact module names to `main`, refused by name when one is not a discovered test module, reusing `run_modules` and `report`; a run without it is byte-identical.
3. Add the tests below to `tests/test_wave_driver.py` and `tests/test_concurrent_test_run.py`; the module-selection test runs the script as a real subprocess with the repository root filtered out of `PYTHONPATH`.

The source Area also names `tests/__init__.py` and `tools/round_evidence.py`: both are left out, the first because its PATH prepend is sound inside its own process and removing it is out of scope (source preview), the second because `full_gate_identity` correctly records the environment it is given and Agent 1 owns that file in wave 1.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tools/concurrent_test_run.py`, `tests/test_wave_driver.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-36's reading prints `ok-control: resolves /usr/bin/git; after-census: leaked_shim=False, gate-run resolves /usr/bin/git; after-cleanup: gate-run would now resolve /usr/bin/git, matches recorded=True` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the no-leak case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A failing selected module makes the lane step `failed` with the child's exit code, as today.
- An unknown module name is refused by name before any module runs.
- `close-round`'s own `os.environ["PATH"]` is identical before and after the lane step.

#### Test scenarios
- **Unit:** `run_integration_lane` with the child process stubbed returns its exit code; `concurrent_test_run.main` with one named module runs exactly that module.
- **Integration:** `close-round --final` over a fixture whose lane imports `tests.gate_scope` leaves the following `gate-run` record's `git` equal to the ambient one.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: `launch-verify` and `operator-acts` read the head every collection reaches

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-37`
**Severity/Priority:** low
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_wave_driver` 438.7 s; seconds from that run, retained only to size the run.

#### Context

`_collection_integration_heads` returns a head only from a `--collection` carrying a `role == "integration"` worker, so a writer-only re-delivery collection contributes nothing (`tools/wave_driver.py` 3406-3449). `launch_verify` compares `--integration-base` against that stale head, and `close-round`'s `operator-acts` step starts `operator_act_commits` from it, classifying ordinary writer re-delivery commits as operator acts (`collect_operator_acts`). On the 16.3.1 round the true final head `f111cb1c` was refused against `0b9caa4f`, and only passing the final wave's own close collection last let it pass (E-31).

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-37` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/op37_collection_reach.py` — from the repository root

Value at emission: At `34b66b56`: `both-collections-head=['integration_head']; integration-only-head=['integration_head']; --integration-base stale-integration-head: accepted; --integration-base true-reached-head: refused; operator_act_commits(integration_head, w2) classifies ['w1', 'w2'] as operator acts, although both are writer-x's own receipts in col-writer-only.json`; after this finding: `both-collections-head=['w2']; integration-only-head=['integration_head']; --integration-base stale-integration-head: refused; --integration-base true-reached-head: accepted; operator_act_commits(integration_head, w2) classifies [] as operator acts`

#### What to do

1. In `tools/wave_driver.py`, add `_collection_reached_head(root, collections)`, which returns the one head every collection's own receipts reach: the latest `_collection_integration_heads` candidate, extended forward through any writer-only collection whose writers' `final_head`s descend from it, ancestry proven the way `_writer_precedes` proves sequential delivery.
2. Make `launch_verify`'s `--integration-base` check and `collect_operator_acts`'s starting head both call it instead of `_collection_integration_heads`; a collection set with no writer-only reach beyond the integration head is unchanged, and a forked or non-ancestor writer-only reach still refuses.
3. Add the tests below to `tests/test_wave_driver.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-37's reading prints `both-collections-head=['w2']; integration-only-head=['integration_head']; --integration-base stale-integration-head: refused; --integration-base true-reached-head: accepted; operator_act_commits(integration_head, w2) classifies [] as operator acts` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the writer-only reach case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A writer-only collection whose writer head does not descend from the integration head is refused, never adopted.
- A genuine operator commit after the reached head is still classified an operator act.

#### Test scenarios
- **Unit:** `_collection_reached_head` over an integration collection plus a descending writer-only collection, and over the integration collection alone.
- **Integration:** `launch-verify --integration-base <true head>` over both collections is accepted and the stale head refused; `close-round`'s `operator-acts` step classifies none of the writer-only collection's commits.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: A card's two readings sharing one command yield one required reading

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-38`
**Severity/Priority:** low
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_wave_driver` 438.7 s; seconds from that run, retained only to size the run.

#### Context

`guide_readings` appends one `(card, command)` tuple per reading line of a card's `#### Reading at guide time` block with no per-card dedup (`tools/wave_driver.py` 3619-3644), and the `readings` step writes one row per tuple, so a card whose two findings share one exact command — the 16.3.1 guide's IMPL-14 — yields two identical rows that `report_preflight.required_readings_errors` refuses as `duplicate required reading` (`tools/report_preflight.py` 1412-1428); the drafter deduplicated it by hand (E-31). `tools/codex_wave.py` and the test-side census in `tests/test_runtime_execution_contract.py` call the same function.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-38` — Read how: `python3 -B - tools/wave_driver.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/op38_duplicate_reading.py` — from the repository root

Value at emission: At `34b66b56`: `same-command rows for IMPL-14: [('IMPL-14', "python3 -B -c 'print(1)'"), ('IMPL-14', "python3 -B -c 'print(1)'")] (duplicate=True); different-command rows for IMPL-14: [('IMPL-14', "python3 -B -c 'print(1)'"), ('IMPL-14', "python3 -B -c 'print(2)'")] (duplicate=False); required_readings_errors on the two identical rows a same-command card's own guide_readings would hand close-round: 'duplicate required reading' in errors`; after this finding: `same-command rows for IMPL-14: [('IMPL-14', "python3 -B -c 'print(1)'")] (duplicate=False); different-command rows for IMPL-14: [('IMPL-14', "python3 -B -c 'print(1)'"), ('IMPL-14', "python3 -B -c 'print(2)'")] (duplicate=False); required_readings_errors on the deduplicated row: no refusal`

#### What to do

1. In `tools/wave_driver.py`, make `guide_readings` keep a set of the `(card, command)` tuples it has returned and skip a repeat, so a card listing one command twice contributes exactly one row; a card with two distinct commands is unchanged.
2. Add the tests below to `tests/test_wave_driver.py`, keeping `tests.test_report_preflight.VerifierReadinessTests`, which OP-38's reading imports, as it is.

The source Area also names `tools/report_preflight.py`: it is left out because `required_readings_errors`' duplicate refusal stays as it is.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-38's reading prints `same-command rows for IMPL-14: [('IMPL-14', "python3 -B -c 'print(1)'")] (duplicate=False); different-command rows for IMPL-14: [('IMPL-14', "python3 -B -c 'print(1)'"), ('IMPL-14', "python3 -B -c 'print(2)'")] (duplicate=False); required_readings_errors on the deduplicated row: no refusal` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the same-command case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Two different cards sharing one command keep one row each.
- The order of the remaining rows is the guide's order.

#### Test scenarios
- **Unit:** `guide_readings` over a card listing one command twice, a card listing two commands, and two cards sharing one command.
- **Integration:** `close-round`'s `readings` step over that guide writes a `required-readings.json` that `preflight --required-readings` admits.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: A later run of one wave integrates on top of the earlier close it names

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-04`
**Severity/Priority:** low
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_close` 332.6 s, `tests.test_wave_driver` 438.7 s; seconds from that run, retained only to size the run.

#### Context

`integrate` refuses pending picks unless HEAD equals `--base` (`tools/round_close.py` 423-427), and close and close-round pass the run's own prepare base (`tools/wave_driver.py` 3011-3022) (E-09). A partial close moves HEAD, so a later run of the same wave is refused `integrate/base: HEAD 56a57c81… is not the wave base 8a74099e…`, and the only working route was a hand-run `round_close.py integrate --base <current HEAD>` (spa-w1e, spa-w1g, spa-w1h), which passes the check trivially and would admit an unrecorded commit on HEAD as well.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-04` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/d4_second_run_integrate.py` — from the repository root; proxy: a refusal is printed by its code before the first colon, and the `after_close` input is passed only once `integrate` takes it; negative control: intruder (one unrecorded commit on HEAD) → refused (integrate/base)

Value at emission: At `34b66b56`: `second-run=refused (integrate/base); intruder=refused (integrate/base)`; after this finding: `second-run=picked; intruder=refused (integrate/base)`

#### What to do

1. In `tools/round_close.py`, add `--after-close <record>` (repeatable, oldest first; `after_close` in `integrate`) naming each earlier integration of the same wave by its `round-close-integrate-v1` result: each record's `root` is this repository, the first record's `base` equals this run's `--base`, each later record's `base` equals the previous one's `head`, and HEAD equals the last record's `head`; then pick the run's writers onto HEAD. Any other commit on HEAD still refuses `integrate/base`.
2. In `tools/wave_driver.py`, add `--after-close` to `close` and `close-round` and pass it through to the integrate step; earlier closes are named explicitly, never discovered (A-22), and `--with-run` for repeated agents stays refused.
3. Add the tests below to `tests/test_round_close.py` and `tests/test_wave_driver.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tools/wave_driver.py`, `tests/test_round_close.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `second-run=picked; intruder=refused (integrate/base)` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the second-run case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- One unrecorded commit on HEAD after the named close is refused `integrate/base`.
- A chain whose second record's `base` is not the first record's `head` is refused naming both records.
- A record from another repository root is refused.

#### Test scenarios
- **Unit:** `integrate(after_close=[first])` after a partial close picks the second writer; the same with an intruder commit refuses.
- **Integration:** `close --after-close <first close record>` for a second run of one wave passes the record to its integrate step and integrates.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-16: `launch-outcome --runtime codex` passes an explicit owner budget

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-24`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_wave_driver` 438.7 s; seconds from that run, retained only to size the run.

#### Context

`launch-outcome --runtime codex` builds its `codex_thread.py` call without `--timeout` (`tools/wave_driver.py` 6241-6262), leaving an outcome owner `codex_thread.py`'s 3,600 s default, preparation included (E-20); SPA's interrupted verifier needed 10,134 s. This card is OP-24's `launch-outcome` half; IMPL-26 (wave 3) re-arms the owner deadline at `turn/start` and names the recovery routes, because `tools/codex_runtime.py`'s tests import modules this wave changes.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-24` — Read how: `python3 -B - tools/codex_runtime.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t14_owner_deadline.py` — from the repository root

Value at emission: At `34b66b56`: `owner seconds left at turn/start: 6501`; after this finding: `owner seconds left at turn/start: 7200`

This card's half of OP-24 is read by its own test of the call argv `tools/wave_driver.py launch-outcome --runtime codex` writes; the owner-seconds key above moves with IMPL-26.

#### What to do

1. In `tools/wave_driver.py`, add `--timeout SECONDS` to `launch-outcome`, required with `--runtime codex` and refused by name when absent, non-finite or not positive, and pass it to the generated `codex_thread.py` call as `--timeout`; the Claude route is unchanged.
2. Add the tests below to `tests/test_wave_driver.py`.

The source Area also names `tools/codex_runtime.py` and `tools/protected_codex.py`: both are left out here because IMPL-26 owns them in wave 3.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `launch-outcome --runtime codex --timeout 7200` writes a `codex_thread.py` call argv holding `--timeout 7200`, and `--runtime codex` without `--timeout` exits non-zero naming it, at the round's result commit.
- [ ] OP-24's reading prints `owner seconds left at turn/start: 7200` at the round's result commit, after IMPL-26.
- [ ] The new tests pass at the round's result commit, and the argv case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `--timeout 0`, a negative value and `nan` are refused by name.
- The Claude route's launch bundle is byte-identical with or without the flag.

#### Test scenarios
- **Unit:** the `launch-outcome` parser over each refused value.
- **Integration:** `launch-outcome --runtime codex --timeout 7200` over the existing Codex outcome fixture writes the argv with `--timeout 7200` and an unchanged envelope.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-17: Ledger identity is read from the reader-visible header only

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-17`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_inner_redispatch` 78.5 s; seconds from that run, retained only to size the run.

#### Context

Ledger identity is an H1 containing "ledger" without `**Live register:**`, and its plan is every `**Cycle plan:**` line anywhere in the raw text (`tools/inner_redispatch.py` 113-121 `_field_values`, 826-872 `_is_ledger`, `cycle_ledgers`), with no CommonMark masking, against the repository's rule of one reader-visible representation (E-16). SPA's 16.3.0 reader counted three ledgers for one plan — the live one, a closing copy repeating it visibly and one quoting it inside a fenced `text` block — and a native wave-5 prepare was refused after a READY qualification. This repository's own terminal ledgers name their plan in the header, the shape OP-16 measures.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-17` — Read how: `python3 -B - tools/inner_redispatch.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/ledger_identity.py` — from the repository root

Value at emission: At `34b66b56`: `fenced 2; visible 2; second 2`; after this finding: `fenced 1; visible 1; second 2`

#### What to do

1. In `tools/inner_redispatch.py`, add `ledger_parent(text)`, which reads ledger identity from the reader-visible lines of the header region only (before the first `## `), through the lifecycle's one reader-visible representation: an H1 containing `ledger`, no `**Live register:**`, exactly one `**Cycle plan:**`, returning its plan or `None`.
2. Make `_is_ledger`, `cycle_ledgers`, `admit`, `amend`, `_pending_row_owner` and `pending_records` use it; a genuine second live ledger still refuses `admit`, `amend` and `ledger-init`.
3. Add one sentence to `review-cycle/SKILL.md` saying the terminator's accumulated ledger header names its live ledger under `**Live register:**` and carries no `**Cycle plan:**` (A-09); keep `review-cycle/SKILL.md` under its 48,000 B payload target.
4. Add the tests below to `tests/test_inner_redispatch.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/inner_redispatch.py`, `review-cycle/SKILL.md`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-17's reading prints `fenced 1; visible 1; second 2` at the round's result commit.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle/SKILL.md` under 48,000 B at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the fenced-copy case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `**Cycle plan:**` line below the first `## ` heading names no ledger.
- A header carrying two `**Cycle plan:**` lines is no ledger and is not counted.
- A file whose header names `**Live register:**` is a closing copy, not a live ledger.

#### Test scenarios
- **Unit:** `ledger_parent` over a live ledger, a fenced copy, a visible closing copy and a terminal ledger header.
- **Integration:** `cycle_ledgers` beside a fenced and a visible closing copy counts one ledger; with a genuine second live ledger `admit` refuses `cycle has another execution ledger`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-19

### IMPL-18: The documented scoped outcome is not a hunt

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-25`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_inner_redispatch` 78.5 s; seconds from that run, retained only to size the run.

#### Context

`protected_hunt` exempts only the three-token `/impl-verify` and `/outcome-review` forms (`tools/inner_redispatch.py` 1816-1829); the documented scoped form `/outcome-review {source} {verification} --scoped {refs}` has five tokens (`outcome-review/SKILL.md` 122-127; its writer `ScopedOutcomeAdmission.command` in `references/review-cycle-phase-contract.py` 3407-3412), so on a cycle guide it falls into the hunt branch and refuses "launch needs exact execution_budget" (E-21). `assert_verifier_readiness` runs this on both runtimes; SPA's scoped outcome preparation was refused before any native preflight and SPA wrote private patch C5.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-25` — Read how: `python3 -B - tools/inner_redispatch.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t21_scoped_outcome_hunt.py` — from the repository root; proxy: a refusal is printed by its first 62 characters; negative control: closing form (three tokens) → not a hunt

Value at emission: At `34b66b56`: `scoped OP-01: INNER_REDISPATCH: launch needs exact execution_budget {record,; scoped OP-99: INNER_REDISPATCH: launch needs exact execution_budget {record,; scoped duplicate: INNER_REDISPATCH: launch needs exact execution_budget {record,; closing form: not a hunt`; after this finding: `scoped OP-01: not a hunt`

#### What to do

1. In `tools/inner_redispatch.py`, make `protected_hunt` also exempt the five-token scoped form when its second argument is a verification and every comma-separated ref, canonicalised, is a finding of its source report, unique and non-empty; any other `/outcome-review` instruction refuses `INNER_REDISPATCH: protected outcome invocation is neither the closing form nor the scoped form` (A-17). Budgeted hunts are unchanged.
2. Add the tests below to `tests/test_inner_redispatch.py`, one of them classifying the command `ScopedOutcomeAdmission.command` produces (loaded from the phase contract by path) as not a hunt.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-25's reading prints `scoped OP-01: not a hunt`, an `INNER_REDISPATCH: protected outcome invocation …` refusal for the unknown and the duplicate ref, and `closing form: not a hunt` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the scoped-form case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A scoped ref that is not a finding of its source report refuses with the outcome-specific message.
- A repeated ref, after canonical path normalisation, refuses.
- A budgeted hunt still needs its exact `execution_budget`.

#### Test scenarios
- **Unit:** `protected_hunt` over the scoped form with a valid ref, an unknown ref, a duplicate ref and the closing form.
- **Integration:** the command `ScopedOutcomeAdmission.command` writes, run through `assert_verifier_readiness` for a cycle guide, is not refused as a hunt.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-19: The continuation proof reads its grants and ledger at its own first write, row by row

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-14`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-15`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-16`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_close_2` 292.6 s, `tests.test_inner_redispatch` 78.5 s; seconds from that run, retained only to size the run.

#### Context

`_continued_initial_attempt` (`tools/round_close.py` 5625-5700) requires exactly one `(guide, initial)` budget grant naming the failed report and reads it from the ledger at HEAD (5647-5659), while the producer `inner_redispatch.amend` admits chained grants (`tools/inner_redispatch.py` 497-521, 586-777) — OP-14. It requires the ledger's dispatch cycles sorted and contiguous (5779-5790), while `admit` applies per-row rules (planned rows at cycle 0, integration at the used cycle, hunt and repair at the used cycle or the next, never above the effective limit; 1227-1300); SPA's real ledger holds `[0,1,0,0,1,0,0,0,0,0,0,0,2,2,2,3,3,3,3]` — OP-15. It selects the ledger and grants from HEAD although its docstring says history is measured at the successor's first write (5631, 5647-5652; the cutoff is computed only at 5680-5686), and `cycle_ledgers` reads only HEAD, the index or the worktree (834-872), so a ledger-like file committed later breaks the published proof and the next `admit` refuses `cycle has another execution ledger` — OP-16 (E-16). One function carries all three, so they are one card, after IMPL-17's ledger identity.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-14` — Read how: `python3 -B - tools/round_close.py one two < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/continuation.py` — from the repository root

Value at emission: At `34b66b56`: `one: cycles [0, 1, 2], chain_head_errors []; two: cycles [0, 1, 2, 3], chain_head_errors ['progress/supersession: docs/impl-guides/initial-impl-report-20261001-1000.md changes the attempted cards, result commit or delivery round']`; after this finding: `one: cycles [0, 1, 2], chain_head_errors []; two: cycles [0, 1, 2, 3], chain_head_errors []`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-15` — Read how: `python3 -B - tools/round_close.py planned backwards < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/continuation.py` — from the repository root

Value at emission: At `34b66b56`: `planned: cycles [0, 1, 0, 2], chain_head_errors ['continuation result lacks its bounded dispatch reservation']; backwards: cycles [0, 1, 2, 1], chain_head_errors ['continuation result lacks its bounded dispatch reservation']`; after this finding: `planned: cycles [0, 1, 0, 2], chain_head_errors []`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-16` — Read how: `python3 -B - tools/round_close.py closing later-ledger < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/continuation.py` — from the repository root

Value at emission: At `34b66b56`: `closing: cycles [0, 1, 2], chain_head_errors ['progress/supersession: docs/impl-guides/initial-impl-report-20261001-1000.md changes the attempted cards, result commit or delivery round'], next admit INNER_REDISPATCH: cycle has another execution ledger; retain its original record identity; later-ledger: cycles [0, 1, 2], chain_head_errors ['progress/supersession: docs/impl-guides/initial-impl-report-20261001-1000.md changes the attempted cards, result commit or delivery round']`; after this finding: `closing: cycles [0, 1, 2], chain_head_errors [], next admit admitted; later-ledger: cycles [0, 1, 2], chain_head_errors []`

#### What to do

1. In `tools/inner_redispatch.py`, add `cycle_identity_error(kind, cycle, used, effective)` holding `admit`'s three identity rules and messages, and make `admit` call it with byte-identical refusals; add `replay_cycle_identities(text, guide, feedback, bound)`, which walks the ledger rows in order with each row's own effective limit.
2. In `tools/inner_redispatch.py`, extend `cycle_ledgers(root, parent, tree=…)` to read one full commit's tree as well as today's HEAD, index and worktree.
3. In `tools/round_close.py`, make `_continued_initial_attempt` compute its cutoff (the successor's first write; HEAD for a draft) before selecting anything, select the cycle's ledger and its grants at the cutoff with `cycle_ledgers(…, tree=<cutoff>)`, and keep only the append-only check at HEAD.
4. Replace the single-grant rule with: every `(guide, initial)` grant naming the failed report, prefix-stable across history, each committed after the original and before the result, and all of them used (`grants[-1][2] < max(cycles) <= effective`, A-08); HEAD must only extend them. Replace the sorted-and-contiguous checks with `replay_cycle_identities`. A refused continuation names its reason instead of "changes the attempted cards, result commit or delivery round".
5. Add the tests below to `tests/test_round_close_2.py` and `tests/test_inner_redispatch.py`; grant production (`amend`) is unchanged.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tools/inner_redispatch.py`, `tests/test_round_close_2.py`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-14's reading prints `one: cycles [0, 1, 2], chain_head_errors []; two: cycles [0, 1, 2, 3], chain_head_errors []` at the round's result commit.
- [ ] OP-15's reading prints `planned: cycles [0, 1, 0, 2], chain_head_errors []` and a non-empty refusal for `backwards` at the round's result commit.
- [ ] OP-16's reading prints `closing: cycles [0, 1, 2], chain_head_errors [], next admit admitted; later-ledger: cycles [0, 1, 2], chain_head_errors []` at the round's result commit.
- [ ] Every `admit` refusal text is byte-identical to the guide's base for the same input.
- [ ] The new tests pass at the round's result commit, and the chained-grant, planned-after-repair and later-ledger cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A self-consistent forged row whose cycle goes backwards is refused with a named reason.
- A grant committed after the continuation result does not change the published proof.
- A second grant that was never used is refused naming it.

#### Test scenarios
- **Unit:** `cycle_identity_error` per kind at, below and above its limit; `replay_cycle_identities` over SPA's 19-row sequence.
- **Integration:** `report_preflight.chain_head_errors` over a published continuation, then a terminal ledger naming the plan committed later: no error, and the next `admit` is admitted.

#### Dependencies
- Blocked by: IMPL-17
- Blocks: nothing

### IMPL-20: Supersession is declared by one exact sentence, and the package is read from the report's own header

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-12`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-13`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_close_2` 292.6 s, `tests.test_report_preflight` 89.4 s; seconds from that run, retained only to size the run.

#### Context

OP-12: `superseded_report` returns the first `This report supersedes` sentence in a visible `## Superseded report` section and `None` without any diagnosis for other wording (`tools/round_close.py` 3745-3753); preflight never checks the section, and the writer contract never states the sentence (`references/report-draft-preflight.md` 187-189). SPA's P1 successor used its own sentence, every preflight passed, progress counted the attempt twice and resume missed the supersession (E-15); two sentences naming two predecessors read silently as the first (E-04). OP-13: `_resume_package_tuple` reads each Goal package field through `_visible_fields` over the whole document and refuses a repeat (1922-1942, 2720-2736), so a later section quoting another document's `**First guide:**` makes the report unreadable; SPA's P1b and this repository's `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md` both refuse ("duplicate … metadata"), while `context_packet._package_tuple` already bounds its read to the header region.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-12` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t2_supersession.py` — from the repository root; proxy: preflight errors matched by the substring `Superseded report`, and `strict=True` passed only once the reader takes it; negative control: canonical → reader g-impl-guide-20261016-0504-impl-report-20261015-1928.md, preflight errors 0

Value at emission: At `34b66b56`: `spa-wording: reader none, preflight errors 0; two-claims: reader g-impl-guide-20261016-0504-impl-report-20261015-1928.md, preflight errors 0; canonical: reader g-impl-guide-20261016-0504-impl-report-20261015-1928.md, preflight errors 0`; after this finding: `spa-wording: reader refused (…), preflight errors 1; two-claims: reader refused (…), preflight errors 1; canonical: reader g-impl-guide-20261016-0504-impl-report-20261015-1928.md, preflight errors 0`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-13` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t3_package_region.py` — from the repository root

Value at emission: At `34b66b56`: `appended-document: refused (package: duplicate First guide metadata); duplicate-summary: refused (package: duplicate First guide metadata)`; after this finding: `appended-document: First guide g-impl-guide-20261008-2225.md; duplicate-summary: refused (package: duplicate First guide metadata)`

#### What to do

1. In `tools/round_close.py`, give `superseded_report` a keyword `strict=False`: strict mode refuses a non-empty visible `## Superseded report` section without exactly one `This report supersedes <path>` sentence (the path in backticks). Make `attempt_lineage`'s first read and progress's and resume's reads of the guide's own reports strict; repository-wide scans stay lenient, and SPA's committed P1b gets no artifact-bound exception (A-07).
2. In `tools/report_preflight.py`, make `draft_errors` run the strict reader on the subject report and name `Superseded report` in its error.
3. Update `references/report-draft-preflight.md` with the exact sentence.
4. In `tools/round_close.py`, add `_metadata_region(text)`: the reader-visible lines before the first `## ` heading plus the bodies of the single `## Summary` and `## Verification moment`; make `_resume_package_tuple` and its Budget state read only that region, matching fields on the visible lines without re-parsing; a repeated metadata heading or a duplicate inside the region still refuses.
5. Add the tests below to `tests/test_round_close_2.py` and `tests/test_report_preflight.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tools/report_preflight.py`, `references/report-draft-preflight.md`, `tests/test_round_close_2.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-12's reading prints `spa-wording: reader refused (…), preflight errors 1; two-claims: reader refused (…), preflight errors 1; canonical: reader g-impl-guide-20261016-0504-impl-report-20261015-1928.md, preflight errors 0` at the round's result commit.
- [ ] OP-13's reading prints `appended-document: First guide g-impl-guide-20261008-2225.md; duplicate-summary: refused (package: duplicate First guide metadata)` at the round's result commit.
- [ ] `round_close.py progress` over `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md` no longer prints `duplicate Severity floor metadata` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the SPA-wording and appended-document cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A report with no `## Superseded report` section reads as no supersession in both modes.
- A repository-wide scan meeting SPA's sentence stays lenient and returns `None`.
- A duplicate `**First guide:**` inside the report's own Summary still refuses.

#### Test scenarios
- **Unit:** `superseded_report(strict=True)` over the canonical sentence, an unrecognised sentence and two sentences; `_metadata_region` over a report quoting another package after its Summary.
- **Integration:** draft preflight over a successor whose section uses SPA's wording returns one `Superseded report` error; progress over a guide whose goal doc quotes another package reads its own package.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-21, IMPL-23

### IMPL-21: A public same-attempt successor records a supplement the committed report omitted

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-11`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_close_2` 292.6 s; seconds from that run, retained only to size the run.

#### Context

A committed implementation report is immutable, and the only same-attempt metadata successor, `round_close.py correct-head`, may change nothing but the previous verification-chain head (`tools/round_close.py` 3754-3784 `head_correction`, 4069-4130 `correct_head`) (E-14). SPA's committed P4 (`fe3f9617`) omits its `**Measurement repair supplement:**` field: IMPL-24 refuses the next such report before publication, but P4 and its paid V4 stay unreplayable on the public toolkit, and SPA's private C6 infers the supplement from prose, the inference the reader-adjudication contract forbids (E-03).

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-11` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t22b_supplement_successor.py` — from the repository root; proxy: a refusal is printed by its code before the first colon; negative control: already-named Q (a committed report whose field already names its supplement) → absent today; refused once the route exists

Value at emission: At `34b66b56`: `committed P: absent; already-named Q: absent`; after this finding: `committed P: successor supersedes docs/impl-guides/m-impl-guide-20261008-2225-impl-report-20261017-1544.md, resume reads docs/impl-guides/m-impl-guide-20261008-2225-measurement-repair-20261017-1435.md; already-named Q: refused (…)`

#### What to do

1. In `tools/round_close.py`, add `correct_supplement` and its CLI `correct-supplement --report <committed report> --supplement <path or none> --output <later-stamped successor>`, which writes the same-attempt successor adding only the `**Measurement repair supplement:**` field and a `## Superseded report` section in the exact sentence IMPL-20 makes strict, checked by a `head_correction`-style byte comparison.
2. Give it `correct-head`'s refusals: a successor already exists (committed or not), the field is already present, another guide's report, an earlier stamp. It writes the file and never stages or commits it.
3. Make resume, progress and readiness read the attempt through the successor with the same round, cost and outcomes, as they read a `correct-head` successor.
4. Add the tests below to `tests/test_round_close_2.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-11's reading prints `committed P: successor supersedes docs/impl-guides/m-impl-guide-20261008-2225-impl-report-20261017-1544.md, resume reads docs/impl-guides/m-impl-guide-20261008-2225-measurement-repair-20261017-1435.md; already-named Q: refused (…)` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the successor case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A successor differing from its report in any byte beyond the field and the section is refused by the byte comparison.
- A report whose field already names a supplement is refused.
- A second successor for the same report is refused, committed or not.

#### Test scenarios
- **Unit:** the byte comparison over a successor adding exactly the field and section, and over one changing a third line.
- **Integration:** `correct-supplement` over a committed report that named its supplement only in prose writes a successor that resume reads with that supplement, spending no extra round.

#### Dependencies
- Blocked by: IMPL-20
- Blocks: nothing

### IMPL-22: Resume replays committed scoped outcomes and closes over their reused achievements

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-18`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-19`
**Severity/Priority:** critical
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_round_close_outcome_resume` 113.4 s; seconds from that run, retained only to size the run.

#### Context

OP-18: the phase contract admits a scoped outcome on the current verification (`begin_scoped_outcome`, `finish_scoped_outcome`, `references/review-cycle-phase-contract.py` 6218-6338), but `tools/round_close.py` never calls either: the replay consumes only closing and not-read-recovery reports, a named scoped report stays pending, and `_entering_accounting` admits only IV rows (2980-3075 `_ClosingOutcomeReplay`, 3188-3370 `_replay_outcome_group`, 3688-3716) (E-17). SPA's resume then refused "O(2) cardinality/digest does not bind the reconstructed canonical set", and the outcome-resume fixture refuses `entering subject needs explicit IV finding evidence: …#EFF-01`. OP-19: after a scoped achievement the closing transition requires one `ScopedScopeChange` per scoped report and exactly the scope's fresh refs as measured (6340-6400, 6439-6481), but nothing in `tools/` produces `changed_declared_scope`, `_replay_outcome_group` calls `begin_next_outcome` without `scope_changes`, and it requires the closing report to measure every source ref (3249, 3296); outcome-review's documented closing form carries a reused scoped achievement in `## Reused scoped achievements` (`outcome-review/SKILL.md` 510-514). Replaying scoped reports without the scope-change producer would make every later closing replay refuse, so the two are one card. The phase contract's transitions already exist; its file is Agent 1's in wave 1 and this card reads it.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-18` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/g2_scoped_replay.py` — from the repository root

Value at emission: At `34b66b56`: `named=refused: resume: entering subject needs explicit IV finding evidence: docs/audits/outcome-review-source-20260101-1130.md#EFF-01; unnamed=refused: resume: entering subject needs explicit IV finding evidence: docs/audits/outcome-review-source-20260101-1130.md#EFF-01`; after this finding: `named=resumed: phase verify clean, scoped outcomes 1, queued ['outcome-review-source-20260101-1130.md#EFF-01']`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-19` — Read how: `python3 -B - tools/round_close.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/g3_closing_reuse.py` — from the repository root

Value at emission: At `34b66b56`: `reused=refused: resume/outcome: closing source, head or order does not follow the reconstructed chain; fresh=refused: resume/outcome: closing source, head or order does not follow the reconstructed chain`; after this finding: `reused=resumed: phase outcome, scoped outcomes 1`

#### What to do

1. In `tools/round_close.py`, make resume replay each committed scoped outcome report it is given (`--outcome`), in Git order after the verification it measures and before the first observation that sees its EFF refs, through `begin_scoped_outcome` and `finish_scoped_outcome`, reading its `Mode: scoped`, source, verification, measured commit, scoped findings and card evidence, with the closing replay's protected-admission, fresh-owner and EFF-accounting checks (`--outcome-accounting`).
2. Make `_entering_accounting` admit an EFF ref a replayed scoped report emitted; a committed scoped report on the cycle's verification that is not named refuses as an omitted closing report does (A-10).
3. Add `scoped_scope_changes(root, guide, admissions, closing_head)`, which derives each scoped report's `ScopedScopeChange` from its covering cards' declared `Files` and `New files` and `git diff --name-only <measured commit> <closing head>`, a trailing-slash entry matching by prefix as `plan_ownership` does and a parenthetical restriction counting as its path (A-11).
4. Make the closing replay pass those facts to `begin_next_outcome`, require the report's `## Measurements` to cover exactly the scope's fresh refs and its `## Reused scoped achievements` rows to equal the scope's reused refs, and pass the fresh refs as measured to `finish_outcome`.
5. Add the tests below to `tests/test_round_close_outcome_resume.py`, keeping `OutcomeResumeFixture` (`observation`, `admission`, `handoff`, `write`, `commit`, `closing_outcome_text`), which OP-18's and OP-19's readings import.

The source Area also names `references/review-cycle-phase-contract.py`: it is left out because this card calls its existing transitions unchanged and Agent 1 owns the file in wave 1.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-18's reading prints `named=resumed: phase verify clean, scoped outcomes 1, queued ['outcome-review-source-20260101-1130.md#EFF-01']`, and for `unnamed` a refusal naming the scoped report as omitted from the replay, at the round's result commit.
- [ ] OP-19's reading prints `reused=resumed: phase outcome, scoped outcomes 1` and, for `fresh`, a refusal that the closing outcome must measure exactly the scope's fresh refs, at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the named-scoped and reused-closing cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A scoped achievement whose covering card's declared scope changed since its measured commit must be measured afresh at closing, and a reuse row for it refuses.
- A scoped report not named to resume on the cycle's verification refuses naming it.
- A scoped report naming another verification than the one it follows refuses.

#### Test scenarios
- **Unit:** `scoped_scope_changes` over a card whose `Files` holds a trailing-slash entry and one whose declared file changed.
- **Integration:** public resume over the outcome-resume fixture with a committed scoped report that emitted EFF-01, then a closing outcome reusing its achievement.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-23: One consumer-derived readiness check runs at every hook before a paid verifier

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-08`
**Severity/Priority:** critical
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_report_preflight` 89.4 s, `tests.test_worker_terminal_record` 30.3 s, `tests.test_context_packet` 39.7 s; seconds from that run, retained only to size the run.

#### Context

The verifier blocks a report whose `**Wave gate exit status:**` lacks an entry for a guide execution wave (`references/worker-execution-protocol.md` 135-146; template `start-impl/SKILL.md` 496), but the field's only executable reader is the test helper pair `published_wave_gate_field` and `wave_gate_record_defects` sweeping the toolkit's own corpus with `waves=1` (`tests/test_worker_terminal_record.py` 1140-1194, 1390-1414), and every readiness hook — draft preflight with a root and the signer, `--before-verifier` with `assert_verifier_readiness`, `context_packet.protected_payload` — round-trips only `chain_head_errors` (`tools/report_preflight.py` 888-938, 1058-1059, 1223-1226; `tools/context_packet.py` 1229-1246) (E-13). SPA's P2 carried prose in the field, passed every preflight, and its paid fresh Astra verification stopped BLOCKED 0/64 on exactly that. The published template governs the grammar (A-04, C-06); the protocol's sentence at `references/worker-execution-protocol.md` 136 states only `wave {N}: {exit code}`. The readers move into `tools/report_preflight.py`, not `tools/worker_terminal_record.py`, because Agent 1 owns that file in wave 1 and its test module imports it.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-08` — Read how: `python3 -B - tools/report_preflight.py full < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t15_wave_status.py` — from the repository root; proxy: wave numbers matched by `\bwave (\d+)\b` in the hooks' error strings; negative control: complete (every wave with its exit and completion evidence) → draft [], before-verifier []

Value at emission: At `34b66b56`: `descriptive: draft [], before-verifier []; bare-code: draft [], before-verifier []; complete: draft [], before-verifier []`; after this finding: `descriptive: draft [1, 2, 3], before-verifier [1, 2, 3]; bare-code: draft [1, 2, 3], before-verifier [1, 2, 3]; complete: draft [], before-verifier []`

#### What to do

1. In `tools/report_preflight.py`, add `implementation_readiness_errors(text, root, artifact_path)`, which calls only consumer readers — the existing chain and lineage readers, the package tuple comparison against the report's guide (as `_guide_links` does, reading IMPL-20's region) and the wave-gate status reader — and replace `chain_head_errors` with it at the draft and signer hook and at `verifier_readiness_errors`.
2. Move `published_wave_gate_field` and `wave_gate_record_defects` from `tests/test_worker_terminal_record.py` into `tools/report_preflight.py` with their messages unchanged, and add `wave_gate_status_errors`, refusing a missing, repeated or undeclared wave. It reads the guide's waves from its plan; the field label comes out of the shipped start-impl template through `published_wave_gate_field`, which this card reads and does not change. Make `tests/test_worker_terminal_record.py` import the moved readers back.
3. In `tools/context_packet.py`, make `protected_payload` call `implementation_readiness_errors` for every `/impl-verify` payload, keeping `PROTECTED_CHAIN_HEAD_INVALID` for a chain-head error and refusing every other readiness error `PROTECTED_REPORT_NOT_READY: <errors>` before any thread or model turn.
4. Add a census test to `tests/test_report_preflight.py` pinning that every reader `resume_machine` runs on an implementation report is also run by `implementation_readiness_errors`.
5. Rewrite the sentence at `references/worker-execution-protocol.md` 136 to match the template's form, `wave {N}: {exit code} (marker present, log {N}B)` or `wave {N}: blocked — {exact reason}`, keeping the file's byte count (it reaches the delivery family's largest invocation).
6. Read the attempted set only through readers `references/finding_guard.py`'s attempted-contract census already names, so that census stays unchanged. `references/finding_guard.py` belongs to no agent this round: `tests/test_round_evidence.py`, which Agent 1 owns in wave 1, imports it.
7. The CLAUDE.md bullet naming the readers' location is updated at the release step; record its new text in the implementation report.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/report_preflight.py`, `tools/context_packet.py`, `references/worker-execution-protocol.md`, `tests/test_report_preflight.py`, `tests/test_worker_terminal_record.py`, `tests/test_context_packet.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `descriptive: draft [1, 2, 3], before-verifier [1, 2, 3]; bare-code: draft [1, 2, 3], before-verifier [1, 2, 3]; complete: draft [], before-verifier []` at the round's result commit.
- [ ] `context_packet.protected_payload` and `assert_verifier_readiness` refuse the descriptive report before any thread or model turn.
- [ ] `references/worker-execution-protocol.md` keeps its byte count.
- [ ] `tests.test_finding_guard`'s `test_every_reader_of_the_attempted_contract_is_enumerated` passes unchanged at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the descriptive and bare-code cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A report whose field names a wave the guide does not declare is refused naming it.
- A report naming one wave twice is refused.
- A committed report active at HEAD is read as history by every reader resume uses, exactly as resume reads it.

#### Test scenarios
- **Unit:** `wave_gate_status_errors` over prose, bare codes, the complete template form, a repeated wave and an undeclared wave of a committed three-wave guide.
- **Integration:** `report_preflight.py --before-verifier` and `context_packet.py protected-payload` over the descriptive report both refuse before any launch.

#### Dependencies
- Blocked by: IMPL-20
- Blocks: IMPL-24

### IMPL-24: Readiness proves `not attempted` waves and the supplement a reader adjudication owes

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-09`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-10`
**Severity/Priority:** critical
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_report_preflight` 89.4 s, `tests.test_round_close_2` 292.6 s, `tests.test_measurement_corrections` 17.7 s; seconds from that run, retained only to size the run.

#### Context

OP-09: the grammar has two legal entries per wave and the template requires one for every guide execution wave (`start-impl/SKILL.md` 496); a selective repair attempts some cards only, so SPA's P4 wrote `wave 2..9: blocked — no P4 execution was selected`, which reads as gates that could not run (E-13). The report carries its attempted set and the guide maps cards to waves, but no reader joins them. OP-10: resume reads a repair attempt's measurement corrections only from `**Measurement repair supplement:**` (`tools/round_close.py` 5137-5150), and the phase contract then requires the next verification to check exactly those corrections (`references/review-cycle-phase-contract.py` 6039-6047); a missing field reads as no corrections and no readiness hook checks it (E-14). SPA's P4 attempted IMPL-64, which V3 adjudicated as reader defect IV-07, named its supplement only in prose, passed every preflight, and its paid V4 (64/64) became unreplayable. `references/measurement-corrections.md` reaches `impl-verify` 42 B below the delivery maximum, so the obligation sentence goes into the on-demand writer contract `references/report-draft-preflight.md` instead.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-09` — Read how: `python3 -B - tools/report_preflight.py selective < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t15_wave_status.py` — from the repository root; proxy: wave numbers matched by `\bwave (\d+)\b` in the hooks' error strings; negative control: not-attempted (only the wave none of whose cards was attempted is marked) → draft [], before-verifier []

Value at emission: At `34b66b56`: `not-attempted: draft [], before-verifier []; wrongly-skipped: draft [], before-verifier []`; after this finding: `not-attempted: draft [], before-verifier []; wrongly-skipped: draft [1], before-verifier [1]`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-10` — Read how: `python3 -B - tools/report_preflight.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t22_supplement.py` — from the repository root; proxy: errors matched by the substring `Measurement repair supplement`; negative control: explicit-none → draft errors 0, before-verifier errors 0

Value at emission: At `34b66b56`: `prose-only: resume reads None, draft errors 0, before-verifier errors 0; explicit-none: resume reads None, draft errors 0, before-verifier errors 0`; after this finding: `prose-only: resume reads None, draft errors 1, before-verifier errors 1; explicit-none: resume reads None, draft errors 0, before-verifier errors 0`

#### What to do

1. In `tools/report_preflight.py`, make `wave_gate_status_errors` admit `wave {N}: not attempted` only in a selective repair, for a wave that carries cards none of which the report attempted, proven against the report's `## Card results` (the set `effective_attempted_cards` returns for a committed report and `_attempted_card_set_errors` already requires a draft's declared subset to equal) and the plan's agent lines; a wave with an attempted card, a cardless `— Integration` wave and every wave of a full attempt refuse it with the reason (A-05).
2. Rewrite `start-impl/SKILL.md`'s `**Wave gate exit status:**` template line to name the `not attempted` form for a selective repair, keeping the file's byte count; state the proof rule in `references/report-draft-preflight.md`.
3. In `tools/round_close.py`, add `attempt_measurement_corrections(root, guide, head, text)` holding resume's supplement reading, and make `resume_machine` call it with unchanged results.
4. Make `implementation_readiness_errors` call the same helper, so a named supplement is validated exactly as resume will read it, and, when the field is absent while the previous head's reader adjudications (`read_reader_adjudications`) name an attempted card, refuse `<head>#IV-nn adjudicates a reader defect for attempted <card>; record - **Measurement repair supplement:** <path> or none`; an explicit `none` passes (A-06). Update `references/report-draft-preflight.md` to state the obligation in one sentence; `references/measurement-corrections.md` is unchanged.
5. Add the tests below to `tests/test_report_preflight.py`, `tests/test_round_close_2.py` and `tests/test_measurement_corrections.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/report_preflight.py`, `tools/round_close.py`, `start-impl/SKILL.md`, `references/report-draft-preflight.md`, `tests/test_report_preflight.py`, `tests/test_round_close_2.py`, `tests/test_measurement_corrections.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `not-attempted: draft [], before-verifier []; wrongly-skipped: draft [1], before-verifier [1]` at the round's result commit.
- [ ] OP-10's reading prints `prose-only: resume reads None, draft errors 1, before-verifier errors 1; explicit-none: resume reads None, draft errors 0, before-verifier errors 0` at the round's result commit.
- [ ] `start-impl/SKILL.md` keeps its byte count and `references/measurement-corrections.md` is byte-identical to the guide's base.
- [ ] `tests.test_finding_guard`'s `test_every_reader_of_the_attempted_contract_is_enumerated` passes unchanged at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the wrongly-skipped and prose-only cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `wave {N}: not attempted` in a full attempt is refused naming the wave.
- A cardless `— Integration` wave marked `not attempted` is refused.
- A repair report whose previous head adjudicates no reader defect for its attempted cards needs no supplement field.

#### Test scenarios
- **Unit:** `wave_gate_status_errors` over a selective repair marking its only unattempted wave and one marking an attempted wave; `attempt_measurement_corrections` over a named supplement, an explicit `none` and an absent field.
- **Integration:** draft preflight and `--before-verifier` over a repair report, on SPA's P4 and V3 shapes, whose previous head adjudicates IV-07 for its attempted card and whose field is absent: one error each.

#### Dependencies
- Blocked by: IMPL-23
- Blocks: nothing

### IMPL-25: Research, mapping and drafting helpers resolve an advisory `standard` route

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-35`
**Severity/Priority:** medium
**Workstream:** D — The lifecycle core: delegated pipeline, close, continuation, replay and readiness
**Wave:** 2
**Reasoning tier:** standard
**Decision needed:** A-27 (`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md`): this card grows `references/runtime-execution.md`, which reaches the delivery family's largest invocation (`start-impl`, 238,023 B; 158 B of 1.10-floor headroom under the 262,000 B ceiling) and the review family's (`redo-code-review`, 191,687 B; 2,858 B under 214,000 B) — do you re-floor the delivery ceiling in its own commit before this growth lands, as commit `3d8e8bf` did, or keep this card's change to `references/runtime-execution.md` byte-neutral?
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_runtime_execution_contract` 164.0 s, `tests.test_launch_preconditions` 47.5 s; seconds from that run, retained only to size the run.

#### Context

`references/runtime-execution.md` Step 2 obliges the orchestrator to resolve every cardless agent from its task class through `tools/launch_preconditions.py rung` before launch (850-861), but `## Task-class routing policy` (16-36) has no class for a read-only research, code-mapping or drafting agent whose output is a claim set the orchestrator or a judgment owner re-verifies (E-30). Step 2 sends a read-only enumeration agent to `mechanical evidence gathering` (`economy`, `evidence-only`), and every semantic row is `final`, so such a helper gets a rung that does not fit, or is launched unresolved and inherits the session's model; Mateusz asked for these helpers on Sonnet if it does not weaken quality, and the orchestrator judged it does not (B-14, A-26). `rung` reads the table through `_task_class_routes`, so the row needs no Python change; `tests/test_runtime_execution_contract.py` pins the exact ordered row set (`TASK_CLASSES`) and each row's fragments (`task_class_policy_defects`). `tools/launch_preconditions.py` is imported at module scope by `tests/test_round_evidence.py`, which Agent 1 owns in wave 1, so it is left out of this card's Scope.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-35` — Read how: `python3 -B - tools/launch_preconditions.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/op35_research_rung.py` — from the repository root; proxy: a refusal is printed by its code before the first colon; negative control: semantic review (a judged class) → claude-code claude-opus-5-5/xhigh standard/promoted final, codex gpt-6.1-sol/ultra high/default final

Value at emission: At `34b66b56`: `research and drafting: claude-code RUNG_CLASS_UNKNOWN, codex RUNG_CLASS_UNKNOWN; semantic review: claude-code claude-opus-5-5/xhigh standard/promoted final, codex gpt-6.1-sol/ultra high/default final`; after this finding: `research and drafting: claude-code claude-sonnet-5-5/high standard/default advisory, codex gpt-6-luna/max standard/default advisory; semantic review: claude-code claude-opus-5-5/xhigh standard/promoted final, codex gpt-6.1-sol/ultra high/default final`

The reading's subject is the `## Task-class routing policy` table of `references/runtime-execution.md`, read by the unchanged `tools/launch_preconditions.py rung`.

#### What to do

1. Wait for the A-27 answer. If the operator re-floors the delivery ceiling, the orchestrator commits the new ceiling before this card's growth lands; otherwise keep `references/runtime-execution.md` byte-neutral.
2. Add the row `research and drafting` to `references/runtime-execution.md`'s `## Task-class routing policy`: `standard/default`, `advisory`; read-only research, code mapping and drafts whose every claim the orchestrator or a judgment owner re-verifies; it never signs, verifies, measures an outcome, plans a guide or owns a gate. Make Step 2's cardless sentence name it beside `mechanical evidence gathering`, which keeps exact enumeration and evidence transport. The judged rows (planning owner, signer, independent verification, outcome measurement, synthesis, gates, the terminal owner) are unchanged, and no model is named.
3. Add to `references/operator-intake-research.md` one pointer: a research, mapping or drafting helper resolves `tools/launch_preconditions.py rung --task-class "research and drafting"` before launch, naming the class and no model.
4. Update `TASK_CLASSES` and `task_class_policy_defects`' requirements in `tests/test_runtime_execution_contract.py` for the new row, and add a test that `rung --task-class "research and drafting"` resolves an `advisory` route on both runtimes while `semantic review` is unchanged.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/runtime-execution.md`, `references/operator-intake-research.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

The source Area also names `tools/launch_preconditions.py`: it is left out because `rung` already reads the table, and owning it would order this card before wave 1 (see Context).

#### Definition of Done
- [ ] OP-35's reading prints `research and drafting: claude-code claude-sonnet-5-5/high standard/default advisory, codex gpt-6-luna/max standard/default advisory; semantic review: claude-code claude-opus-5-5/xhigh standard/promoted final, codex gpt-6.1-sol/ultra high/default final` at the round's result commit.
- [ ] Under the A-27 answer, either the delivery ceiling commit precedes this growth or `references/runtime-execution.md` keeps its byte count.
- [ ] `tests.test_runtime_execution_contract` passes at the round's result commit with the new row in `TASK_CLASSES`.
- [ ] The new test passes at the round's result commit, and it fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `semantic review`, `independent verification`, `outcome measurement`, `synthesis/integration`, `gates` and `planning` resolve exactly as at the guide's base.
- No skill or reference names a model for the new class.

#### Test scenarios
- **Unit:** `task_class_policy_defects` over the table with the new row returns no defect, and over the table without it returns the ordered-set defect.
- **Integration:** `tools/launch_preconditions.py rung --task-class "research and drafting"` with the fixture catalogues resolves Sonnet 5.5 `high` on Claude Code and Luna `max` on Codex, both `advisory`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-26: A Codex turn's input is bounded before `thread/start`, and a verifier's deadline starts at its turn

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-22`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-24`
**Severity/Priority:** medium
**Workstream:** E — Protected Codex transport, capacity launch, same-head evidence and the terminal owner
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_codex_runtime` 21.2 s, `tests.test_codex_thread` 57.4 s, `tests.test_protected_codex_flow` 51.2 s, `tests.test_terminal_abort_recovery` 235.4 s; seconds from that run, retained only to size the run.

#### Context

OP-22: nothing compares a turn's input with the app-server's limit before `thread/start` (`tools/codex_thread.py` 505-537, `run_thread`); the only bound is the 16 MiB JSON-RPC frame (`tools/codex_runtime.py` 25), so an oversized payload is refused only by `turn/start`, after the thread exists and the protected launch slot is spent, as on SPA's first protected launch (`input_too_large`, 4,003,488 > 1,048,576) (E-18). OP-24: `FreshAppServer` sets one deadline in its constructor that bounds every request (`tools/codex_runtime.py` 75, 121-125), so `--timeout` also covers app-server start, catalogue, workspace readiness, the record and the payload before `turn/start` (`tools/protected_codex.py` 374-395); SPA's interrupted Astra/ultra verifier lost about 699 s of its 7,200 s to preparation and was aborted after 6,498 s of turn time with no report, against a measured need of 10,134 s, and the only message afterwards was `PROTECTED_LAUNCH_EXISTS: recover the existing launch`, though nothing can be recovered (E-20, C-02, C-03). `tools/terminal_recovery.py` already holds `native_status` (110-210). IMPL-16 delivered `launch-outcome`'s explicit `--timeout` in wave 2.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-22` — Read how: `python3 -B - tools/codex_thread.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t6b_turn_input.py` — from the repository root; proxy: a refusal is printed by its code before the first colon; negative control: 1,048,576 characters → requests sent ['thread/start']

Value at emission: At `34b66b56`: `1048576 chars: requests sent ['thread/start']; 1048577 chars: requests sent ['thread/start']`; after this finding: `1048576 chars: requests sent ['thread/start']; 1048577 chars: requests sent [], refused CODEX_INPUT_TOO_LARGE`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-24` — Read how: `python3 -B - tools/codex_runtime.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t14_owner_deadline.py` — from the repository root

Value at emission: At `34b66b56`: `owner seconds left at turn/start: 6501`; after this finding: `owner seconds left at turn/start: 7200`

#### What to do

1. In `tools/codex_runtime.py`, add `TURN_INPUT_MAX_CHARS = 1_048_576` and `require_turn_input(text)`, refusing `CODEX_INPUT_TOO_LARGE: <n> characters exceed the app-server turn input limit 1048576; no thread was started` (A-13); the server's own refusal stays the backstop.
2. In `tools/codex_thread.py`, make `run_thread` check before `thread/start` for every task class; in `tools/protected_codex.py`, make `launch` check the static payload before the app-server starts. The Claude Workflow route, which passes a file path, is unchanged.
3. In `tools/codex_runtime.py`, make `FreshAppServer.request` re-arm its deadline to the full `timeout` when it sends `turn/start`, so `--timeout` is the owner's working time and preparation is bounded separately by the same value (A-15).
4. In `tools/protected_codex.py`, change `PROTECTED_LAUNCH_EXISTS` to name both routes: a completed launch is collected with `--collect-native`; an aborted, failed or unknown one keeps its evidence, and the next verification is a fresh protected one on the same implementation report with a new launch context.
5. In `tools/codex_thread.py`, make `--collect-native` read the owner's status through the shared `terminal_recovery.native_status`, given the verifier's log, and refuse `PROTECTED_VERIFIER_ABORTED: <owner> <turn> aborted <at> (<reason>); no report was saved; start a fresh protected verification with a new launch context` (or `…_PENDING`, `…_UNKNOWN`); adjust `tools/terminal_recovery.py` only as far as that shared reading needs.
6. Add to `references/full-measurements.md` the zero-verdict rule — a protected verification that published nothing is retried fresh on the same implementation report, its cost kept only in retained evidence — and the measured 10,134 s data point. No `thread/resume` and no continuation type (C-02, C-03).
7. Add the tests below to `tests/test_codex_runtime.py`, `tests/test_codex_thread.py`, `tests/test_protected_codex_flow.py` and `tests/test_terminal_abort_recovery.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/codex_runtime.py`, `tools/codex_thread.py`, `tools/protected_codex.py`, `tools/terminal_recovery.py`, `references/full-measurements.md`, `tests/test_codex_runtime.py`, `tests/test_codex_thread.py`, `tests/test_protected_codex_flow.py`, `tests/test_terminal_abort_recovery.py`
- New files: none
- Dependencies: none

The source Area for OP-24 also names `tools/wave_driver.py`: it is left out here because IMPL-16 delivered that half in wave 2.

#### Definition of Done
- [ ] OP-22's reading prints `1048576 chars: requests sent ['thread/start']; 1048577 chars: requests sent [], refused CODEX_INPUT_TOO_LARGE` at the round's result commit.
- [ ] OP-24's reading prints `owner seconds left at turn/start: 7200` at the round's result commit.
- [ ] `PROTECTED_LAUNCH_EXISTS` names both routes, and `--collect-native` on an aborted owner refuses `PROTECTED_VERIFIER_ABORTED`.
- [ ] The new tests pass at the round's result commit, and the 1,048,577-character and owner-deadline cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A prompt of exactly 1,048,576 characters starts its thread as today.
- Preparation that exceeds `--timeout` still fails before `turn/start`.
- A completed owner is collected by `--collect-native` exactly as today.

#### Test scenarios
- **Unit:** `require_turn_input` at 1,048,576 and 1,048,577 characters; `FreshAppServer`'s remaining time just after `turn/start` equals `timeout` after a simulated 699 s of preparation.
- **Integration:** `protected_codex.launch` with an oversized static payload starts no app-server; `--collect-native` over a retained aborted rollout refuses `PROTECTED_VERIFIER_ABORTED` naming its owner and turn.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-27

### IMPL-27: The protected Codex launch checks capacity before the app-server starts

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-29`
**Severity/Priority:** medium
**Workstream:** E — Protected Codex transport, capacity launch, same-head evidence and the terminal owner
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_protected_codex_flow` 51.2 s; seconds from that run, retained only to size the run.

#### Context

IMPL-8 (wave 1) added `ProtectedWorkspace.capacity_readiness` and the pinned limits; nothing calls it before the owner's turn yet. `protected_codex.launch` constructs its `ProtectedWorkspace` before `FreshThreadServer` starts and calls `workspace.readiness` only after the catalogue (`tools/protected_codex.py` 374-395), so the capacity check belongs between the two, where SPA's shortfall (E-24) was knowable. This card is OP-29's launch half.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-29` — Read how: `python3 -B - tools/protected_workspace.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t9_capacity_readiness.py` — from the repository root; proxy: a refusal is printed by its code before the first colon, and the check is looked up by name; negative control: reserve 1 → absent today; admitted with the estimate once the check exists

Value at emission: At `34b66b56`: `capacity readiness before the owner turn: absent`; after this finding: `reserve 1: admitted, estimate <bytes>; reserve free: PROTECTED_CAPACITY_UNAVAILABLE`

This card's half of OP-29 is read by its own test of `tools/protected_codex.py` launch; the readiness key above moved with IMPL-8.

#### What to do

1. In `tools/protected_codex.py`, make `launch` call `workspace.capacity_readiness` with the envelope's `capacity_limits` (`protected_dispatch.envelope.capacity_limits`) when the host set them, else the pinned documented limits, before `FreshThreadServer` starts; a refusal starts no app-server and spends no launch slot.
2. Record the limits, the estimate and the free bytes in the evidence directory's `readiness.json`, and pass the same limits to the workspace so its model-call refusal compares against them.
3. Add the tests below to `tests/test_protected_codex_flow.py`; `tools/protected_workspace.py` and `references/scratch_workspace.py` are Agent 2's from wave 1 and stay as IMPL-8 left them.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/protected_codex.py`, `tests/test_protected_codex_flow.py`
- New files: none
- Dependencies: none

The source Area for OP-29 names `tools/protected_workspace.py` and `references/scratch_workspace.py`: both are left out here because IMPL-8 changed them in wave 1.

#### Definition of Done
- [ ] OP-29's reading prints `reserve 1: admitted, estimate <bytes>; reserve free: PROTECTED_CAPACITY_UNAVAILABLE` (with this repository's estimate in place of `<bytes>`) at the round's result commit.
- [ ] A protected launch whose capacity readiness refuses starts no app-server process and writes no launch record, and an admitted one writes its limits, estimate and free bytes in `readiness.json`.
- [ ] The new tests pass at the round's result commit, and the no-app-server case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An envelope without `capacity_limits` uses the pinned documented limits.
- An envelope whose `capacity_limits` differ from what a later model call carries makes that call refuse.

#### Test scenarios
- **Unit:** `launch`'s limit selection with and without `capacity_limits` in the envelope.
- **Integration:** `protected_codex.launch` over a fixture whose free space is below the estimate plus the reserve refuses `PROTECTED_CAPACITY_UNAVAILABLE` before the app-server stub is called.

#### Dependencies
- Blocked by: IMPL-8, IMPL-26
- Blocks: nothing

### IMPL-28: The same-head descriptor binds a digest, and its re-probe runs under the recorded environment

**Source:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-21`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-23`
**Severity/Priority:** critical
**Workstream:** E — Protected Codex transport, capacity launch, same-head evidence and the terminal owner
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_protected_gate_evidence` 25.6 s; seconds from that run, retained only to size the run.

#### Context

OP-21: `bind` embeds the whole pre-run snapshot in the same-head descriptor, one `{mode, sha256, git_blob}` row per tracked file (`tools/protected_gate_evidence.py` 119, 248-278), and `context_packet.protected_payload` copies it into the protected Codex verifier's prompt, while `read` uses the snapshot only for an equality check (379) (E-18). SPA's 19,549 tracked inputs made it 3,958,853 of 3,971,879 context characters and `turn/start` refused `input_too_large`; this repository's 2,174 inputs already give a 496,666-character `before`. OP-23: `read` re-probes the run's executables and selectors in the verifier's own process environment (`_identity`, 296-313) and refuses unless every recorded value equals it (449-452); PATH is always a selector and a fresh Codex verifier's shell sets its own (E-19). The sidecar and its readers exist (`round_evidence.recorded_environment`, `full_gate_reuse(environment=)`, `launch-verify --gate-environment`), and `round_evidence.full_gate_identity`, `_resolve_gate_name` and `_python_identity` already take `environ`. SPA's paid Astra/ultra verification stopped BLOCKED 0/64 after about 16 minutes on a PATH-only difference. `tools/round_evidence.py` is Agent 1's in wave 1 and imported by earlier waves' tests, so the merge helper lives in this card's file.

#### Reading at guide time

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-21` — Read how: `python3 -B - tools/protected_gate_evidence.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t6a_descriptor_size.py` — from the repository root

Value at emission: At `34b66b56`: `exit 0 schema same-head-gate-evidence-v1 tracked 2174 before_chars 496666 keys ['before', 'bound_at', 'log', 'record', 'schema']`; after this finding: `exit 0 schema same-head-gate-evidence-v2 tracked <this repository's count> before_chars <at most 1000>`

`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-23` — Read how: `python3 -B - tools/protected_gate_evidence.py < /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/next-round-1640/readings/t8_recorded_environment.py` — from the repository root; proxy: `inspect.signature` selects only the call form, passing the recorded environment once `_identity` takes it, while the printed equality is the real predicate's; negative control: a sidecar whose PATH was changed after the run → changed sidecar refused: True

Value at emission: At `34b66b56`: `protected identity equal: False ; differing: ['PATH'] ; gate-reuse v3 mismatches under recorded env: [] ; changed sidecar refused: True`; after this finding: `protected identity equal: True ; differing: [] ; gate-reuse v3 mismatches under recorded env: [] ; changed sidecar refused: True`

#### What to do

1. In `tools/protected_gate_evidence.py`, make `bind` emit `same-head-gate-evidence-v2`, whose `before.state` holds `tracked_input_count` and `tracked_inputs_sha256` (SHA-256 of the inventory's canonical JSON) instead of the inventory, after its unchanged full comparison; make `read` compare the recomputed digest for v2 and still read v1 for one release (A-13).
2. Add `recorded_environ(values)` to `tools/protected_gate_evidence.py`: the process environment without the recorded names, plus the recorded non-null values — the merge `round_evidence.full_gate_reuse` applies, which stays unchanged.
3. Make `bind` bind the run's `<log>.environment.json` as `environment: {path, sha256}` once `round_evidence.recorded_environment` admits it; make `read` re-read and digest-check that file and run `_identity(…, environ=recorded_environ(values))`, threading it to `full_gate_identity`, `_resolve_gate_name` and the interpreter snippet; a run without a sidecar reads as today (A-14).
4. Add to `references/full-measurements.md` that the descriptor is v2 (digest, not inventory), v1 stays readable for one release, and the protected re-probe runs under the recorded environment.
5. Add the tests below to `tests/test_protected_gate_evidence.py`, updating its fixtures that mutate `descriptor["before"]` to the v2 shape and keeping a v1 case.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/protected_gate_evidence.py`, `references/full-measurements.md`, `tests/test_protected_gate_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-21's reading prints `exit 0 schema same-head-gate-evidence-v2 tracked <this repository's count> before_chars <at most 1000>` at the round's result commit, with `before_chars` at most 1000.
- [ ] OP-23's reading prints `protected identity equal: True ; differing: [] ; gate-reuse v3 mismatches under recorded env: [] ; changed sidecar refused: True` at the round's result commit.
- [ ] A test pins that `recorded_environ` and `round_evidence.full_gate_reuse(environment=…)` admit the same sidecar and refuse the same changed one.
- [ ] The new tests pass at the round's result commit, and the v2-size and PATH-prefixed cases fail against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A v1 descriptor bound before this card is still read and compared in full.
- A v2 descriptor whose recomputed inventory digest differs refuses.
- A sidecar changed after the run refuses, and a run with no sidecar reads in the verifier's own environment as today.

#### Test scenarios
- **Unit:** `bind`'s `before` for 10 and 10,000 synthetic tracked inputs stays under 1,000 characters; `recorded_environ` over a sidecar with a null value.
- **Integration:** `read` under a PATH-prefixed shell with the run's sidecar returns identity equal; the same with a sidecar whose PATH was changed after the run refuses.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-29: A promoted-profile package's Codex terminal owner resolves the decided pair

**Source:** `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01`
**Severity/Priority:** low
**Workstream:** E — Protected Codex transport, capacity launch, same-head evidence and the terminal owner
**Wave:** 3
**Reasoning tier:** standard
**Decision needed:** IV-01's inherited requirement: which pair does a promoted-profile package's Codex terminal owner resolve — (A) Sol 6.1 at `ultra` for both package profiles, as `tools/terminal_owner._resolved_pair` does today and as the Claude route resolves Opus 5.5 for both profiles (`_resolved_pair` maps a default package to `high/default`, Opus 5.5 `max`, and a promoted one to `standard/promoted`, Opus 5.5 `xhigh`; neither reaches a high promoted rung), with Astra kept for a judged `high/promoted` route after a recorded failure as 16.3.1's OP-01 requires; or (B) Astra for a promoted package by resolving it `high/promoted`, so the Codex `high` promoted rung serves the package profile as the IV's second option and the standing "Codex `high` promoted rung = Astra" rule read for the package profile would have it?
**Test baseline:** `Ran 5426 tests in 2114.8s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `34b66b56c6d9417401504530b9c288afb4e77e4e` (log SHA-256 `96f0244e947d891ff7aee170f02e354b7af4f27b2b48b0914832684969b559a6`), the 16.3.1 release's official gate; the guide's base `f3ef13fe539c5443f50dc81d9ad08d8600f02199` differs from it only in this round's source report. Modules: `tests.test_terminal_owner` 844.9 s; seconds from that run, retained only to size the run.

#### Context

16.3.1's IMPL-1 moved the Codex judgment floor to `high/default`; its edge case kept a promoted-profile package's Codex terminal owner on Astra, but `_resolved_pair` (`tools/terminal_owner.py` 903-941) maps a promoted package to `standard/promoted`, which the floor lifts to `high/default`, so both profiles resolve `gpt-6.1-sol/ultra`, and the writer rewrote the pinning test to Sol for both (`test_codex_terminal_uses_sol_at_runtime_floor_for_both_profiles`) without recording a deviation. The verification carried this as IV-01 (low, reachable through `round_close.py terminal` for a Codex package whose Start profile is `promoted`), recommending that the inherited requirement be decided first. On Claude the same function resolves Opus 5.5 for both package profiles (`max` for a default package, `xhigh` for a promoted one, read from the advisory table at the guide's base), which is why option A mirrors Claude and option B makes the Codex package profile select a high promoted rung that Claude's package profile never selects.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01` — From the repository root: `python3 -c 'import json,tempfile,pathlib;from types import SimpleNamespace as N;from tools import terminal_owner as t;from tests.test_launch_preconditions import model_catalogue_fixture as k;p=pathlib.Path(tempfile.mkdtemp())/"c.json";p.write_text(json.dumps(k()));print({s:"/".join(t._resolved_pair({"execution_runtime":"codex","catalogue":str(p)},N(terminal_package_context=N(start_profile=s)))) for s in ("default","promoted")})'`

Value at emission: At `edbc0d4edf5c9e2c83b00b7d92af83a0d996ff4f`: `{'default': 'gpt-6.1-sol/ultra', 'promoted': 'gpt-6.1-sol/ultra'}` (at `8a74099ef0cfeeb94970e196b2804df7441cd3d6` both `gpt-6-astra/ultra`; IMPL-1's edge case expects `promoted` at `gpt-6-astra/ultra`)

The reading's subject is `_resolved_pair` in `tools/terminal_owner.py`.

#### What to do

1. Wait for the operator's answer to the decision above; implement exactly that branch.
2. Answer A: change no product byte. Keep `test_codex_terminal_uses_sol_at_runtime_floor_for_both_profiles` and add one exact `assertEqual` test in `tests/test_terminal_owner.py` that a judged `high/promoted` Codex terminal route still resolves `gpt-6-astra/ultra`; record in the implementation report that the reading was already at the decided target.
3. Answer B: change `_resolved_pair` in `tools/terminal_owner.py` so a promoted package resolves `high/promoted` on Codex (Astra at its strongest accepted effort) while a default package keeps `high/default` (Sol 6.1); the Claude route is byte-identical in what it resolves. Rewrite the pinning test in `tests/test_terminal_owner.py` to one pair per profile and add a catalogue-without-Astra refusal test.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/terminal_owner.py`, `tests/test_terminal_owner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Answer A: IV-01's reading prints `{'default': 'gpt-6.1-sol/ultra', 'promoted': 'gpt-6.1-sol/ultra'}` and `tools/terminal_owner.py` is byte-identical to the guide's base at the round's result commit. Answer B: IV-01's reading prints `{'default': 'gpt-6.1-sol/ultra', 'promoted': 'gpt-6-astra/ultra'}` at the round's result commit.
- [ ] The new tests pass at the round's result commit; under answer B the promoted-profile case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A Claude package of either profile resolves exactly the pair it resolves at the guide's base.
- Under answer B, a catalogue without Astra refuses by name and never falls back to Sol.

#### Test scenarios
- **Unit:** `_resolved_pair` per runtime and package profile from the test catalogue offering Astra and Sol 6.1.
- **Integration:** `round_close.py terminal` for a Codex package per Start profile launches the decided owner pair.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Process-local success memo keyed by full SHAs and canonical digests, never caching a refusal (`clear_derivation_cache`) | IMPL-1, IMPL-2 | `tools/round_evidence.py`, `tools/worker_terminal_record.py` | IMPL-1, IMPL-2, IMPL-3 |
| The wave gate's overlap rule is the collector's `_writer_precedes` proof, per agent | IMPL-3 | `tools/worker_terminal_record.py`, `tools/round_evidence.py` | IMPL-3 |
| `capacity_refusal` shared by the allocator and protected readiness | IMPL-8 | `references/scratch_workspace.py`, `tools/protected_workspace.py` | IMPL-8, IMPL-27 |
| `final_block_lines` as the one relayed-final-block reader | IMPL-10 | `tools/workflow_codex.py` | IMPL-10 (generated Workflow, `stage_due`) |
| `ledger_parent` as the one reader-visible ledger identity | IMPL-17 | `tools/inner_redispatch.py` | IMPL-17, IMPL-19 |
| `implementation_readiness_errors`: one consumer-derived readiness check at every hook | IMPL-23 | `tools/report_preflight.py` | IMPL-23, IMPL-24, `tools/context_packet.py` |
| `attempt_measurement_corrections` shared by resume and readiness | IMPL-24 | `tools/round_close.py` | IMPL-24 |
| `require_turn_input` before any Codex thread | IMPL-26 | `tools/codex_runtime.py` | IMPL-26 |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Every agent is `standard` and runs through the delegated Codex pipeline on `gpt-6-luna` at `max` under the operator's executor act `docs/audits/operator-decisions-20261018-2055-codex-delegation.md#X-02` (economy and standard). Wave 2 waits for the A-27 answer on IMPL-25 and wave 3 for the IV-01 answer on IMPL-29; wave 1 launches without either. Within an agent, cards run in the listed order.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Collection, provenance, plan ownership and the phase contract** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 — files: `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tests/test_round_evidence.py`, `references/historical-reader-adjudication.md`, `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: Probe runner and managed-workspace capacity** — IMPL-6, IMPL-7, IMPL-8 — files: `tools/probe_runner.py`, `tests/test_probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py`, `references/scratch_workspace.py`, `tools/protected_workspace.py`, `references/managed-probe-worktrees.md`, `tests/test_protected_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: Review evidence** — IMPL-9 — files: `tools/review_evidence.py`, `tests/test_review_evidence.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (single agent; after wave 1)
- Relation forced by: a card's test reads a file it does not own — the wave-2 test modules import `tools/round_evidence.py` and `tools/worker_terminal_record.py` (Agent 1), and `tests/test_runtime_execution_contract.py` imports `references/scratch_workspace.py` and `tools/probe_runner.py` (Agent 2); IMPL-22's tests drive `references/review-cycle-phase-contract.py` (Agent 1) through replay
- **Agent 4 — Workstream D: The lifecycle core: delegated pipeline, close, continuation, replay and readiness** — IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25 — files: `tools/workflow_codex.py`, `tools/delegated_routing.py`, `tools/wave_driver.py`, `tools/concurrent_test_run.py`, `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/report_preflight.py`, `tools/context_packet.py`, `references/execution-cost-controls.md`, `references/implementation-report-authorship.md`, `references/report-draft-preflight.md`, `references/worker-execution-protocol.md`, `references/runtime-execution.md`, `references/operator-intake-research.md`, `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py`, `tests/test_delegated_routing.py`, `tests/test_tier_honouring.py`, `tests/test_wave_driver.py`, `tests/test_concurrent_test_run.py`, `tests/test_round_close.py`, `tests/test_inner_redispatch.py`, `tests/test_round_close_2.py`, `tests/test_report_preflight.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_worker_terminal_record.py`, `tests/test_context_packet.py`, `tests/test_measurement_corrections.py`, `tests/test_runtime_execution_contract.py` — complexity: XL — reasoning: standard

### Guide execution wave 3 (single agent; after wave 2)
- Relation forced by: a card's test reads a file it does not own — `tests/test_codex_thread.py` and `tests/test_protected_codex_flow.py` import `tools/wave_driver.py`, `tools/report_preflight.py` and `tools/context_packet.py`, `tests/test_terminal_abort_recovery.py` and `tests/test_terminal_owner.py` import `tools/round_close.py`, and `tests/test_protected_gate_evidence.py` imports `tools/context_packet.py` (Agent 4); dependency — IMPL-27 is blocked by IMPL-8
- **Agent 5 — Workstream E: Protected Codex transport, capacity launch, same-head evidence and the terminal owner** — IMPL-26, IMPL-27, IMPL-28, IMPL-29 — files: `tools/codex_runtime.py`, `tools/codex_thread.py`, `tools/protected_codex.py`, `tools/terminal_recovery.py`, `tools/protected_gate_evidence.py`, `tools/terminal_owner.py`, `references/full-measurements.md`, `tests/test_codex_runtime.py`, `tests/test_codex_thread.py`, `tests/test_protected_codex_flow.py`, `tests/test_terminal_abort_recovery.py`, `tests/test_protected_gate_evidence.py`, `tests/test_terminal_owner.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 9 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 16 | XL | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 4 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`. The integration writer re-records the context figures once (two passes, `context_budget_rerecord.py apply --advance-provenance`) for the mandatory-path growth of `review-cycle/SKILL.md` (IMPL-17), `references/operator-intake-research.md` and `references/runtime-execution.md` (IMPL-25); if A-27 is answered with a re-floor, the ceiling commit lands before IMPL-25's growth is integrated. CLAUDE.md's recorded context figures and the reader-location bullet IMPL-23 moves are updated at the release step, after running CLAUDE.md's readers.

## Handoff
- Source: `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md`, `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md`
- Scope: `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12,OP-13,OP-14,OP-15,OP-16,OP-17,OP-18,OP-19,OP-20,OP-21,OP-22,OP-23,OP-24,OP-25,OP-26,OP-27,OP-28,OP-29,OP-30,OP-31,OP-32,OP-33,OP-34,OP-35,OP-36,OP-37,OP-38}`, `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01`, `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `f3ef13fe539c5443f50dc81d9ad08d8600f02199`, whose code tree equals the source's emission head `34b66b56c6d9417401504530b9c288afb4e77e4e` and the IV readings' head `edbc0d4edf5c9e2c83b00b7d92af83a0d996ff4f`
- Next: `/start-impl docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md`
