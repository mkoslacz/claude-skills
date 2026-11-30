# Goal — lifecycle path types: one owner constructs `LifecycleRef` and `PhysicalPath`, every lifecycle Git, history and content read in `tools/` takes a `PhysicalPath`, and a code-owned census fails on a new unclassified sink (OP-01 to OP-03)

**Toolkit version:** 16.12.56
**Generated:** 2026-11-30 23:44:00
**Goal doc:** `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261130-2344.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md`

## Goal

The lifecycle-ref versus physical-path class, repaired in ten releases from 16.8.1 to 16.12.56, is closed at the type level in `tools/`, so mypy refuses its two commonest shapes before a release does. This cycle itself ends at `cycle_complete: true`:
- **One owner (`OP-01`).** `tools/lifecycle_paths.py` defines `LifecycleRef` and `PhysicalPath`, loads `finding_guard` once, and alone constructs either type through one conversion each way: `canonical_ref`, `physical_path` and `committed_physical_path`. The existing resolvers are thin callers that keep their answers, and no `tools/` module folds or resolves a root by hand.
- **Typed sinks (`OP-02`).** `blob_at`, `history` and `read_artifact` take `path: PhysicalPath`, and every lifecycle Git object, history and content read of `tools/` routes through them. The identity sides of the four instance comparisons hold `LifecycleRef`. A folded ref or bare `str` handed to a sink, and a physical path compared with an identity, are mypy errors under the repository's own configuration.
- **A code-owned census (`OP-03`).** `tests/test_lifecycle_path_census.py` fails when a Git object, history, `ls-tree` or direct disk read appears in `tools/` outside the owner that is neither a typed-sink call nor a `NOT_LIFECYCLE` key with a reason. `CLAUDE.md`'s rule names the owner and the census.
- **No runtime change.** `NewType` is erased: every end-to-end cell in both layouts stays green, and the only `SKILL.md` byte this cycle may change is the step claim the first guide's IMPL-1 decision binds.

The root is `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` (`OP-01`, `OP-02`, `OP-03`).

The decisions:
- `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md#G-408` holds Mateusz's "D1-B"; this is item (1). Item (2) is a separate later cycle.
- `docs/audits/operator-decisions-20261130-2343-ptc-source-defaults.md` holds the coordinator's continuous-mode defaults `G-418-Q1` to `G-418-Q12`, for his review. `G-418-Q12` sets the round bound 20.
- The step-claim question IMPL-1 carries as `**Decision needed:**` is answered by a decision the coordinator records before wave 1; the first guide's `## Open at planning` names it.
- `G-162` and `G-175` carry the release authority.
- Economy and standard implementation is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

No reading or test opens another repository: every repository a test builds is synthetic, under a temporary directory it deletes.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads L1 to L8 are the first guide's, run verbatim;
- "this cycle's commits" are the commits its implementation reports list.

BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | One owner constructs both types, with one conversion each way; no `tools/` module converts by hand, and the existing resolvers keep their answers (`OP-01`, `G-418-Q1` to `Q3`). | `OP-01`'s Read how prints nothing, where the planning base `4f7e6ea158a0f2543dbb7c598e1b1505a73cb97d` prints 40 lines. The first guide's lead L1 prints `'resolver_sites': []` and `'guard_reexport': True`, with the `skill_bytes` IMPL-1's decision binds (47764 under answer A). The characterization tests in `tests/test_lifecycle_paths.py` pass, every thin caller on all four states in both layouts. |
| BC-2 | Every lifecycle Git object, history and content read in `tools/` takes a `PhysicalPath`, and mypy refuses a folded ref or bare `str` at a sink and a physical path compared with an identity (`OP-02`, `G-418-Q4`, `Q5`). | `OP-02`'s Read how prints nothing, where the planning base prints 5 lines. The first guide's lead L2 prints `{'history': True, 'blob': True, 'read': True}`. Leads L3, L5 and L7 print `{'left': [], 'mixed': {}, 'unlisted': []}`; L4 and L6 print `'left': []`, `'unlisted': []` and the residual kinds their cards' Definitions of Done state. `tests/test_lifecycle_paths.py`'s misuse test passes, and on a disposable clone with `blob_at`'s parameter reverted to `path: str` it fails. |
| BC-3 | A code-owned census fails when a Git or disk sink appears in `tools/` that is neither typed nor classified, and the rule's prose names the owner and the census (`OP-03`, `G-418-Q6` to `Q8`). | `OP-03`'s Read how prints nothing, where the planning base prints 114 lines. The first guide's lead L8 prints `'census': []`, `'blank_reasons': []` and `'owner_in_table': []`. On a disposable clone, a planted `tools/_planted.py` returning `f"{commit}:{path}"` makes the census return `tools/_planted.py:2`, and `blob_at(path: str)` makes it return `tools/lifecycle_paths.py`. `CLAUDE.md`'s amended sentence names `tools/lifecycle_paths.py` and `tests/test_lifecycle_path_census.py`. |
| BC-4 | The tree type-checks under the repository's own configuration, and the misuses are refused with their recorded codes (`B-03`, `B-10`). | `python3 -m mypy` exits 0. A throwaway module outside the repository, checked with `python3 -m mypy --config-file pyproject.toml --cache-dir <temporary directory> <module>`, is refused at each misuse with the first guide's recorded lines: `Argument 3 to "history" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, `Argument 3 to "blob_at" has incompatible type "str"; expected "PhysicalPath"  [arg-type]`, `Argument 2 to "read_artifact" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, `Invalid index type "PhysicalPath" for "dict[LifecycleRef, int]"; expected type "LifecycleRef"  [index]` and `Non-overlapping equality check (left operand type: "LifecycleRef", right operand type: "PhysicalPath")  [comparison-overlap]`. Each card's implementation-report negative control is re-run on a disposable clone and refused with its recorded line. |
| BC-5 | No runtime behaviour change: every end-to-end cell in both layouts stays green (`B-11`). | In the run of record at the closing head these pass, each module in its own process: the 12 `CHAIN_MATRIX` cells' modules (`tests.test_consumer_chain_e2e` and `_2` to `_10`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3`), `tests.test_delivery_flow_e2e`, `_4`, `_5`, `_6`, `tests.test_admission_parity_e2e`, `_2`, `_3`, `tests.test_replan_admission_e2e`, `_2`, `tests.test_repair_round_label_e2e`, `_2`, `tests.test_protected_on_demand_e2e`, `_2` and `tests.test_foreign_repo_gate`. |
| BC-6 | The batch lands without regressions or budget moves: no test is deleted or weakened, and the release gate stays green (integrity; `B-13`). | The whole-tree count at the closing head is not below the guide baseline's 6,242: `Ran 6242 tests` at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238`, on this host. In that run of record these pass: `tests.test_lifecycle_paths`, `tests.test_lifecycle_path_census`, `tests.test_source_field_census`, `tests.test_continuous_mode_contract`, `tests.test_guardian_register`, `tests.test_install_contract`, `tests.test_version_consistency`, `tests.test_project_context_contract` and `tests.test_lightweight_contract`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and none of this cycle's commits changes a `SKILL.md` other than `review-cycle/SKILL.md`'s step claim, a `references/` file or `pyproject.toml`. |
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
Prowadź docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344-goal.md według references/prototype-delivery-phase-machine.md i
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
