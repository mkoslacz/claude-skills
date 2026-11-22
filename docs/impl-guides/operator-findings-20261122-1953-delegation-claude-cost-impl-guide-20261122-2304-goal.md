# Goal — 16.12.26, second package: the delegated pipeline's Claude cost (operator findings 1953, OP-01 to OP-05) and close-round's own context re-record commit (pragmatic review v104 CR-02)

**Toolkit version:** 16.12.25
**Generated:** 2026-11-23 00:37:00
**Goal doc:** `docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261122-2304.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md`, `docs/audits/pragmatic-review-report-v104.md`

## Goal

16.12.26 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `CLAUDE.md`, which every Workflow subagent loads in its first message, keeps its rules, structure and gates. Its release history and five history bullets move verbatim into `docs/current-state-history.md`.
- The delegated integrator commits each card and runs its targeted tests only. Card readings stay with `close-round --final`, which records them, and with the independent verifier, and a seeded defect in a delegated card's reading is still recorded.
- `workflow_codex.py status` names each workstream of a delegated run in one of four plain-language states. The reference documents the one recovery route for an interrupted run: rerun the same prepared `launch.workflow.js`.
- `tools/delegation_usage.py` reads per-agent and per-role Claude usage from Workflow transcripts, each assistant message once, and each run's Codex usage from its `CODEX-USAGE` line. It reproduces the coordinator's medians and native-versus-delegated comparison from the same transcripts.
- `impl-verify/SKILL.md` names `wave_driver.py launch-verify` as the route that assembles a protected verifier launch, and the `missing_admission_coordinate: accepted_model` stop of a bare `Agent(prompt)`. Its context figures are re-recorded and no ceiling is raised.
- `close-round`'s `context` step stages the re-record it wrote, and the `commit` step lands it, so a final wave that moves a context figure but no maximum closes in one run.
- No consumer repository is read or changed by this delivery.

The roots, in order, are `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md` (`OP-01` to `OP-05`) and `docs/audits/pragmatic-review-report-v104.md` (`CR-02`).

The decisions:
- `docs/audits/operator-decisions-20261122-2300-v104-routes.md#G-275` routes v104 `CR-02` into this package, verified and measured with the delegation findings and released in 16.12.26.
- `#G-276` makes v104's first open question `OP-05`.
- `#G-277` builds no closure route for a committed pre-admission-blocked verification.
- v104 `CR-01` is outside this package's cards: the coordinator repaired it inline (`170e9649`) and closed it `landed` (G-279). The second root's closing outcome re-reads that row as the root's own inline repair.
- The operator's delivery constraint is one release (`B-09`). G-162 and G-175 carry the release authority.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

The cost effect of the first two properties sits in later runs' transcripts. The closing outcome observes it with the new reader and gates nothing on it: the first-turn cache write of the second launcher of a parallel pair (57,705 and 58,034 tokens in run `c30-v102-w1`) and the integrator output median against 14,431, in a run launched by a session started after the release.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset), and each is compared with the values the first guide states. The source's readings are the exact `Read how` commands of its `## Expected effects` rows, and the leads are the first guide's, run verbatim. IMPL-3's and IMPL-4's leads read the retained run `records.noindex/c30-v102-w1` and this session's Workflow transcripts, read only. BC-8 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | `CLAUDE.md` is smaller, keeps its ten sections, and its 21 history bullets live verbatim in `docs/current-state-history.md` (`OP-01`). | `OP-01`'s Read how prints a `CLAUDE.md` size of at most 74,400 B, a `## Current state` size of at most 28,600 B and the ten level-2 headings in the planning base's order; the planning base `1195950f7ccf43f1c975575d2cb4958e1ca81421` prints `101339 55501`. The first guide's IMPL-1 lead, its `CLAUDE.md` lead, prints `21 0 0 0`. The closing outcome owner of the first root records both lines beside `OP-01`'s verdict. |
| BC-2 | The integrator brief owes no reading or control row, and a seeded defect in a delegated card's reading is still recorded by close-round (`OP-02`). | `OP-02`'s Read how prints `[]`, where the planning base prints its four sentences, and its negative control prints `[]`. The first guide's IMPL-2 lead, its `tests/test_delegated_pipeline_integrity.py` lead, prints `<n> 0 0` with `n` at least 1. |
| BC-3 | A delegated run's status reads per workstream in plain language, and one paragraph documents the rerun route (`OP-03`). | `OP-03`'s Read how prints `<n> 0 0 1` with `n` at least 3, where the planning base prints `1 0 1 0`. The first guide's IMPL-3 lead, its `tools/workflow_codex.py` lead, prints `0 ['codex-A: result ready', 'codex-B: result ready']`, where the planning base prints `2 []`. |
| BC-4 | The usage reader reproduces the coordinator's three medians and the native-versus-delegated comparison from the same transcripts (`OP-04`). | `OP-04`'s Read how prints `<n> 0 0` with `n` at least 7, where the planning base prints `1 0 1`. The first guide's IMPL-4 medians lead prints `4570.5 14431.0 42643.0`. Its comparison lead prints `[(7, 83881, 411499, 1936), (4, 86482, 245711, 4068), (13, 180057, 1160455, 8089), (41, 363508, 5708307, 34845)] (20836079, 20516992, 124107, 93674)`. |
| BC-5 | `impl-verify`'s fresh-session section names the launch route and the `accepted_model` stop, and its pinned phrases stay (`OP-05`). | `OP-05`'s Read how prints `<n> True True`, where the planning base prints `3347 False False`, and its negative control prints `1711 False False`. `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_impl_verify_requires_a_launched_verifier_with_explicit_selectors tests.test_runtime_execution_contract.ProtectedLaunchDocumentationTests` prints `OK`. |
| BC-6 | A final close commits the re-record its context step wrote, reading the outputs from the one derivation (v104 `CR-02`). | `CR-02`'s Read how prints `0`, where the planning base prints `1`. The first guide's IMPL-6 class lead prints `10 0 0` and its reuse lead prints `True`. |
| BC-7 | The recorded context figures match the live bytes, no ceiling was raised, and every skill stays within its payload target. | `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. The fixture's delivery ceiling is still 264,000 B, and `impl-verify/SKILL.md` is at most 46,644 B. `python3 tools/skill_payload_budget.py` exits 0. |
| BC-8 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,044, `Ran 6044 tests` at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. In that run of record, the following pass: `tests.test_workflow_codex`, `tests.test_delegated_pipeline_integrity`, `tests.test_integrator_brief_rows`, `tests.test_delegation_usage`, `tests.test_wave_driver`, `tests.test_continuous_mode_contract`, `tests.test_version_consistency`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract` and `tests.test_runtime_execution_contract`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-9 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with each closing outcome as `--outcome` in root order and its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-9; nie osłabiaj testów.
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
