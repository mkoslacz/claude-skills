# Implementation guide — B-13 subtractive simplification, cycle unblockers, CPU slot pool and cost discipline

**Toolkit version:** 16.12.88
**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md`
**Generated:** 2026-12-13 22:30:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261213-2205.md`
**Acceptance sweep:** none

## Triage notes

All seven findings clear the `low` filter and map in order to IMPL-1 through IMPL-7. The original requirements live in `docs/specs/b13-simplification-unblockers-slots-and-cost-20261213-1915.md`; the source's B-08 row binds every card. All seven source commands reproduced their emission values at the planning base `39902b7bc900ede98266bd3a6af6df37f66ef06e`. The cycle uses the low floor, the default profile, 5 rounds and K=2. This guide declares one initial admission.

- **Extra source on IMPL-4.** The operator's request for this cycle orders `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08` cited on the OP-04 card so its verification also closes that finding. At the planning base `finding_guard.py open` lists it `verification open` (`partial` in all five verifications of `docs/impl-guides/b12-impl-guide-20261213-1012.md#IMPL-8`) and lists no other open ref of that report and no `IV-nn` of that guide: the five verifications emitted none, so there is no card-bound IV to add. IMPL-4 is the only non-superseded card planning it, so a `verified` IMPL-4 closes both refs. The B-12 report is not a root of this cycle and joins neither the guide-level Source nor the outcome queue.
- **The B-12 reading is superseded by design.** `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08`'s own `Read how` reads `True True True True True` at the planning base. Its second key feeds `classify_worker_sandbox_eperm` a free-text `PermissionError` line. `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-04` orders that free-text matching deleted, so after IMPL-4 that key reads `False` and the B-12 row can no longer reach its recorded target. IMPL-4 carries the B-12 requirement's meaning (a worker's read denial is told apart from a logic failure, routed to an actionable recovery and spends no logic retry) and measures it with the B-13 reading. The B-12 row stays a recorded baseline only.
- **Convergence gate — `ratified at attempted=5`.** Lines for the worker read-denial subject: B-12, card `docs/impl-guides/b12-impl-guide-20261213-1012.md#IMPL-8`, one Review Cycle, five executed delivery rounds, each changing `tools/wave_driver.py` and its tests, each recorded `partial` (verifications `…-1211`, `…-1453`, `…-1609`, `…-1724`, `…-1838`); the cycle stopped at its round bound and the subject re-entered as this source's OP-04, a fresh finding. Counted per Review Cycle that is 1 attempted cycle; counted per executed round, conservatively, it is 5. The gate's question was already put to and answered by the operator with that history in view: the source finding itself records the five failed rounds, its `G-DECISION` row is `cleared`, and the operator's request for this cycle orders the attempt again with a changed mechanism. That answer is recorded here as `ratified at attempted=5`. It holds while the count is 5 and fires again if IMPL-4 does not close the subject.
- **Other subjects: attempted cycles 0.** Budget replay: `docs/impl-guides/b12-impl-guide-20261213-1012.md#IMPL-3` closed `verified` in round 2 and named only `observe` and `resume`; converged. Resolved prior IVs: `…#IMPL-7` closed `verified` in round 1; converged. Host gate classes: `…#IMPL-4` closed `verified` in round 4; converged, and this source's OP-03 is the next attempt. Global-gate resumption: last changed by `58ae2997`, `130445e0`, `6ac325eb` and `679a44f8`, each converged, none naming a stop before verification. Launch floor replay: B-11 converged and never carded the loop's removal. Gate-run interpreter identity, orchestrator defaults and the convergence rule were never carded. No subject reaches three attempted cycles or two ending in a fresh finding beyond the ratified one.
- **Paperwork gate.** Every listed cycle changed tools or tests. Zero paperwork cycles.
- **OP-01 names a subcommand in the wrong module.** `repair-preflight` is a subcommand of `tools/round_evidence.py`, whose `repair_preflight` calls `round_close.resume_machine` twice. `python3 tools/round_close.py repair-preflight --help` exits 2 at the base with empty stdout, which is why the reading's second key is `False`. The source names `tools/round_close.py repair-preflight` and reads it there, and it requires the approval to admit round N+1 end to end. IMPL-1 therefore plans both: the flag on the real command, and a forwarding `repair-preflight` entry in `tools/round_close.py` sharing one argument declaration. Nothing is narrowed and no decision is owed. The planner reports the discrepancy to the coordinator.
- **OP-06 meets three standing readers.** `test_cards_and_execution_plans_carry_no_vendor_model_name` refuses any calibrated model token in `impl-guide/SKILL.md`. `tests/test_falsifiable_card_contract.py` and `tests/test_review_cycle_change_brief_contract.py` refuse one in `review-cycle/SKILL.md`. `test_the_adapter_resolves_tiers_against_the_live_environment` admits one in `references/runtime-execution.md` only inside the dated advisory calibration. None of the three skills prints a Codex launch command today. IMPL-6 keeps those readers intact: the literal pairs live once in the advisory calibration and in `handover/SKILL.md`, which no reader sweeps, and the other two skills emit the command with the pair that rule resolves. The planner reports this resolution to the coordinator.
- **Operator decision `ORCH-01`.** `docs/audits/operator-decisions-20261213-2226-b13-claude-orchestrator-default.md` records the operator's 2026-12-13 addition, relayed by the coordinator before this plan was written: the Claude Code default orchestrator is named beside the Codex one. It binds IMPL-6 and adds no finding.
- **Standing rule G-435.** The operator's feedback memory `consumer-repos-read-only` requires every consumer-defect fix to carry a chain cell through `cycle_complete` in both layouts. OP-01 and OP-02 are Cheatboard defects, so IMPL-2 registers their combined shape in `CHAIN_MATRIX`. The consumer repository is read-only evidence and no test reads it.
- **Tiers.** IMPL-2 is high: it rewrites the resumption-act contract across `tools/global_gate_resumption.py`, `tools/round_close.py` and the phase oracle. IMPL-3 is high: one weighted slot pool replaces the two-file lock contract that the runner, the dispatcher, the evidence runner and the protected workspace consume. IMPL-4 is high on recorded evidence: it repeats a card that recorded `partial` five times. IMPL-1, IMPL-5, IMPL-6 and IMPL-7 are standard, with closed designs and deterministic tests.
- **Baseline.** A fresh whole-tree run at the clean planning base `39902b7bc900ede98266bd3a6af6df37f66ef06e` printed `Ran 7333 tests in 417.2s across 193 modules (0 failed)`, an empty `Failing records:` set and `LANE modules=11 differential=0 held=0 stale=0 flaky=0`, exit 0. It matches the 7,333 of 193 the last B-12 verification recorded at `ef0f4f7613d095dfc25cfc385b5e0901b5e6ce01`. The seconds only size the run. A new complete run is required for verification.

## Boundaries for every card

Use only `/Users/botmateusz/workspaces/claude/claude-skills-b13` on `claude/b13-simplification-unblockers-slots-and-cost-20261213`. Keep any admitted wave checkouts under its `.plumbrule/tmp.noindex/waves/`. Run repository Python as `tools/plumbrule-env python3 …`. Leave main, `./install.sh`, `version.txt`, `CHANGELOG.md`, pushes, tags and committed lifecycle evidence outside this work. No new skill, no cap or ceiling increase, no release act.

**Subtractive package.** Orchestration code reads 4,364,861 B against the 4,420,000 B cap at the base and must end lower. IMPL-3 and IMPL-4 delete more than they add; no card adds a parser of free text, shell text or wrapper scripts.

**Tests.** A test may be removed only when its whole subject is code its card's source orders deleted: the flag-table classifier (IMPL-3), the traceback parser (IMPL-4), the `git show` replay (IMPL-5). The writer lists each removed test identity with the deleted symbol it exercised, and the implementation report repeats that list under `## Deviations from plan`. Every other test identity and assertion survives unweakened. The census may fall below the baseline only by those listed removals.

**Skill bytes.** The 48,000 B target and 50,000 B hard cap stand, and `tools/skill_payload_budget.py` warns below 500 B of headroom, so every skill ends at or under 47,500 B. At the base that leaves 51 B for `review-cycle/SKILL.md` (47,449 B), 79 B for `impl-verify/SKILL.md` (47,421 B), 563 B for `start-impl/SKILL.md` (46,937 B) and 799 B for `impl-guide/SKILL.md` (46,701 B). A card that adds more than its room first moves a self-contained block of that skill into the on-demand reference the card names, leaving a conditional citation. A block pinned by a test outside the card's own files is not a candidate. The largest skill stays at or above 45,455 B. A new citation from a skill is conditional and never joins its mandatory path.

**Review-family window.** `references/review-lifecycle.md` and `references/runtime-execution.md` both sit on the `review` family's mandatory path, which reads 193,924 B against a 214,000 B ceiling. The fixture's floor rule holds only up to 194,545 B, so the two files may grow by 621 B combined. IMPL-7 takes at most 250 B net on `references/review-lifecycle.md`. IMPL-6 takes what the live window then leaves on `references/runtime-execution.md`, at least 350 B. Anything larger is offset in the same file by the same card. Read the live window with the family one-liner in `CLAUDE.md` `## Gotchas`. No author owns generated context figures.

Each reading comes from its exact source row. Run the command from the toolkit root and record the actual output. Integration owns the combined measurements and checks named below. The critical-path record declares no running application.

## Cards

### IMPL-1: Admit a proven below-floor IV resolution and honour budget approvals in repair preflight

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — cycle state and resumption
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

A repair verification can list an IV under `## Resolved prior IVs` only when that IV is open target work. An IV the cycle already admitted and holds below the severity floor is refused there even when every card it names is freshly verified. Separately, an approved budget increase is replayed by `observe` and `resume` but not by the preflight that admits the next attempt.

#### Reading at guide time

`python3 -c "import ast,pathlib as P,subprocess as S,sys;tree=ast.parse(P.Path('references/review-cycle-phase-contract.py').read_text(encoding='utf-8'));fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_accept_verification');for_resolved=[n for n in ast.walk(fn) if isinstance(n,ast.For) and isinstance(n.iter,ast.Call) and any(isinstance(a,ast.Name) and a.id=='resolved' for a in n.iter.args)];names={n.id for f in for_resolved for n in ast.walk(f) if isinstance(n,ast.Name)}.union({n.attr for f in for_resolved for n in ast.walk(f) if isinstance(n,ast.Attribute)});r=S.run([sys.executable,'tools/round_close.py','repair-preflight','--help'],capture_output=True,text=True);print(bool(names.intersection({'held_below_floor','_below_floor_ivs','admitted_iv_cards','_admitted_iv_cards'})),{'--budget-amendment'}.issubset(r.stdout.split()))"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-01` — Read how: `python3 -c "import ast,pathlib as P,subprocess as S,sys;tree=ast.parse(P.Path('references/review-cycle-phase-contract.py').read_text(encoding='utf-8'));fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_accept_verification');for_resolved=[n for n in ast.walk(fn) if isinstance(n,ast.For) and isinstance(n.iter,ast.Call) and any(isinstance(a,ast.Name) and a.id=='resolved' for a in n.iter.args)];names={n.id for f in for_resolved for n in ast.walk(f) if isinstance(n,ast.Name)}.union({n.attr for f in for_resolved for n in ast.walk(f) if isinstance(n,ast.Attribute)});r=S.run([sys.executable,'tools/round_close.py','repair-preflight','--help'],capture_output=True,text=True);print(bool(names.intersection({'held_below_floor','_below_floor_ivs','admitted_iv_cards','_admitted_iv_cards'})),{'--budget-amendment'}.issubset(r.stdout.split()))"` — from the toolkit root

Value at emission: `False False` at `0329f04`; target: `True True`

Reading subject: `references/review-cycle-phase-contract.py`.

#### What to do

1. In `_accept_verification`, look each resolved ref up across the open target bindings and the held below-floor bindings, the way `_admitted_iv_cards` already does. A proven resolved below-floor IV leaves the held set. Keep its exact original card binding, the holistic-IV refusal, the carried-and-resolved refusal and the fresh `CardOutcome.VERIFIED` proof for every bound card. A below-floor IV never becomes target work through this path, and the carry, downgrade and replan rules stay as they are.
2. Add repeatable `--budget-amendment <path>` to `tools/round_evidence.py repair-preflight` and pass the paths into both `round_close.resume_machine` calls behind `repair_preflight`. Expose the same act as `tools/round_close.py repair-preflight`, forwarding to that implementation with one shared argument declaration.
3. Cover a valid below-floor resolution, and an unknown IV, an unverified bound card and a holistic IV each still refused. Cover an approved amendment flowing through `observe`, `resume` and `repair-preflight` on both entry points.
Reuse: `_admitted_iv_cards`, `_below_floor_iv_refs`, `resume_machine(budget_amendments=…)`, `_budget_flags` and the `--budget-amendment` argument `observe` and `resume` declare.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_evidence.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib as P,subprocess as S,sys;tree=ast.parse(P.Path('references/review-cycle-phase-contract.py').read_text(encoding='utf-8'));fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_accept_verification');for_resolved=[n for n in ast.walk(fn) if isinstance(n,ast.For) and isinstance(n.iter,ast.Call) and any(isinstance(a,ast.Name) and a.id=='resolved' for a in n.iter.args)];names={n.id for f in for_resolved for n in ast.walk(f) if isinstance(n,ast.Name)}.union({n.attr for f in for_resolved for n in ast.walk(f) if isinstance(n,ast.Attribute)});r=S.run([sys.executable,'tools/round_close.py','repair-preflight','--help'],capture_output=True,text=True);print(bool(names.intersection({'held_below_floor','_below_floor_ivs','admitted_iv_cards','_admitted_iv_cards'})),{'--budget-amendment'}.issubset(r.stdout.split()))"` prints `True True`.
- [ ] reading: `python3 tools/round_evidence.py repair-preflight --help` lists `--budget-amendment` and exits 0.
- [ ] judgment: A below-floor IV whose bound cards are all freshly verified is admitted as resolved and leaves the held set. An unknown IV, an unverified bound card, a holistic IV and a ref both carried and resolved are each refused with the existing reason. The cycle's target set gains no ref.
- [ ] judgment: With five rounds spent under a bound of five, a committed approval raising the bound admits round six through `repair-preflight`; without the flag the same call still reads `BOUND`. Both entry points return the same result for the same inputs.
- [ ] judgment: `python3 -m unittest tests.test_review_cycle_phase_contract tests.test_round_close tests.test_round_close_2 tests.test_round_evidence` passes with no test removed.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`.

#### Edge cases

- A resolved below-floor IV that a downgrade in the same report names stays target work and is refused as resolved.
- An amendment file that is uncommitted or lowers the bound is refused by `repair-preflight` exactly as `resume` refuses it.

#### Test scenarios

- **Unit:** A medium-floor machine holding a low IV bound to one card accepts a verification that resolves it once that card is verified, and refuses it when the card is `partial`.
- **Integration:** One fixture runs `observe`, `resume` and `repair-preflight` with the same committed approval and reads the raised bound in all three. Dropping the flag from the last call reads `BOUND`.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: Resume a round stopped at the global gate before verification

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — cycle state and resumption
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

Since `same-head-gate-before-verify`, a round can stop at the global gate before any verification report exists for that attempt. The resumption act reader demands a committed blocked verification, so such a stop has no lawful continuation.

#### Reading at guide time

`python3 -c "import ast,pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import global_gate_resumption as GGR;tree=ast.parse(P.Path('tools/global_gate_resumption.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};rc=P.Path('review-cycle/SKILL.md');C={c.content for t in MarkdownIt().parse(rc.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(len(GGR.KINDS)==3,{'Blocked terminal ledger'}.issubset(strs),{'pre-verify-global-gate-resumption'}.issubset(C),rc.stat().st_size<=48000)"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-02` — Read how: `python3 -c "import ast,pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import global_gate_resumption as GGR;tree=ast.parse(P.Path('tools/global_gate_resumption.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};rc=P.Path('review-cycle/SKILL.md');C={c.content for t in MarkdownIt().parse(rc.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(len(GGR.KINDS)==3,{'Blocked terminal ledger'}.issubset(strs),{'pre-verify-global-gate-resumption'}.issubset(C),rc.stat().st_size<=48000)"` — from the toolkit root

Value at emission: `True False False True` at `0329f04`; target: `True True True True`

Reading subject: `tools/global_gate_resumption.py`.

#### What to do

1. Extend the existing act, keeping exactly three kinds. `Blocked verification` may be absent, or read `none — pre-verify stop`, only when the act binds a committed `Blocked terminal ledger` with its commit and SHA-256. That ledger must record `stop_reason: global gate` and `phase_at_stop: verify` and carry no fresh verification verdict for the blocked attempt. The act still binds `Latest implementation` with commit and SHA-256, `Guide`, `Round bound`, `Failed global checks`, `Status: approved` and `Operator message`.
2. Carry the pre-verify form through `tools/round_close.py`, `tools/round_evidence.py repair-preflight` and the phase oracle. Import no verdict from the blocked attempt, keep every earlier verified verdict, and spend the next delivery round under the effective bound, budget approvals included.
3. Refuse a forged, uncommitted, mutated or mismatched ledger or report, and refuse a ledger written after a verification of that attempt exists.
4. Document `pre-verify-global-gate-resumption` in `review-cycle/SKILL.md` in two or three lines, within the skill byte boundary. Move a self-contained block to `references/review-cycle-scheduling.md` when room is needed.
5. Add replay and negative-control tests, and one anonymized combined Cheatboard replay: pre-verify stop, act, repair verification resolving a below-floor IV, `observe`, `resume`, `repair-preflight` under an approval. Register that shape in `CHAIN_MATRIX` for both layouts with this source's `#OP-01` and `#OP-02` as provenance.
Reuse: `read`, `binding_acts`, `_committed_text` and `_committed_blob` already validate committed bytes; `GlobalGateResumption` already carries the act into the oracle.

#### Scope

- Files: `tools/global_gate_resumption.py`, `tools/round_close.py`, `tools/round_evidence.py`, `references/review-cycle-phase-contract.py`, `review-cycle/SKILL.md`, `references/review-cycle-scheduling.md`, `tests/test_global_gate_resumption.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import global_gate_resumption as GGR;tree=ast.parse(P.Path('tools/global_gate_resumption.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};rc=P.Path('review-cycle/SKILL.md');C={c.content for t in MarkdownIt().parse(rc.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(len(GGR.KINDS)==3,{'Blocked terminal ledger'}.issubset(strs),{'pre-verify-global-gate-resumption'}.issubset(C),rc.stat().st_size<=48000)"` prints `True True True True`.
- [ ] judgment: A pre-verify act binding a committed ledger and implementation report continues the cycle into the next round with zero imported verdicts and every earlier verified card kept. The same act with a ledger that records another stop reason, another phase, a verification verdict for the attempt, a wrong digest or an uncommitted path is refused before any state changes. An act with neither a blocked verification nor a ledger is refused.
- [ ] judgment: The existing three kinds and both scopes read as before, and every existing resumption test passes unchanged.
- [ ] judgment: The combined replay reaches `cycle_complete` in both layouts and is a `CHAIN_MATRIX` cell with no `NO_CHAIN_SHAPE` entry. No test reads a consumer repository.
- [ ] judgment: `review-cycle/SKILL.md` is at most 47,500 B and `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line.
- [ ] judgment: `python3 -m unittest tests.test_global_gate_resumption tests.test_round_close tests.test_round_close_2 tests.test_review_cycle_phase_contract tests.test_consumer_chain_e2e tests.test_consumer_chain_e2e_2` passes with no test removed.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_falsifiable_card_contract`, `tests.test_runtime_execution_contract`.

#### Edge cases

- A ledger committed after the act's first write is refused, as a late blocked report is today.
- A pre-verify act presented when the round bound is spent is refused unless a committed approval raises the bound.
- A block moved out of the skill keeps every sentence a test outside this card's files pins.

#### Test scenarios

- **Unit:** The act reader returns a record for the pre-verify form and refuses each of the five malformed ledgers by name.
- **Integration:** The combined replay spends exactly one further round, resolves the below-floor IV and ends `cycle_complete`. Removing the ledger binding from the act stops it at the first replay step.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: Replace the gate flag parser with a weighted CPU slot pool

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-03`
**Severity/Priority:** high
**Workstream:** D — host gate slots
**Wave:** 2
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

The host lock classifies commands by parsing Python, Node and shell flags, and holds one exclusive heavy lock beside one light lock. Moderate suites and unknown repository scripts queue behind the heavy lock while most cores idle.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tools import host_gate_lock as HGL;gone=not any(hasattr(HGL,n) for n in ('_python_test_runner','_NODE_FLAGS','_NODE_VALUE_OPTIONS','_node_test_runner','_shell_gate'));cls=getattr(HGL,'classify_gate_command',None);cls_ok=callable(cls) and cls(['python3','tools/concurrent_test_run.py'])=='heavy' and cls(['swift','test'])=='medium' and cls(['node','--test'])=='light';has_slots=hasattr(HGL,'SLOTS_ENVIRONMENT') or hasattr(HGL,'slot_count');print(gone,cls_ok,has_slots)"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-03` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import host_gate_lock as HGL;gone=not any(hasattr(HGL,n) for n in ('_python_test_runner','_NODE_FLAGS','_NODE_VALUE_OPTIONS','_node_test_runner','_shell_gate'));cls=getattr(HGL,'classify_gate_command',None);cls_ok=callable(cls) and cls(['python3','tools/concurrent_test_run.py'])=='heavy' and cls(['swift','test'])=='medium' and cls(['node','--test'])=='light';has_slots=hasattr(HGL,'SLOTS_ENVIRONMENT') or hasattr(HGL,'slot_count');print(gone,cls_ok,has_slots)"` — from the toolkit root

Value at emission: `False False False` at `0329f04`; target: `True True True`

Reading subject: `tools/host_gate_lock.py`.

#### What to do

1. Delete `_python_test_runner`, `_NODE_FLAGS`, `_NODE_VALUE_OPTIONS`, `_node_test_runner` and `_shell_gate`. Add no reader of a Makefile, wrapper script or shell text.
2. Replace the two lock files with one pool of `N` kernel `flock` slot files beside the current lock path, `host-gate.slot-0.lock` upward. `slot_count()` returns `min(max(2, (os.cpu_count() or 4) // 3), 6)` unless `SLOTS_ENVIRONMENT = "PLUMBRULE_HOST_GATE_SLOTS"` sets it, clamped to 1 through 8. `light` takes 1 slot, `medium` 2, `heavy` all `N`.
3. Keep `classify_gate_command` to about 25 lines with no flag table. An explicit class wins: `--lock-class light|medium|heavy`, then `PLUMBRULE_HOST_GATE_CLASS`. Otherwise match the closed token list in the Definition of Done and return `light` for everything else.
4. Reuse the `_queued` FIFO tickets and take slots in ascending order, so a waiting `heavy` or `medium` gate is never overtaken and a dead holder's slots return through the kernel. `status` prints used and total slots with the live holders.
5. Wire `--lock-class` through `tools/round_evidence.py gate-run` and the `tools/protected_workspace.py` measurements. Callers that pass no class keep `heavy`. Replace the flag-table tests and add process-level tests for the pool.
Reuse: `_queued`, `_try_lock`, `_held_by_ancestor`, `hold`, `call`, `spawn` and `wait_bound` keep their roles and signatures.

#### Scope

- Files: `tools/host_gate_lock.py`, `tools/round_evidence.py`, `tools/protected_workspace.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_host_gate_lock.py`, `tests/test_round_evidence.py`, `tests/test_protected_workspace.py`, `tests/test_protected_measurement.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/__init__.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import host_gate_lock as HGL;gone=not any(hasattr(HGL,n) for n in ('_python_test_runner','_NODE_FLAGS','_NODE_VALUE_OPTIONS','_node_test_runner','_shell_gate'));cls=getattr(HGL,'classify_gate_command',None);cls_ok=callable(cls) and cls(['python3','tools/concurrent_test_run.py'])=='heavy' and cls(['swift','test'])=='medium' and cls(['node','--test'])=='light';has_slots=hasattr(HGL,'SLOTS_ENVIRONMENT') or hasattr(HGL,'slot_count');print(gone,cls_ok,has_slots)"` prints `True True True`.
- [ ] judgment: Supported shapes, a closed list. `heavy`: any argv token whose basename is `concurrent_test_run.py`; a `pytest` or `py.test` token followed later by the two tokens `-n auto`, `-n logical` or `-n K` with `K` at least 8. `medium`: that same `-n K` with `K` from 2 through 7; a first token named `swift`, `cargo` or `go` followed by `test`; a first token named `xcodebuild` or `mypy`. Everything else is `light`, including `node --test`, a single unittest module, a repository script and a shell wrapper. Each listed shape has a positive case and a neighbouring negative case. Out-of-scope shapes: `-nK`, `-n=K`, `--numprocesses`, shell command strings and the contents of any script; the explicit class is their route.
- [ ] judgment: With `N` at least 3, a `medium` and a `light` gate run at the same time. A `heavy` gate queued behind them starts before any gate that arrived after it. A holder killed with SIGKILL frees its slots for the next waiter. A gate started under a holder never waits for its own ancestor, whatever the two classes are.
- [ ] judgment: Two `heavy` gates never overlap, so two full gate blocks still never run at once. `HOST_GATE_BUSY`, `HOST_GATE_UNAVAILABLE` and `HOST_GATE_INTERRUPTED` keep their exit codes 75, 78 and 130.
- [ ] judgment: `tools/host_gate_lock.py` is smaller than its 26,573 B at the base. Removed tests are listed with the deleted symbol each exercised.
- [ ] judgment: `python3 -m unittest tests.test_host_gate_lock tests.test_round_evidence tests.test_protected_workspace tests.test_protected_measurement tests.test_lifecycle_gate_dispatch` passes.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`.

#### Edge cases

- A `light` wrapper whose child is the full runner holds 1 slot while the child needs all `N`; the child takes only the missing slots and the pair cannot deadlock.
- `PLUMBRULE_HOST_GATE_SLOTS=1` makes every class exclusive, and a value of 0, 9 or text is clamped or ignored, never a crash.
- A `medium` request on a two-slot host takes both slots and still queues in arrival order.
- The suite's own isolated lock in `tests/__init__.py` still gives a targeted run a pool no real gate shares.

#### Test scenarios

- **Unit:** The classifier returns the listed class for every supported shape and `light` for each neighbouring negative. `slot_count()` returns 6 for 18 cores, 2 for 4 and the clamped override.
- **Integration:** Synchronized child processes prove concurrent `medium` and `light` holds, FIFO order for a waiting `heavy`, and slot release after a killed holder. `gate-run --lock-class medium` reaches `hold` with that class.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Replace the read-denial parser with one worker sentinel line

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-04`, `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08`
**Severity/Priority:** high
**Workstream:** B — worker read-denial sentinel
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

The coordinator recognises a worker's sandbox read denial by parsing free-text tracebacks with an AST walk and open-flag masks. That parser failed five verification rounds on new spellings. The toolkit writes both the worker prompt and the coordinator, so the two can agree on one literal line.

#### Reading at guide time

`python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import wave_driver as WD;gone=not any(hasattr(WD,n) for n in ('_read_flags','_read_open_path','_direct_read','_python_writes','_READ_FLAGS','_READ_MASK'));keep=callable(getattr(WD,'_coordinator_can_read',None));fn=WD.classify_worker_sandbox_eperm;pos=bool(fn('SANDBOX_READ_EPERM: src/app.py'));neg_err=not bool(fn('AssertionError: expected 1'));neg_fence=not bool(fn(chr(96)*3+chr(10)+'SANDBOX_READ_EPERM: src/app.py'+chr(10)+chr(96)*3));si=P.Path('start-impl/SKILL.md');C={c.content for t in MarkdownIt().parse(si.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(gone,keep,pos,neg_err,neg_fence,{'SANDBOX_READ_EPERM'}.issubset(C),si.stat().st_size<=48000)"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-04` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import wave_driver as WD;gone=not any(hasattr(WD,n) for n in ('_read_flags','_read_open_path','_direct_read','_python_writes','_READ_FLAGS','_READ_MASK'));keep=callable(getattr(WD,'_coordinator_can_read',None));fn=WD.classify_worker_sandbox_eperm;pos=bool(fn('SANDBOX_READ_EPERM: src/app.py'));neg_err=not bool(fn('AssertionError: expected 1'));neg_fence=not bool(fn(chr(96)*3+chr(10)+'SANDBOX_READ_EPERM: src/app.py'+chr(10)+chr(96)*3));si=P.Path('start-impl/SKILL.md');C={c.content for t in MarkdownIt().parse(si.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(gone,keep,pos,neg_err,neg_fence,{'SANDBOX_READ_EPERM'}.issubset(C),si.stat().st_size<=48000)"` — from the toolkit root

Value at emission: `False True False True True False True` at `0329f04`; target: `True True True True True True True`

`docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import wave_driver as WD;fn=getattr(WD,'classify_worker_sandbox_eperm',None);pos=bool(fn(\"PermissionError: [Errno 1] Operation not permitted: 'src'\")) if callable(fn) else False;neg=not bool(fn('AssertionError: expected 1')) if callable(fn) else True;si=P.Path('start-impl/SKILL.md');C={c.content for t in MarkdownIt().parse(si.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(callable(fn),pos,neg,{'worker-eperm-preflight'}.issubset(C),si.stat().st_size<=48000)"` — from the toolkit root

Value at emission: `False False True False True` at `4d3bd40`; target: `True True True True True`

At the planning base the B-12 row reads `True True True True True`. Its second key feeds the classifier a free-text `PermissionError` line and reads `False` once this card lands, by the operator's decision in the B-13 source. It is recorded here as a baseline and is not this card's target.

Reading subject: `tools/wave_driver.py`.

#### What to do

1. Delete the traceback parser in `tools/wave_driver.py`: `_READ_OPERATION`, `_EPERM`, `_WRITE_OPERATION`, `_READ_FLAGS`, `_READ_MASK`, `_CALL_ERROR`, `_READ_ERRORS`, `_diagnostic_lines`, `_read_flags`, `_read_open_path`, `_direct_read`, `_python_writes`, `_read_denial` and the then unused `import ast`. Trim what B-12 added around it in `tools/inner_redispatch.py`. `git diff d351d5a72f933ebccf0cb54d2a82f054172b1fc5 HEAD -- tools/wave_driver.py tools/inner_redispatch.py` maps that growth.
2. Change `WORKER_READ_PREFLIGHT` and the `worker-eperm-preflight` rule in `start-impl/SKILL.md`. When the read preflight hits `EPERM`, the worker marks each affected card `FAILED` and prints, outside any code fence, one line per denied path: `SANDBOX_READ_EPERM: <repo-relative-path>`.
3. The coordinator reads only that line. `classify_worker_sandbox_eperm` matches it outside fenced blocks, and each named path is confirmed readable from the coordinator checkout through the existing `_coordinator_can_read`. A confirmed card goes to environment recovery and spends none of the worker's logic retry. An unconfirmed path, a write error, a fenced example and an ordinary test failure stay on the normal repair route.
4. Replace the parser's tests with tests of the sentinel and of mixed-worker isolation.
Reuse: `_coordinator_can_read`, `_worker_failures`, `validate_worker_recovery`, `_require_worker_recovery` and the `worker_environment_refusals` record keep their roles.

#### Scope

- Files: `tools/wave_driver.py`, `tools/inner_redispatch.py`, `start-impl/SKILL.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_inner_redispatch.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import wave_driver as WD;gone=not any(hasattr(WD,n) for n in ('_read_flags','_read_open_path','_direct_read','_python_writes','_READ_FLAGS','_READ_MASK'));keep=callable(getattr(WD,'_coordinator_can_read',None));fn=WD.classify_worker_sandbox_eperm;pos=bool(fn('SANDBOX_READ_EPERM: src/app.py'));neg_err=not bool(fn('AssertionError: expected 1'));neg_fence=not bool(fn(chr(96)*3+chr(10)+'SANDBOX_READ_EPERM: src/app.py'+chr(10)+chr(96)*3));si=P.Path('start-impl/SKILL.md');C={c.content for t in MarkdownIt().parse(si.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(gone,keep,pos,neg_err,neg_fence,{'SANDBOX_READ_EPERM'}.issubset(C),si.stat().st_size<=48000)"` prints `True True True True True True True`.
- [ ] judgment: Supported shapes, a closed list of one: a line that starts with `SANDBOX_READ_EPERM: ` followed by a non-empty repository-relative path running to the end of the line, outside any backtick or tilde fenced block. `src/app.py`, `src/my folder` and `2026` are each read as the whole path. Negative cases: the same line inside a fence, the token in the middle of a sentence, an empty path, an absolute path outside the worktree and a path leaving the repository. Out-of-scope shapes: every traceback, `PermissionError`, `opendir(...)`, `Errno 1` and `Operation not permitted` text, which never classify.
- [ ] judgment: A worker return carrying the sentinel for a path the coordinator can read sends exactly its affected cards to environment recovery with zero logic retries spent. The same return for a path the coordinator cannot read, and a return with a write error or a failing assertion, takes the normal repair route with its retry allowance intact.
- [ ] judgment: `tools/wave_driver.py` and `tools/inner_redispatch.py` together are smaller than their 601,654 B at the base, and no `ast` use remains for worker diagnostics. Removed tests are listed with the deleted symbol each exercised.
- [ ] judgment: `start-impl/SKILL.md` keeps `worker-eperm-preflight`, is at most 47,500 B, and `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line.
- [ ] judgment: `python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2 tests.test_wave_driver_routes tests.test_inner_redispatch` passes.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_falsifiable_card_contract`, `tests.test_runtime_execution_contract`.

#### Edge cases

- One worker's sentinel never erases another worker's genuine logic failure in the same wave.
- A blocked worker with no commit and a confirmed sentinel is never counted as successful.
- Two sentinel lines for one card are both confirmed before that card is routed to recovery.
- A retained record written before this change, which holds an `operation` field, is still validated on recovery or refused by name.

#### Test scenarios

- **Unit:** The classifier is true for the three supported paths and false for each negative case and for a `PermissionError` traceback.
- **Integration:** Retained worker evidence with one sentinel card and one failing-assertion card goes through close; the first is kept blocked for environment recovery, the second is redispatched once. Removing the coordinator's read access moves the first card to the repair route.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-5: Read legacy launch floors from a frozen tuple instead of Git history

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-05`
**Severity/Priority:** medium
**Workstream:** C — launch floor records
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

The terminal owner admits a retained owner by replaying the runtime contract from two hardcoded commits through `git show`. Each model-table change would append another commit, and the read fails wherever that history is absent.

#### Reading at guide time

`python3 -c "import ast,inspect,sys;sys.path.insert(0,'.');from tools import terminal_owner as TO;tree=ast.parse(inspect.getsource(TO._launch_floor_pairs));calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)};strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};print({'run'}.isdisjoint(calls) and {'git','667c1719a47422045763759d7e077bec48920889','5d7fdacc15e930e12f115debb7fcc71e8957b64e'}.isdisjoint(strs))"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-05` — Read how: `python3 -c "import ast,inspect,sys;sys.path.insert(0,'.');from tools import terminal_owner as TO;tree=ast.parse(inspect.getsource(TO._launch_floor_pairs));calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)};strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};print({'run'}.isdisjoint(calls) and {'git','667c1719a47422045763759d7e077bec48920889','5d7fdacc15e930e12f115debb7fcc71e8957b64e'}.isdisjoint(strs))"` — from the toolkit root

Value at emission: `False` at `0329f04`; target: `True`

Reading subject: `tools/terminal_owner.py`.

#### What to do

1. Record the resolved launch floor pairs in each newly written owner or binding record at launch, and read them back from that record when it is assessed.
2. Replace the `git show` loop in `_launch_floor_pairs` with one small frozen tuple of legacy floor pairs, used only for records written before this change. Derive the tuple by running the base's own replay for every runtime and start profile, and pin those values in a test.
3. Remove the lookup plumbing this leaves unused in `tools/codex_native.py` and `tools/launch_preconditions.py`, `prefer_commit` included, only where no caller remains.
4. Replace the three `git show` failure cases with tests of the tuple and of the recorded pairs.
Reuse: `judgment_pairs_at_or_above`, `floor_efforts` and `_floor_runtime` already compute and compare the pairs.

#### Scope

- Files: `tools/terminal_owner.py`, `tools/codex_native.py`, `tools/launch_preconditions.py`, `tests/test_terminal_owner.py`, `tests/test_terminal_owner_2.py`, `tests/test_terminal_owner_3.py`, `tests/test_codex_native_flow.py`, `tests/test_launch_preconditions.py`
- Pinned text: `terminal owner: cannot read retained floor contract at`, `terminal owner: invalid retained floor contract at`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,inspect,sys;sys.path.insert(0,'.');from tools import terminal_owner as TO;tree=ast.parse(inspect.getsource(TO._launch_floor_pairs));calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)};strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};print({'run'}.isdisjoint(calls) and {'git','667c1719a47422045763759d7e077bec48920889','5d7fdacc15e930e12f115debb7fcc71e8957b64e'}.isdisjoint(strs))"` prints `True`.
- [ ] judgment: For every runtime and start profile the frozen tuple admits exactly the pairs the base's replay admitted, and every retained-record test passes unchanged. A record written after this change is assessed from its own recorded pairs and starts no subprocess.
- [ ] judgment: A future model-table edit needs no new commit hash anywhere in `tools/`. A legacy Codex pair is still judged against the launch's live catalogue.
- [ ] judgment: Removed tests are listed with the deleted symbol each exercised; the only removals are the cases of `test_an_unreadable_retained_floor_history_refuses_by_name`.
- [ ] judgment: `python3 -m unittest tests.test_terminal_owner tests.test_terminal_owner_2 tests.test_terminal_owner_3 tests.test_codex_native_flow tests.test_launch_preconditions` passes.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`.

#### Edge cases

- A new record whose recorded pairs are missing or malformed is refused by name and never falls back to the legacy tuple.
- An `antigravity` owner still reads only the current floor.
- A legacy native writer whose base selected its contract still resolves one contract after `prefer_commit` goes, or the parameter stays.

#### Test scenarios

- **Unit:** With `subprocess.run` patched to raise, `_launch_floor_pairs` returns the expected pairs for both runtimes and both profiles.
- **Integration:** A retained owner fixture from before this change and a freshly launched one are both admitted; altering the fresh record's pairs refuses it.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-6: Record the gate interpreter, default the orchestrator routes and keep orchestrator output compact

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-06`
**Severity/Priority:** high
**Workstream:** E — cost defaults and gate identity
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

`gate-run` records no interpreter unless told to, so a bound record is accepted and later refused for reuse. Orchestrator sessions start on the runtime's most expensive default model, planners over-assign `high`, and verbose gate output inflates the orchestrator's cached context. The operator's decision `ORCH-01` in `docs/audits/operator-decisions-20261213-2226-b13-claude-orchestrator-default.md` adds the Claude Code default orchestrator beside the Codex one.

#### Reading at guide time

`python3 -c "import pathlib as P;from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};re_c=C('references/runtime-execution.md');ec_c=C('references/execution-cost-controls.md');ig=P.Path('impl-guide/SKILL.md');rc=P.Path('review-cycle/SKILL.md');ho=P.Path('handover/SKILL.md');toks=set(' '.join(C(ig).union(C(rc),C(ho))).split());print({'subfloor-orchestrator-delegation'}.issubset(re_c),{'high-tier-discipline'}.issubset(C(ig)),{'compact-orchestrator-stdout'}.issubset(ec_c),{'gpt-6.2-sol'}.issubset(toks),ig.stat().st_size<=48000,rc.stat().st_size<=48000,ho.stat().st_size<=48000)"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-06` — Read how: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};re_c=C('references/runtime-execution.md');ec_c=C('references/execution-cost-controls.md');ig=P.Path('impl-guide/SKILL.md');rc=P.Path('review-cycle/SKILL.md');ho=P.Path('handover/SKILL.md');toks=set(' '.join(C(ig).union(C(rc),C(ho))).split());print({'subfloor-orchestrator-delegation'}.issubset(re_c),{'high-tier-discipline'}.issubset(C(ig)),{'compact-orchestrator-stdout'}.issubset(ec_c),{'gpt-6.2-sol'}.issubset(toks),ig.stat().st_size<=48000,rc.stat().st_size<=48000,ho.stat().st_size<=48000)"` — from the toolkit root

Value at emission: `False False False False True True True` at `0329f04`; target: `True True True True True True True`

Reading subject: `references/runtime-execution.md`.

#### What to do

1. `tools/round_evidence.py gate-run` records `[sys.executable]` when `--python` is omitted and still honours an explicit one. `tools/protected_gate_evidence.py bind` refuses early, with an actionable message, a record whose interpreter or tool identity section is empty when gate reuse needs it. Guess no repository language.
2. In the dated advisory calibration of `references/runtime-execution.md`, add `subfloor-orchestrator-delegation`. It names the two default orchestrator routes: Codex `gpt-6.2-sol` at `high`, and by `ORCH-01` Claude Code `claude-opus-5-5` at `high`. Each orchestrator delegates planning, verification, outcome review and synthesis to fresh judgment children at the existing judgment floor. Leave the tier table and the judgment floor unchanged.
3. Make the three skills emit the orchestrator launch or resume command with an explicit model and effort, never a bare command: `impl-guide/SKILL.md` Step 7, `review-cycle/SKILL.md` and `handover/SKILL.md`. `handover/SKILL.md` prints both literal defaults, the Codex form as `-m gpt-6.2-sol -c model_reasoning_effort=high`. The other two skills stay vendor-neutral and emit the pair that rule resolves, citing it conditionally.
4. Add `high-tier-discipline` to `impl-guide/SKILL.md`, with its detail beside the new rule: a well-specified execution card with deterministic tests starts on `standard`, even in core orchestration files, and `high` is kept for open architectural, security or state-machine choices.
5. Add `compact-orchestrator-stdout` to `references/execution-cost-controls.md`, cited in one line from `review-cycle/SKILL.md`: verbose gate, test and diff output goes to a scratch file and the orchestrator reads its tail.
6. Add contract tests for the three named rules and both orchestrator defaults, an admission test for each default orchestrator with floor-level judgment children, and tests for the interpreter default and the early refusal.
Reuse: `full_gate_run`, the advisory calibration's existing pair vocabulary, `resolve_judgment_route` and `contains_vendor_model`.

#### Scope

- Files: `tools/round_evidence.py`, `tools/protected_gate_evidence.py`, `references/runtime-execution.md`, `references/execution-cost-controls.md`, `impl-guide/SKILL.md`, `review-cycle/SKILL.md`, `handover/SKILL.md`, `references/impl-guide-templates.md`, `references/review-cycle-scheduling.md`, `tests/test_round_evidence.py`, `tests/test_protected_gate_evidence.py`, `tests/test_protected_runtime_record.py`, `tests/test_runtime_execution_contract.py`, `tests/test_continuous_mode_contract.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};re_c=C('references/runtime-execution.md');ec_c=C('references/execution-cost-controls.md');ig=P.Path('impl-guide/SKILL.md');rc=P.Path('review-cycle/SKILL.md');ho=P.Path('handover/SKILL.md');toks=set(' '.join(C(ig).union(C(rc),C(ho))).split());print({'subfloor-orchestrator-delegation'}.issubset(re_c),{'high-tier-discipline'}.issubset(C(ig)),{'compact-orchestrator-stdout'}.issubset(ec_c),{'gpt-6.2-sol'}.issubset(toks),ig.stat().st_size<=48000,rc.stat().st_size<=48000,ho.stat().st_size<=48000)"` prints `True True True True True True True`.
- [ ] judgment: A `gate-run` without `--python` records the running interpreter and its record passes `consume`. A bound record with an empty identity section is refused at `bind`, before any downstream reuse reading.
- [ ] judgment: `references/runtime-execution.md` names both default orchestrators inside its advisory calibration, and a contract test reads both, so a Claude orchestrator never defaults to the judgment model. The tier table, the judgment floor and every vendor-neutrality reader are unchanged and green.
- [ ] judgment: The launch and resume commands the three skills produce carry an explicit model and effort for both runtimes. `handover/SKILL.md` holds both literals, and a contract test fails when either differs from the adapter's rule.
- [ ] judgment: A sub-floor orchestrator on either default route is admitted when its judgment owners sit at the floor, and a judgment owner below the floor is still refused.
- [ ] judgment: `impl-guide/SKILL.md`, `review-cycle/SKILL.md` and `handover/SKILL.md` are each at most 47,500 B, `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line, and `references/runtime-execution.md` grows by no more than the live review-family window.
- [ ] judgment: `python3 -m unittest tests.test_round_evidence tests.test_protected_gate_evidence tests.test_protected_runtime_record tests.test_runtime_execution_contract tests.test_continuous_mode_contract` passes with no test removed.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`.

#### Edge cases

- An explicit `--python` naming another interpreter is recorded as given and `sys.executable` is not added beside it.
- The emitted Goal condition still names no model or vendor.
- A model token outside the advisory calibration of the adapter reddens the existing reader.
- A newer release of either default family needs an edit in the adapter and in `handover/SKILL.md` only, and the binding test names both places.

#### Test scenarios

- **Unit:** `gate-run` with and without `--python` yields the expected interpreter list; `bind` refuses the empty-identity record and names the missing section.
- **Integration:** The contract reader finds the three rule tokens in their files and both default pairs in the adapter and the handover skill. Deleting either pair from either file fails it.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-7: State one convergence rule for structured signals and repair verification

**Source:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-07`
**Severity/Priority:** high
**Workstream:** F — convergence rule
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,333 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` in 417.2 s. Modules: unmeasured.

#### Context

Free-text and command-line heuristic parsers, and fresh medium findings invented in repair rounds about synthetic variants, kept several deliveries from converging. The lifecycle reference and the three skills that plan and verify carry no rule against either.

#### Reading at guide time

`python3 -c "import pathlib as P;from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};rl=C('references/review-lifecycle.md');ob=P.Path('operator-brief/SKILL.md');ig=P.Path('impl-guide/SKILL.md');iv=P.Path('impl-verify/SKILL.md');print({'structured-over-heuristics','repair-verify-focus'}.issubset(rl),{'structured-over-heuristics'}.issubset(C(ob)),{'structured-over-heuristics'}.issubset(C(ig)),{'repair-verify-focus'}.issubset(C(iv)),ob.stat().st_size<=48000,ig.stat().st_size<=48000,iv.stat().st_size<=48000)"` — from the toolkit root

`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-07` — Read how: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};rl=C('references/review-lifecycle.md');ob=P.Path('operator-brief/SKILL.md');ig=P.Path('impl-guide/SKILL.md');iv=P.Path('impl-verify/SKILL.md');print({'structured-over-heuristics','repair-verify-focus'}.issubset(rl),{'structured-over-heuristics'}.issubset(C(ob)),{'structured-over-heuristics'}.issubset(C(ig)),{'repair-verify-focus'}.issubset(C(iv)),ob.stat().st_size<=48000,ig.stat().st_size<=48000,iv.stat().st_size<=48000)"` — from the toolkit root

Value at emission: `False False False False True True True` at `0329f04`; target: `True True True True True True True`

Reading subject: `references/review-lifecycle.md`.

#### What to do

1. Add one two-part rule to `references/review-lifecycle.md`. `structured-over-heuristics`: state, status and errors crossing a boundary the toolkit controls use a structured field or one literal sentinel line, never a free-text, command-line or traceback parser; where external text must be parsed, `Supported shapes` lists finite literal patterns or tokens and no open grammar category. `repair-verify-focus`: in a selective-repair round, round 2 or later, verify each repaired defect, its class and real regressions in full; a newly invented synthetic edge case outside the repaired defect and the declared shapes is capped at `low` unless it shows a critical failure, a security vulnerability or data loss. Round 1 keeps full strength, and regressions, security and data loss keep full rigour in every round.
2. Add a two or three line pointer to `structured-over-heuristics` in `operator-brief/SKILL.md` and `impl-guide/SKILL.md`, and to `repair-verify-focus` in `impl-verify/SKILL.md`. Move a self-contained block of `impl-verify/SKILL.md` to `references/impl-verify-templates.md` for room.
3. Add contract tests reading the rule and each pointer. Add no scanner of Git history and no further policy text.
Reuse: the `finite-shape-contract` rule in `impl-guide/SKILL.md` and its reader in `tests/test_falsifiable_card_contract.py`.

#### Scope

- Files: `references/review-lifecycle.md`, `operator-brief/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `references/impl-verify-templates.md`, `tests/test_falsifiable_card_contract.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};rl=C('references/review-lifecycle.md');ob=P.Path('operator-brief/SKILL.md');ig=P.Path('impl-guide/SKILL.md');iv=P.Path('impl-verify/SKILL.md');print({'structured-over-heuristics','repair-verify-focus'}.issubset(rl),{'structured-over-heuristics'}.issubset(C(ob)),{'structured-over-heuristics'}.issubset(C(ig)),{'repair-verify-focus'}.issubset(C(iv)),ob.stat().st_size<=48000,ig.stat().st_size<=48000,iv.stat().st_size<=48000)"` prints `True True True True True True True`.
- [ ] judgment: The lifecycle rule states both parts with every qualifier above: the boundary the toolkit controls, the finite literal shapes, the round 2 threshold, the three exceptions that escape the `low` cap, and full round 1 strength.
- [ ] judgment: `references/review-lifecycle.md` grows by at most 250 B net. `impl-guide/SKILL.md` ends at most 47,000 B and `impl-verify/SKILL.md` at most 47,500 B. `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line.
- [ ] judgment: The contract tests fail when either token leaves its file or when the `low` cap loses one of its three exceptions. `python3 -m unittest tests.test_falsifiable_card_contract` passes with no test removed.
- [ ] judgment: Integration confirms the published block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract`, `tests.test_goal_loop_contract`.

