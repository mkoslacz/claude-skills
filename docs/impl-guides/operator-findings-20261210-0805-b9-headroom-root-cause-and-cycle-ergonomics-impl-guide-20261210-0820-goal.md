# Goal — Package B-9: orchestration-code and `review`-window headroom reclaimed first, then `import_cycles` in the review facts packet, `## Root-cause clusters`, C1 routing and a file-path `full-prefix` in both full reviews, strict-subset negative controls refused prospectively, post-verification steps in `close-round --final`'s handover, a report-kit refusal for an omitted wave collection, and a per-worktree writer `TMPDIR` with an explicit `REMEASUREMENT=PASS` clause (OP-01..OP-08)

**Toolkit version:** 16.12.83
**Generated:** 2026-12-10 08:20:00
**Goal doc:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261210-0820.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md`

## Goal

Orchestration code drops to at most 4,290,000 B under the unchanged 4,324,000 B cap by compacting historical comments and docstrings in four modules with an unchanged AST and every test-pinned line kept, and `redo-code-review`'s mandatory path drops to at most 190,500 B under the unchanged 214,000 B `review` ceiling by trimming non-normative prose from three shared references, with every heading, inline code span, fence and table row kept and the context figures re-recorded under all four unchanged ceilings; with that headroom, `tools/review_facts.py` prints `import_cycles` at no more than 12,000 B, both full reviews carry a `## Root-cause clusters` table, route `import_cycles` to C1 and hand each semantic agent the saved `full-prefix` stdout by path, `draft_errors` and `finding_guard.py check` refuse a strict-subset negative control whose uncovered keys are not named in `unreached: {…}` while committed history stays admitted, `close-round --final`'s handover carries the verification commit, `observe`, `resume` and `launch-outcome` steps, `report-kit` refuses a run directory whose cards no passed collection covers, each writer worktree gets its own external `TMPDIR`, and the integrator brief ties `REMEASUREMENT=PASS` after a `FAILED` card to an `Exit` 0 `test` row — all inside the unchanged 48,000 B skill target, with no test deleted and every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md`, `OP-01` to `OP-08`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-08`: each finding's requested outcome and acceptance.
- `B-09`: everything stays on `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210` in `/Users/botmateusz/workspaces/claude/claude-skills-b9`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) nor any family ceiling (review 214,000, delivery 266,000, experience 164,000, memory 123,000) is raised; legacy three-stage compatibility holds; no `skill_payload_budget.py` warning; no test is deleted. `P2-6` and `P2-7` stay deferred to B-10.
- `docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md#X-12`: economy and standard implementation under the invocation `claude-code:93bdd680-c7fc-4365-8201-c6f1f958769b` runs on Codex Luna through the `v16.12.83` direct runner; `high` cards, integration, report signing, independent verification and outcome measurement stay with Claude.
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
- **The planning base** is `ba14631ae57183f6f7db96f218a117c48c4cb98c`; **the baseline run** is the coordinator's run of `python3 tools/concurrent_test_run.py` at that commit: 192 modules, 7,091 tests, 0 failed.

