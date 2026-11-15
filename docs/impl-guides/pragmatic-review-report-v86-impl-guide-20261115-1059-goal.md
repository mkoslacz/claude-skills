# Goal — 16.12.14 second package: delivered code fits the target repository's code, conventions and libraries (pragmatic review v86 CR-02 and the convention-fit operator findings)

**Toolkit version:** 16.12.13
**Generated:** 2026-11-15 13:55:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261115-1059.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v86.md`, `docs/audits/operator-findings-20261115-1059-convention-fit.md`

## Goal

16.12.14 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `impl-verify`'s holistic audit turns a conflict or duplication, across cards or of repo code, into an `IV-nn` (`docs/audits/pragmatic-review-report-v86.md#CR-02`), and a `low` `IV-nn` under a `medium` floor stays open and visible without blocking the floor terminator, while a `medium` one still requires its replan (G-242). The lifecycle oracle applies the severity floor to a verification's IVs as it already applies it to a full re-audit's fresh CRs.
- `impl-verify` 2d checks the patterns documented in `CLAUDE.md` or `AGENTS.md` and the files they import (`OP-01`), and the context figures that line moves are re-recorded.
- The shared `CLAUDE.md` template prefers the repository's existing enum or constant and reads how the rest of the repository solves the same thing (`OP-02`).
- A Review Cycle that starts in a repository with no toolkit history first records a one-time inventory in the toolkit-owned `docs/plumbrule/repo-conventions.md`: declared dependencies with the capability each provides, framework components in use, a role-suffix census and the homes of shared helpers and enums, never in the team's `CLAUDE.md`. Every guide cites it, and a card that creates a module says why no existing library or component suffices (`OP-03` to `OP-05`).
- `impl-verify` checks each attempted card's new code against the repository's conventions, its existing code and the libraries it already declares, one `IV-nn` per miss naming the card (`OP-06`). The check is a verifier judgment carried by one on-demand reference, cited only conditionally.

The two roots, in order, are `docs/audits/pragmatic-review-report-v86.md` (`CR-02`; `CR-01` is closed `landed` by G-243 and is re-read at its closing outcome) and `docs/audits/operator-findings-20261115-1059-convention-fit.md` (`OP-01` to `OP-06`).

Mateusz decided every item: G-238, G-240, G-241 and G-242 in `docs/audits/operator-decisions-20261114-1911-v86-questions.md`, and G-244, G-245 and G-247 in `docs/audits/operator-decisions-20261115-1047-16-12-14-scope-and-repo-inventory.md`; on 2026-11-15 he also asked for the convention-fit check (`OP-06`, the source report's E-19). This package is released with the v85 package as one 16.12.14 (G-244). The `standard` agent is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`; the `high` agent runs natively.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). The test readings build their repositories under temporary directories they delete. BC-7 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | `impl-verify`'s holistic audit emits a conflict or duplication, across cards or of repo code, as an `IV-nn` (v86 `CR-02`). | The closing outcome owner of `docs/audits/pragmatic-review-report-v86.md` re-runs `CR-02`'s reading, which the first guide's IMPL-1 copies verbatim, and records the printed `` '#### 3a. Consistency across cards\n- Conflict or duplication, across cards or of repo code: `IV-nn`.\n' ``, where the planning base `cc00d24cde0d6a32f7340cf0d4584b22c230d509` prints the "Check cross-workstream conflicts, shared code, and duplication." bullet. It also re-reads the inline `landed` row G-243 and records that its reading still prints its `Value at decision`. |
| BC-2 | A `low` `IV-nn` under a `medium` floor stays open and visible and does not block the floor terminator, while a `medium` one still requires its target-IV replan (G-242, production effect through the public `observe` and `resume`). | `python3 -m unittest tests.test_review_cycle_phase_contract.BelowFloorIvTests tests.test_round_close_outcome_resume.CycleScopedReconcileTests.test_an_open_below_floor_iv_of_the_cycle_does_not_block_cycle_complete tests.test_delivery_flow_e2e_2.DeliveryFlowSlowE2ETests.test_a_low_iv_under_a_medium_floor_stays_open_without_blocking tests.test_delivery_flow_e2e_2.DeliveryFlowSlowE2ETests.test_a_medium_iv_under_a_medium_floor_still_requires_its_replan` prints `OK`. At the planning base the same delivery-flow scenario leaves `resume` at `verify dirty` with the target-IV replan due (the first guide's IMPL-1 planning probe). |
| BC-3 | `impl-verify` 2d checks the patterns documented in `CLAUDE.md` or `AGENTS.md` and the files they import, and the context figures it moves are re-recorded (`OP-01`). | The closing outcome owner of `docs/audits/operator-findings-20261115-1059-convention-fit.md` re-runs `OP-01`'s reading and records the second bullet `- Does the new code respect project patterns documented in CLAUDE.md or AGENTS.md and the files they import (architecture, conventions, module template)`. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and the first guide's IMPL-2 lead prints a value under `240000`. |
| BC-4 | The shared `CLAUDE.md` template prefers the existing enum or constant and reads how the rest of the repository solves the same thing (`OP-02`). | The same owner re-runs `OP-02`'s reading and records `["- [ ] Read existing code in the module you're modifying and how the rest of the repository solves the same thing", '- [ ] No magic values — the existing enum or constant first, else a named one']`, where the planning base prints the two old lines. |
| BC-5 | A cycle in a repository with no toolkit history records a one-time inventory in `docs/plumbrule/repo-conventions.md`, never in the team's `CLAUDE.md`, every guide cites it, and a card creating a module gives its reason (`OP-03` to `OP-05`). | The same owner re-runs `OP-03`, `OP-04` and `OP-05`'s readings and records the values the first guide's IMPL-4 Definition of Done names, where the planning base prints the old 1b and `None`, `[]`, `[]` and `None`, and `[]`. IMPL-4's mandatory-path check prints `[]`, and `python3 tools/skill_payload_budget.py` exits 0. |
| BC-6 | `impl-verify` checks each attempted card's new code for convention fit, against the repository's conventions, its existing code and the libraries it declares, and records each miss as an `IV-nn` naming the card (`OP-06`). | The same owner re-runs `OP-06`'s reading and records the `#### 2f. Convention fit` subsection, whose one bullet cites `references/convention-fit.md` conditionally, and `[('Restated enum value', 'IV-nn'), ('Rebuilt framework component', 'IV-nn'), ('Missing role suffix', 'IV-nn'), ('Reuse control', 'none')]`, where the planning base prints `None` and `None`. The first guide's IMPL-5 mandatory-path lead prints `[]`. Whether a verifier reaches those verdicts on consumer code is the closing outcome's observation, not this criterion. |
| BC-7 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,005, `Ran 6005 tests` at `8f4acd086cf54e1b88e040b39d9ed7b0b9b83d41`, the 16.12.13 release gate. In that run of record, `tests.test_review_cycle_phase_contract`, `tests.test_round_close_outcome_resume`, `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3`, `tests.test_round_close`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_version_consistency` and `tests.test_project_context_contract` pass. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>` runs with both closing outcomes as `--outcome`, in root order, and their `--outcome-accounting`. It prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-goal.md według references/prototype-delivery-phase-machine.md i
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
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
