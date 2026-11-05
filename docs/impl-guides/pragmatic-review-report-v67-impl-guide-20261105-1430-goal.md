# Goal — 16.12.7: `launch-outcome` drops a held target ref that a committed decision closed, and the delegated integrator and fix briefs name the one route that commits their worktree (pragmatic reviews v67 and v68)

**Toolkit version:** 16.12.5
**Generated:** 2026-11-05 14:50:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v67-impl-guide-20261105-1430-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v67-impl-guide-20261105-1430.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261105-1430.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v67.md`, `docs/audits/pragmatic-review-report-v68.md`

## Goal

16.12.7 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `wave_driver.py launch-outcome` drops from the latest observation's exact target subset each ref that a committed decision row the canonical reader admits closes, as `observe` and `resume` already do. A ref no admitted decision closes, and a decision only an uncommitted lifecycle file carries, still refuse. This repository's own 16.12.5 closing launch, pinned at the commit of its `landed` row, then assembles with no refusal.
- The integrator and fix briefs a delegated workstream receives name `lifecycle_gate_dispatch.py --root <worktree> --commit-index --message-file <file> --path <each staged path>` as the route that commits their worktree, never `--execute --then-commit`, and keep the `cd <worktree> && ` rule and the toplevel check. The route, run as written, commits the stage's own linked worktree.
- No consumer repository is read or changed by this delivery.

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v67.md` (`CR-01`);
- `docs/audits/pragmatic-review-report-v68.md` (`CR-01`).

`docs/audits/operator-decisions-20261105-1410-v67-v68-join-16127.md#G-199` admits both reviews into this one 16.12.7 guide, both findings carded, with v68 `CR-01` as a card rather than an inline repair. It makes the closing outcomes of 16.12.4 and 16.12.5 wait for this release, and it leaves v67 Q2 and Q3 and v68 Q2 open for the operator. It rests on the standing release authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`. The delivery is delegated under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). BC-1 to BC-5 are compared with the values the first guide's IMPL-1 and IMPL-2 state. BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A held target ref that a committed decision closed no longer blocks a closing outcome launch (v67 `CR-01`, production effect at fixture level). A ledger whose latest `O(0)` holds a target ref that a committed `rejected` row closes makes the shipped `launch-outcome --ledger` exit 0 with status `ok`. | v67 `CR-01`'s reading, which the first guide's IMPL-1 `#### Reading at guide time` copies verbatim, prints `OK`. |
| BC-2 | The decision closure admits nothing else (v67 `CR-01`). A ref no admitted decision closes still refuses `latest O(n) has a non-empty exact target subset`. A decision only an uncommitted lifecycle file carries refuses by name. A decision-closed ref beside an effect-pending `EFF` ref leaves the `EFF` ref to its own check, and the lifecycle gap rule is unchanged. | `python3 -m unittest tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_an_uncommitted_decision_does_not_close_a_target_ref tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_a_decision_closed_ref_leaves_the_effect_pending_subset_to_its_check tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_latest_subset_with_any_non_effect_ref_keeps_the_existing_refusal tests.test_wave_driver.LaunchOutcomeTests.test_observation_requires_continuous_rows_and_an_empty_latest_target_subset_before_output tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_inline_repair_commits` prints `OK` (`Ran 5 tests`). |
| BC-3 | This repository's own 16.12.5 closing outcome launches (v67 `CR-01`, live production effect). The shipped `launch-outcome` over a clean clone pinned at `2576591a`, the commit of G-198's `landed` row, with that cycle's ledger and its two retained collections, exits 0, and all ten steps of its protected launch read `ok`. | The closing outcome owner of `docs/audits/pragmatic-review-report-v67.md` runs the first guide's IMPL-1 live reading, its second reading lead, from the toolkit repository root at the closing head, after `python3 tools/claude_models.py refresh`. Beside `CR-01`'s verdict it records the two printed lines: `exit 0` and `[('observation', 'ok'), ('capture', 'ok'), ('collect', 'ok'), ('merge', 'ok'), ('launch-preconditions', 'ok'), ('admitted-state', 'ok'), ('preflight', 'ok'), ('launch-context', 'ok'), ('payload', 'ok'), ('dispatch-calls', 'ok')]`. If an input is gone from this host, the owner records the reading as unavailable and names the missing input, and BC-3 is not met. |
| BC-4 | A committing stage's brief names the route that commits its worktree (v68 `CR-01`, production effect at fixture level). A workstream the real delegated `prepare` renders has briefs naming the route 0, 1 and 1 times for its launcher, integrator and fix stages, with equal routes. The `cd <worktree> && ` rule and the toplevel check stay once in each committing brief. The integrator's route, run as written, exits 0 and commits the stage's own linked worktree. | v68 `CR-01`'s reading, which the first guide's IMPL-2 copies verbatim, prints `OK`, and `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests tests.test_workflow_codex.WorkflowCodexTests.test_resume_refuses_a_changed_stage_route_and_rewrites_no_brief tests.test_workflow_codex.WorkflowCodexTests.test_every_stage_brief_states_its_real_workspace_mode` prints `OK`. |
| BC-5 | The briefs that the economy integrator of this repository's own wave `c23-16126-w1` would now receive name its route (v68 `CR-01`, live production effect). The shipped `stages`, rendering workstream B of `c23-16126-w1` from its retained spec and model evidence, names the route once in the integrator brief, once in the fix brief and never in the launcher brief, with `--root` B's own worktree. | The closing outcome owner of `docs/audits/pragmatic-review-report-v68.md` runs the first guide's IMPL-2 live reading, its second reading lead, from the toolkit repository root at the closing head. Beside `CR-01`'s verdict it records the two printed lines: `{'launcher': 0, 'integrator': 1, 'fix': 1}` and `True ['/usr/local/opt/python@3.14/bin/python3.14', '<toolkit>/tools/lifecycle_gate_dispatch.py', '--root', '/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-16126-w1/worktrees/B', '--commit-index']`. If an input is gone from this host, the owner records the reading as unavailable and names the missing input, and BC-5 is not met. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,965 (`Ran 5965 tests` at `2e1d8b63b51dae2daecfb7f38baaf662ce866703`, the 16.12.6 release gate, which the planning base `35001ff998d0fb95e072aec57d28db82101ad433` changes by three lifecycle reports only). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcomes as `--outcome` and their `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v67-impl-guide-20261105-1430-goal.md według references/prototype-delivery-phase-machine.md i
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
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
