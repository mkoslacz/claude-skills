# Goal — 16.12.70: the recurring defect classes fixed as classes, each census proven on its own past (v166 CR-01..CR-11)

**Toolkit version:** 16.12.69
**Generated:** 2026-12-04 23:10:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261204-2310.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v166.md`

## Goal

16.12.70 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- **Every class census is proven on its own class's past.** A class-history check puts each census's historical pre-fix bytes back over a copy of the tree, its own table included, and requires the census to report the instance's own site there; the three censuses v166 found blind on their own past report it, and every class this package fixes carries its seed (`G-449-D5-A`).
- **A refusal that renders the oracle's BLOCKED handover names the handover's lawful route.** The consumer's plain `resume` over a `GLOBAL_GATE` stop names its own committed act, the stop without an act names the operator act route, and `BOUND` names the budget amendment.
- **One owner per class.** One reach owner selects the tests of a writer, a wave close and the targeted gate, in both layouts; a wave close runs that reach, ruff, mypy and the wave's readings, and refuses a reddened reached module (`G-449-D10-B`, `D18`, `D22`). One gap deriver serves `launch-verify`, `launch-outcome` and `terminal`; one attempt owner reads every run of an attempt, a same-wave first pass included; the delegated close admits its corpus row from the writer-checks ledger; a protected owner returns the artifact path it preflighted.
- **The cells said to build both layouts build both**, and the one test red in layout new is repaired.
- **Every Definition-of-Done bullet carries a reading or a `judgment:` mark**, refused in the staged guide gate and read at each close (`G-449-D26-A`).
- **Fixture repositories run with Git's automatic maintenance off**, and a defect sighted twice makes `toolkit-repair`'s intake due before the next wave.
- **Each row that needs one carries a chain cell to `terminal` in both layouts**, its refused variant as negative control (`G-435-Q1`, `G-444-D6`).

The one root is `docs/audits/pragmatic-review-report-v166.md`, `CR-01` to `CR-11`.

The decisions:
- `docs/audits/operator-decisions-20261204-2305-v166-admission.md`: `G-450` (the package, one root, floor `low`, round bound 20, release 16.12.70).
- `docs/audits/operator-decisions-20261204-2152-speed-reliability-and-release-order.md`: `G-449-D5`, `D6`, `D10`, `D13`, `D18`, `D22`, `D23`, `D26` and `D27`.
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`: `G-444-D1` to `D9` and `P17`.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`: `G-435-Q1` (D1-A), `G-435-Q2` (D2-A), `G-435-Q3` (D3-A) and `G-429-Q1`.
- `G-162` (release authority) and `G-426` (blocker mode); `G-422-Q2`; `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md#G-428-Q13`.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: `standard` implementation goes to Codex Luna, and `high` stays with Claude.

