# Goal — Package B-6: new Claude→Codex delegated waves run as a two-stage `integrator`/`fix` pipeline that a deterministic `workflow_codex.py run-wave` starts, waits for and validates from disk, with fail-closed retention, `integrator`-anchored session provenance and tier honouring, the runtime contract documented and the chain tested end to end, while every historical three-stage run keeps its exact semantics (OP-01..OP-04)

**Toolkit version:** 16.12.80
**Generated:** 2026-12-09 12:00:00
**Goal doc:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-1200.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261209-1147-b6-deterministic-luna-delegation.md`

## Goal

A new Claude→Codex delegated wave is prepared as two Claude stages, `integrator` then `fix`, with a `"runner": "direct"` spec, a launch script that refuses `DELEGATED_EXECUTOR_NOT_RUN` and the exact `workflow_codex.py run-wave --run-dir <run_dir>` command as `executor_runner`; that runner starts every executor concurrently, waits in Python, validates each `.out` against its `.done` digest, classifies each workstream `ready`, `no_delivery` or `failed` and renders the Workflow script with render-time model evidence, so no Claude turn waits or relays; `collect` and the wave close admit a direct-runner receipt from disk and record `direct-runner`, `validate_stages` admits exactly the shape its spec declares, retention, stage-due, session provenance (anchored on the `integrator` record) and tier honouring admit a two-stage wave fail-closed, `resume` reads both shapes, `references/runtime-execution.md` and `references/implementation-report-authorship.md` document the route inside the context windows, and one chain-test module drives it end to end — while every historical three-stage run keeps its exact fail-closed semantics and every historical three-stage test still passes, inside the unchanged 48,000 B skill target, 4,324,000 B orchestration-code cap and context-budget ceilings, with every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261209-1147-b6-deterministic-luna-delegation.md`, `OP-01` to `OP-04`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-04`: each finding's requested outcome and acceptance, including `DIRECT_STAGE_ROLES`, `stages(..., include_launcher: bool = False)`, the `"runner": "direct"` stamp, `run_wave` and its `run-wave` subcommand, the `DELEGATED_EXECUTOR_NOT_RUN` guard and `executor_runner`, two-shape `resume`, disk-direct `collect` and close with `"launcher_model": "direct-runner"`, two-shape `validate_stages`, the `integrator`-anchored proof, and the kept historical three-stage reads.
- `B-05`: everything stays on `claude/b6-deterministic-luna-delegation-20261209`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet`, `/Users/botmateusz/workspaces/claude/ab-test-diagnosis*`, Guardian's parked worktrees under `.plumbrule/tmp.noindex/worktrees/`, measurement repair (P2: `measurement_repair`, `supplement`, `references/measurement-corrections.md`), `tools/claude_models.py` and the Claude table of `references/runtime-execution.md` stay untouched; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) is raised, nor any context-budget ceiling; every `SKILL.md` stays at or under 48,000 B with no `headroom:` warning; no test is deleted.
- The operator's run instruction for this package: implementation stays with native Claude writers (this package changes the delegated route itself), with strict disjoint file ownership per wave, and every historical three-stage test is kept by an explicit request for the historical shape, never deleted.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes a consumer repository.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter, then `/opt/homebrew/bin`, first on `PATH`);
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **IMPL-n's reading** is the named `reading:` command of that card's Definition of Done in the first guide.
- **The planning base** is `95e3da075255580ee48a03020026df0a0c8e3c12`; **the baseline run** is the coordinator's run of `python3 tools/concurrent_test_run.py` at that commit: 190 modules, 6,924 tests, 0 failed.