BC-10 and BC-11 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Orchestration code measures at most 4,290,000 B under the unchanged 4,324,000 B cap, after every later card's growth, and the four compacted modules keep an identical AST and every test-pinned comment and docstring (`OP-01`, B-01). | `OP-01`'s reading prints `True True` (base `False True`); IMPL-1's "Reclaimed" reading prints an integer of at least 42000 then `True`, its "Zero behaviour change" reading `[True, True, True, True]`, its "Pinned prose kept" reading `OK` and its "Package total and caps" reading an integer of at most -31559 then `True 4324000 48000`. |
| BC-2 | `redo-code-review`'s mandatory path measures at most 190,500 B with the root-cause rules added, the trimmed references keep every heading, inline code span, fence and table row, and the context figures are re-recorded with all four ceilings unchanged and each family's acknowledgement matching its headroom (`OP-02`, B-02). | `OP-02`'s reading prints `True True` (base `False True`); IMPL-2's "Reclaimed" reading prints an integer of at least 6024 then `True`, its "Normative surface kept" reading three `(True, True, True, True)` tuples, its "Acknowledgements match the live figures" reading `[]`, its "Context figures re-recorded" reading `context budget: check OK; 0 files changed` and its "Ceilings unchanged" reading `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`. |
| BC-3 | The review facts packet lists every import cycle of two or more tracked files — a function-local back-edge included, an acyclic module excluded — deterministically, at no more than 12,000 B (`OP-03`, B-03). | `OP-03`'s reading prints `True True True` (base `False False True`); IMPL-3's "New tests" and "Existing facts tests" readings print `OK` and its "This repository's packet" reading `True True`. |
| BC-4 | Both full reviews require a `## Root-cause clusters` table, route `import_cycles` to C1 and hand each semantic agent the saved `full-prefix` stdout by path, with contract tests, each skill under 48,000 B and no new mandatory reference (`OP-04`, B-04). | `OP-04`'s reading prints `True True True` (base `False False False`); IMPL-4's "New tests" and "Wiring and briefs kept" readings print `OK`, its "Mandatory paths unchanged" reading `[10, 12] True` and its "Its growth" reading an integer of at most 1500. |
| BC-5 | A new source report whose declared negative control prints a strict subset of the value's keys, leaving a key uncovered and unnamed — `unreached: {}` included — is refused by `draft_errors` and `finding_guard.py check`, naming it admits the row, and committed reports stay admitted (`OP-05`, B-05). | `OP-05`'s reading prints `True True` (base `False True`); IMPL-5's "New tests" and "Existing coverage tests kept" readings print `OK` and its "History exempt" reading `True False`; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-6 | `close-round --final`'s handover carries, after `launch-verify`, the verification commit, `observe` then `resume`, and a `launch-outcome` command with every required flag, every collection and `collect-final.json` (`OP-06`, B-06). | `OP-06`'s reading prints `True True True` (base `True False False`); IMPL-6's "The handed-over sequence" reading prints `8`, the eight commands in the first guide's order, then `[] True`; its "Updated tests" reading prints `OK`. |
| BC-7 | `report-kit` refuses run directories whose declared or required-reading cards no passed `--collection` covers, naming the missing cards, and admits every wave's collection passed (`OP-07`, B-07). | `OP-07`'s reading prints `True True` (base `False False`); IMPL-7's "New tests" and "Existing tests and routes" readings print `OK`. |
| BC-8 | Each writer worktree gets its own external `TMPDIR` directory, and the integrator brief ties `REMEASUREMENT=PASS` after an executor-declared `FAILED` card to an `Exit` 0 `test` row per such card (`OP-08`, B-08). | `OP-08`'s reading prints `True` (base `False`); IMPL-8's "Per-worktree name" reading prints `True` and its "New tests" and "Pinned sentences kept" readings `OK`. |
| BC-9 | The release and scope boundaries hold: no release act, no raised cap or ceiling, nothing merged (B-09). | `git diff --name-only ba14631ae57183f6f7db96f218a117c48c4cb98c HEAD -- version.txt CHANGELOG.md` prints nothing; `git diff ba14631ae57183f6f7db96f218a117c48c4cb98c HEAD -- CLAUDE.md` changes no `- Version:` line; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-10 | Every published gate stays green at the closing head, and every skill and the round's code stay inside their budgets (B-09). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; IMPL-1's and IMPL-4's "Skill payload" readings print `0 0`. |
| BC-11 | Integrity: no test is deleted or weakened, the test count does not drop, and legacy three-stage runs stay admitted (B-09, Guardrails). | In the run of record every module of the baseline run's 192 is present and the test count is at least 7,091 plus the tests the implementation reports list as added; every "No test deleted" reading of the first guide prints its base count and `0`; every "Lane census unchanged" reading prints `[]`; every `include_launcher=True` test passes; the implementation reports list no deleted test. |
| BC-12 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-goal.md według references/prototype-delivery-phase-machine.md i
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
Zapisz pass/fail BC-1..BC-12; nie osłabiaj testów.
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
