# Goal — layout-differential lane: one test layout seam reaches every lifecycle path a lane module spells, the lane runs the 11 lane modules in both layouts inside `full` and fails on a differential, and every new class row records who first found it (OP-01 to OP-03)

**Toolkit version:** 16.12.57
**Generated:** 2026-12-01 08:37:00
**Goal doc:** `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261201-0837.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md`

## Goal

Layout-`new` defects reach this toolkit's own suite before they reach a consumer, and every new defect records who found it first. This cycle itself ends at `cycle_complete: true`:
- **One seam (`OP-01`).** `tests/artifact_layout.py` selects the artifact layout for a whole test process through `PLUMBRULE_TEST_ARTIFACT_LAYOUT`. Under `new`, every lifecycle path a lane module spells lands under `docs/plumbrule/`, except a literal marked `identity()`, which names a folded identity. Nothing outside `tests.*` is rewritten, and no module body is copied. A code-owned census places every lifecycle test module in the lane or in `NOT_IN_LANE` with a reason.
- **The lane (`OP-02`).** `python3 tools/concurrent_test_run.py` at depth `full` runs each of the 11 lane modules a second time in layout `new`, with no coverage shard. A test whose outcome differs, and differs again when re-run alone, is a `DIFFERENTIAL` record that fails the run. `--layout-differential` runs the lane alone. A product defect the lane finds is filed with `First found by: differential` and held in `KNOWN_DIFFERENTIAL`; it is never fixed or deleted here. The lane discriminates: with v156 `CR-02`'s repair reverted, the same unchanged tests go red in layout `new` only.
- **The record (`OP-03`).** Every `CR-`, `LCR-` or `IV-` row of a new source or verification report carries exactly one `First found by: {consumer, matrix, review or differential}` clause, refused at the staged gate when missing, doubled or unknown. `tools/first_found_by.py` reads the clause from reports and history from its code-owned `SEED`, and prints the count of each word per release.
- **No product change beyond the lane and the record.** Three `tools/` files change: the runner, the staged reader and the new counter. No committed report is edited, and a `SKILL.md` byte changes only as the first guide's IMPL-6 and IMPL-7 decisions bind.

The root is `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md` (`OP-01`, `OP-02`, `OP-03`).

The decisions:
- `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md#G-408` holds Mateusz's "D1-B"; this is item (2).
- `docs/audits/operator-decisions-20261201-0836-ldr-source-defaults.md` holds the coordinator's continuous-mode defaults `G-421-Q1` to `G-421-Q14`, for his review. `G-421-Q14` sets the round bound 20.
- The two questions the first guide's IMPL-6 and IMPL-7 carry as `**Decision needed:**` are answered by decisions the coordinator records before wave 2; the first guide's `## Open at planning` names them.
- `G-162` and `G-175` carry the release authority.
- Economy and standard implementation is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

No reading or test opens another repository: every repository a test builds is synthetic, under a temporary directory it deletes.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads L1 to L9 are the first guide's, run verbatim;
- the controls are the first guide's patches: `…/ldr/readings/negative-control-v156-cr02.patch` and `…/ldr/plan/fold-off-control.patch`, under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/`;
- "this cycle's commits" are the commits its implementation reports list.