#### Edge cases

- The cap never lowers a finding that names a downgraded card, because a regression keeps full rigour.
- The rule adds no verdict word and changes no closure rule in `references/review-lifecycle.md`.
- A block moved out of `impl-verify/SKILL.md` keeps every sentence a test outside this card's files pins.

#### Test scenarios

- **Unit:** The reader returns no defect on the live files and names the missing token, qualifier or exception when one is removed from a copy.
- **Integration:** The staged skill and lifecycle readers pass with the new text, and the context figures re-record inside the existing ceilings.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Weighted slot pool with FIFO admission | IMPL-3 | `tools/host_gate_lock.py` | Gate evidence, protected measurements, the runner and the dispatcher |
| One literal sentinel line across a worker boundary | IMPL-4 | `tools/wave_driver.py` | Worker prompt and coordinator close |
| Convergence rule for structured signals and repair verification | IMPL-7 | `references/review-lifecycle.md` | Later briefs, guides and verifications |

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. One implementation attempt includes all three waves and integration. Its fresh verification completes delivery round 1. Only a later admitted implementation attempt spends another round.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — Agent 1 applies IMPL-1 before IMPL-2 in the shared phase oracle, `tools/round_close.py`, `tools/round_evidence.py` and their suites.
- Relation forced by: dependency — IMPL-2's combined replay needs IMPL-1's below-floor resolution and preflight flag, so both run in one agent in that order.
- The four writers own disjoint paths. Agent 1 resolves to high for IMPL-2's cross-module act contract, with IMPL-1 paying the uplift; splitting them would cost one more wave boundary and gate pass on files both cards rewrite.