BC-7 and BC-8 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A new delegated wave is prepared as `integrator` then `fix` with a `"runner": "direct"` spec, a `DELEGATED_EXECUTOR_NOT_RUN` guard and `executor_runner`; `run-wave` starts every executor concurrently, waits in Python, validates and classifies each receipt and renders the script, idempotently and refreshed after `rebind`; `resume` reads both shapes; the historical shape still renders the planning base's bytes and the `prepare` CLI never prepares it (`OP-01`, B-01). | `OP-01`'s reading prints `True True True True` (base `False False False False`). IMPL-1's "New tests" reading prints `OK`; its "The default renders the direct shape" reading prints `['integrator', 'fix'] False False`; its "The historical shape renders the base's bytes" reading prints `['launcher', 'integrator', 'fix'] f6a51bc1a7d32969`; its "The CLI prepares no historical shape" reading prints `0 0`. |
| BC-2 | `collect` and the wave close admit a direct-runner receipt from disk `.out`/`.done` with no relay and record `direct-runner`; a tampered `.done` is refused; a delivered historical run still closes only with its verbatim relay; `validate_stages` admits exactly the shape its spec declares (`OP-02`, B-02). | `OP-02`'s reading prints `True True` (base `False True`). IMPL-2's "New tests" reading prints `OK`; its "Both role lists" reading prints `('integrator', 'fix') ('launcher', 'integrator', 'fix')`; its "The direct shape" reading prints `['integrator', 'fix'] False False`. |
| BC-3 | Retention, `stage_due`, `executor_choice_proof` and tier honouring admit a two-stage direct-runner wave from its disk receipt and its `integrator` session, refuse a missing due `integrator` record and a mismatched session, and keep every historical three-stage refusal (`OP-03`, B-03). | IMPL-3's "At target, corrected" reading prints `True EXECUTOR_INVOCATION_MISMATCH True` (base `False EXECUTOR_SESSION_UNREADABLE False`); `OP-03`'s reading prints `True` as its third key (base `False`), its first key held by the unregistered runtime name the first guide's base item 5 records; IMPL-3's "New tests" and "Historical modules" readings print `OK`. |
| BC-4 | `references/runtime-execution.md` and `references/implementation-report-authorship.md` document `run-wave`, the guard, the disk-direct two-stage handoff, `integrator`-anchored provenance and the kept historical reads, inside the context windows; one chain-test module drives the direct runner through the real CLI entry points, its negative controls included (`OP-04`, B-04). | `OP-04`'s reading prints `True True True` (base `False False True`). IMPL-4's "Chain tests" and "Contract readers" readings print `OK`; its "Inside the context windows" reading prints `True [('review', 'redo-code-review', True, True), ('delivery', 'impl-verify', True, True)]`. |
| BC-5 | Historical three-stage compatibility: no test of the six modules the operator named is lost, and every test the first guide lists under `## Historical three-stage tests and how each is kept` passes on the historical shape with its assertions unchanged (operator instruction, B-05). | `python3 -c "import ast,pathlib as P,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';fs=['tests/test_workflow_codex.py','tests/test_workflow_codex_reports.py','tests/test_delegated_routing.py','tests/test_tier_honouring.py','tests/test_wave_driver.py','tests/test_wave_driver_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `576 0`; in the run of record tests.test_workflow_codex, tests.test_workflow_codex_reports, tests.test_delegated_routing, tests.test_tier_honouring, tests.test_wave_driver, tests.test_wave_driver_2, tests.test_wave_driver_routes, tests.test_integrator_brief_rows, tests.test_delegated_pipeline_integrity, tests.test_delivery_flow_e2e, tests.test_with_run_chain_e2e and tests.test_with_run_chain_e2e_2 each report `ok`. |
| BC-6 | The release and scope boundaries hold: no release act, no raised cap or ceiling, no Claude routing or measurement-repair change, nothing merged (B-05). | `git diff --name-only 95e3da075255580ee48a03020026df0a0c8e3c12 HEAD -- version.txt CHANGELOG.md tools/claude_models.py tools/round_close.py references/measurement-corrections.md` prints nothing; `git diff 95e3da075255580ee48a03020026df0a0c8e3c12 HEAD -- CLAUDE.md` changes no `- Version:` line; IMPL-4's "Claude routing untouched" reading prints `True`; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-7 | Every published gate stays green at the closing head and every skill and the round's code stay inside their budgets (B-05). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line, orchestration code at most 4,324,000 B, largest skill between 45,455 B and 48,000 B), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; IMPL-4's "Budgets and caps" reading prints `0 0 True 4324000 48000` and its "The round's code inside its budget" reading stays inside the first guide's `## Code budget`; `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`. |
| BC-8 | Integrity: no test is deleted or weakened and the test count does not drop (B-05, Guardrails). | In the run of record every module of the baseline run's 190 is present beside the new chain module and the test count is at least 6,924 plus the tests the implementation reports list as added; each card's "No test deleted" reading prints its base count and `0`; the implementation reports list no deleted test. |
| BC-9 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   that artifact is staged-role checked, committed, and digested, return only the eight-field compact
   projection. Replay a verification resume with its exact
   linked implementation report and prior chain rather than resetting it to `implement`.
   Every `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile onto the new guide. It includes `--runtime-profile promoted`
   only when this goal-doc records `promoted`; never infer it from a failure or the current model.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs.
   Record every IV in `O(n)` and carry it through repair verification. Only after no target card is
   cumulatively dirty, admit the required IV guide before another implementation attempt.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

## Durable turn evidence and compact transcript surface

- Persist the complete mandatory phase snapshot from
  `references/prototype-delivery-phase-machine.md`, all package identity, BC and test-count evidence,
  routing/admission facts, gate results, target deltas, and cost rows in the authoritative report or
  terminal ledger. Deleting any durable row is a defect even if the chat projection still contains
  its summary.
- A nonterminal reply contains exactly the eight fields owned by
  `references/review-lifecycle.md`: `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  It cannot mint or replace lifecycle evidence.
- `target_refs_and_counts` reports cycle-wide total/open/closed counts from the immutable union of
  every admitted OP/IV/EFF/CR ref and the current open subset. It never shrinks to the active
  IV/EFF/re-review branch or drops the original roots.
- At SUCCESS or BLOCKED, write the accumulated full terminal ledger exactly once, stage-role check,
  commit, and digest it; the protected phase owner mints the frozen v1 terminal attestation only when
  the operator requests one, and a cycle that ends at `cycle_complete` owes none.
  The direct phase driver passes the sealed expected object and marker to `terminal_goal_handoff`;
  only its reserved matched line reaches the transcript. The cheap evaluator exact-matches that
  line and never judges prose, BC rows, snapshots, costs, projections, or raw markers.

## Guardrails
- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The 5th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 6 is `BLOCKED` before agents or an
  implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200-goal.md według references/prototype-delivery-phase-machine.md i
references/review-cycle-phase-contract.py. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Wyznacz fazę; zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost
w report/ledger. Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl: begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia
agentów. Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. IV guide dopiero po domknięciu dirty cards.
Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Zapisz pass/fail BC-1..BC-9; nie osłabiaj testów.
Fresh /impl-verify, każdy /outcome-review i /redo-code-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
Gdy pipeline=full, pozostaw oracle w outcome: fresh /redo-code-review. Target CR:
/impl-guide <exact-redo-report> <severity_floor><PROFILE>; PROFILE="" dla start_profile=default;
PROFILE=" --runtime-profile promoted" dla start_profile=promoted; nie wpisuj nazwy modelu ani
dostawcy. accept_full_reaudit z nowym guide/report ledger zachowuje counters i wraca do implement.
Bez target CR zapisz checkpoint, dopiero wtedy state=success. SUKCES wymaga pustych
target_open_refs/effect_queue, zmierzonych roots, outcome bez EFF i zielonych gates/BC.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