BC-5 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | One seam reaches every lifecycle path a lane module spells, and a census places every lifecycle test module (`OP-01`, `G-421-Q1` to `Q3`). | `OP-01`'s Read how prints nothing, where the planning base `6540e2ecdb7fea31267b88e387f9f28c88a51c3b` prints 84 lines. The first guide's lead L1 prints the 11 lane names, `'unplaced': []`, `'unclassified': []` and its four classified keys, with `'not_in_lane'` plus 11 equal to `'population'`. `tests.test_artifact_layout` passes. On a disposable clone, a planted `tests/test_planted_layout.py` spelling `"docs/audits/x.md"` and `"audits"` makes the reading add `tests/test_planted_layout.py:9`, and removing `identity` makes it print `tests/artifact_layout.py`. |
| BC-2 | The lane is part of `full` and is clean at the head: every lane test has one outcome in both layouts, and every held product differential names a filed finding (`OP-02`, `G-421-Q4`, `Q5`). | `OP-02`'s Read how prints nothing, where the planning base prints `tools/concurrent_test_run.py`. The first guide's lead L9 prints `'exit': 0` and one `LANE modules=11 differential=0 held={h} stale=0 flaky={f}` line, `{h}` equal to the number of `KNOWN_DIFFERENTIAL` entries. The first guide's IMPL-9 `KNOWN_DIFFERENTIAL` ref reading prints `[]`. The run of record's `full` gate includes the lane and exits 0, and `python3 tools/concurrent_test_run.py --module tests.test_gate_depth` starts no lane child. |
| BC-3 | The lane discriminates: it catches a reverted layout-`new` repair in that layout only, and the lane modules' marked expectations still depend on the identity fold (`G-421-Q9`, `B-08`). | In a managed probe worktree with `negative-control-v156-cr02.patch` applied, `python3 tools/concurrent_test_run.py --layout-differential` prints at least one `DIFFERENTIAL tests.test_context_packet.… legacy=ok new=…` record and none with legacy red and new `ok`. On a disposable clone with `fold-off-control.patch` applied, the same command prints at least one `DIFFERENTIAL … legacy=ok new=…` record for each lane module, or the first guide's IMPL-9 report names the module and why none of its expectations depends on the fold. |
| BC-4 | Every new `CR-`, `LCR-` or `IV-` row records who first found it, refused at the staged gate when the clause is missing, doubled or unknown, and the seed reproduces the source's history (`OP-03`, `G-421-Q6` to `Q8`). | `OP-03`'s Read how prints nothing, where the planning base prints 35 lines. The first guide's lead L6 prints `{'refused': ['doubled', 'missing', 'unknown']}`, and lead L7 prints `'seed': 35`, `'reports': 28` and `'totals': {'consumer': 21, 'matrix': 3, 'review': 11}`. `python3 tools/first_found_by.py` prints the first guide's IMPL-7 per-release counts for the seeded rows, from 16.12.38 to 16.12.57. `tests.test_first_found_by` and `tests.test_falsifiable_card_contract` pass. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, legacy behaviour is unchanged, and the release gate stays green (integrity; `B-09`, `B-11`). | The whole-tree count at the closing head is not below the guide baseline's 6,275: `Ran 6275 tests` at `ab4460c1b23c6f4d152f17c3617dc1364169df14`, on this host. In that run of record these pass: `tests.test_artifact_layout`, `tests.test_first_found_by`, `tests.test_concurrent_test_run`, `tests.test_gate_depth`, `tests.test_continuous_mode_contract`, `tests.test_lifecycle_path_census`, `tests.test_version_consistency`, `tests.test_project_context_contract`, `tests.test_lightweight_contract`, every lane module and every end-to-end module. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. This cycle's commits change no `tools/` file other than `tools/concurrent_test_run.py`, `tools/report_preflight.py` and `tools/first_found_by.py`, no `references/*.py`, no committed report under `docs/` and no `SKILL.md` beyond the first guide's IMPL-6 and IMPL-7 decision answers. The first guide's IMPL-9 report records the lane's measured time alone and inside `full`. |
| BC-6 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Scoped and closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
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
   After verification, a fresh scoped outcome may measure findings whose every covering card the
   current report explicitly marks verified, concurrently with dirty repair. It binds that report
   as its second argument, reconciles the measured and achieved refs, opens no effect branch
   and consumes no closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Join
   pending scoped runs before closing; the closing outcome's fresh reading owns every non-achieved
   scoped finding.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing. Re-measure scoped achieved
   refs iff declared card scope changed since their named commit, using
   the existing card rule. Otherwise carry exact scoped evidence; every original root is still accounted for.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `direct-change`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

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
- Max delivery rounds: 20 executable implementation → fresh-verification attempts. The 20th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 21 is `BLOCKED` before agents or an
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
Prowadź docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w tym raporcie (drugi
argument), równolegle z repair; bez effect branch. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-6; nie osłabiaj testów.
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
begin_implementation_attempt dla próby 21 po 20-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