No test reads or writes another repository, and no card reads, copies or changes a consumer repository. BC-2's replay reads a copy of the consumer's committed state under `.plumbrule/tmp.noindex/`, read only (`G-435-Q2`).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH`, `VIRTUAL_ENV`, `TMUX` and `TMUX_PANE` unset;
- compared with the values the first guide states.

Terms the cells use:
- **A row's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **The planning base** is `9c90028983151bfe82bc9425d0b3796473add058`.
- **Leads L2, L3, L5, L7, L10, L11, L16, L20, M17, M18, M19, M21 and M22** are the first guide's, run verbatim.

BC-7 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Every class census this package fixes fails on its own class's past: the class-history check runs every seed in the whole-tree gate, and each census reports the instance's own site on its pre-fix bytes, the three censuses v166 measured blind among them (v166 `CR-01`, `G-449-D5-A`). | v166 `CR-01`'s reading prints nothing; at the planning base it prints its three census paths. Lead L3 prints a list in which every entry ends with 0 failing seeds and which names at least `tests.test_admission_parity_census`, `tests.test_attempt_identity_census`, `tests.test_fixture_git_maintenance` and `tests.test_refusal_route_census`; at the planning base it prints `absent`. Lead L5 prints two counts of at least 1; at the planning base `0 0`. In the run of record `tests.test_class_history` passes. |
| BC-2 | A refusal that renders the oracle's BLOCKED handover names the route the handover names, so the consumer's plain `resume` names its own committed act (v166 `CR-02`, defect 1). | v166 `CR-02`'s reading prints nothing; at the planning base it prints three lines. The consumer replay, read only (`toolkit-repair` step 8): in a fresh `git clone --shared` of `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/replay-16169/consumer` under `.plumbrule/tmp.noindex/`, with a sparse `docs/` checkout detached at `9d9ff299b07d69f2b20a2007b5d6ea13509b7e35`, run from that clone's root `python3 <toolkit at the closing head>/tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261201-2009-booking-money-path-impl-guide-20261201-2009.md --verification docs/impl-guides/operator-findings-20261201-2009-booking-money-path-impl-guide-20261201-2009-verify-report-20261201-2305.md --ledger docs/cycle-state/review-cycle-delivery-20261201-1953-ledger-20261201-1953.md`: it exits 1, and its last line ends with a `Next:` route carrying `--global-gate-resumption` and `docs/audits/operator-decisions-20261203-1601-booking-money-path-resume.md#RESUME-01`; at the planning base it ends `Next: none at 16.12.69 — report it (toolkit-repair)`. The same command with `--global-gate-resumption 'docs/audits/operator-decisions-20261203-1601-booking-money-path-resume.md#RESUME-01'` exits 0, reading `verify dirty`, `stop_reason` null and `next_attempt` 2, as at the planning base. |
| BC-3 | Every step that runs tests for a change takes its selection from one reach owner, in both layouts: a wave close runs its reach set, ruff, mypy and the wave's readings and refuses a reddened reached module, and a writer runs every module that spells its changed message (v166 `CR-03`, `G-449-D10-B`, `D18`, `D22`). | v166 `CR-03`'s reading prints nothing; at the planning base it prints three lines. Lead L7 prints `(True, False, True, False, True)`; at the planning base `absent`. In the run of record `tests.test_gate_depth`, `tests.test_reach_census`, `tests.test_wave_driver`, `tests.test_wave_driver_2` and `tests.test_lifecycle_gate_dispatch` pass. |
| BC-4 | One gap deriver, one attempt owner whose same-wave first pass a final close reads, a corpus row admitted from the writer-checks ledger, and a protected publication that returns its artifact path (v166 `CR-04`, `CR-05`, `CR-07`, `CR-11`). | v166 `CR-04`'s, `CR-05`'s, `CR-07`'s and `CR-11`'s readings print nothing; at the planning base they print two, eight, one and two lines. Lead L16 prints `['c30-v165-w1', 'c30-v165-w2', 'c30-v165-w3', 'c30-v165-w4b']`; at the planning base the first three only. In the run of record `tests.test_gap_census`, `tests.test_attempt_identity_census`, `tests.test_delegated_record_census`, `tests.test_publication_census`, `tests.test_workflow_codex` and `tests.test_writer_checks` pass. |
| BC-5 | The delivery-flow cells run in layout new, every Definition-of-Done bullet carries a reading or a `judgment:` mark read at each close, fixture Git maintenance is off, and a second sighting makes the intake due (v166 `CR-06`, `CR-08`, `CR-09`, `CR-10`). | v166 `CR-06`'s, `CR-08`'s and `CR-09`'s readings print nothing; at the planning base they print three, four and 54 lines. v166 `CR-10`'s prints `1`; at the planning base `0`. Lead L10 prints `0 OK` (base `1 FAILED (failures=1)`); lead L11 prints `[]` (base `absent`); lead L20 prints `[('IMPL-1', 'echo block'), ('IMPL-1', 'echo bullet')]` (base: the first only); lead L2 prints `'false'` (base `''`). `wc -c < impl-guide/SKILL.md` prints `47997`. |
| BC-6 | Each row that needs one carries a chain cell to `terminal` in both layouts, with its refused variant as negative control, and no exemption is added (`G-435-Q1`, `G-444-D6`). | Leads M17, M18, M19, M21 and M22 print `['legacy', 'new']` for each of v166 `CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-07` and `CR-08`, then `True` and `10`; at the planning base `[]` for each. In the run of record, every module those cells name passes (`tests.test_global_gate_floor_chain_e2e`, `tests.test_with_run_chain_e2e`, `tests.test_dod_reading_chain_e2e`, `tests.test_wave_close_reach_chain_e2e`, `tests.test_same_wave_redispatch_chain_e2e` and their `_2` modules, as the first guide plans them), and so do `tests.test_consumer_chain_e2e.ChainCensusTests` and `UnshapedConsumerReportTests`. |
| BC-7 | The batch lands without regressions, moves nothing off a mandatory path and rewrites no committed lifecycle artifact. No test is deleted or weakened, and the release gate stays green (integrity, `G-428-Q13`). | Every command of `CLAUDE.md`'s published quality block exits 0 at that head. In the run of record, the whole-tree count is not below the guide baseline's 6,826 (`Ran 6826 tests` at `5f645d601aa8de28d04ee13a99b023f663e40ca0`, on this host). `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --quiet 9c90028983151bfe82bc9425d0b3796473add058 HEAD -- references/runtime-execution.md start-impl/SKILL.md impl-verify/SKILL.md review-cycle/SKILL.md references/finding_guard.py references/review-lifecycle.md` exits 0. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. `git diff --diff-filter=M --name-only 9c90028983151bfe82bc9425d0b3796473add058 HEAD -- docs/audits docs/impl-guides` prints nothing. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator. The one root is accounted for against the closing head; BC-2's consumer replay is read on a copy before the release.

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
Prowadź docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-8; nie osłabiaj testów.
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
