# Goal — Package B-7: both full code reviews see what `shortcuts_cheatsheet` v6 missed (cross-stack sources measured, lifecycle documents out of the layout census with a `catch-all` trigger, one stateless `review_facts.py` facts packet run in preparation, the checklist's complexity, coverage, lifecycle, migration, cohesion and open-class rules), a consumer's narrowed gate refuses an undeclared proxy reading prospectively (`R7`), a dispatch holder belongs to its own cycle and a sibling's retain refusal names a lawful route (`R5`, `R6`), `reach-new` runs only the lane, `run-wave` renders native writers with fresh evidence, and the coordinator and planner recipe is complete (OP-01..OP-10)

**Toolkit version:** 16.12.81
**Generated:** 2026-12-09 16:20:00
**Goal doc:** `docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-1620.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md`

## Goal

`tools/review_evidence.py` measures Swift, Kotlin, Dart, Objective-C, C#, Scala, Elixir and shell sources and reads `#` comments in the hash-comment ones; `tools/layout_census.py` leaves Plumbrule's lifecycle documents out and flags a ten-file leaf catch-all directory while keeping its fifteen-file rule and its `{"flat": [...]}` shape; `tools/review_facts.py` prints one deterministic, stateless, stdlib-only facts packet of seven sections in at most 12,000 B, which `extended-code-review` and `redo-code-review` run once in preparation, `redo-code-review` still reading no prior audit; the shared checklist, `references/canonical-layout.md` and `references/finding-class.md` carry the blind-spot rules inside the unchanged review context ceiling; `draft_errors` for a new source report and `finding_guard.py check` refuse an undeclared proxy reading while every committed report stays admitted; a dispatch holder is scoped to its reserving cycle and a `--with-run` sibling's retain refusal routes to `close-round` with repeated `--workflow-dir`; `test_reach`'s `new` half stays inside `LANE`; `run_wave` renders native writers with the evidence it captured and `collect` refuses a non-object spec with `ValueError`; and `references/execution-cost-controls.md` shows every pre-close command as its parser accepts it plus a planner pre-flight section — all inside the unchanged 48,000 B skill target, 4,324,000 B orchestration-code cap and context-budget ceilings, with every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md`, `OP-01` to `OP-10`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-10`: each finding's requested outcome and acceptance.
- `B-11`: everything stays on `claude/b7-code-review-blind-spots-20261209` in `/Users/botmateusz/workspaces/claude/claude-skills-b7`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; `claude-skills-b6`, `shortcuts_cheatsheet`, `ab-test-diagnosis*`, Guardian's parked worktrees, `P2` and Claude Code model and effort routing stay untouched; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) nor any context-budget ceiling is raised; `tools/review_facts.py` stays at or under 12,000 B; no `skill_payload_budget.py` warning; no test is deleted.
- The operator's run instruction for this package: `layout_census` keeps `{"flat": [...]}` and `SIZE_TRIGGER_FILES = 15`; `review_facts.py` is stateless, stdlib-only and read-only and `redo-code-review` keeps zero-prior-audit isolation; the proxy readers move into `tools/report_preflight.py`, are re-exported by `tests/test_falsifiable_card_contract.py` with no duplicated code and are enforced prospectively through `_active_at_head`, with `references/finding_guard.py` at or above 91 %; `dispatch_holders` stays backward compatible with `record=None` and `test_refusal_route_census` green; `OP-08` runs in wave 1; `OP-09` and `OP-10` as requested; no `rm -rf` on an unguarded shell variable.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes a consumer repository.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter, then `/opt/homebrew/bin`, first on `PATH`);
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **IMPL-n's "Label" reading** is the `reading:` command of the Definition-of-Done bullet with that bold label on that card in the first guide.
- **The planning base** is `4408a0d078cbc46b8884e65e07e74345df5c5567`; **the baseline run** is the coordinator's run of `python3 tools/concurrent_test_run.py` at that commit: 191 modules, 6,976 tests, 0 failed.