- **Agent 1 — Workstream A: cycle state and resumption** — IMPL-1, IMPL-2 — files: `references/review-cycle-phase-contract.py`, `references/review-cycle-scheduling.md`, `review-cycle/SKILL.md`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_global_gate_resumption.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_evidence.py`, `tools/global_gate_resumption.py`, `tools/round_close.py`, `tools/round_evidence.py` — complexity: L — reasoning: high (resolved from standard+high, IMPL-1 pays the uplift)
- **Agent 2 — Workstream B: worker read-denial sentinel** — IMPL-4 — files: `start-impl/SKILL.md`, `tests/test_inner_redispatch.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: launch floor records** — IMPL-5 — files: `tests/test_codex_native_flow.py`, `tests/test_launch_preconditions.py`, `tests/test_terminal_owner.py`, `tests/test_terminal_owner_2.py`, `tests/test_terminal_owner_3.py`, `tools/codex_native.py`, `tools/launch_preconditions.py`, `tools/terminal_owner.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream F: convergence rule** — IMPL-7 — files: `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `operator-brief/SKILL.md`, `references/impl-verify-templates.md`, `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (after wave 1)

- Relation forced by: file ownership — Workstream D owns `tools/round_evidence.py` and `tests/test_round_evidence.py`, which wave 1 rewrites.

- **Agent 5 — Workstream D: host gate slots** — IMPL-3 — files: `tests/__init__.py`, `tests/test_host_gate_lock.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_protected_measurement.py`, `tests/test_protected_workspace.py`, `tests/test_round_evidence.py`, `tools/host_gate_lock.py`, `tools/lifecycle_gate_dispatch.py`, `tools/protected_workspace.py`, `tools/round_evidence.py` — complexity: L — reasoning: high

### Guide execution wave 3 (after wave 2)

- Relation forced by: file ownership — Workstream E owns `tools/round_evidence.py` and `tests/test_round_evidence.py`, which wave 2 rewrites, and `review-cycle/SKILL.md` and `impl-guide/SKILL.md`, which wave 1 rewrites.
- Relation forced by: records a measurement over another card's bytes — IMPL-6's byte bullets measure `review-cycle/SKILL.md` after IMPL-2, `impl-guide/SKILL.md` after IMPL-7 and the review-family window after IMPL-7.

- **Agent 6 — Workstream E: cost defaults and gate identity** — IMPL-6 — files: `handover/SKILL.md`, `impl-guide/SKILL.md`, `references/execution-cost-controls.md`, `references/impl-guide-templates.md`, `references/review-cycle-scheduling.md`, `references/runtime-execution.md`, `review-cycle/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_protected_gate_evidence.py`, `tests/test_protected_runtime_record.py`, `tests/test_round_evidence.py`, `tests/test_runtime_execution_contract.py`, `tools/protected_gate_evidence.py`, `tools/round_evidence.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 5 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b13` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-b13` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-b13` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The commands follow `references/gate-depth.md` and `CLAUDE.md`. Each writer runs its own source command, targeted tests and changed-file checks through `tools/writer_checks.py`. Reconcile all writer commits and receipts before the final close. Keep consent for any project-supplied command separate.

**Integration owner.** Re-record combined context figures for IMPL-2, IMPL-4, IMPL-6 and IMPL-7 through `tools/context_budget_rerecord.py`, including its two-pass provenance procedure when needed. Only that owner touches the declared measurement outputs `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`, and only for figures and provenance. No ceiling moves; a review-family maximum above 194,545 B is a blocked round, not a re-floor. Retain the exact failing selector, path and reason for any necessary integration repair under the admitted repair procedure. Require `python3 tools/context_budget_rerecord.py check`, all seven source readings, the complete published local gate block, zero payload warnings and orchestration code below 4,364,861 B. Compare the test inventory with the baseline and reconcile every missing identity against the writers' removal lists. Do not waive a failed check.

**Before every impl-verify dispatch.** On the exact HEAD after the implementation report and stage commits, capture all joined writers with `tools/protected_gate_evidence.py snapshot`, run the entire published host block through `tools/round_evidence.py gate-run` and seal its retained record and full log with `tools/protected_gate_evidence.py bind`. Attach the bound descriptor before protected admission and require ready. Repeat from snapshot after any HEAD change. Product checks leave verdict and report ownership with a fresh independent verifier.

## Handoff

- Source: `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md`
- Scope: `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-01`, `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-02`, `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-03`, `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-04`, `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-05`, `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-06`, `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-07`, `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08`
- State: `planned`
- Evidence: `uncommitted`. Seven source commands reproduced at `39902b7bc900ede98266bd3a6af6df37f66ef06e`.
- Next: `/start-impl docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
