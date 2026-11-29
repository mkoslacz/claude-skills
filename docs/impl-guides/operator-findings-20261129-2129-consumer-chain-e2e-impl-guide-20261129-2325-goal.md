# Goal — consumer-chain end-to-end suite: the release gate drives the chain a consumer drives, in both layouts and every shape a consumer hit, to `cycle_complete` and `terminal`, and a consumer-reported defect adds its chain shape (OP-01 to OP-03)

**Toolkit version:** 16.12.52
**Generated:** 2026-11-29 23:25:00
**Goal doc:** `docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261129-2325.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md`

## Goal

The release gate catches the chain defects consumers kept finding first (17 of 22 releases 16.12.30–16.12.51), because it drives the same real CLI chain on synthetic consumer repositories. This cycle itself ends at `cycle_complete: true`:
- **Layout `new`, three shapes (`OP-01`).** `tests/test_consumer_chain_e2e.py`'s `LayoutNewChainTests` drives the chain as subprocesses on a synthetic layout-`new` repository for base, target-IV replan and discharge with residue cards. `DeliveryFlowFixture` takes the artifact root as its one parameter, every child runs without the toolkit root on `PYTHONPATH`, and reverting 2403c9e9's resolver change reddens the class. `CHAIN_MATRIX` is the committed coverage map, and its census refuses a cell whose logged steps miss a declared step.
- **Every cell to the end (`OP-02`).** Every cell of the 12-cell matrix, layouts `legacy` and `new` × shapes `base`, `target-iv-replan`, `discharge-residue`, `landed`, `decision-supplement` and `scoped-outcome`, runs through outcome publication, `observe --outcome`, `resume --outcome` reading `cycle_complete` and `terminal`. The legacy `base` and `discharge-residue` cells are `test_full_flow` and `test_discharged_partial`, extended in place, and the modules are sized by measurement.
- **The add-a-shape rule (`OP-03`).** The `CLAUDE.md` bullet that makes `tests/test_foreign_repo_gate.py` the end-to-end guard also makes a consumer-reported chain defect add its chain shape. `unshaped_consumer_reports` refuses a newest release whose consumer-reported evidence report has no cell and no recorded exemption.
- **No context figure moves.** No `SKILL.md`, mandatory-path reference, gate-depth declaration or context figure changes, and no test reads another repository.

The root is `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md` (`OP-01`, `OP-02`, `OP-03`).

The decisions:
- `docs/audits/operator-decisions-20261129-1048-fix-classes-not-instances.md#G-391` holds Mateusz's answer "D8-C, potem A, potem B"; this is A.
- The source's `G-DECISION` row holds the coordinator's continuous-mode defaults, register `G-403`, for his review.
- The 150 s question IMPL-2 carries as `**Decision needed:**` is answered by a decision the coordinator records before wave 2; the first guide's `## Open at planning` names it.
- `G-162` and `G-175` carry the release authority.
- Economy and standard implementation is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.
- The round bound 20 is G-380's flat 10 (`docs/audits/operator-decisions-20261129-0007-flat-budget-amendment.md#G-380`) plus Mateusz's "dodaje 10 rund", recorded as `docs/audits/operator-decisions-20261130-0019-d8a-budget-and-continuous-mode.md#G-404`.

No reading or test opens another repository: every one builds synthetic repositories under the scratch root or a temporary directory it deletes.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads are the first guide's, run verbatim;
- "this cycle's commits" are the commits its implementation reports list.

BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The release gate drives the layout-`new` chain for base, target-IV replan and discharge with residue cards, and reverting 2403c9e9's resolver change reddens it, at the replan cell's first pass (`OP-01`, `G-403` (1), (3), (12)). | `OP-01`'s Read how prints `{'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}`, where the planning base `e743f232d24079797741ad62c51506ab190c57a2` prints `{'layout_new_chain': 1, 'reverted_2403c9e9_resolver': 1}`; `apply-refused` is no pass. Its positive control prints `{'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}`. The first guide's IMPL-1 lead prints `'pythonpath_filtered': [True, True]`, `'revert_cell': ('tests.test_consumer_chain_e2e', 'LayoutNewChainTests')`, `'new_provenance': ['v142', 'v144', 'v145', 'v149']`, `census_missing` as the replan cell's last step and then `[]`, and `'matrix_defects': ([], True)`; its negative control prints `'revert_cell': ('tests.test_delivery_flow_e2e_2', 'DeliveryFlowSlowE2ETests')`. |
| BC-2 | Every one of the 12 cells runs through outcome publication, O(n) `--outcome`, `cycle_complete` and `terminal`, and the matrix is the committed coverage map: no cell's logged steps miss a declared step (`OP-02`, `G-403` (2), (4), (6)). | `OP-02`'s Read how prints the 12 pairs of {'legacy', 'new'} × {'base', 'decision-supplement', 'discharge-residue', 'landed', 'scoped-outcome', 'target-iv-replan'}, `'last_steps': ['terminal']` and `'cells_exit': 0`, with `max_module_seconds` and `added_module_seconds` read from the run of record and held as IMPL-2's decision binds them (planning base every value `'absent'` or `'unrecorded'`). The first guide's IMPL-2 lead prints `'vocabulary': (14, ('terminal',))`, `'tails': []`, `'replan_steps': True`, `'legacy_in_place': (('tests.test_delivery_flow_e2e_2', 'test_full_flow'), ('tests.test_delivery_flow_e2e_3', 'test_discharged_partial'))`, `'unlisted_shards': []`, `'gate_scope_modules': []` and `'depth': (True, [])`; its negative control prints `'replan_steps': False`. |
| BC-3 | A consumer-reported defect adds its chain shape: the rule is in the existing `CLAUDE.md` owner, and the reader refuses a newest release whose consumer-reported evidence report has no cell and no recorded exemption (`OP-03`, `G-403` (7), (8)). | `OP-03`'s Read how prints `{'v149_no_cells': ['docs/audits/pragmatic-review-report-v149.md'], 'v149_matrix': [], 'v147_no_cells': [], 'cited': True}` (planning base three values `'absent'` and `'cited': False`), and its negative control prints `'cited': False`. The first guide's IMPL-3 lead prints `'v145_no_cells': ['docs/audits/pragmatic-review-report-v145.md']`, `'v145_matrix': []`, `'v139_no_cells': ['docs/audits/pragmatic-review-report-v139.md']`, `newest_matrix` with the newest section and `[]`, `'exempt_blank': ['docs/audits/pragmatic-review-report-v149.md']` and `'exempt_reason': []`; its negative control prints `'v145_no_cells': []`. |
| BC-4 | Synthetic only: no test reads another repository, starts a real `claude` or `codex`, or hands a child the toolkit root on `PYTHONPATH` (`B-06`, `G-403` (12)). | `git grep -n "/Users/" -- 'tests/test_consumer_chain_e2e*.py' 'tests/test_delivery_flow_e2e*.py'` prints nothing, and the first guide's IMPL-1 lead prints `'pythonpath_filtered': [True, True]`. |
| BC-5 | The budgets hold: no context figure moves, and the suite takes no gate-scope or gate-depth declaration (`B-08`, `G-403` (5)). | None of this cycle's commits changes a `SKILL.md`, `references/finding-class.md`, `references/gate-depth.md` or `tools/gate_depth.py`. The `CLAUDE.md` context one-liner prints `[]` for `CLAUDE.md`. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` exits 0. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,164: `Ran 6164 tests` at `caea7c62093a11f48477b772c337a4e8824c098e`, on this host. In that run of record these pass: `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3`, `tests.test_foreign_repo_gate`, every `tests.test_consumer_chain_e2e*` module, `tests.test_concurrent_test_run`, `tests.test_lightweight_contract`, `tests.test_version_consistency`, `tests.test_project_context_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_falsifiable_card_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_source_field_census` and `tests.test_measurement_corrections`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-7; nie osłabiaj testów.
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
