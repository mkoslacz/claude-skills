# Goal — the PR/Jira change summary refuses exactly the placeholders its own skeleton wrote and left in place, and nothing else (OP-05)

**Toolkit version:** 16.12.65
**Generated:** 2026-12-02 20:35:00
**Goal doc:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261202-2035.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`

## Goal

Every PR and Jira task the toolkit produces for a foreign repository carries a summary in which no token the summary skeleton wrote is left in place, while every real value a tester needs passes, angle brackets included. This cycle itself ends at `cycle_complete: true`. A summary placeholder is exactly a token `summary_skeleton` wrote, recorded by the skeleton and refused while still present in any row cell, in any letter case. No pattern over angle brackets decides anything.

The root is `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`, `OP-05` only. Its other six findings were closed by the G-423 package.

The decisions:
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md#G-438-Q1` is Mateusz's: this one-card cycle and its criterion.
- `G-438-Q2` shipped attempt 3 as 16.12.65.
- The one question the first guide's IMPL-1 carries as `**Decision needed:**` is answered by a decision the coordinator records before wave 1; the first guide's `## Open at planning` names it.
- `G-162` and `G-175` carry the release authority.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10` keeps `high` implementation with Claude.

No reading or test opens another repository: every repository a test builds is synthetic, under a temporary directory it deletes.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's reading is the exact `Read how` command of `OP-05`'s `## Expected effects` row;
- `plan/shapes.py` is the first guide's, run verbatim from `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/op05/plan/`;
- the planning base is `bb56dc1803728e212b93eb64a1a15134a89cb1ab`;
- "this cycle's commits" are the commits its implementation reports list.

BC-4 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The source's own acceptance reading holds: the summary owner, its reader and its reference are in place, a complete summary renders, and its planted defects, the reading's `/reservation?id=<id>` row among them, are refused (`OP-05`). | `OP-05`'s Read how prints nothing; at `72beb502` it prints 3 lines. |
| BC-2 | A placeholder is exactly a token the skeleton recorded: every inherited placeholder shape is refused while its token is recorded and left in place, in any case and any position; a replaced token passes; and no angle-bracket pattern remains (`G-438-Q1`). | The first guide's IMPL-1 tests pass: each of the 34 placeholder cases yields exactly one refusal naming row, cell and token under its record; `/reservation?id=42` passes and `/reservation?id=<ID>` is refused under the record `['<id>']`. `python3 plan/shapes.py --record` prints `"refused_shapes": 34` and `"admitted_shapes": []`. `grep -n "SUMMARY_PLACEHOLDER" tools/pr_export.py` prints nothing. |
| BC-3 | Real values a tester needs pass in every summary the skeleton produced: shell redirection, XML bodies and responses, SQL comparisons with and without spaces, `< 100 PLN`, a JSON body (`…-verify-report-20261202-1853.md`, `…-1957.md`). | The first guide's IMPL-1 tests pass: each of the 8 real values yields `[]` under the skeleton's own record. `python3 plan/shapes.py --record` prints `"passing_values": 8` and `"refused_values": []`. |
| BC-4 | The batch lands without regressions: no test is deleted or weakened, the release gate stays green, and the files the card does not own stay unchanged (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,477: `Ran 6477 tests` at `ac83fe0d087a945a6fe96ba6f4a0c1573eb563ef`, on this host. In that run of record these pass: `tests.test_pr_export`, `tests.test_lightweight_contract`, `tests.test_skill_behaviour`, `tests.test_finding_prefix_census`, `tests.test_lifecycle_path_census` and `tests.test_artifact_layout`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --quiet bb56dc1803728e212b93eb64a1a15134a89cb1ab HEAD -- pr-export/SKILL.md start-impl/SKILL.md references/review-lifecycle.md references/finding_guard.py tools/lifecycle_gate_dispatch.py tools/critical_paths.py` exits 0, and `git diff --diff-filter=M --name-only bb56dc1803728e212b93eb64a1a15134a89cb1ab HEAD -- docs/audits docs/impl-guides` prints nothing. |
| BC-5 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-5; nie osłabiaj testów.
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
