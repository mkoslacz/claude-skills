# Goal — Package B-10: `perf_hotspots` in the review facts packet with a de-golfed `tools/review_facts.py`, the code-review clusters re-bundled by subject with Area 6 consuming the hotspots, a deterministic planner pre-flight packet, `long-pole-first` packing and a `Critical path` line, a scoped integrator `revert-probe`, prospective refusal of an identical non-dict negative control, a default `launch-outcome` target with compact green stdout, and the `exhaust-all-defects` verifier rule (OP-01..OP-08)

**Toolkit version:** 16.12.84
**Generated:** 2026-12-10 18:25:00
**Goal doc:** `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261210-1825.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics.md`

## Goal

Every code review receives mechanical performance and complexity evidence and judges it in the cluster that owns it: `tools/review_facts.py`, rewritten readably at no more than 16,000 B, prints a `perf_hotspots` section from the new stdlib-only `tools/review_perf_facts.py` (`loop_io`, `nested_loops`, `serial_external_loops` and `wrappers` over Python, JS/TS, Swift, Dart, Go and Rust); the five canonical clusters keep their identifiers but group areas by subject, Area 6 reads the hotspots and refuses a ✅ without them, and the three code reviews route each packet section to its cluster and surface performance and simplification roots. Planning and delivery get cheaper and converge faster: `tools/plan_facts.py` gives a planner its files, test reach, budgets and test classes before any read; Step 4 packs `long-pole-first`; every round and terminator prints one `Critical path` line; verified performance findings are carded like defects; a delegated integrator runs a `revert-probe` exactly where a DoD names one; a source row whose negative control records its own value at emission is refused before commit; `launch-outcome` provisions its own target and green gates print compact receipts while red ones keep every byte; and a verifier walks every DoD criterion of a `partial` or `failed` card before handing it back — all inside the unchanged 4,324,000 B code cap, 48,000 B skill target and four family ceilings, with no test deleted and every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics.md`, `OP-01` to `OP-08`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-08`: each finding's requested outcome and acceptance.
- `B-09`: everything stays on `claude/b10-performance-bundling-and-ergonomics-20261210` in `/Users/botmateusz/workspaces/claude/claude-skills-b10`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) nor any family ceiling (review 214,000, delivery 266,000, experience 164,000, memory 123,000) is raised; legacy three-stage compatibility holds; no `skill_payload_budget.py` warning; no test is deleted; the stale `CLAUDE.md` writer-`TMPDIR` bullet is refreshed; streaming per-workstream integrators stay out.
- `docs/audits/operator-decisions-20261210-1815-b10-codex-delegation.md#X-13`: economy and standard implementation under the invocation `claude-code:03d2dd23-ee3c-4fbe-ab6f-5d9288cbe395` runs on Codex Luna through the `v16.12.84` direct runner; `high` cards, integration, report signing, independent verification and outcome measurement stay with Claude.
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
- **The planning base** is `c47bbd1df1971db494b00ff2682f3bee97967224`; **the baseline run** is the coordinator's run of `python3 tools/concurrent_test_run.py` at that commit: 192 modules, 7,126 tests, 0 failed.