BC-11 and BC-12 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | `tools/review_evidence.py` measures the twelve cross-stack suffixes and reads a leading `#` as a comment in `.bash`, `.zsh`, `.ex` and `.exs` (`OP-01`, B-01). | `OP-01`'s reading prints `True True True` (base `False False False`); IMPL-1's "New tests" reading prints `OK`. |
| BC-2 | The layout census leaves the six lifecycle-document prefixes out, flags a ten-file leaf catch-all directory `catch-all`, and keeps `SIZE_TRIGGER_FILES = 15`, the `{"flat": [...]}` shape and every existing assertion (`OP-02`, B-02). | `OP-02`'s reading prints `True True True` (base `False False True`); IMPL-2's "Constants" reading prints `15 10 ['common', 'core', 'helper', 'helpers', 'lib', 'misc', 'shared', 'util', 'utils']` and its "No test deleted" reading `9 0`. |
| BC-3 | `tools/review_facts.py --root <repo>` prints the seven-section facts packet deterministically, reads no prior audit, writes nothing, imports only the standard library and two toolkit modules, and stays at or under 12,000 B (`OP-03`, B-03). | `OP-03`'s reading prints `True True` (base `False False`); IMPL-3's "Facts on this repository" reading prints `0 ['conditional_and_scripts', 'file_sizes', 'layer_imports', 'layout', 'module_test_map', 'naming_smells', 'readability_outliers'] True True`, its "Isolation and statelessness" reading `0 True True True` and its "Stdlib only" reading `[]`. |
| BC-4 | The checklist, `references/canonical-layout.md` and `references/finding-class.md` carry the blind-spot rules, and both full reviews run the facts packet once in preparation, `redo-code-review` keeping its isolation and its off-path citations (`OP-04`, `OP-05`, B-04, B-05). | `OP-04`'s reading prints `True True True` (base `False False False`); `OP-05`'s reading prints `True True True` (base `False False True`); IMPL-5's "New tests" and "Isolation and off-path citations kept" readings print `OK`. |
| BC-5 | A new source report with an undeclared proxy reading is refused by `draft_errors` and by `finding_guard.py check`, the reader lives once in `tools/report_preflight.py`, and every committed report stays admitted (`OP-06`, B-06). | `OP-06`'s reading prints `True True True` (base `False False False`); IMPL-6's "Moved, not copied" reading prints `[] True` and its "History exempt" reading `True False`; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-6 | Another cycle's runs never hold a new cycle's dispatch while the same cycle's second prepare still refuses, record-free callers keep today's behaviour, and a sibling's retain refusal in `close-round --with-run` names `close-round` with repeated `--workflow-dir` (`OP-07`, B-07). | `OP-07`'s reading prints `True True True` (base `False False True`); IMPL-7's "New holder tests", "New driver tests" and "Legacy holder and routes kept" readings print `OK`. |
| BC-7 | `test_reach`'s `new` half is `default` intersected with the declared `LANE`, and a layout declaring no `LANE` keeps the subtraction (`OP-08`, B-08). | `OP-08`'s reading prints `True True True` (base `True False False`); IMPL-8's "Wave 1's own diff" reading prints `True True` and its "Fallback kept" reading `OK`. |
| BC-8 | `run_wave` renders every native writer with the evidence it captured at render, and `collect` refuses a non-object spec with `ValueError` (`OP-09`, B-09). | `OP-09`'s reading prints `True True` (base `False False`); IMPL-9's "New tests" reading prints `OK`; in the run of record tests.test_workflow_codex and tests.test_direct_runner_e2e report `ok`. |
| BC-9 | `references/execution-cost-controls.md` shows the facts JSON, the identity-only pre-ledger check, the full check after `ledger-init`, `--collection`, `--outcome-accounting` and `--target-subset`, every shown command as its parser accepts it, and a planner pre-flight section naming five real readers (`OP-10`, B-10). | `OP-10`'s reading prints `True True` (base `False False`); IMPL-10's "Every shown command parses" reading prints `[] True` and its "The planner helpers named and real" reading `True [] []`. |
| BC-10 | The release and scope boundaries hold: no release act, no raised cap or ceiling, no Claude routing change, nothing merged (B-11). | `git diff --name-only 4408a0d078cbc46b8884e65e07e74345df5c5567 HEAD -- version.txt CHANGELOG.md tools/claude_models.py` prints nothing; `git diff 4408a0d078cbc46b8884e65e07e74345df5c5567 HEAD -- CLAUDE.md` changes no `- Version:` line; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-11 | Every published gate stays green at the closing head, and every skill, the round's code and the review context window stay inside their budgets (B-11). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; IMPL-5's "Budgets and caps" reading prints `0 0 True 4324000 48000`, its "The review window" reading `redo-code-review True True True 214000`, and its "The round's code inside its budget" reading stays inside the first guide's `## Code budget`; `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`. |
| BC-12 | Integrity: no test is deleted or weakened and the test count does not drop (B-11, Guardrails). | In the run of record every module of the baseline run's 191 is present beside tests.test_review_facts and the test count is at least 6,976 plus the tests the implementation reports list as added; every "No test deleted" reading of the first guide prints its base count and `0`; every "Lane census unchanged" reading prints `[]`; the implementation reports list no deleted test. |
| BC-13 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620-goal.md według references/prototype-delivery-phase-machine.md i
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
Zapisz pass/fail BC-1..BC-13; nie osłabiaj testów.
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
