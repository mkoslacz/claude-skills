# Goal — 16.12.26: the staged gate reads a target-IV replan through `resume`'s own admission before its commit, and Step 1.6 and continuous mode card what an unconfirmed proposal leaves (pragmatic review v102)

**Toolkit version:** 16.12.25
**Generated:** 2026-11-22 17:59:43
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v102-impl-guide-20261121-1200-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v102-impl-guide-20261121-1200.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261121-1200.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v102.md`

## Goal

16.12.26 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- The staged gate reads a staged target-IV replan through `resume`'s own admission, before the commit that would make any corrected successor a fork. `round_close.prospective_replan_errors` runs `resume_machine`, admission-only, over the guide's index blob with the one execution ledger its `Parent cycle` names, and one `corpus-sweep` test of the runtime reader calls it for every guide staged as new. Three replans are each refused at staging with `resume`'s own text: one that omits an at-floor target IV no committed decision closed, a second guide from a head that already started one, and one staged before the observation that binds the cycle's moved open set. A covering replan is admitted. A guide that is no target-IV replan reads no ledger. `resume`, its coverage predicate and its fork refusal are unchanged.
- `impl-guide/SKILL.md` Step 1, item 6 and the `proposed decision row` row of `references/continuous-mode.md` name the one exception to the no-card default: a target-IV replan cards an IV whose proposed decision the operator did not confirm.
- `impl-guide/SKILL.md` stays under the 48,000 B target, and the context figures its bytes move are re-recorded once, in their own commit.
- No consumer repository is changed by this delivery. v102 `CR-01`'s own reading clones one consumer worktree, read only.

The root is `docs/audits/pragmatic-review-report-v102.md` (`CR-01` and `CR-02`).

`docs/audits/operator-decisions-20261121-1157-v102-routes.md#G-273` admits both findings into 16.12.26 through the full route: guide, wave, close-round, verification and closing outcome. Its floor is `low`, and neither finding is an inline repair. `docs/audits/operator-decisions-20261121-1157-v102-routes.md#G-274` answers v102's Q1: no route that supersedes a committed, attempted target-IV replan is built. G-273 rests on the standing instructions `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`. The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset), and each is compared with the values the first guide states. The source's readings are the exact `Read how` commands of its `## Expected effects` rows, and the leads are the first guide's, run verbatim. BC-1's reading leaves its sparse clone under the work root's `.plumbrule/tmp.noindex/`, and BC-2's reading deletes its own temporary directory. BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The consumer's IV-omitting replan is refused at staging and its covering successor is admitted (v102 `CR-01`, the production effect on the consumer's own bytes). Staged on its parent commit `897b5989`, the 0520 guide of `d977cbc4` fails the real staged gate and the 0900 guide of `a587feea` passes it. | `CR-01`'s Read how prints `1` at the closing head, and its positive control, the same command staging `a587feea`'s `…-0900.md` instead, prints `0`. At `e7c31e12` the reading printed `0` (`test.log` §4). The closing outcome owner of `docs/audits/pragmatic-review-report-v102.md` records both lines beside `CR-01`'s verdict. The reading needs the consumer worktree `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102` and its commits `897b5989`, `d977cbc4` and `a587feea`, read only. |
| BC-2 | This toolkit's own 16.9.0 target-IV replan, staged on its parent commit `ca6b7209`, is refused by the real staged gate with `resume`'s remedy (v102 `CR-01`, the production effect on this toolkit's own history). | The first guide's IMPL-1 third lead, its `tools/round_close.py` lead, run verbatim from a clean clone of the closing head as the toolkit root, exits 0 and prints `1 True`. The planning base `43cb7aa15e28c747337e0e00953399e32ed04950` prints `0 False`. The closing outcome owner of `docs/audits/pragmatic-review-report-v102.md` records the line the final close recorded beside `CR-01`'s verdict. |
| BC-3 | The staged reading is `resume`'s own reading, case for case, and a guide that is no target-IV replan reads no ledger (v102 `CR-01`). | The first guide's IMPL-1 first lead, its `tests/test_round_close_2.py` lead, prints `OK` (`Ran 4 tests`). `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests` prints `OK` in its own invocation. IMPL-1's second lead, its `tests/test_runtime_execution_contract.py` lead, prints `1 0 0 ['no guide is staged as new; this sweep reads only a guide before its commit, because resume itself reads every committed one']`, where the planning base prints `1 0 1 []`. |
| BC-4 | Step 1, item 6 and the continuous-mode gate table name the target-IV replan exception, and every other default keeps its no-card wording (v102 `CR-02`). | `CR-02`'s Read how prints `impl-guide/SKILL.md:1` and `references/continuous-mode.md:1`, and its negative control over `review-cycle/SKILL.md` prints `0`; the planning base prints `:0` for both files. The first guide's IMPL-2 lead, its `impl-guide/SKILL.md` lead, prints `True True True`, where the planning base prints `False False False`. The closing outcome owner of `docs/audits/pragmatic-review-report-v102.md` records both lines beside `CR-02`'s verdict. |
| BC-5 | The planning skill stays within its payload target, and the recorded context figures match the live bytes. | `python3 tools/skill_payload_budget.py` exits 0 and names `impl-guide` under the 48,000 B target. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,039, `Ran 6039 tests` at `edc907c021f5a9e5d11de2f2a19b03c58408b049`, the 16.12.25 release gate. In that run of record, `tests.test_round_close_2`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_continuous_mode_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract_2`, `tests.test_falsifiable_card_contract` and `tests.test_lightweight_contract` pass. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcome as `--outcome` and its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v102-impl-guide-20261121-1200-goal.md według references/prototype-delivery-phase-machine.md i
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