BC-10 and BC-11 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The review facts packet prints `perf_hotspots` — all four detectors finding their case in each of Python, JS/TS, Swift, Dart, Go and Rust, clean controls staying empty, both capped lists at most 50 with totals — from a stdlib-only `tools/review_perf_facts.py` of at most 12,000 B, and `tools/review_facts.py` names nothing with one letter and is at most 16,000 B (`OP-01`, B-01). | `OP-01`'s reading prints `True True True` (base `False False True`); IMPL-1's "Seven languages" reading prints four lists each `['dart', 'go', 'js', 'py', 'rs', 'swift', 'ts']`, its "Clean controls" reading `[[], [], [], []]`, its "Packet shape" and "Repeatable" readings `True True`, its "Readable names" reading `[[], []]`, its "Stdlib only" reading `[]`, and its "New tests" and "Existing facts tests" readings `OK`. |
| BC-2 | The canonical clusters partition the 24 areas by subject (`C1` `1, 2, 3, 9, 16`; `C2` `5, 7, 8, 14, 15`; `C3` `4, 6, 17`; `C4` `10, 11, 12, 13`; `C5` `18-24`), Area 6 consumes `perf_hotspots` and its five checks, the three code reviews route the packet per cluster, both full reviews surface performance and simplification roots in `## Root-cause clusters` and Quick Wins, and the `review` window stays inside its budget with every ceiling unchanged (`OP-02`, B-02). | `OP-02`'s reading prints `True True True` (base `False False False`); IMPL-2's "Partition" and "Root causes and quick wins" readings print `True True`, its "Per-cluster routing" reading `[True, True, True]`, its "Area 6" reading `[]`, its "The review window" reading an integer of at most 191939 then `True True`, its "New tests" and "Readers kept" readings `OK`, its "Context figures re-recorded" reading `context budget: check OK; 0 files changed` and its "Ceilings unchanged" reading `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`. |
| BC-3 | `tools/plan_facts.py` prints one deterministic `files`/`test_reach`/`budgets`/`test_classes` packet for any source and root, refuses a missing source or root by exit 2, falls back to name matches without `tools/gate_depth.py`, and runs first in `impl-guide/SKILL.md` Step 1 and `## Planner pre-flight checks` (`OP-03`, B-03). | `OP-03`'s reading prints `True True True` (base `False False False`); IMPL-3's "Packet shape" reading prints `(True, True, True, True, True)`, its "Repeatable" reading `(True, 1)`, its "Refusals" reading `[(2, '', 1), (2, '', 1)]`, its "Name-match fallback" reading the first guide's tuple, its "Compact, stdlib-only, readable" reading an integer of at most 7000 then `True [] []`, and its "New tests" reading `OK`. |
| BC-4 | Step 4 packs `long-pole-first` without moving any Step 4 relation key, and review-cycle prints one `Critical path` line per round and terminator and cards verified performance and simplification findings like defects, both skills at most 47,500 B (`OP-04`, B-04). | `OP-04`'s reading prints `True True` (base `False False`); IMPL-4's "Step 4 placement" reading prints `True` and the first guide's base dict, its "Review-cycle placement" reading `True True`, its "New tests" and "Step 4 readers kept" readings `OK`, and its "Growth and size" reading two integers then `True True`. |
| BC-5 | The delegated integrator brief, and only it, carries the scoped `revert-probe` rule, and `cleared()` admits a cleared `FAILED` card beside a non-zero `control` row while still refusing every other non-zero row (`OP-05`, B-05). | `OP-05`'s reading prints `True` (base `False`); IMPL-5's "Rendered briefs" reading prints `[('launcher', 0), ('integrator', 1), ('fix', 0)]`, its "Control rows" reading `[True, False, False, False]`, and its "New tests" and "Pinned brief text kept" readings `OK`. |
| BC-6 | A new source row whose declared negative control records its value at emission — after normalising backticks, `at <sha>`, `; target:`, whitespace and literal dicts — is refused by `draft_errors` and `finding_guard.py check`, a discriminating control is admitted, and committed reports stay admitted (`OP-06`, B-06). | `OP-06`'s reading prints `True True` (base `False True`); IMPL-6's "Normalisation matrix" reading prints `[True, True, True, True, False, False, False, False, False]`, its "History exempt" reading `True False`, its "The guard refuses it" reading `[True, True, 0]`, and its "New tests" and "Existing control readers kept" readings `OK`; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | `launch-outcome` defaults and provisions its target outside the repository, the post-close handover passes no `--target`, green `lifecycle_gate_dispatch.py --execute` and `round_close.py report` runs print compact receipts with every structured field, and red runs keep every failure byte (`OP-07`, B-07). | `OP-07`'s reading prints `True True True` (base `False False False`); IMPL-7's "Default target" reading prints `[True, True, True, True, True, True]`, its "Optional flag" reading `None`, its "The handed-over command" reading `[] False`, and its "New tests" and "Existing launch, handover and route tests" readings `OK`. |
| BC-8 | `impl-verify/SKILL.md` Step 2 carries the `exhaust-all-defects` rule for `partial` and `failed` cards at most 47,500 B, and `CLAUDE.md` states the per-worktree writer `TMPDIR` and the packet's 16,000 B cap (`OP-08`, B-08, B-09). | `OP-08`'s reading prints `True True` (base `False True`); IMPL-8's "In Step 2" reading prints `True True`, its "CLAUDE.md refreshed" reading `False True False True`, its "Version line untouched" reading `True 1` and its "New tests" reading `OK`. |
| BC-9 | The release and scope boundaries hold: no release act, no raised cap or ceiling, nothing merged (B-09). | `git diff --name-only c47bbd1df1971db494b00ff2682f3bee97967224 HEAD -- version.txt CHANGELOG.md` prints nothing; IMPL-8's "Version line untouched" reading prints `True 1`; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; IMPL-2's "Ceilings unchanged" reading prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-10 | Every published gate stays green at the closing head, both new tools are claimed in the review-cycle step table, and every skill and the package's code stay inside their budgets (B-09). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; IMPL-1's "Claimed in the step table (integration leg)" reading prints `True True`; `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools import skill_payload_budget as b;m=b.measure_orchestration_code(Path('.'));print(m<=4317224)"` prints `True`. |
| BC-11 | Integrity: no test is deleted or weakened, the test count does not drop, and legacy three-stage runs stay admitted (B-09, Guardrails). | In the run of record every module of the baseline run's 192 is present and the test count is at least 7,126 plus the tests the implementation reports list as added; every "No test deleted" reading of the first guide prints its base count and `0`; every "Lane census unchanged" reading prints `[]`; every `include_launcher=True` test passes; the implementation reports list no deleted test. |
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
Prowadź docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-goal.md według references/prototype-delivery-phase-machine.md i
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
