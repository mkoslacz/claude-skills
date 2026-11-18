# Goal — 16.12.19: the convention-fit check in the code-review skills, and wherever else it is owed (operator findings 20261118-1704)

**Toolkit version:** 16.12.18
**Generated:** 2026-11-18 17:55:00
**Goal doc:** `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261118-1704.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md`

## Goal

16.12.19 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- The extended review, the latest-changes review and the fresh redo audit apply the convention-fit check `impl-verify` 2f gained in 16.12.14 (the repository's conventions read repository-wide, existing code, and mechanisms the repository or a declared dependency already provides) each to its own subject: the whole project, a diff's added code against the whole repository, and the whole current tree. The subtractive review's area 6 proposes for removal a value, helper or mechanism restated beside existing code or a declared dependency.
- `references/convention-fit.md` is the one copy of that check: subject-neutral, cited with a condition word by every consumer, and on no skill's mandatory path. `impl-verify` 2f and the reference's measured verdicts are unchanged.
- No recorded context figure moves: `redo-code-review/SKILL.md`, on the `review` family's maximum invocation, stays byte-neutral.
- No consumer repository is read or changed by this delivery.

The root is `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md` (`OP-01` to `OP-04`), promoted from Mateusz's 2026-11-18 request that the check also run in the extended and the latest-changes review, and wherever else it is owed (its E-01). The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`, and the coordinator releases it under `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset), and each is compared with the values the first guide states. The source's readings are the exact `Read how` commands of its `## Expected effects` rows, and the leads are the first guide's, run verbatim. BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The extended review hands its C1 reviewer the shared check with the whole project as its subject, and the reference opens on no single consumer (`OP-01`) | `OP-01`'s Read how prints one paragraph of `extended-code-review/SKILL.md` that cites `references/convention-fit.md` in a sentence carrying a condition word and names the whole project as its subject, then one paragraph of the reference opening `Read this file only when` that does not name `impl-verify` 2f as its only reader. The planning base `0ccffe98070fc0fd034fa810f1dd7644d8da6c4d` prints `[]` and the 2f-only opening. The closing outcome owner of the root records both lines beside `OP-01`'s verdict. |
| BC-2 | The latest-changes review checks a diff's added code against the whole repository, never the changed file alone (`OP-02`) | `OP-02`'s Read how prints exactly one line opening `- **Convention fit**` that cites `references/convention-fit.md`; the planning base prints the "Convention drift" line. |
| BC-3 | The fresh redo audit applies the same check to the whole tree, and its file stays byte-neutral (`OP-03`) | `OP-03`'s Read how prints the one Step 2 item-3 line that gives C1's brief `references/convention-fit.md`; the planning base prints the `CLAUDE.md`-only item. The first guide's lead C, `python3 -c "print(len(open('redo-code-review/SKILL.md','rb').read()))"`, prints `19664`. |
| BC-4 | The subtractive review's area 6 names a value or mechanism restated beside existing code or a declared dependency, the existing one surviving (`OP-04`) | `OP-04`'s Read how prints area 6 with exactly one more bullet before its removal shape, citing checks 2 and 3 of `references/convention-fit.md`, and the other four lines as at the planning base. |
| BC-5 | The check stays one copy on no mandatory path, `impl-verify`'s use of it holds, and no recorded context figure moved | The first guide's lead A prints `[]`. Lead B prints `impl-verify`'s 2f subsection and then `[('Restated enum value', 'IV-nn'), ('Rebuilt framework component', 'IV-nn'), ('Missing role suffix', 'IV-nn'), ('Reuse control', 'none')]`. Lead D, `python3 tools/context_budget_rerecord.py check --root .`, prints `context budget: check OK; 0 files changed`. `git grep -l -F '**Existing mechanism.**' -- ':!docs'` prints only `references/convention-fit.md`. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity) | The whole-tree count at the closing head is not below the guide baseline's 6,028, `Ran 6028 tests` at `fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9`, the 16.12.18 release gate. In that run of record, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_goal_loop_contract`, `tests.test_tests_review_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_context_budget_rerecord` pass. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcome as `--outcome` and its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-goal.md według references/prototype-delivery-phase-machine.md i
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
